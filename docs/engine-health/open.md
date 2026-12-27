# Engine health — what is still wrong, and how to find out why

**The working document for one open investigation into the engine itself.**
It holds only what is **unresolved**: the symptoms still present, the
hypotheses still standing, and the test that would confirm or kill each one.
It has an end date. When every symptom below is either fixed or shown to be
normal for this engine, the file is deleted.

| file | what is in it |
|---|---|
| **this one** | symptoms → hypotheses → tests. Short on purpose |
| `refuted.md` | every hypothesis **settled against** and every symptom closed, with what settled it. Read it before proposing something |
| `vcds.md` | the VCDS blocks read on this car, their specifications, and how to record them |
| `vehicle-history.md` | the service record: parts, dates, distances. **Stays when this investigation closes** |
| `idle-log.md` | **the diary of the idle investigation**: what was done and measured at each stage. **Stays** |
| `plan.md` | **the planned fixes, in order**. Emptied as the work is done |
| `lambda-adaptation.md` | **032's negative idle cell**: every reading, what the data say, its causes ranked (since 28/11) |
| `../proposals.md` | **what could be done next, in one list** — on the car, in the ECU, in the tools and in the converter, the reviews of 10/12 to 18/12 behind it; a proposal, not the plan (until 18/12 `roi-plan.md` here) |
| `audit-responses.md` | **the response to every finding of the independent audit** (`docs/audit/engine-health/`, the auditor's; since 15/12), by its ID |

**The full text this file was condensed from** is in git: before 18/12,
[open.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/open.md);
on 2/12/2026 canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md); on
20/10/2026 canfuel's [`d327332:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/d327332/docs/engine-health/open.md). The dated log
before it: canfuel's [`7c69883:docs/engine-health.md`](https://github.com/PoJD/canfuel/blob/7c69883/docs/engine-health.md). Nothing in the tree
depends on any of them.

**Rules for this file.** A hypothesis that is refuted, or a symptom that
closes, moves to `refuted.md` in the same commit and leaves this file. A
new measurement goes into the evidence of the symptom and of every
hypothesis it touches, not into a dated section. Owner reports are marked
*owner*; general engine knowledge *general*; an inference *reasoned*.
**Every new observation of the owner's is checked against the symptom
list, and the owner decides** whether it is a symptom. When the symptom
list changes, every fit table gains or loses the column in the same commit
and the ranked list is re-read.

⚠ **Nothing here changes a constant in `src/`** (canfuel's). `IdleHealth` and the start
bytes on 0x604 are one of the instruments ([`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md)).

---

## Where it stands — 27 December 2026

*Only the current state. What was done and measured, day by day, is
`idle-log.md`; each result is in the evidence of its symptom and
hypotheses below. Every reading of 16–17/12 as it was written that day:
[open.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/open.md);
of 16/12, canfuel's [`ca2afc4:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/ca2afc4/docs/engine-health/open.md);
of 2–8/12, canfuel's [`d8cbf35:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/d8cbf35/docs/engine-health/open.md).*

**The image in the ECU:
`cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target-closed-cut-cap-tooth-early-vent-tel9`,
release 13** (written 26/12, 20:35, `19f75bf9…3ce9`, over release 12; *Last done*,
below): release 12 with the trim's centre at 128 / 131 / 137 / 132, its reach six steps
and a quicker rule, the spark at 5,000 rpm a step back, a little fuel back to cylinder
4 at a light load, the lambda loop's jump at 8, **the idle's injection ended thirty
teeth earlier by itself** (`tooth48+early30`; release 12's idle one request over CAN
away), the front probe's threshold as a setting, off, and a RESTORE of the idle's kept
setting. **The image before it,
`cylg-adv8-swing6-throttle-gate-wot5-air2-target-closed-cut-cap-tooth-vent-tel9`,
release 12** (written 25/12, about 03:14, `1adba47d…be3f`, over release 11): release 11's maps to the byte with **the idle's timed spark told the
crank's last tooth** (`tooth48`, in force by itself, release 11's idle one request
over CAN away), the coils' interrupt mended and the venting valve's test opened more
gently. **The image before it,
`cylg-adv8-swing6-throttle-gate-wot5-air2-target-closed-cut-cap-tel9`,
release 11** (written 24/12, 03:38, `829d277f…71b1`, over release 10): release 10 with the fuel off the idle and the spark at full
throttle found by driving in the maps, less spark in warm intake air, the
image's own idle four 131 / 127 / 136 / 134 and the trim's step of two. **The
image before it, `cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-cap-tel9`,
release 10** (written 23/12, 22:12, `3a341476…a590`, over release 9): release 9 with **the load's cap at the top row raised**, the
ECU's frames made anew and the spark and the fuel moved over CAN — **and kept
in it from 24/12 the fuel off the idle found by driving**, +3 / +2 / −1 / −4
steps on 1 / 2 / 3 / 4 at part throttle. **The image before it,
`cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8`,
release 9** (written 23/12, 01:49, `eff80e17…43ca`, over release 7): release 7 with **the overrun's fuel cut held to a pedal
let go**, a load of 22 or under. **The image before it,
`cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-tel8`, release 7**
(written 22/12, 22:35, `10fdeee6…b6cf`, over release 6): release 6 with **the released pedal's spark at the main map's
from 1,800 rpm and a load of 26**, and **the trim feeding cylinders 1
and 3 until they stand 0.3 units of roughness under 2 and 4**; the trim
runs, from B, the owner's decision of 22/12. **The image before it,
`cylb-adv8-swing6-throttle-gate-wot4-air-tel8`, release 6** (written
21/12 late evening, `5a8fdb09…30f8`, over release 3): release 3's maps,
frames and front-probe ring, **set B — 1=128 2=128 3=138 4=134 — the
image's own four, and the ECU trimming them itself at a standing
idle**. **The image before it,
`cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7`, release 3** (written
21/12, about 11:00–11:30, `d4e431f1…85d9`, over release 2): release 2
with **the intake-air spark map's row at 5,000 rpm lowered** and **the
front probe at every conversion on a third frame, 0x6B3**, set B SAVED
in it. **The image before it,
`cyl2860-adv8-swing6-throttle-gate-wot4-tel6`, release 2** (written
20/12, 23:06–23:22, `bc6e786f…09e2`, over release 1 of 21:37, which
sent no status before the start and was never started): the image
before it with the code that chooses the idle's four bytes over CAN
before the start, or keeps a set in the ECU for every later start, its
status 0x6B2 sent before the start and with the engine running.
**The image before it,
`cyl2860-adv8-swing6-throttle-gate-wot4-tel4`**
(written 20/12, 04:14, `8f975bc1…4f33`; its first drive read, `97`): the image
before it with **the fuel factor a map for each cylinder**, 130 / 136 /
134 / 128 on 1 / 3 / 4 / 2 at the idle, the rest as it was. **The image
before it, `fuel34b-adv8-swing6-throttle-gate-wot4-tel4.bin`**
(written 19/12 late night, `12c9196b…f1a5`; `…-wot4-tel3` of 19/12
evening, `ae64df76…5789`, but for one byte of the second frame):
**`wot4`'s maps** — `wot3`'s
(written 17/12, `69cc4028…8707`) with the row at 5,000 rpm back at the
original's cells — **the ECU's own frames 0x6B0 and 0x6B1** with the
ignition on and the engine running, **and the clearing of the fault
memory on a frame from the bus**. The maps:
- **the lambda controller's smaller swing, 6 / 20**, and **the ECU's
  throttle model fitted to the throttle body of 2/10** (`image`, `85`;
  *the owner*, 16/12: the new body stays, the map is brought to it;
  H23, *The model fitted*);
- **the spark 8 steps earlier at the idle** (since `fuel134-adv8`,
  `81`; +10 and +12 declined, *the owner*, 16/12);
- **the fuel factor on 3 and 4 alone at 134** (until `cyl2860`) — after the loop 3 and 4
  +2.3 %, 1 and 2 −2.3 %, the pairs fed alike as on `78` at three
  fifths of its step — and **misfire detection's load gate at 26**
  (`gate`, `86`);
- **the spark's full-throttle corner**, each row on the columns of load
  its own pulls read (120–150 to 5,600 rpm, 110–140 above; `A6` stands
  at 137–141 to 5,500 rpm and 121 above 6,000 — the audit's A011.2):
  **+2.25 / +3.0 / +2.9 / +1.5° at 4,500 / 5,000 / 5,500 / 6,000 rpm and
  over** (`gate-wot`, 218 cells, `e16cf98e…3d82`; moved there on the
  owner's word before its write; `plan.md` Part 2 at 27bb6c3, *The spark at the
  top*); **then `wot3`: the rows at 6,200 and 6,520 rpm capped at 29°
  on load 110–140 and the row at 5,000 rpm two steps back, nothing
  added; then `wot4`: that row on load 130 and 140 at the original's
  60 / 58**.

**The owner's aim at the top** (17/12 night): **this car on this petrol
is the yardstick, not the original map — no knock anywhere, the whole
range of engine speed, and which cylinder knocks does not matter**.
Read by cell (`knockscan.py --cells`) the image before `wot3` knocked
at full throttle from about 5,000 rpm and nowhere else (13 minutes
under load below 4,800 rpm, one knock), so nothing was added lower
down. **The audit (A011.3) advised the fuel split and the gate first
and the corner apart; the owner keeps it in this image** — with it
cylinder 1 loses its factor at full load too (about 3 % of its fuel
there, if the factor runs there), so 1 is read by name on 020. **A
factor for each cylinder**, which trades nothing, **was built at the desk
and written on 20/12/2026**: a map for each cylinder, looked up
by the ECU's own routine from 27 bytes of new code, each byte the
factor itself — half the mask's step (`ecu/README.md`, *A factor for
each cylinder*; `ecu/cylfuel.py`, which also reads a set of bytes ahead
on the warm stops so far). Its first image, `cyl2860-…`, feeds 1 and 3
two steps more at the idle and leaves the rows above it as `fuel34b`
has them (`plan.md`, *`cyl2860`*).

**020's fields are cylinders 1, 3, 4, 2** — the code keeps them in
firing order, **taken as it stands** (*the owner*, 17/12 night: trusted
over VCDS's label, no check on the car; S4, *Which cylinder a field
is*); it changes nothing on the map. **The hypotheses brought to the
code's order the same night**: the top's knock is cylinder 3's, the
idle's weak cylinder; September's retard cylinder 2's, the strongest;
H5 is cylinder 2's window on G61; **the ranking's order unchanged**.

**Read whole at the desk — why the idle still jumps to 60 and 70, and what
else stands in the engine's running** (24/12, *the owner*: at times 30 and
lower, at times still 60 to 70, and anything else worth mending; the captures
`85`–`132` and the ECU's code, nothing driven for it).
- **The jumps** (S1, *The jumps to 60 and 70*): 60 and over is 4.0 % of the
  warm idle on releases 6 to 11, nine times an hour for three seconds and more,
  half of that time in a stop's first minute. **Not misfires**: the scatter
  common to all four makes about half of it, the four not level a third, the
  slow swing a sixth. **A tenth to a fifth is the display's own**, the clutch's
  shake of moving off carried into the next stop; the converter's rule from 7.5,
  in the car as its 8.0 since 25/12, leaves that and the arrival out: 2.7 % for 3.9 on the
  same idles.
- **Any electrical load takes a third of the scatter's variance away within two
  seconds**, on all four alike (S1, *The electrical load*): the radiator fan
  alone −13.7 ± 0.5 points; a second reader, given the question alone, found the
  same size and the same step. Neither the charge, the volts nor the speed does
  it. **Read again by a fresh reader, 25/12**: it is real motion and no artefact
  of the teeth's timing; it is not the spark's stabiliser; the unrest is back half
  a second after the load goes off, with a third to a half of the charge's step
  still standing; and what goes leaves no trace at the front probe, so the burns
  are not simply more even. **What is left, by elimination and not by proof, is a
  torque that is no burn's and goes with the alternator's load**; which part makes
  it is *not known*. The ribbed belt's drive, loose under a light
  alternator, is the first suspect, less surely than this said: a cylinder that
  does not fire gains about a quarter of what a firing one does. Its tensioner is
  to be filmed, the lights and the rear window's heating switched meanwhile
  (`plan.md`, *the owner*, 24/12). Some of what 014 and the ECU
  count at a light load may be no misfire (*reasoned*, on two errors; S3).
- **Every write sets the learnt idle air to nought**, and the first four to six
  warm stops after it hang over the target and ring; **the venting valve's own
  test** roughens some fifteen seconds of every drive's first long stand
  (`../../ecu/README.md`; what both do to a reading: `plan.md`, *After a
  change*). **After every write one stand with the accelerator touched five
  times lets it settle** (*the owner*, 24/12 late evening; `plan.md`, *After
  every write*; **done for the first time 25/12**, `134`: the regulator home in
  eight minutes, `plan.md` Part 2); the test's gentler curve is
  in release 12 and passed its first run (`../../ecu/README.md`).
- **What the ECU could still give the idle** was its spark stabiliser given the last
  tooth's speed: **release 12, in the car since 25/12 and read the same night — the
  steps from stroke to stroke 15 % smaller within one stop** (*Before it*, below; S1,
  *The last tooth read on the car*).
- **Gone through and found in order**: full throttle, the cruise, the
  injectors, the probes, the transient fuel, the start and the warm-up (S4,
  *The whole range gone through*; S1, *The first half minute of a cold
  start*). The jerk at a release is the drive's play taken up, not the fuel's
  cut nor the spark's table (S31, *reasoned*).
- **The owner's answers on it, late the same evening**: the stand after every
  write into the plan; of `../proposals.md`, C39 (each stop of the trim begun on
  the centre) and C46 (the idle's spark three degrees earlier) closed, C30's
  last step (the released pedal's spark at a load of 22) dropped; the captured cold
  start postponed then is `136`'s; **S30 and S31 stay two symptoms, and the stroke lost at a
  quick closing stays a note under S3**.
- **No symptom and no hypothesis added, the ranking unchanged.**

**Last done — release 13 written and driven, its own idle set against release 12's
and the probe's threshold tried** (26/12, 20:35 the write, 20:57–23:05 `139`–`142`,
31 km; `idle-log.md`).
- **The three calmest stops on file, one evening** (S1, *Release 13's stop*): the warm
  stop behind the drive graded 23 for release 12's 31, its minutes 10 to 25 grade 21;
  the two stops after it 21 and 21. All eight predictions of the drive as written. No
  order sets the image against release 12 whole, so how much is the image's and how
  much the evening's is not known.
- **The trim holds the four inside its new room**: no byte at its reach for ten
  minutes together, 131 / 127 / 139 / 131 at the stop's end; 1.1 of the ECU's misfires
  a minute of warm idle for 2.4.
- **The injection's end is closed in hot air** (S1, *The injection's end closed*): the
  image's own idle against `tooth48` with the four level, the steps −0.6 ± 4.6 %; with
  `138`'s order −2.2 ± 2.7 %. Nothing gained, nothing lost at 48 to 63 °C of intake
  air; **in cool air it is not read** (the audit's A020 K02.1; the plan's order, *Next*).
  Under it cylinder 1 reads a little rougher and 2 a little smoother, which the trim
  follows.
- **The probe's threshold at 550 mV does next to nothing here** (S1, *The probe's
  threshold tried*): 0.08 ± 0.13 % richer, the idle the same. Nothing kept.
- **The front probe at 100 a second shows no bad contact and no slow turn** (*the
  owner's* doubt of the corroded wiring; `refuted.md` C31): 40 and 60 ms across, no
  rest at the ECU's own 0.435 V with the loop closed, no spike.
- **Five knocks in six pulls, on 2 and 3** (S4, *Release 13's drive*): one at
  4,800–5,300 rpm, where the spark went a step back, but none of that row's 55 s in
  air under 12 °C; three at 5,300–5,900 rpm, two of them in 26 s under 12 °C — one
  pull's last seconds, both (A020 K04.1).
  **Cylinder 4 at a light load**: one count in four minutes for sixteen in eight, its
  roughness as it was. The mixture in 5th level.
- The requests the image has anew — a STAND dropped by a RESTORE, the clearing held to
  its length — each accepted before the first start. The stand after the write: the
  idle's air learnt in six minutes, and the arrivals after it no longer hang. The
  fault page empty, no lamp with the engine running; 032 0 / 0 → −6.25 / +7.03 →
  −4.69 / +7.03. **No symptom and no hypothesis added, the ranking unchanged.**

**Taken apart the night after** (27/12; S1, *What made release 13's stops calmer*):
heat-soaked, release 13 idles as release 12 did, and the small gains counted add up to
that; in cool intake air, the first minutes after a drive, it reads 25 for 33 to 40, and
7 points of `140`'s stop are explained by nothing counted — the earlier injection hardly
ever ran in an order under 30 °C. **The order that tells is in the plan** (*the owner*,
27/12; `plan.md`, *Next*).

**Every symptom read anew, S1 and S3 first** (27/12 night, *the owner's* request,
some two weeks and several images after the last such reading; the recordings, the
listing, the desk and the twin; no drive, nothing on the car):
- **What the ECU still counts at the warm idle is random, and four fifths of it goes
  with the electrical load** (S3, *What is left at the idle on release 13*): 1.04 a
  minute with the radiator fan off, 0.22 with it on, `IdleHealth` 23.6 and 15.4; tied
  to nothing else the ECU does — not the venting, the regulator, the load, the loop's
  half, the time stood. The fan's part is the same at every supply, intake air and
  time stood (S1, *The electrical load*). **The belt's drive, or whatever of the
  alternator it is, is now the largest thing between this idle and a closed S3**; with
  it cured the count would be some 0.2 a minute, not nought.
- **The rest is 1's and 2's**: 54 of the 71 counts; 3, at seven per cent more fuel, is
  the calmest of the four. No other four would take more than a tenth of them.
- **The ECU's roughness read to the formula** (`../../ecu/README.md`, *Misfire
  detection*, *The roughness itself*): a fall the next two strokes make good reads a
  third more than one that stays, which is the whole of why the last tooth's law
  calms the crank and counts no fewer. The idle's twin reads its own crank that way
  since (`tools/idletwin.py`); a weaker or a stronger law is worth a twentieth of the
  counts at most, either way.
- **Nothing found in the ECU that would take what is left** without touching the
  detection, which is no cure (*the owner*). `../proposals.md`: A8 re-read on release
  13, nothing new in section C.
- **No symptom and no hypothesis added, the ranking unchanged**: that 3 is quiet says
  what its fuel masks, not that its cause is gone, and that 1 and 2 carry the counts
  stays a note under S3 (*the owner*, 27/12).

**Since then — a night's drive on the display, the converter's 9.1 checked, and the
audit's review of releases 7 to 13 answered** (27/12; the drive about an hour to 01:45,
46 km, the MFD in, no capture; `idle-log.md`, `display.csv`, `audit-responses.md`
A020).
- **The converter's 9.1 is checked in the car** (*the owner*, 27/12: the gestures left
  in the plan tried, everything in order): the parking brake's and the brake pedal's.
  After the drive every page a real figure, Fault 0, **Learn 2222** — the band learnt,
  the idle's air learnt, the trim running, the image's own idle in force. Nothing of
  it is left in the plan.
- **The idle of about 21 was not seen again** (*the owner*; the display): DrvHealth
  **35** over 19 minutes of warm idle — by the same rule `140` reads 29, `137` 31 and
  `136` 37 — `IdleHealth` 32 at the photograph; 1.7 of the ECU's misfires a minute of
  warm idle (1.3 and 1.8 on `140` and `136`). **Release 12's level, not `140`'s.** The
  trim began the drive at the image's own four, the brake pedal's gesture having been
  tried (*the owner*), and stood at 131 / 125 / 137 / 135 at its end (CylConfig 8158),
  cylinder 2 at its reach. So the night says neither that the image is no calmer nor
  that it is; it says `140`'s evening is not every evening (S1, *Release 13's stop*).
- **Four knocks in a drive of many long pulls** (*the owner*: long ones in 5th nearly
  to the limiter, the first two with none, then cylinder 3 once in each; the display:
  Knocks 4, the largest retard 3.0 °CA, on 3 — `140` counts 6 by that rule and `136`
  29). **The knock as it stands is acceptable to him, and is watched on the display**
  (*the owner*, 27/12); no step back at 5,600 rpm (`../proposals.md` C59, closed on
  his word). S4, *The night's pulls on the display*.
- **032** −6.25 / +7.81 % (page 6), as the evening before left it.
- **The audit's A020, six findings, all accepted** (`audit-responses.md`): its scripts
  give its figures, and its figures are this file's own. What it changed here:
  "nothing gained, nothing lost" of the earlier injection is said of hot air alone, and
  `abtest.py`'s verdict names the intake air it was read in (K02.1); both of `140`'s
  knocks in cold air at 5,300–5,900 rpm are one pull's (K04.1); cylinder 4's counts at
  a light load are `closedflag.py`'s now, 16 on `136` where one place had 15 (K03.2);
  a CylConfig with two digits at 1 or 9 does not name its four (`m59tel.display_fours`,
  K01.1). Nothing of the ECU or the converter is changed by it.
- **No symptom and no hypothesis added, the ranking unchanged.**

**Before it — release 12's captured drive, and the injection's end tried ten and
thirty teeth earlier** (25/12 21:34 to 26/12 00:17, `136`–`138`, 69 km; `idle-log.md`).
- **The idle as calm as it has been read behind a drive** (S1, *The protocol's stop on
  release 12*): the stop's grade 31 for 38 before release 12, the third lowest of 91, its
  last fifteen minutes 27, the lowest of 39 such; no swell; `137`'s stop 25, the lowest
  of all. "Not shown" by one drive, as was written before it.
- **The injection ended ten teeth earlier does nothing** (+0.7 ± 2.2 % of the steps);
  **thirty is not decided** (−3.1 ± 3.4 %, `IdleHealth` 38.8 → 36.2), and what it gained
  stood on cylinder 2, lean in that stop (S1, *The injection's end tried*).
- **What the four need has moved**: 1 asks for some four steps less than over the days
  before and 2 for three more, 3 for two more and 4 for two less; the trim's reach is
  on its stop most of the time now (S1, *What the four ask for since release 12*).
- **The knock in cold air came up**: 17 in 175 s at 4,800–5,900 rpm under 12 °C, all on
  2 and 3, on the spark that had given two in 188 s; none in warm air (S4, *Release
  12's drive*). The first drive on which the row at 5,000 rpm is over his limit.
- **Cylinder 4 pays for its fuel at a light load, with the A/C off as well** (S4, the
  same place). The mixture in 5th level. An ordinary cold start is no rough one (S1,
  *The first half minute of a cold start*).
- The fault page empty, no lamp with the engine running; 032 −1.56 / +4.69 → −5.47 /
  +8.59. **No symptom and no hypothesis added, the ranking unchanged.**

**Before that — release 12 written, and its idle set against release 11's within one
stop** (25/12, about 03:14 the write, 03:23–04:39 `133`–`135`, 14 km; `idle-log.md`).
- **The new law is worth what the desk said** (S1, *The last tooth read on the car*):
  the ECU itself went between the two idles 64 times in 24.6 minutes of one warm stop
  — the steps from stroke to stroke **−15.2 ± 2.5 %**, `IdleHealth` **38.8 → 28.7**, the
  falls over 10 rpm 4.6 → 1.4 a thousand strokes, the slow swing a quarter smaller; the
  idle's speed and spark unmoved. It stays in force (*the owner*, at the car). With the
  trim running again the stop ended at an `IdleHealth` of 22 to 23.
- **The ECU's own figures read the other way** (S3, *The roughness under the last
  tooth's law*): its roughness scatters 19 % more under the law and it counts no fewer
  misfires — more on a cylinder that is not level. `IdleHealth` and the crank's falls
  are the yardstick across the law; DrvMisfIdle, Rough1–4 and 014 are not.
- **The way back works**: release 11's idle asked for over CAN, kept over a key cycle,
  and the law asked back. The crank wheel's two constants read as built in.
- **The stand after a write, done for the first time**: the idle's air learnt in eight
  minutes and five touches (`plan.md`, *After every write*). The venting valve's test
  passed on its gentler curve, the idle no rougher through it.
- **Five pulls in cold air, one knock** (S4, *Release 12's first pulls*): on 2, 3 °CA
  at 5,040 rpm in 5th. The air mass meter's state high (b7 191).
- The fault page empty; 032 0 / 0 → −4.69 / +3.91 → −2.34 / +3.91. **No symptom and no
  hypothesis added, the ranking unchanged**: the law calms the idle, it names no cause.
- **The day's research read again with the law driven** (25/12; `../proposals.md`,
  *Gone through again*): the idle's twin bore out, in size and in how the calm comes
  about; the law stands at its knee, stronger or weaker is not worth a stop; what is
  left of the steps is the burns' own. **Off the idle the law has nothing to take**
  (S3, *The misfires counted while driving*): three of four counts in driving follow
  the pedal's release within a second, and a knock wants spark taken, not given.

**And before that — release 11 written and driven once** (24/12, 03:38 the write,
03:44–04:27 `132`, 23 km in the rain; `idle-log.md`). One pull and half a second
of another, the A/C on for 21 minutes, a warm stop of ten.
- **What it was built for holds as far as it was driven**: the four's mixture
  level in 5th with nothing added over CAN, the spark the map's within a step,
  the idle's speed, fuel and air unmoved; the trim within two steps of its new
  centre and the four within 0.6 of a unit of their targets from the first
  minute (`120` 1.2).
- **It has a price, on 4** (S4, *Release 11 read*): fed four steps less at a
  light load, 4 runs rougher there and has more misfires counted, 1 fewer. The
  probe says level, the crank says 4 is weaker for it.
- **Two knocks on 1** at about 4,090 rpm in air of 14 °C, half a second into a
  pull in 3rd: too short to judge the row. **The warm air, the plan's question,
  was not driven.**
- The fault page empty; 032 0 / 0 → −6.25 / +7.03. **The ranking unchanged.**

**And before — release 10's first drive, then the fuel and the spark sought
over CAN in one night** (23/12 22:51 to 24/12 01:59, `120`–`130`, 115 km, the
captures alone; `idle-log.md`). *The owner*: one hesitation in the whole night,
1st to 2nd on a wet road with the ESP lamp blinking, all else fine — **S32
closed at his word** (`refuted.md` D20).
- **The load's cap as predicted** (*measured*): never under 150 from 4,000 rpm
  (the lowest 152.6), nine reopenings in 3rd and up from 4,000 rpm and none
  slow; the pulls, the idle's speed, fuel and air unmoved.
- **The four cylinders burn alike at part throttle for the first time** (S4,
  *The mixture by cylinder off the idle*): the front probe's ripple once a
  cycle from 10.0 mV to 0.5 ± 0.4 on +3 / +2 / −1 / −4, **kept**. **What it
  took corrects what was read on 23/12**: off the idle the engine itself makes
  4 richer than 1 by three to four steps, not one — nearly the four to five of
  the idle; 2 and 3 are level by themselves. H7's one injector, 4's, is a
  *possible* again beside less air into 4 (H7, H2; no mark changed).
- **The spark at full throttle found and not kept** (S4, *The spark over
  CAN*): two steps earlier at 4,000 and 4,600 rpm and one at 5,000 hold his 0.3
  knocks a 10 s in cold air, two more are over it; in air of 30 °C one knock at
  4,572 rpm. **His word: both into the next image, the warm air answered by the
  intake-air map** — release 11 (above).
- **The trim's restlessness is not chance** (S1, *The trim on release 10*): a
  stop begins on the four the last one ended with and asks for another — the
  need moves within a stop by one to two steps on 2 and 4 —, and 1 stands at its
  reach because the centre, B, lies beside what the engine asks for. **Release 11
  has the centre at 131 / 127 / 136 / 134 and a step of two from 0.9 of a unit**
  (his word, 24/12).
- The fault page empty on all eleven, the lamp only at the bulb checks; 032
  0 / 0 (the write) → −5.47 / +5.47 after `120`, −6.25 / +8.59 at the end.
  **The ranking unchanged.**

**Before it — release 9 written and driven** (23/12, 01:49 the write,
02:10–02:39 the capture `116`; 21 minutes moving, no VCDS, no warm stop
and no pulls asked; `idle-log.md`). *The owner*, at the car: **"completely
solved for me, not a single jerk"**.
- **The fuel is no longer cut at a held pedal** (*measured*; `refuted.md` D19,
  *Release 9 read*): 28 cuts, none at a load over 22, where `115` had
  eleven of 31; eleven times on this drive the factory's rule would have
  cut it. The overrun's cut comes at about 1.6 s for 1.2, as predicted.
- **The ECU's counts at the switch did not move with it**, as predicted:
  2.9 a minute for 3.9. That most of them fall at the lean end of the
  loop's swing is **not repeated**: three of nine, for 13 of 18 (S3,
  *On release 9*).
- **The jerk at a release is not covered by that** (*the owner*, asked:
  "no"): S31 stays open. **S12 is closed** at his word (`refuted.md` D19).
- 032 0 / 0 (the write) → −5.47 / +4.69; no fault.

**Before it — release 7 written and driven** (22/12, 22:35 the write,
22:57–23:54 the capture `115`; a drive of 20 minutes, most of it at a
light held pedal as asked, and a warm stop of 26½ minutes; no VCDS;
`idle-log.md`). *The owner*, the same night: **the jerking at a light
pedal is gone; the jerk at a release the same (*23/12*); and at a gentle pedal
it now and then jerks still, "as if it lost power"** — is that the
column at load 22, left alone?
- **The spark no longer steps** (*measured*; `refuted.md` D19, *Release 7 read*): at
  the flag's turn 0.00 °CA at the median, one flip of 1,216 at 6 and
  over (12.0, 99 % before); the unevenness of the car's acceleration at
  a light pedal is half what it was.
- **What is left at a gentle pedal is the fuel, not the spark** (`refuted.md` D19,
  *The fuel cut at a held pedal*): the ECU takes the closed idle switch
  for a pedal let go and after 1.2 s of it shuts all four injectors,
  the pedal held — eleven times on this drive, the largest jerk of it at
  a cut of 0.06 s. It has always been so (27 on the nine drives before);
  the spark's steps covered it. **The load of 22 is the line that tells
  the two apart**: a cut at a pedal let go comes at 6 to 20, one at a
  held pedal at 23 to 32. The way out is ten bytes in the ECU's own
  routine: **release 9**, above.
- **The hesitation after an upshift is named** (read at the desk 23/12;
  `refuted.md` D20, *What holds it*): after a lift near 6,000 rpm the ECU keeps the
  load's cap of that moment for up to a second into the next gear — all
  six slow reopenings since the frames carry it. Today it costs 6 to 17 %
  of the fuel for 0.3 to 0.9 s and no acceleration that shows; a change
  of nine cells takes it out: **release 10**, above.
- **The idle is the calmest on file by the first ten minutes of the
  stop** (S1, *The trim with its target*): the grade 34 in minutes 2–10,
  the lowest of 59 stops, 33 over the whole; the four's weak strokes 1.6
  a thousand (`108` 3.5), the ECU's misfires 0.52 a minute, the lowest
  of 17; the trim's target met, 1 and 3 0.28–0.30 under 2 and 4. One
  stop.
- **A miss**: the ECU's misfire counts at a flip did not go with the
  step — 19 where two or fewer were predicted. By the minute spent at
  that load beside a flip they come nearly as often as before (3.0 for
  3.7). **Read at the desk 23/12** (S3, *Read again at the desk*): what
  crosses the ECU's threshold there fell from 15 to 4 a minute, so the
  step, by the shake it gave the car, made three quarters of it; **the
  4 left, mostly on 1 and 4, are weak strokes at the lean end of the
  lambda loop's swing at a light load**, 13 of 18 within 0.24 s after its
  jump back to rich; the switch itself adds nothing that shows. A smaller
  swing there was `../proposals.md` C35, closed 24/12.
- **With the clutch in and the pedal let go
  the engine speed rises a little** (*owner*; no symptom of its own, *his
  decision*, 23/12). It is on the bus: 48 rpm at
  the median of 34 releases, for 33 on the nine drives before — S31,
  *With the clutch in*.
- The knock: one at full throttle (cylinder 1, 5,969 rpm), five at part
  throttle about 1,300–1,550 rpm. 032 0 / 0 (the write) → −6.25 / +7.81.
  What the trim had learnt did not outlive the write. The fault page
  empty, the lamp only at the bulb check; 158,339 → 158,351 km. **The
  ranking unchanged.**

**Before that — release 6 written, the trim's first evening and C14's sets
in one** (21/12 23:16 to 22/12 about 02:20, *the owner*; `104`–`114`,
the captures alone, no VCDS; `idle-log.md`). Every request over CAN
accepted, with the engine stopped and running; no FALLBACK, no status
lost, the fault page empty throughout, the lamp only at the bulb checks.

**The trim runs on the car, and does what it was built for on the ECU's
own figure alone** (`108`, 41 minutes standing; S1, *The trim on the
car*). *Measured*: eleven steps, 128 / 138 / 134 / 128 → 129 / 134 / 138
/ 127; **the ECU's roughness of the four from 0.8–0.9 units apart held
on B to 0.06–0.4 trimmed** — as predicted; **the four's spread by the
camshaft's mark did not shrink** — 4.1–4.4 points held, 3.4–4.8
trimmed after its first five minutes. **The written miss happened**: 3
stood at its reach, 134, for the stop's last 15½ minutes (ten were the
limit) and 4 at 138 for most of them. **What it costs is 3**: its weak
strokes 4.2 a thousand trimmed against 1.6 on the evening's three
stops on B, **the ECU's misfires on 3 13 in 41 minutes against 2 in
33½** (`107`, `109`, `114`); the four together about as they were (3.5
against 2.8). *One stop, and by `changecheck.py` inside what two drives
differ by; what carries it is that eighteen stops say the same of 3's
byte* (S1, *Weak strokes by the cylinder's own byte*). The trim levels
the mean and takes fuel off the cylinder whose weak strokes need it —
what the owner suspected at the car. **Read again at the desk the same
day, the four together** (S1, *The four together, set by set*; S3, *A
count, stroke by stroke*): what 3 lost, 1 and 4 gained — the ECU's
counts a thousand evaluations 0.58 on B held, 0.50 trimmed, 0.46 on the
base, 2.11 on F; **a count is a half stroke of the cylinder it names,
not a misfire, and follows that cylinder's mean roughness** (×1.33 a
tenth of a unit), so the rule on the mean already stands within a step
of where a rule on the counts would. **A second trimmed stop, by the
display** (22/12, 03:09–03:43, 27 minutes of warm idle, no capture; S1,
*The trim on the car*): from B to 130 / 135 / 136 / 127 by way of the
base's own four, **3 never at its reach**; the ECU's misfires 0.8 a
minute, the four level by the ECU to 0.04, DrvHealth 43 for B's 54 and
54, 032 −6.25 / +7.03, no fault. **All of this is release 6, before the
trim had its target**: with it (release 7 on, four stops, 63 minutes; S1,
*The trim with its target, four stops together*) 3 has 2.6 weak strokes a
thousand and the four 2.0 to 2.6.

**The whole engine read on the frame, and two drives on the display**
(22/12, *the owner's request*: all of the running, the misfires too, not
the idle alone; S4, *The whole range on the frame*; S3, *Off the idle on
the frame*; S5; `lambda-adaptation.md`, *The loop by engine speed and
load*). *Measured* on the eleven drives with 0x6B0: **under load nothing
misfires** — every count with the car moving came at `A6` under 48, most
as the pedal is released, on 1 and 4; **the roughness the display shows
off the idle carries the crank wheel's pair** (1 and 4 over nought, 2
and 3 under, with the fuel cut too), and what stands under it is **4
rougher than 1 and 3 rougher than 2 under load, two to four per cent of
a stroke, the same on both fuel splits** — S4's third part, not a new
symptom; **the lambda controller stands within 2 % of nought in every
cell of engine speed and load**, so the fuel's shape is right and what
is off is its two constants (032 **−7.81 / +8.59** on the display at
14:00, the part-load cell 1.4 from VW's workshop limit, 14 from the
ECU's own fault at +22.7); **cylinder 2's knock
window reads up to two thirds over 1's with the fuel cut as at full
throttle** (S5). The display, two drives with the trim running:
DrvHealth 46 and 40, the ECU's misfires 1.0 and 1.1 a minute of warm
idle, no fault, **Knocks 7 on each — a pull on the first with nothing
retarded in it, none on the second** (*the owner*) — part throttle, its
cells not known without a capture — the
trim's four walking with each stop (S1, *The trim on the car*), and
`Unhealthy` latched on both (the converter's; *the owner*: while
driving, when he does not know; he suspects the ECU's added frames,
though RxLost reads 0 — not pursued for now). **Both observations are
S4's, no symptom of their own** (*the owner's decision*, 22/12): 4
rougher under load its third part, the knock at part throttle its
first. **And whether nought is the trim's right target, the wheel
being in 202** (*the owner's* question, the same day): at the idle the
wheel's term is about 0.15 of the ECU's unit, 1 and 4 over and 2 and 3
under; replayed with it as the target the trim stands 0.7 of a step
lower on 1 and 4 and levels the cylinders by the mark, the weak strokes
the same and `IdleHealth` 2 to 4 higher on every stop — the grade is
made of the same wheel (S1, *The target, were it the wheel's*); **left
as it is** (*the owner*). **Why the trim takes from 3** (*the
owner's* question, 22/12 night; S1, *Why the trim takes from 3*): on B
3 is the calmest of the four and the rule levels the means, blind to
the weak strokes, which 1 and 3 carry at a level mean; replayed, a
target of their own for 1 and 3 puts the four's weak strokes within
1.4 a thousand of each other for 2.5 today and keeps most of the catch
on 4 and 2 — proposed as C31 and **taken by him straight into release
7** (22/12 night; written and read the same night, above). **What
could be done about each is `../proposals.md`: E12 (the fuel maps `plan.md`'s since 23/12; C24–C26 and C30 closed by him 24/12),
F9** — proposals, none a step but the released pedal's spark and the
trim's target, both in the ECU since that night (above). **C28, the two adaptations given
where 032 stands, was closed by *the owner* on 22/12, reopened by him
that night and closed again on the code read for it — the gain is
small** (2 to 5 % of fuel at the first drive's pulls after a reset,
nothing once learnt; `../proposals.md`, *Declined*): the idle cell's negative is the
part-load cell's positive taken back at the idle — the two together at
the warm idle +1.0 % — and the ECU's own fault limits are ±22.7 and
±17.2 %, not VW's ±10 (`lambda-adaptation.md`, *Where it stands*).

**The mixture by cylinder off the idle, read for the first time** (23/12,
at the desk, on six drives; S4, *The mixture by cylinder off the idle*):
it is the fuel maps' own rows that part the cylinders there, 3 and 4 up
to 3 % richer; ~~the engine adds about a step, where at the idle 4 reads 4
to 5 richer than 1~~ — *three to four, read by the search of the same night
(above)*. **The ranking unchanged**; the maps' part was set right by
driving, 23–24/12.

**What the spark at full throttle still has in it** (23/12, at the desk, off
the ECU's own maps; S4, *How far from the best the spark stands*): 7 to 9
steps to the spark the ECU holds to be the best at 4,000–5,400 rpm in cold
air, a step worth 0.3 to 0.5 % of torque and less towards the best. **Two
of them can be had within his 0.3 knocks a 10 s, one at 5,000 rpm** (above).

**C14's evening — one contrast at a time** (`109`–`114`, six standing
stops; S1, *One contrast at a time*). *Measured*: each contrast answered
its own bytes, 32 and 36 mV for eight steps (36 predicted) — **but 59°
apart where a quarter of a cycle was assumed, a miss as written** (66°
against the two B's mean over the whole stops, 72° against the first B
alone, 61° against the last: *what the audit narrowed*, S1): the
probe's reading is not straight along the two axes, and its gain was
fitted again on fifteen stops of eight sets — **4.03 mV a step for 4.5**.
Pair against pair does not show. **On F again, 3 level with 2 by the
probe, not leaner** (−0.6 steps, `100` −1.4), and **3 gives 10 points
less work** — as on `100`; 63 of the ECU's misfires on 3 in 20 minutes,
no swell. With each contrast's own gain the engine's part of 2 less 3
is +0.2 of a step: **"3 the richer" is withdrawn, "3 not leaner by the
reading's step and a half" stands**, and with it H4's place.

**Every cylinder's weak strokes go with its own fuel** (the stops of
`97`–`114` by the byte; S1, *Weak strokes by the cylinder's own byte*; an
association over whole sets, not one byte moved alone):
1 from 5.5 a thousand at 128 to 0.7 at 132, 3 from 13.3 at 128 to 1.8 at
138, 4 from 2.5 at 130 to 0.3 at 138, 2 from 4.7 at 124 to none at 132
— the owner's question about 4: it goes the same way too.

**The knock in warm air** (`109`, the pulls on the intake at 66 → 10 °C;
S4, *Warm intake air on release 6*): **from 30 °C 18 s at 4,800–5,900
rpm without a knock, 9.84 a 10 s before release 3's row** — the band
that row had not been read in, and too few seconds of it to hold to his
0.3 a 10 s (no knock in 18 s leaves up to 1.7); one knock at full throttle
all evening
(cylinder 3, 5,673 rpm, 26 °C, 21 s into a pull). 032 0 / 0 (the write)
→ −4.69 / +7.03; 158,279 → 158,307 km. **The ranking unchanged.**

**Before it — release 3 written and driven** (21/12, the write about
11:00–11:30, `102` 11:42–12:00 and `103` 12:10–12:38, *the owner*; the
captures alone, no VCDS; `idle-log.md`). The write emptied the kept
RAM (IMAGE before the start), **B saved again** over CAN on his word;
every 0x6B2 of both captures SAVED B. **The knock by the intake air as
predicted, and better**: full throttle at 4,800–5,900 rpm **no knock
under 12 °C (46.5 s), at 12–20 °C (41.5 s) nor at 20–30 °C (25.5 s)**,
where the six captures before had 0.11, 0.97 and 2.92 a 10 s; 30 °C
and over not reached (the warm stop cut to 8 minutes on his word).
**The spark is the map's** at the pulls — the main map less the
intake-air map's steps, within a step in 98 % (S4, *Release 3 read*).
**The twelve `--expect` of the idle and full throttle** (`check 103
--before 101`): eleven as predicted; **the advance at the idle against
it** (10.2° for 9.0°, +2.3) — **`101`'s warm intake air, not the row**
(*measured* 24/12; *this said the write's reset of the learnt idle air*).
Over 21 warm stops of `97`–`132` the spark fired goes with the engine speed,
−0.19° a rpm, and with the intake air over 40 °C, −0.17° a °C — the ECU's own
curve (`../proposals.md` C47) — to 0.14° of a spread of 0.80, and with the
learnt air not at all (−0.15 ± 0.10° a g/s): `101`'s stop ran to 54 °C of
intake, `103`'s to 24. The row lies above every engine speed of the idle. **0x6B3
came**: 94–95 samples a second of the 100 converted (read that day as
104–106: the reader took the frame's counter for eight bits where it
turns at sixteen, and gave two passes twice at every turn; corrected
the same day, `ecu/README.md`, *Read on the car*), its last sample page 2's front probe
in 99.7 % (`102`) and 95.9 % (`103`); **the A/D scan's place locked to the
probe at the idle, as predicted** — the front probe is entries 1, 11
and 21 of the scan's thirty, so places ten apart are one phase to it:
by the place modulo ten 5 in 81 % at the idle on `102`, 4 and 5 in 88 %
on `103` (one value, or two next to each other); **above 3,000 rpm not
locked** (`103`: spread over all ten, 17 % at most) — there some passes
repeat a conversion and some skip one, and each sample is dated by the
place it carries (read again 21/12 at *the owner's* question: the first
reading, "three values, not locked", had missed the probe's three
entries); **the adapter's catch of 0x6B0 unchanged at the idle**
(92–102 %) **and some 7–10 points lower above 3,000 rpm** than `101`
(61 against 71 % at 3,000–4,000 rpm) — 26.8 % lost on `103`, whose
drive was mostly there. **New: 29 knocks on cylinder 2, 28 at part
throttle** (`103`, mostly 5th at 3,000–4,000 rpm after the pulls,
the retard held at 9–10.5 °CA; *the owner* saw it on the MFD too, also
at small load; **read step by step 22/12: three or four knocks and one
stored value put back at each return**, S4) — not the row, which only lowers the spark from 4,500
rpm; new on this drive (S4, *Release 3 read*). The warm stop by the
mark and the ECU (8 min): **1 +0.5, 3 +5.4, 4 +0.5, 2 −6.4 %**, 2 the
roughest by the ECU too, 3's weak strokes 1.6 a thousand, the ECU's
misfires 1 3, 2 3, 3 0, 4 5 over the stop (1.4 a minute). The lamp only at the bulb
check, the fault page empty throughout; 032 0 / 0 (the write's reset)
→ −4.69 / +4.69. 158,244 → 158,276 km. **The ranking unchanged.**

**Before it — the `…-tel6` night: release 2 written, its requests over
CAN tried, four drives on four sets of the idle's bytes** (20/12 23:06
to 21/12 02:46, *the owner*; `98`–`101`, the captures alone, no VCDS;
`idle-log.md`). **0x6B2 came before the start and with the engine
running**; every request was accepted and read back (a SET gone at a
key cycle, a SAVE kept over one, the RESTORE back to the image's own),
and each capture's status labels its run — **`98` IMAGE, `99` SAVED A,
`100` TEMP F, `101` SAVED B** — `101` across two starts (the engine off
at a petrol station), labelled since its every status says SAVED B, one
after the second start too (*the owner*, 21/12: a valid run;
`ecuframe.selection()` amended so, A013.1's rule kept for `…-tel5`). The four
warm stops, about 25 minutes each after a drive with pulls, by the mark
held to the ECU's counter (`cylscan.py --windows`, 0–25 min):

| stop | bytes 1 / 3 / 4 / 2 | 1 | 3 | 4 | 2 | 3's weak strokes a 1000 | the ECU's misfires on 3 | 3's deepest half minute |
|---|---|---|---|---|---|---|---|---|
| `98`, the image's own | 130 / 136 / 134 / 128 | +2.1 | +0.3 | −2.8 | +0.4 | 2.1 | 2 | −3.4 |
| `99`, A | 128 / 136 / 134 / 130 | −4.8 | −2.0 | +3.4 | +3.4 | 4.0 | 6 | −4.8 |
| `100`, F | 130 / 128 / 130 / 128 | +1.2 | −8.5 | +3.9 | +3.4 | 14.4 | 81 | −13.0 |
| `101`, B | 128 / 138 / 134 / 128 | −1.3 | +1.0 | +1.4 | −1.1 | 2.0 | 0 | −1.3 |

**Set F, the factory's split at the idle, gave 3 its old floor back and
not its swell** (S1, *No swell of 3 since the fuel images*): 3 at −8.5 %
the whole stop — where the factory's fuel had it on `65`–`75` between
swells (−5.7 to −9.4 %) — its weak strokes seven times the base's, 81 of
the ECU's misfires on it, **the deepest half minute −13.0 % and none at
−15 %, the largest rise within 30–90 s 4.2 points** (the old shape 8 and
more; `65` and `66` 18.7 and 17.5): a static deficit. `check 100
--before 98`: 3's level, its weak strokes and its deepest half minute
moved the way predicted, each just short of one reference's threshold —
"not shown" (3 at −8.5 % where −8.86 or under would show it, its weak
strokes 14.4 for 15.8, the deepest half minute −13.0 for −14.1);
**4 against** (+6.7 points, predicted unmoved) — though 4 rose as far on
A with its byte unchanged, so more the evening's drift than F's (4 moves
by itself, A014.2); 1 and 2 not shown; the speed, the fuel and the air
as predicted. **B** (`check 101 --before 98`): 4, 2, the speed, the fuel
and the air as predicted, 1 down and 3 up the way predicted and not
shown, 3's weak strokes out of reach — 3 back to level within its drive.
**A** (`check
99 --before 98`): 1 down as predicted (−6.7 points, past the threshold),
3 and 4 as predicted, 2 and the pairs by name not shown — **2 sank
through A's stop as through the base's** (+6.8 → +0.3 % from 0–5 to
20–25; the base +2.9 → −0.8), so two steps more on 2 did not stop it.
**The base**: all thirteen of `tel6`'s figures as predicted — the code
in the factor's path moved nothing at the idle or at full throttle.
**032's idle cell followed the sets' sums**: −4.69 → −2.34 % over F's
stop (its bytes 2.3 % short of the others'), back to −5.47 over B's
(`lambda-adaptation.md`). Knock: none on the base, 2 on A, 4 on F, **18
on B's drive** (10 on cylinder 2, 6 on 3; S4). The lamp only at the bulb
check, the fault page empty throughout; **two puffs from the
exhaust on F's stop — S2, gone since the fuel maps, back on the
factory's split** (*the owner*; S2). 158,168 → 158,221 km. **The
ranking re-read with F** (*the owner*, 21/12): 3's floor answers
the dose; **the order stands** (*the owner*, 21/12: 3 without a
swell was seen on the original map too, `67` and `72`; *The idle's
candidates, ranked*, *Re-read 21/12, set F*).

**Read again at the desk, 21/12 — the knock by the intake air** (*the
owner's question*: is the knock about 5,000 rpm still too much — he saw
cylinder 2 retard to about 9 °CA on the night's drives, in 3rd too; S4,
*The knock by the intake air*). On the six frame captures on `wot4`'s
maps full throttle at 4,800–5,900 rpm knocked **0.11 times a 10 s with
the intake air under 12 °C, 0.97 at 12–20 °C, 2.92 at 20–30 °C and 9.84
from 30 °C** (187.5, 72.0, 20.6 and 7.1 s): within the rule in the
winter's air, far over it heat-soaked — `101`'s first pulls after a
stop, at 44–36 °C, held ten of its eighteen knocks in 16 s. The
original takes no spark off by the intake air from 5,000 rpm. **Built
at the desk on his word the same day and written before noon:
`cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7`, release 3**
(`d4e431f1…85d9`) — the intake-air spark map's row at 5,000 rpm
lowered (3 steps off at 16 °C, 5 at 25, 7 at 35, none under 9.75), and
**the front probe at every one of the ECU's conversions on a third
frame, 0x6B3** — 100 samples a second where 0x6B0 carries 25
(`../proposals.md`'s C15 taken up, *the owner*; `ecu/README.md`, *The
front probe at every conversion*; `plan.md`, *`…-wot4-air-tel7` —
why*).

**Read again at the desk, 21/12 — the front probe by cylinder** (*the
owner*: the night's stops read again on what the ECU's frame gives at
its rate; S1, *The mixture by cylinder, from the front probe*;
`tools/probecyl.py`). The frame carries the front probe every 40 ms,
four times in a cycle of the engine at the idle, and against the
cycle's phase its voltage carries **a ripple once a cycle — each
cylinder's gas passing in its turn**: 50–70 mV on the fed sets, 20 mV
on F, a tenth of a millivolt at the rear probe. Its first harmonic is
two contrasts, **1 less 4 and 2 less 3**, and the idle's bytes, known
on seven stops of five sets, calibrate it: 4.5 mV a step of the fuel
factor (4.03 since C14's evening, above), good to about a step and a half to two (1.2–1.6 %; `97`
against `98`, the same bytes, 1.7). **At the factory's split 3 is not
lean**: fed byte for byte with 2 on F, its gas reads 1.4 steps richer
than 2's — within the reading's own step and a half, so *not leaner*
rather than richer — while it gives 12 points of a stroke less —
**3's floor is not fuel short against its air; at the mixture 2 burns
well on, 3 does not**. The probe reads the mixture, not the fuel's
quantity: fuel and air short together would read the same (A015.2).
The fuel maps level the work by running 3 some 9 % richer than 2 (4
some 7 % richer than 1; B by the probe) — inside each pair; where the
four stand against their mean the two contrasts do not say (A015.1).
**4 reads 2–5 % richer than 1 at equal bytes** on every stop. **2's
fall through a warm stop is not the mixture moving**: after the first
five minutes the probe's 2 less 3 holds to a step or two while 2 falls
2–10 points against 3. **A weak stroke reads lean at the probe 0.4 s
later** (−80 to −170 mV), not rich. One evening's stops and a
calibration that rests on F against the fed sets; inside the pairs
only. **The ranking read on it: H4 below H20, last of the forms that
name a cylinder — agreed with the owner, 21/12** — on another ground than
the move he declined on F's stop (the swell's absence, above): this is
the floor's fuel, which reaches 3; H4's form for the swell stands
where he left it (*The idle's candidates, ranked*, *Re-read 21/12, the
probe by cylinder*).

**Read again at the desk, 21/12 — the probe at every conversion** (*the
owner*: `../proposals.md`'s F7 taken up, and widened as the data
allowed; S1, *The probe at every conversion*; `probecyl.py`,
`ecuframe.py --lambda`). `102`'s cold standing idle and `103`'s
eight-minute warm stop, both on B, carry the front probe 94–95 times a
second. **The ripple once a cycle is the same quantity at half the
error** (`103`: 71.9 mV at −62.7° for page 2's 70.4 at −62.9), the 4.5
mV a step holding for both. **It is the probe's turn**: 24 mV with the
probe on either plateau, 183 mV with the cycle's mean at the threshold
— there the probe switches once a cycle, rich for 3's and 4's gas and
lean for 1's and 2's — so a stop's figure in millivolts is mostly how
long the probe stood in its turn, and **two stops on the same bytes
stand 7 to 19 mV apart whatever the samples' count**. **The second
harmonic is the first one's distortion** (at twice its angle below the
threshold, against it above; 2 mV left of the two over the whole
swing): **pair against pair stays unread** (A015.1). **The lambda
controller's hold read to a pass**: down 11 ms after the probe reads
rich, up 101 ms after it reads lean — and in a third of the jumps up
the probe stood rich again when the jump came, the next cylinder's
gas; the hold follows the rear probe (none at 0.535 V, nine to twelve
updates at 0.59–0.65 V; S29). **A cold standing idle reads the bytes'
own contrasts** (−6.1 and −9.5 steps for −6 and −10), nothing of what
the warm stops add — one stop, the warm gain, *not read further*.
The dip after a weak stroke at 10 ms was read later, on `113`. **No cylinder named, no hypothesis moved; the
ranking unchanged.** What would sharpen the reading was a contrast
moved against one base: **C14's evening, done 22/12** (above).

**Read again at the desk, 21/12 — the ECU's roughness as each
cylinder's level, and a trim replayed** (*the owner*: the idle's four
bytes trimmed by the ECU itself, `../proposals.md`'s C18, taken into
the plan before C17 and before C14's evening — the spark series left 3
where it was, `refuted.md` C37, and the fuel moves it; `python
ecu/cylfuel.py trim`; S1, *The ECU's roughness is each cylinder's
level*; `ecu/README.md`, *The idle's bytes trimmed by the ECU*).
**The ECU's own roughness, averaged, is the level by the mark with the
sign turned**: level = −9.9 × the mean roughness, an offset of 0.6 to
1.8 points a cylinder, a piece of five minutes ±1.0 point off the line
(26 pieces of the six warm stops of `97`–`101` and `103`). **The rule
replayed** — every 256 evaluations a step of fuel from the smoothest
cylinder to the roughest, within 4 steps of B, the four's sum kept —
**on the fuel fit's line, not the engine**: the four's spread 8.5
points with B held, 4.0 trimmed; **the weak strokes 2.8 and 2.6 a
thousand: not moved**. What B bought is not bought again; the trim
levels a long stop's last points and follows 2's fall. **Built the
same evening on his word** — releases 4 and 5 held by the audit's A016
and A017, release 6 answering both and cleared by its A018 for a
controlled first write (`audit-responses.md`; `ecu/README.md`, *The
idle's bytes trimmed by the ECU*) — **and written the same night**
(above). **Read for its conditions** (S1, *The ECU's roughness
is each cylinder's level*): the crawl of a queue reads cylinder 2
smoother by 0.43 units against standing, the band not learnt the
pairs apart by up to 0.73. **Nothing was changed on the car; no
hypothesis moved.**

**Before that — `…-tel6` release 1 written; no 0x6B2 before the start;
the USBtin's ground wired** (20/12 night, from 21:37; `idle-log.md`):
release 1 sent its status twice after the key and never again (found
at the desk, `ecu/README.md`, *Release 1: two statuses after the key*;
release 2 written over it the same night); the USBtin's GND wired to the
car's ground, the captures on the laptop's charger clean.

**Earlier — `cyl2860` written and driven** (20/12, 03:57–04:14,
the drive 04:35–05:29, *the owner*; `97`, the capture alone, no VCDS;
`idle-log.md`). **Every level moved the way predicted, none past one
drive's noise** (`changecheck.py check 97 --before 86-88,91,94`; `check
97` alone takes `96`, which has no warm stop — the audit's A012.2): the
29½-minute warm stop by the mark — held to the ECU's counter in every
frame — **1 +3.0, 3 +0.8, 4 −0.1, 2 −3.7 %** (predicted +1.0 / −0.5 /
+0.2 / −0.6). **Two bases, kept apart**: the fit's own, the six stops on
`fuel34b` weighed by their length (1 −1.1, 3 −2.2, 4 +2.2, 2 +1.1) — the
moves +4.1 / +3.0 / −2.3 / −4.8 for the +2.1 / +1.7 / −2.1 / −1.7
predicted, so 1 moved about twice and 2 about 2.8 times as far as the
fit said; and the five captures' pooled windows (1 −1.3, 3 −2.1, 4
+1.4, 2 +2.0), the moves +4.3 / +2.9 / −1.5 / −5.7. Weak strokes a thousand 1 3.1, 3
4.8, 4 2.9, 2 1.6, all four 3.1 against 3.3 (about 12 % fewer
predicted: not shown); the engine speed, the fuel an hour, the air and
the spark at the idle as predicted, the last two the second frame's
for the first time. The grade 39, the calmest minute 29, no dip;
**the ECU's misfires over the stop 1 0, 2 5, 3 10, 4 7** (0.75 a
minute, 45 % on 3; S3). **Over the stop 2 sank** from level to −9.4 %
by the mark and the ECU's roughness of 2 rose from +0.1 to +0.9, the
largest of the four from its 28th minute, while 1 rose to +6.2 % — on
`94` 2 led the deficit over the last ten minutes too (S1, *`cyl2860`
read*); watched, nothing concluded on one stop. The lamp only at the
bulb check, the fault page empty throughout; sixteen pulls, the meter
high, **no knock** (none held in 5th; S4); 032 from 0 / 0 (the write's
reset) to −4.69 / +6.25. **The ranking unchanged.**

**And before — `…-wot4-tel4` written and read** (`96`, 19/12 late
night, *the owner*; `idle-log.md`): `…-wot4-tel3` but for one byte of
the second frame — the spark of 0x6B1 filled as VCDS's own handler
fills 003.4. **At a standing idle the ECU fires the spark at a time,
not at an angle** — the idle's spark stabiliser — and VCDS shows the
angle that time comes to (`ecu/README.md`, *The idle's spark is fired
by time*; the spark's gain against engine speed is that law's own
size — S1, *Around a weak stroke*). **As predicted, 003.4 agrees** at
the idle after the start: 95.1 % of 1,256 samples (83 % at a wrong
moment), the median difference 0 counts, where `94`'s same minutes
gave 27 % — b6 moves spark by spark (7.5–14.25°, median 9.0°), b7
stays at 12.75°; 003.2 *DISAGREES* as on `94` (78.7 %). The engine
started and idled as on `…-tel3`, the lamp out after the bulb check,
no fault on the page or by VCDS. **The cold idle by name** (S1,
*`wot4tel4` read*): 3 the roughest by the ECU (+0.34) and the weakest
by the mark (−5.7 %, 13 weak strokes a thousand), where `94`'s cold
idles had 1. No drive, no warm stop; the misfire counts not read (band
1 not learnt). **On 20/12 night** a fault made on purpose (injector 4's
connector off briefly) showed on the display and **the converter's
pedal gesture cleared it** — the clearing at the code's new place, and
032 reset with it (`idle-log.md`, 20/12). **The ranking unchanged.**

**And before that — `…-wot4-tel3` written and read** (`92`–`94`, 19/12
evening; `idle-log.md`): **the knock held in 5th as predicted** —
4,800–5,300 rpm 65.8 s, one knock, **0.15 a 10 s** (`91` 1.03, the
prediction 0.3–0.6), three knocks over the drive by the frame, every
one on cylinder 2 (S4, *The row at 5,000 rpm by gear*); 003.4 at full
throttle 21.8–22.5° at 5,000 rpm as the map's line said. **The second
frame came and is VCDS's** field by field but for 003.4 at a standing
idle, where VCDS reads another cell (`ecu/README.md`, *The second
frame, read on the car*; 055's three agree once the tool's scale was
put right); **the fault made on purpose** (injector 4's connector off
38 s) stood on the page as P1240 0.8 s after the cut, as VCDS read it,
and **the clearing over CAN cleared it** (three records, then none).
The idle's seven `--expect`: six as predicted, the advance by 003
above its range (10.7°) on the 17 s VCDS logged it at the stop —
watched until a second drive. The warm standing of 21 minutes by the
mark **1 −0.9, 3 −0.8, 4 +2.3, 2 −0.6 %**, the grade 35 (third
calmest of 61), the ECU's misfires over it 1 13, 3 11, 4 1, 2 1 (S1,
S3). **The ranking unchanged.**

**Earlier still — `…-wot3-tel2` written and read** (`90`, `91`, 19/12
night; no map changed): both starts as on `wot3`, no fault in unit 01
at twelve reads, the lamp only at the bulb checks — **and the ECU's
own frame with the engine running, every field of VCDS's it carries
agreeing** (202, 033, 036, 032, 006.4, 204.1, 020, 014.4; S1, S3, S4
and `idle-log.md`, 19/12). **What it settles at once**: the ECU's
cylinder counter names the camshaft's mark's cylinder in 99 % of the
frames in every run (*Naming the cylinder*) — every name since 17/12
stands, and from `90` on the ECU names its cylinders itself; the
lambda loop's update is every 10 ms and the gas's time 0.55 s, as the
code's reading said (S1, *The swing measured*); the adaptations learn
within minutes of a reset (`lambda-adaptation.md`). The adapter
catches 94–100 % of the frames at the idle, under half above 4,000
rpm. **The seven `--expect` as predicted** on the nine-minute warm
stop of `91`: by the mark **1 −1.1, 3 −3.4, 4 −0.2, 2 +4.7 %**; the
ECU's misfires there 1 4, 3 4, 4 1, 2 0, 014's seven rises 1 4, 3 3
(S1, S3). **The knock** (S4, *`…-tel2` read*): **ten knocks and one
stored value put back at 4,800–5,300 rpm in about 105 s (1.0 a 10 s;
`88` 0.35)**, nine of them in **long holds at about 5,000 rpm in
5th** — the first pull, into the wind (*the owner*), and four more
(722, 982, 1,129, 1,193 s) — **two in the pulls in 3rd and 4th**;
cylinder 2 seven, cylinder 3 five over the drive by the frame, 1 and 4
none. **By gear** (19/12, *the owner's question*; S4, *The row at
5,000 rpm by gear*): the knock is that row's own and comes with the
time held on it — in 5th at 4,800–5,300 rpm **0.32 a 10 s on the
original's row (`85`), 1.15 on `wot3`'s** (`87`, `88`, `91`), by the
bus; none in 2nd on any drive. **`wot4` — the row at 5,000 rpm back at
the original's cells — taken into the plan 19/12** (*the owner*; it
replaces his word of 18/12, the row as it is until the 20 °C drive):
**written 19/12 evening with the second frame** (above). **The
ranking unchanged.**

**The readings before it** — `…-tel` written (`89`, 18/12 late
night: the frame with the ignition on alone), `wot3b` (`88`: the
25-minute warm stop, 1 −1.5, 3 −3.6, 4 +2.3, 2 +2.9 % by the mark, the
fuel and the gate staying by their rules; a richer bias at the idle
dropped, `refuted.md` C39), `wot3` (`87`: none from 5,900 rpm, the
corner staying), `gate` (`86`) and `image` (`85`), and the bus readings
of 18/12 (the knock through the pulls, S4; the hesitation after an
upshift, S32 later, `refuted.md` D18, D20) — stand in the evidence of their
symptoms below and in `idle-log.md`; this paragraph as it was written
each day: [open.md at 27bb6c3](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/open.md).

**The cylinders are named by the camshaft's mark alone** (18/12, *the
owner*: "the only method"; *Naming the cylinder*): the ECU sends the
frames after cylinder 4's stroke late, on every image. The strongest
slot, the cut and 202 are retired as ways to name; the stored tables
were read again by it, and `76`, `77`, `78` and `84` have figures by
name again. **014's standing rises by cylinder are quoted frozen at the
last capture on the factory fuel mask** (18/12, *the owner*: from `76`
the fuel factor feeds 3 and masks its fault): **the 30 days to 14/12
(`52`–`75`): 3 85, 4 10, 1 4, 2 1 %** of 20,856. **The converter** named 0x605's cylinders the same way on its
version 2.1 (18/12): named at a standing stop,
often not in a crawl after driving over 2,400 rpm. **Its version 3.0,
in the car since 19/12** (canfuel `3be0b4a`, the MFD's `69a90ac`, hex
`ee2110cd…`, flashed with the EEPROM kept, canfuel's `2a9169f`), takes
the ECU's own frame 0x6B0 instead: the ECU's misfire counts and
roughness by its own cylinders, the knock retard by cylinder, lambda
and the adaptations in place of the converter's own estimates
(canfuel's
[`changelog.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/changelog.md)).
**Its first drive** (19/12, 03:16–03:53, from cold, the pages redrawn
by *the owner*; `display.csv`): DrvHealth 40, the ECU's misfires 1.1 a
minute of warm idle, DrvIdleMin 12, the roughest cylinder 1 by 0.32,
the largest retard 3.0 °CA on cylinder 2 and 4 knocks, 032 −5.47 /
+7.81; RxLost and the `UNHEALTHY` latch 0 throughout, JP2 refitted. The
ECU's misfires and its roughness are not comparable with 2.1's DrvMisf
and DrvWeak, so `displaylog.py` keeps them apart.
**The first drive on its 4.0** (20/12, about 20 minutes and a stop of
about three, after the pedal clearing; `display.csv`): DrvHealth 49,
the ECU's misfires 2.1 a minute, DrvIdleMin 5, **the roughest cylinder
4 by 0.48** (1 on the drive before, 3 at `96`'s cold idle by 202) —
one drive, watched until a second repeats it — the retard 3.0 °CA on
cylinder 2 and one knock, 032 −4.69 / +3.91; `UNHEALTHY` 0 through
the drive (*the owner*).
**The first two drives on its 5.0** (21/12, 04:11 and 09:33, on set B
saved; `display.csv`): CylConfig 1164 on both, as `101`'s statuses —
the converter reads the ECU's B; DrvHealth 54 and 54, the ECU's
misfires 2.5 and 2.3 a minute, DrvIdleMin 3 and 14, **the roughest
cylinder 1, by 0.44 and 0.52** (4 on 4.0's first drive, 1 on 3.0's),
no fault; 032 −7.03 / +8.59 on both. Page 5 not photographed. The
first drive showed `UNHEALTHY` latched (the second 0) and an oil
maximum of 195 °C, no temperature the oil can reach — very probably
the flash and the TRI's upload through oDSS before it, which latch it
(canfuel's `frames.md`, *What has actually set it*; *reasoned*; *the
owner*, 21/12: "that is possible").

**Closed**, in `refuted.md` §D: **S12's older form, the drive's
unevenness** (17/12 evening, at his word: the hopping and the wandering
no longer happen since the throttle model's fit, "maybe placebo"; D18) —
**S12 reopened 22/12 as the jerking at a light pedal and closed 23/12 at
his word, releases 7 and 9 having taken it out (D19)**; the hesitation
after an upshift, S12's from 18/12 and S32 from 23/12, **closed 24/12 at his
word, the load's cap raised in release 10 (D20)**; **S8
the top end** (closed 4/10, reopened and closed again 17/12 at his
word, D3: on `wot3` no knock from 5,900 rpm, none at the limiter, the
pull cleaner to him; the sound above 6,000 rpm, he says, probably the
engine's own noise at those revs), S6 the exhaust joint behind the
converter, S7 the cold start (the fuel), S9 the rich trim, S10 the oil
leak at the back of the head, S13 the throttle's routine, S15 the
sputter, S16 the tick in neutral, S18 cylinder 3 out with a tick, S21
P0440 and the summer overpressure, S23 the new rear probe's signal at
zero, S24 the coolant reading, S25 the supply at idle under load (8/12).
**Hypotheses settled** (`refuted.md` §C): H3 (C28), H9, H10, H11 (C32),
H14 (C23, C33), H15, H16 (C30), H17, H19, H21 (C31), **H24, the timing
belt (C34, 8/12)**, and the forms C25 (the purge times the swell), C26
(a shared sender earth), C27 (the meter's plug or the ECU's earth makes
032's idle cell), C29 (injector 3), **C35 (warm air at the meter makes
its low state, 10/12)**, **C36 (the low state a fault on the signal's
voltage, 10/12)**, **C37 (a slow burn on 3, H13's form; 14/12)** and
**C38 (the low state the meter's own reading; it is the ECU's cap on
the load, 16/12)**; H4's form, the coil 2 and 3 share, set aside 17/12
(`refuted.md` A3). H12 became a symptom, S30 (*the owner*, 2/12).

**What is known about the idle**:
- **It came a long way, then stood** (S1, *From the beginning*): **the
  new air mass meter (24/9) and the plugs, leads and intake gasket
  (10–12/10)** moved it — the warm grade 110 → about 82 → 60–65 by the
  converter's rule from 7.5 (113, 83 and 61–67 as it was read then), 3's
  weak strokes about halved, 014 from about 10 misfires a minute to
  3–4. **Since 12/10 the grade over minutes 2–10 of a long warm stop
  ran 45–70, median 61, through every repair** — the belt, the pump,
  the new alternator, both earth points and the throttle body's plug
  included (`63`, `65`).
- **It is two things on top of each other.** **Cylinder 3's part**: a
  floor of about −6 to −9 % of a stroke under the mean at every warm
  idle since 24/9 on the factory's fuel, swelling over minutes to −20
  to −28 % and falling back in under a minute; level once for 32
  minutes (`58`) and for minutes at a time since (`65`). Most weak
  strokes and **85 % of 014's standing rises are 3's** (the 30 days
  to 14/12, `52`–`75`, the last capture on the factory fuel mask: 3
  85, 4 10, 1 4, 2 1 %; `changecheck.py share014`, frozen there since
  18/12, *the owner*; on the fuel factor's images from `76` the rises
  go elsewhere — `76` 4 1,752 of 2,292, `78` 1 1,020 of 1,116, named by
  the camshaft's mark — and are read capture by capture, S3) **against about 50 % for the same pick at moments 3–11 s
  away**: the rises lean on 3 by some 35 points, which names it, but
  that is not the share of misfires that are 3's (S3, *What 014
  counts, by cylinder*). On the fuel images, by the cut's names: `79` 3
  32, 2 21 of 58; `80` 3 42, 2 12 of 60; `81` 3 30, 2 16 of 48; **`82`
  2 69, 3 18, 4 4, 1 none of 91**.
  **The common part**: 2.6–3.2 rpm rms on all four at every warm idle
  since 24/9, moved by a load, the provider's gas and temperature, by
  no repair — **a third of its variance gone within two seconds of any
  electrical load, and back within half a second of its end** (24/12, timed
  anew 25/12; S1, *The electrical load*; *this said within a second both
  ways*) — **and by the spark, a little**: Stage Z's 3° nothing
  (`67`), the series' 14° about a quarter as much as the governor's
  lever, **later spark rougher** (2.55 at +9.8°, 3.27 at −4.4°; S1,
  *The spark series read*), on 1, 4 and 2, not on 3; with the spark
  after top dead centre **2 stands 15–18 % of a stroke over the mean
  and 4 7–12 % under it**, an image's pattern, **not a symptom** (*the
  owner*, 14/12 night; S1, *The spark series, cylinder by cylinder*).
  **How hard the spark answers engine speed**: `70` (6° steeper above
  the idle) 3.16 with the lowest slow swing of 54 (2.98 rpm rms; S1,
  *`70` read as what it was*); **`74`, steeper still** (`steep.bin`,
  −0.33° a rpm): the slow swing 2.71, the lowest of 45, but **moved up
  to 2–3.5 Hz rather than gone**, the common part 3.71 (the highest of
  46), 3's weak strokes 43 per 1000 and the others' 9.8 — **the seat
  worse** (*owner*: "rocking really unpleasantly"); not kept (S1, *`74`,
  the steep spark, read*). **`75`, the idle at 860 rpm**: the swings and
  the common part `73`'s, the seat "about the same as `73`" (*owner*) —
  the flywheel was not the lever (S1, *`75`, the idle at 860 rpm,
  read*).
- **The idle sits close to its lean limit**: the lambda loop's lean
  half holds twice the weak strokes of its rich half, at the lowest
  load only, **on the fuel images too** (`79`–`80` pooled, all four
  2.7 ×; **`81`: 2 3.8 ×, 3 2.5 ×**); on the original's maps **the
  cycle's lean part holds a third of 3's weak strokes**, 3 keeping
  about 10 a thousand at its richest; a scenario with those bins at the
  middle's rate gives about 14 % fewer on 3 — an illustration, not a
  ceiling nor a prediction for 2 or the seat (A004.1; S1, *The swing
  measured*). **The ECU's own fuel command, off 0x480** (A006.1; S1,
  *The ECU's own command, off the bus*): on `81` 3's weak strokes 18.3 a
  thousand with the command low against its recent mean, **4.6 when
  high** (×4.0), 2's ×2.6; on the factory's fuel ×1.7 on 3 — an
  association within one stop, not a change's result. Load helps 3 (a
  fifth of a stroke short at idle, 1–3 % at full load); 8ah's unplugged
  meter made 3 misfire first (H23).
- **Each cylinder's level follows its pair's fuel** (S1, *The fuel
  factor series, read by pair*; *The four against their fuel*). The
  factor on 3 (`76`–`78`, 15/12) took pair 2/3 below every original
  stop but `58` and 3's swells away: **3 answers fuel at the factory's
  idle**, where the mixture's mean (10/12), 14° of spark, the charge
  from −9 to +16 %, the idle speed and an easy-burning gas moved
  nothing (14/12 night). That is against H1's charge-loss form (a valve
  late onto its seat; *agreed with the owner* as H1's first form, 14/12
  night). **It does not show fuel short at the valve**: extra fuel also
  makes up for a weak ignition, a local mixture or residual gas — H4's
  drive, H13's deposit, H1's dilution form read alike (*reasoned*; an
  independent review, 15/12). **Every cylinder's margin is a few per
  cent of fuel, 2's included.** Named stop by stop (S1, each image's
  *read*):

  | capture | image | 1 | 4 | 3 | 2 | named by |
  |---|---|---|---|---|---|---|
  | `79` | `fuel134` | +9.1 | +2.6 | −3.9 | −7.8 | the cut, the wheel agreeing |
  | `80` | `fuel134b` | +10.2 | +5.6 | −6.7 | −9.1 | the cut |
  | `81` | `fuel134-adv8` | +7.9 | +4.8 | −5.7 | −7.0 | the cut |
  | `82` | the same, a day on (`alt1`) | +12.3 | +1.3 | +0.2 | −13.7 | the cut |
  | `85` | `image` | +9.5 | +1.9 | +0.9 | −12.3 | the cut |
  | `86` | `gate` (first 25 min) | −1.1 | +0.2 | −0.6 | +1.6 | 202 |
  | `87` | `wot3` (five minutes) | −1.9 | +0.9 | −0.8 | +1.8 | 202 |
  | `88` | `wot3b` (first 25 min) | −1.5 | +2.3 | −3.6 | +2.9 | the mark |

  **A pair's level follows the pair's fuel**, about 3 to 3.5 points of
  level for each per cent; the pairs stood level on the images that fed
  them alike (`78`, `86`); **what a pair lacks sits on one of its
  two, and on 2/3 it moves between them** — on `80` in 40 s (3 from
  −14.5 to +2 %, 2 to −18 %), nothing on the bus or in VCDS with it;
  from `82` on 2's −12 % was the 3.7 % of fuel pair 2/3 got less than
  pair 1/4, the pair's sum unmoved (`82` −13.5 %, `81` −12.7). **Minute
  by minute** (*the owner's* question; S1, *2 against 3, minute by
  minute*): beyond the arithmetic of a mean the governor holds,
  **something moves between 2 and 3 alone** — on five long stops of
  thirteen 2 gives 0.7 to 1.2 points for each point 3 gains, 1 and 4
  standing — **and it is on the original too** (`58` ended at 1 +7, 3
  0, 4 0, 2 −7 %). Not the stroke count, not the governor's spark, not
  fuel moved between them; *not known* what — the coil they share was
  **set aside 17/12** (*the owner*: the trouble was there before the
  coil of 6/2026; H4, `refuted.md` A3). **The cylinders are named
  by the bus alone** (18/12: one stroke in four sends its frames late,
  cylinder 4's in every one of 297 stops named otherwise; *Naming the
  cylinder*) — the only way they are named since, with no cut and no
  202. The A/C's
  charge still helps 3 beyond any map.
- **What 3's swells follow: nothing measured** (the sixth research,
  9/12; S1, *From the beginning*): over nineteen long stops neither the
  temperature, the date nor high revs before the stop stands (t 1.1,
  −1.6, −1.3); since 26/11 five of seven long stops spent 6–12 % of
  their time in swells, `60` 42 % and `63` 62 %.
- **Not the swell's cause, measured**: 3's air or fuel as a quantity,
  its spark, the supply, the probes, the purge (C25), a shared earth
  (C26); **nor its floor**: injector 3 (C29), runner 3's lower gasket
  (C28), a fixed fault on one road to 3 (the injector, its supply) —
  the lambda controller's mean holds within a few tenths of a per cent
  while 3 goes from −14…−19 % to level (`58`) and through a swell and
  its fall (`65`; S1, *Thirty-two minutes level*); fuel short or a
  weak burn that more fuel makes up for stays open (above). **Changed
  and moving neither part**: every part in the fuel and ignition path
  but the meter and the plugs and leads, the cleaners, the oil, the
  hydrogen clean, the canister and N80, the gasket, the earth points,
  the probes and their sockets, the meter's plug, the belt, the pump,
  the alternator, the throttle body's plug; the original map 3/11–12/12;
  **the spark itself** (C37). **Stage Z at 4 steps** (12–13/12; S1,
  *What Stage Z 4 changed, measured*): the idle's spark 2.9° later,
  the charge only 3.5–4 % larger (116 → 120 mg a stroke), not the fifth
  reckoned; the slow swing 12–14 % under what 3's state predicts.
- **The meter's "low state" is not the meter: it is the ECU's cap on
  the load, set by its altitude factor** (16/12; H23, *The low state is
  the load's cap*, *What the factor reaches*; `ecu/README.md`, *The
  altitude factor, the throttle model and the cap*;
  `tools/altfactor.py`). **Read in the code**: the meter's load is cut
  off at about 1.3 × a throttle model × the altitude factor, the factor
  learnt as the measured load over that model at 25–80° of throttle and
  1,900–4,500 rpm. **Measured**: VCDS's load field at its top, 99.5 %,
  through the low pulls (`60` 142 of 145 full-throttle samples, `65` 48
  of 48, `66` 52 of 56, `81` 129 of 129; 24/9 0 of 207); the factor
  from its reset value (0.90) to 0.60–0.65 within minutes at 20–35° of
  throttle, the engine taking about 0.6–0.7 of the model's air on every
  log since 3/10 and 0.97–0.99 on 24/9, 0.93–0.94 on 25/9 (A008.4) —
  before **the new throttle body of 2/10**, the only part between them
  that sets air against plate angle (*reasoned*; the old body is kept).
  The meter itself reads the model's air within 3 % whenever the cap is
  clear; on `alt1` (`82`) the rebuild matched 006.4 within 0.02 in every
  one of 100 stable minutes, and the pulls stood at the cap's edge (22
  of 27 at the top, 006.4 −22 to −27 %). **The idle does not go with
  the factor** over 17–20 captures (ρ within ±0.3; 032's idle cell
  −0.4, not shown). **Its one path into the warm idle is the idle air**
  (pre-control, adaptation and regulator scaled by 128 / factor: the
  governor's air at 1.45 times its gain with the factor at 0.70 or
  below; H8; not shown in the swings); **not** the idle's spark, the
  warm idle's fuel, the lambda maps or 014's counting; the cranking fuel
  11 % down and the phase after a cold start ended under 0.70; four
  diagnoses at a standing idle not run under 0.72–0.74. **Since the
  model's fit** (`85`): 006.4 **−1.6 %** at the end of `85` and `86`,
  the load over the model 0.94 inside the window, every pull high (b7
  192, the load field 79–84 %); whether the factor now stands still is
  read on 006 at the next session's start and end.
- **What was measured of the two states before that** (H23, *Only with
  the throttle open*, *Not one night*, *Not the pedal*, *The intake's
  temperature*): eight of seventeen drives on the original map read
  13–17 % less air at full throttle while the car pulled the same; only
  with the throttle open; switching within a drive both ways (`66`:
  nine pulls low, eleven high) with nothing on the bus or in VCDS
  switching with it; G42 at the outside air's 7.5–10.5 °C in both
  (C35); **on the low drives 014 counted 4.5 misfires a minute at the
  warm stop against 1.4** — a lead (S3), against it the drive home of
  10/12 (every pull high, 5.0 a minute). The meter's literature
  (9/12): no meter in two states on record.
- **014 after a write counts nothing until the crank wheel is learnt
  again**, on the overrun fuel cut at 1,520–2,520 rpm — until then a
  dead cylinder stores nothing (`85`'s cut of 4 stored P1240 alone);
  **and with the spark 8 steps earlier the load gate (`A6` 30 at 800
  rpm) cut detection out at the warm idle** — recognition on 31–74 % of
  the stops on the four +8 images, 98–100 % before (17/12, read in the
  code and on `85`; S3, *Misfire detection in the code*; `ecu/README.md`,
  *Misfire detection*). **The gate at 26 since `gate`**: recognition on
  through 100 % of the stops, 014 counting about a rise a minute (S3).
- **3's floor is not a lean mixture** (21/12; S1, *The mixture by
  cylinder, from the front probe*): the front probe read against the
  engine's cycle has 3's gas level with 2's or a per cent richer at the
  factory's split, where 3 gives 12 points less — on seven stops never
  leaner than 2 by more than 0.6 of a step of the factor (`99`); the fuel maps
  buy 3's level with a mixture some 9 % richer than 2's. 4 reads 2–5 %
  richer than 1 at equal bytes. Inside the pairs only, to about a step
  and a half (1.2 %); a weak stroke reads lean 0.4 s later.

**Open symptoms**:
- **The idle**: **S1** the unsettled idle, **S3** 014's misfires at idle
  — what `plan.md` works on; they close together.
- **Around the idle**: S2 a puff from the exhaust (a misfire's charge;
  after it the idle does not calm on any capture, S2, *After a puff the
  idle calms*), S11 a hiss at the back (the throttle's own air, or H2),
  S14 bangs on an unblipped downshift and on engine braking (the garage
  found nothing, 8/12).
- **The knock control's field 4 — cylinder 2 by the code**: S4 retard
  on field 4 (field 2, cylinder 3, beside it at the limiter and in
  every pull to the top on `gate`; on `wot3` none from 5,900 rpm and
  none at the limiter); S5 field 4 high in 026 in neutral — and with
  the fuel cut while driving (22/12); **by the display 7 knocks on each
  of 22/12's two drives, none in the first's one pull, the second
  without a pull** (*the owner*; S4's, his decision); 8w kept for
  later.
  **The fields run in firing order — 1, 3, 4, 2** (above; S4,
  *Which cylinder a field is*). *Until 17/12 this read "the cylinder 4
  knock window" (`refuted.md` B).*
- **The mixture**: S19 P0172 once, and 032's split — **ranked in
  `lambda-adaptation.md`**: the idle cell −4 to −9 % on every settled
  reading before the garage; since the ECU writes of 12/12 −3.9 to +0.8
  on each first drive, then on the fuel images −7.0 (`79`, about −2
  without the image's extra 5 %), −4.7 (`80`, `81`), −8.6 (`loop1`),
  −7.0 (`alt1`), −5.5 (`85`, `86`), −4.7 to −6.25 on `97`–`101` (−2.34
  at the end of F's stop, its bytes 2.3 % short), 0 → −4.69 over `102`–`103`
  after release 3's write, **−7.81 on the display at the end of both
  drives of 22/12**; the part-load cell +2 to +9.4 %, **+8.6 on `86`**
  and **+7.81 and +8.59 on 22/12**, at the top of its range — watched;
  C27 stays settled.
- **The drive**: **S31** a jerk every time the pedal is released
  (added 22/12, *the owner*; on release 7 the same, on release 9 not said
  to be gone, *owner*; nothing said of it on release 10) — by the recordings
  the drive's play, S30's, taken up from the other side (24/12, *reasoned*);
  **S30** a jerk at a crawl and on moving off, the driveline's play — still
  there, not pursued (*the owner*, 17/12 evening).
- **S22** a tick once per engine cycle, warm, and in waves at about
  2,400 rpm in neutral; **S28** oil leaking at the oil cooler's line;
  **S17** a resonance and a metal knock on the exhaust; **S29** the
  rear probe swinging with the front at a warm idle (the exhaust's, not
  the idle's) — **since the smaller swing (17/12) steady for the first
  minutes of a hot stop**, then slower than the front (19/12, S29).
- **S26** the squeal from the engine bay, **reopened 11/12** — the
  belt, the alternator and the pump renewed 8/12; very rare (once in
  about four hours' driving), not pursued until it comes more often
  (*the owner*); the A/C off and the belt looking all right when it
  came back (*owner*); **the radiator fan's motor first** — its pitch
  falls for about 10 s at a steady idle, a part slowing that the crank
  does not drive (not the idle's).

**Ranked** (*The idle's candidates, ranked*; *agreed with the owner*;
one list read cylinder by cylinder since 15/12; H4 to second as the
injector's drive at 3 and then H1 above it, *the owner's decisions*,
14–15/12; H23 reworded 16/12, *the owner*; re-read after every drive
since; re-read with F 21/12, the order kept, *the owner*; **with the
front probe by cylinder the same day: H4 below H0 and H20, on the
floor's fuel, *agreed with the owner***): the symptom is **each cylinder's
margin of stable combustion at the factory's idle** — 1 H13 deposits,
each cylinder in its own measure; 2 H1 a valve of 3 that does not seat
cleanly (a seat that dilutes; a stem dragging in its guide; last a
tappet); 3 H0 this engine's own margin at the factory's idle; 4 H20
coolant into 3; 5 H4 the injector's drive at 3 (the loom, the ECU's
output, the mixture at the nozzle — kept for the swell alone); then, all four alike, H8 the
throttle and idle control, H7 the rail's pressure, H2 a leak ahead of
the converter, H18 the stem seals, H22 the ECU's supply below the
injectors', H23 the ECU's throttle model against the new throttle body.

**The closed throttle's flag, the counts off the idle and the code**
(22/12 evening, *the owner*: the proposals for the whole engine read
together, the data and the ECU's code first, and could the counts off
the idle be the jerk — S12 then, `refuted.md` D19; S3, *Off the idle on the frame*; S4;
`../../ecu/README.md`, *The closed throttle's flag, and the spark it
switches*). *Measured*: **the ECU's closed-throttle flag flips 3,629
times in 127 minutes of driving on nine drives, 2,661 of them in 227
runs of three and more inside a second and a half** — a light pedal
held where the plate stands at the angle the flag turns on, 8° at
1,000–1,500 rpm to 13° at 2,500 — **and at every flip the spark steps
11 to 13°** between the idle's table and the main map (12–15° against
23–28°); **35 of the 64 counts with the car moving follow a flip within
0.6 s, 24 of them inside such a run**. The factory's image does the
same (0.7 to 3.3 runs a minute of driving on `30`–`66`; 1.8 on the
nine). *By the code*: the fuel factor
by cylinder runs at every load (its gate is the start and the
camshaft's phase); the roughness on the overrun is the wheel
uncorrected by design, and with the fuel on the pair's term is 0.25 to
0.36 of a unit to 3,000 rpm; the knock at part throttle on `103` was
three or four knocks and one stored value put back some twenty-five
times. **Whether the flag's step is the jerk he feels is not shown**:
the engine's acceleration moves by 6 to 24 rpm/s at a flip. **Taken up
by the owner the same night**: the jerk at a light held pedal S12's,
reopened (closed 23/12, `refuted.md` D19), the jerk at a release a symptom of its own (S31), **and the
step was taken out in an image, release 7** — the table's nine cells
from 1,800 rpm at the main map's spark and its second column moved
from load 30 down to 26 (*the owner*, later the same night: C30's first
step into the same image; and the trim's target for 1 and 3 with
it, its third build), written the same night
(`../../ecu/README.md`, *The table brought to
the main map*, *The trim's target*). The flag itself is the throttle body's idle switch read
straight, no time and no hysteresis in it off the idle (the routine
read to its end). What the image leaves — the flips under load 26, the
switch itself — was `../proposals.md` C30 and, since its drive, release 9 (above); C25's gate, last then, was closed 24/12,
**and C30 with its last step, the column at load 22, dropped by the owner late the same evening**: a softer spark with the
pedal let go is refuted for S31 (S31, below; `../proposals.md`, *Declined*).

**Next** (`plan.md` Part 1): **at the next captured drive's stop, the earlier
injection tried in cool air** (*the owner*, 27/12): `tooth48` against the image's own
from the stop's first minute, read by the intake air — whether it is what calmed the
first minutes after a drive; before its ignition two listening lines say that the
converter's gestures left nothing kept in the ECU.
**Release 13 is in the car and read** (*Last done*, above); nothing of the idle's
settings is kept, and no image is planned. **The knock is left as it is** (*the owner*,
27/12: acceptable, watched on the display): the row at 5,000 rpm in air under 12 °C,
which no drive has ridden on its step back, is read on whatever captured pulls come —
no drive is made for it — and no step at 5,600 rpm is planned. **Beside it, at any warm standing
idle, the ribbed belt's tensioner filmed while the lights and the rear window's
heating are switched five times** (*the owner*, 24/12; the phone alone). **The converter is on 9.1 since 26/12, checked in the car 27/12** (*the owner*: its
gestures tried, all in order; "on" by the parking brake is a RESTORE there, the image's
own idle whichever it is, and CylConfig has a 1 or a 9 for four steps and more), **on 9.0 from the evening of 25/12, the display on its file with it**
(*the owner*: all in order; 8.0 from the night before until then, 7.4 before that, 7.5 never
flashed by itself). From 8.0 it has `IdleHealth` without the car's pulling away and coming to a
stop, and in Learn whether the idle's air is learnt (Air
right since 7.2, 0x6B6 received since 7.4, CylConfig counted from the four the
image says are its own). **Checked by the owner** (25/12), nothing of it left. **New
in 9.0** (25/12, *the owner's* wish):
Learn in four digits, the last whether release 12's spark law is in force, and that
law switched off and on by the parking brake pulled three times, no laptop. **After every write
from now on, on the first warm engine, one stand of about five minutes with the
accelerator touched five times, for the learnt idle air** (*the owner*, 24/12 late
evening; `plan.md`, *After every write*; release 12's write was the first to have it); **and at the first
ignition-on after a write the accelerator left alone until the throttle's positioner is quiet, some 20 s, with
no 098 after a write any more and the instruments' "no communication" entries left** (*the owner*, 26/12: the adaptation is in the ECU's EEPROM, which a write
leaves alone; `plan.md`, the same section). Then the spring's soak (Step 3). **The
trim stays running** (*the owner*, 22/12); on `115` nothing asks for
FIX any more, and the brake's gesture is the way to it
at any time. C18 and C14 are done.
The evening's figures: S1, *The trim on
the car*, *Weak strokes by the cylinder's own byte*. **The knock is
watched on the MFD's display**, drive by drive, in heat too (*the
owner*, 21/12; "020 with the pulls at about 20 °C" and `calm1` taken
out of the plan by him the same night — `109`'s pulls in warm intake
air stand in for the first). Between sessions the MFD back in, its
pages photographed after each drive; the fault memory read at each
session (on a capture its fault page), **any P0301–P0304 said to him at
once, the lamp lit or not** (A008.3).

**Kept for later** (the routine and every test: *The plan, the routine,
and what is kept for later*, at the end of this file):
- **Step 3, repair A — the cleaner soaked in 3's and 4's chambers and
  inlet ports through the plug holes, the upper intake off, with a BG
  EPR oil flush, in the spring** (*the owner*, 10/12 evening; no reading
  before it).
- **The two throttle bodies** compared on the bench and the kept
  original refitted for one captured drive were **closed by the owner,
  22/12** (`../proposals.md`, was C5 and C6).
- `stagez-10.bin` (`73`) stays to go back to — the exhaust's heat at 10
  later sits badly with him. Not run or dropped: `ecu4`, `first3` (the
  low state was the cap, gone with the fit), Step 4 (the meter's plug
  measured from behind; `refuted.md` C38).

**The drives before `86`**, each read in S1 under its name and in
`idle-log.md` (one line each as it stood:
[open.md at 27bb6c3](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/open.md)).

**The review of 10/12** (*the owner's request*; `../proposals.md`): cylinder
3's part is inside the engine, at one of 3's valves most likely (*15/12:
3 answers extra fuel — not proof of fuel short at the valve*); the best
return is one session with the upper intake off (the plugs, a
leak-down with 3 first, the borescope, a soak of 3's chamber and inlet
port), a proposal — **but for the soak, which is `plan.md` Step 3**.
**What 3's level stretches tell apart** (*agreed with the owner*; S1,
*What the level states tell apart*): 3 runs level for minutes after
every swell's fall and once for 32 minutes (`58`), 014 agreeing — so
the fault is one that moves (deposit at a seat's edge, a stem), not one
that is fixed (a burnt seat face, worn rings, a weep, oil down a stem);
floor and swell are one mechanism.

**The review of 18/12** (*the owner's request*; `../proposals.md`, which
replaced `roi-plan.md` that day): the image in the ECU holds the
symptom, not the cause; what holds the work up is that nothing reads
cylinder 3 with the intake on, that data come only with the laptop, and
the converter's full program memory. **What he named from it is done**:
the ECU's own frame 0x6B0, in the ECU since 19/12 (`90`, `91`; `ecu/README.md`,
*The ECU's own figures on the bus*), and the converter's 3.0 reading it,
in the car since 19/12. The recordings with the intake on (A1, A2) are
not for now; the larger PIC (was E1) closed by him, 21/12: not
ordered, put off. Nothing in the ranking
changed.

---

## The symptoms

### S1. Unsettled idle — engine speed fluctuates

*Condensed 2/12/2026 and again 17/12 at the owner's request; every
reading, session table and argument as they stood is in canfuel's
[`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md)
(to 2/12) and [open.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/open.md)
(to 17/12), under the same headings. The captures' figures are
`captures.csv` (`tools/changecheck.py`), the display's drives
`display.csv`, the days `idle-log.md`.*

**What is seen.** Every few seconds the idle dips by 20–45 rpm and
recovers in about a quarter of a second; the larger dips are felt as a
slight jerk in the seat and heard (*owner*, 23/10), and at a calm warm
stop as frequent small shudders (12/11, `IdleHealth` 35–40: the common
part's steps on all four, not 3's misfires). In calmer stretches the
engine speed drops a little and holds (*owner*, by ear, 25/10). After a
puff from the exhaust the idle calms for seconds to minutes, every time
(*owner*, 10/12; S2, *After a puff the idle calms*: on the captures since
24/9 no calm follows 3's deepest strokes beyond a swell's ordinary end).

**How it is measured.** `IdleHealth` on 0x604 grades one firing against
the next, the mean step in rpm × 50 (*owner's decision*, 12/10); lower is
calmer; `tools/idledips.py --roughness` gives it from a capture. **A
reading without the oil temperature beside it compares with nothing**;
since 23/10 only the everyday state is read. Fresh adaptations are not
shown to read calmer or rougher (`refuted.md` C19).

**The rule changed on 24/12/2026** (*the owner*: the car's pulling away and its
coming to a stop move the figure, and it is to say neither; the converter's 7.5,
in the car as its 8.0 since 25/12, canfuel's `frames.md`, *The idle grade*, and with
it every tool here): **the settled
idle alone is graded**, from the moment the engine has come to rest at a stop to
the last seconds before the car leaves, on the same scale. `captures.csv` is read
again by it, all 101 captures (`changecheck.py regrade`; the seven figures that rest
on the rule, nothing else): a capture's warm grade is 0.3 lower at the median and
1.0 on the mean, a point and more on 20 of 88, most where a stop was short (`102`
59.7 → 38.0, `36` 73.1 → 64.4, `123` 44.2 → 38.1); **over minutes 2–10 of a long stop
nothing moved**, and no verdict recorded on a change turns. **From drive to drive the
grade now scatters less**: 9.6 points for 11.4, on 3's floor 5.0 for 9.1, so a smaller
change shows. ⚠ **A dated figure of the grade from before that day, here and in the
other documents, is by the older rule and stays as it was read**; so do the
photographs of the display (`display.csv`), whose DrvHealth the new rule reads 0.4
lower on the mean, 5 at most (`displaylog.py compare`).

**What `IdleHealth` is made of** (17/11; `idlehealth-parts.svg`). Of a
typical warm grade of about 68: **about 8 the crank wheel's
alternation** (no combustion; every engine with this wheel); **about 22
cylinder 3's steady deficit and its weak strokes** (list B); **about 38
the common part** (list A), 2.6–3.2 rpm rms a stroke on all four, of
which about 4 is the bus's own noise. 3 level would leave about 38–46;
the provider's gas gave 14–29 with 3 still short. The calmest floor stops
read 36–45, the old MAF 113.

**What one dip is worth.** 0x280 is recomputed once per 180° of crank, so
a dip is one cylinder's stroke ([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md)
trap 5); a stroke that gives nothing costs 33–57 rpm, the typical dip is
20–22 — a partial burn. **The dip is the failed combustion itself**, the
recovery the idle governor. **How many strokes make a dip**: one weak
firing in 75 %, two in a row in 22 % (mostly on two cylinders), three or
more in 3 %; no repair changed the mix.

**The last tooth read on the car** (25/12, release 12, `133`–`135`; *measured*;
`tools/abtest.py`, `changecheck.py`, scratch scripts on the ECU's frames). The idle's
timed spark told the crank's last tooth (`tooth48`; `../../ecu/README.md`, *The idle's
settings, tried against each other*), set against release 11's idle (setting 0) by the
ECU itself: 64 blocks of 23 s in one warm stop, A B B A …, the trim held at 130 / 127 /
136 / 135, each block's first five seconds left out, 32 pairs.

| | release 11's idle | `tooth48` | the difference, ± 95 % | predicted |
|---|---|---|---|---|
| the steps from stroke to stroke, rpm | 3.02 | 2.56 | −0.46 ± 0.08, **−15.2 %** | −10 to −14 % |
| `IdleHealth` | 38.8 | 28.7 | −10.1 ± 1.8, **−26 %** | −20 to −25 % |
| falls over 8 rpm, a 1,000 strokes | 12.5 | 4.5 | −8.0 ± 2.2 | |
| falls over 10 rpm | 4.6 | 1.4 | −3.2 ± 1.3 | to about a half |
| the slow swing, 0.5–1.2 Hz, rpm | 3.41 | 2.64 | −0.77 ± 0.54 | no larger |
| the ECU's misfire counts a minute | 1.19 | 2.06 | +0.87 ± 1.24 | fewer |
| the spark, °BTDC; the speed, rpm | 8.75; 799.2 | 8.82; 798.5 | | unmoved |

- **As predicted, at the better end**; 31 of the 32 pairs calmer on the law. It is the
  first change of the ECU's rules shown inside one stop, where the same setting against
  itself differs by some 2 %.
- **What it does to the crank**: a fall no longer runs on into the next stroke. The
  steps' correlation with the step before is +0.40 on the old law and +0.12 on the new
  (with the one two before −0.05 and −0.19): the old law answers a weak stroke one
  stroke late, the new within it. The speed's scatter about its level 6.2 → 5.1 rpm.
- **After the order**, the law and the trim running, 19 minutes, by the same tool:
  `IdleHealth` 22.5 (22.1 to 22.9 over five minutes) for the order's 27.1 on the law and
  36.6 off it, **the steps' own scatter as on the law, 2.47 for 2.52 rpm**: the trim took
  the four from 130 / 127 / 136 / 135 to 131 / 130 / 135 / 132 and the steady pattern
  between the cylinders out (2's level from −7 % to −1…−3), which the grade holds and
  the scatter does not. No old law beside those minutes.
- **The whole stop by `changecheck.py`** (44 minutes, the first 24 half on the old law):
  the grade 28 — the second lowest of the 90 captures since 24/9 —, the calmest minute
  20 and 3's scatter 2.46 rpm the lowest read, all four's scatter 2.58 the second
  lowest, 3's floor unbroken for 43.5 minutes, no swell. One stop, on the night of a
  write.
- **The wheel's two constants** as built in: +25.2 / −2.5 rpm on `134`, +23.7 / −3.3 on
  `135`, for +23.75 / −4.0.
- **What it is not**: a cause found. The common scatter's source is what it was (*The
  electrical load*, below); the law answers it sooner.
- **What it does to the ECU's own figures**: S3, *The roughness under the last tooth's
  law*.
- **A warm stop behind a drive and the trim's four over it**: next.

**The protocol's stop on release 12** (`136`, 25/12 late night; *measured*;
`changecheck.py check 136 --before 108,109,115,120,130,132`, `abtest.py`,
`idletwin.py`). An hour's drive, 20.5 minutes at the idle, ten pulls, then 26.7 minutes
with nothing touched, `tooth48`, the trim running, the intake air to 52 °C.
- **The grade 31 for 38, "not shown"**, as foretold of one drive; the third lowest of
  91 captures. Minutes 10 to 25 grade 27, the lowest of 39 such stops; the calmest
  minute 22; weak strokes 1.1 a thousand; no swell. All four's scatter 2.68 rpm for
  3.07, not shown either; the speed, the fuel, the air, the advance and the slow swing
  as predicted. The stop `137` begins on, the same one going on: 25, the lowest of 92.
- **The idle's twin holds**: release 12 is 1 % off the stop's grade with this stop's own burn, 8 %
  low with the burn of the other images (`idletwin.py score`; its usual miss 9 %).
- **The trim's four, 1 / 2 / 3 / 4**: 131 / 127 / 136 / 134 → 127 / 128 / 137 / 136 over
  the first stop → **128 / 131 / 137 / 132 at the end of the second**, the
  means at −0.11 / +0.33 / −0.26 / +0.07 units. Each byte within a step of where they
  stood on releases 10 and 11, but **2 at its reach for the stop's last 24 minutes: the
  miss as it was written** (ten minutes together).
- **The mixture inside the pairs by the front probe** (`probecyl.py --windows 5`, in
  steps of the fuel factor, 1 less 4 / 2 less 3): −12.2 / −10.0 in the first stop, −7.4 /
  −4.6 in the second, −6.6 / −5.3 on `137`, −3.5 / −9.1 on `138`. The four level by the
  crank are not level by the probe, as before.
- 2.35 of the ECU's misfires a minute, no yardstick across the law (S3).

**The injection's end tried** (C20; `137`, `138`; `tools/abtest.py`; predicted: nothing
to 5 % of `IdleHealth`). `tooth48` against itself with the injection ended ten, then
thirty teeth earlier, 64 blocks each, both on the last tooth, so the ECU's own roughness
is a yardstick here. The differences ± 95 %:

| | ten teeth (`137`) | thirty (`138`) |
|---|---|---|
| the steps from stroke to stroke | +0.7 ± 2.2 % | −3.1 ± 3.4 % |
| `IdleHealth` | 25.9 → 26.6 | 38.8 → 36.2, −6.7 % |
| the order's four quarters | 26.9/28.2, 24.5/25.1, 25.8/27.1, 26.5/26.4 | 36.2/33.3, 38.1/34.0, 39.1/38.0, 41.5/39.1 |
| the ECU's mean roughness on 1 / 2 / 3 / 4 | −0.01 / −0.07 / +0.06 / +0.02 | +0.10 / **−0.19 ± 0.05 (one error)** / +0.07 / +0.01 |
| the tool's verdict | no difference | not enough yet |

- **Ten teeth: nothing**, on a stop as calm as any. What *the owner* saw on the page, one
  ahead and then the other, is chance: the quarters show no trend.
- **Thirty: a hint, by the plan's rule once more** (3 to 7 %). All four quarters lean the
  same way. **But the gain is cylinder 2's alone**, and the trim, waiting while an order
  runs, held 2 at 126 with 131 about its need: 2 was lean and the roughest throughout
  (+1.2 units, 5.9 misfires a minute; after the order the trim took it back to 131). *Reasoned*: more time to evaporate helps a lean
  cylinder; it need not help four level ones.
- **What differed between the two**: the intake air 21 → 57 °C for 51 → 64, and the four
  the trim stood at when the order began — level on `137`, 2 short on `138`. Not only the
  air, as *the owner* has it.
- **For H13 nothing**: 3 and 4, the cylinders it would name, gain nothing at ten or at
  thirty.
- **The lambda loop turns 0.1 s slower with the earlier end** (read 26/12 for release 13,
  which runs thirty teeth by itself; the controller's turn block by block, 0x6B4, a
  scratch script): **1.592 ± 0.026 s for 1.492 ± 0.036 at thirty teeth** (`138`, 32 and 31
  blocks), 1.649 ± 0.024 for 1.558 ± 0.025 at ten (`137`); the controller's scatter and
  mean no different (0.79 % for 0.84, 0.80 for 0.77). Each difference is two of its own
  errors, and the two do not tell ten teeth from thirty. *Reasoned*: the fuel is settled
  earlier by the teeth, 38 ms at thirty and 13 at ten at this idle, and a loop of this
  kind turns in some four times its dead time — 0.15 and 0.05 s. It adds to what the
  smaller jump does to the turn in release 13 (`plan.md`, *Release 13*, *Predicted*).

**What the four ask for since release 12** (26/12, *the owner's* question whether the
trim's reach of four steps is too narrow; the 29 warm stops of `115`–`138`, 4.3 hours,
the ECU's evaluations, the rule replayed on each cylinder's need, 0.15 of a unit a step;
*measured* and *modelled*). The byte each cylinder asks for, medians, and the share of
the trim's windows in which at least one asks for more than four steps from the centre
131 / 127 / 136 / 134:

| | 1 / 2 / 3 / 4 | over 4 steps | over 5 | over 6 |
|---|---|---|---|---|
| `115`–`135` | 131 / 129 / 136 / 133 | 4 % | | |
| `136`–`138` | **127 / 132 / 138 / 131** | **86 %** | 38 % | 16 % |

- **He is right: the reach holds now**, and it did not until this night. How far off
  their targets the four stand, on `136`–`138`, units: 0.158 as it is, 0.112 with a reach of
  six, 0.110 with eight. A centre moved to where they ask, 128 / 131 / 137 / 132, with the
  reach of four as it is, does as much (0.109 to 0.113 on `135`–`138`).
- **In the first three minutes of a stop the reach does nothing** (0.231 → 0.233); a window
  a quarter as long does (0.144; C48). Both together 0.139, and 0.093 over `136`–`138`.
- **What it costs is small**: `137` stood at the reach with 2 left at +0.3 units and was
  the calmest stop on file.
- *Reasoned*, how much of it is the law's: under the last tooth the ECU reads a weak
  cylinder weaker and the one after it, 2 and then 1, smoother (S3), which moves the need
  just this way. The crank's own levels agree in the direction, 1 strong and 2 weak. *Not
  known*: whether it is the engine, the tank or the night; three captures of one evening.
- **2 is the weak cylinder after a pull and 1 was at `137`'s last arrival**: +0.8 units and
  27 misfires in two minutes, until the trim's two steps. What is asked for changes
  inside minutes, which a reach does not answer and a quicker trim does.
- **Into release 13** (*the owner*, 26/12; written that evening): the centre at
  128 / 131 / 137 / 132 and the reach 6, `plan.md`, *Release 13*. **Whether the need stays
  is only watched** (his word): no symptom. What the four did on it: *Release 13's
  stop*, below.

**Release 13's stop** (`140`, 26/12 evening, the image's first drive; *measured*;
`changecheck.py check 140 --before 136`, `idletwin.py`, `ecuframe.py --lambda`, scratch
scripts on the ECU's frames). 67 minutes from a cold start at 16 °C: the stand after the
write, six pulls, then 25.0 minutes with nothing touched, the image's own idle
(`tooth48+early30`), the trim running, the intake air to 48 °C. `141` and `142` are the
same stop going on, 50 minutes more, an order in each.
- **The grade 23 for release 12's 31**, under every one of the 93 captures before it;
  minutes 10 to 25 grade 21, the lowest of 42 such stops; the calmest minute 18; weak
  strokes 0.4 a thousand; no swell, 3's floor unbroken. All four's scatter 2.39 rpm for
  2.68. **Then 21 on `141` and 21 on `142`**, the calmest minute 17 and 16, the scatter
  2.34 and 2.33: the three lowest grades on file. The eight figures written before the
  drive — the grade, the scatter, the speed, the fuel, the air, the advance, the slow
  swing, the lambda controller — all "as predicted", that is, none moved past what one
  drive shows.
- **What it may not be read as**: the image shown calmer than release 12. `137`'s stop
  graded 25 on release 12; no order sets the two images against each other whole, and
  the two orders that set parts of release 13 against itself found nothing (next). One
  evening, the stops of `141` and `142` behind 25 minutes of idling already.
- **The idle's twin does not account for it**: with the burn's scatter of the other
  images release 13's rules give a grade 20 % over the stop's (its usual miss 11 %); the
  stop's own burn is the least scattered of any image's, 0.76 for 0.82 to 1.06
  (`idletwin.py fit`, `score`). The rules were not what made it calm; the burn was.
- **The trim's four, 1 / 2 / 3 / 4**: from the image's 128 / 131 / 137 / 132. In the
  stand after the write 2 went to 125, its reach of six, and stood there for parts of
  six minutes with the idle's air still being learnt (*the owner* saw it on the page).
  Through the warm stop 130–132 / 126–129 / 136–139 / 131–135, at the end **131 / 127 /
  139 / 131**; `141` held 130 / 128 / 139 / 131, `142` 131 / 128 / 140 / 129. **No byte
  at its reach for ten minutes together**, as predicted. The ECU's mean roughness over
  the stop −0.14 / +0.16 / −0.13 / +0.13 units: 1 and 3 some 0.28 under 2 and 4, the
  target of 0.3.
- **How near their targets** (a plain count, not the replay of *What the four ask for*:
  windows of 256 evaluations, each cylinder's mean less its target, the mean distance
  from the four's mean, units): **0.073** on `140`, 0.097 and 0.116 on `141` and `142`
  with the trim held; by the same count 0.228 and 0.108 on `136`'s two stops, 0.142 on
  `137`, 0.444 on `138`.
- **Where the four went is not the centre they were given**: 1 two to three steps over
  it, 2 three to four under, where `136`–`138` had asked for 128 and 131. The earlier
  injection moves just these two (next).
- **The ECU's misfires**: 1.14 a minute of warm idle (2.35 on `136`; under 1.5
  predicted), 0.80 and 0.71 on the two stops after; 12 % of them on 3.
- **The lambda loop** (`ecuframe.py --lambda --pieces 5`): the jump **0.39 % for release
  12's 0.98**; the turn over the stop **1.81 s for 1.63** (its five pieces 1.75, 1.58,
  1.89, 1.93, 1.91 for 1.53, 1.56, 1.70, 1.65, 1.65), the controller's scatter about its
  trend 0.68 % for 0.77. The slow swing of the engine speed 3.60 rpm for 3.04, then 2.72
  and 2.49: the 8 % the twin gave the smaller jump is not to be seen in one stop.
- **The mixture inside the pairs by the front probe** (`probecyl.py --windows 5`, steps
  of the fuel factor, 1 less 4 / 2 less 3, by the probe alone, the bytes moving): −5.0 /
  −9.0 on `140`, −2.7 / −9.8 on `141`, +4.1 / −15.4 on `142`. Level by the crank is not
  level by the probe, as before; 2 less 3 further apart than on release 12.
- **The supply falls through a long stop**: 13.5 V at the warm stop's start, 13.1 at its
  end, 12.9 V after 75 minutes standing, the intake air at 66 °C, the lights on. Every
  long stop since `135` shows the same slope (`135` 13.4 → 13.2 V in 44 minutes); this
  evening stood longest. *Not read further*; the calmest stops on file are the ones with
  the lowest supply, which is the way *The electrical load*, below, reads too.
- **The first cold start on the earlier injection** (coolant 16 °C): no misfire counted
  in the first nine minutes (three on `136`), cylinders 3 and 4 at −8.6 and −6.9 % cold
  as on every cold start; nothing said against it (*owner*).
- **The arrivals after the stand after the write** no longer hang: 828 and 813 rpm at
  the highest (`plan.md`, *After every write*).
- **The next drive did not repeat it** (27/12, about an hour to 01:45, the MFD in, no
  capture; *the owner*: the extremely calm idle of about 21 not seen again; the
  display, *measured*): **DrvHealth 35 over 19 minutes of warm idle**, `IdleHealth` 32
  as it was photographed (82 at most), DrvMisfIdle 1.7, the weakest cylinder 4 by 0.18
  of a unit. By the converter's own rule on the captures (`idledips.health_summary()`)
  `140` reads 29, `137` 31 and `136` 37, and 1.3, 1.2 and 1.8 misfires a minute: the
  night stands with release 12's drives. **What was not alike**: the trim began at the
  image's own four — the brake pedal's gesture had been tried before the drive (*the
  owner*: "the trims went from nought") — and ended at 131 / 125 / 137 / 135 (CylConfig
  8158: the one four that number can stand for), cylinder 2 at its reach of six as in
  the stand after the write, where `140`'s stop held it at 126 to 129. *Not known*
  from a display: whether the 19 minutes were one stop or many between the pulls, the
  intake air at each (33 °C at the photograph, 56 at most), the four's levelness. **So `140`'s evening is not
  taken for the image's level**, which is what *What it may not be read as*, above,
  kept open, and what the audit's A020 says of it too.

**What made release 13's stops calmer — taken apart** (27/12, *the owner's* question:
can the cause be found, the simulations having promised less — did small gains add up?;
`135`–`138` and `140`–`142` in two-minute windows, canfuel's `roughness()` for the grade,
`cylscan.py`'s strokes, the ECU's roughness for the four's levelness; scratch scripts;
*measured*, the reading *reasoned*).

- **Release 12's five stops lie on one line**: `IdleHealth` = 37.0 − 0.26 × the intake
  air (°C) + 20 × how far the four stand from their targets (units of the ECU's
  roughness). Each stop within 0.6 of it — `135` 28.7, `136` 34.5 and 30.6, `137` 24.0,
  `138` 34.9 — **three numbers fitted to five stops, so the 0.6 is two degrees of
  freedom's and describes the five; it does not test the line** (the audit's A020),
  and the ± on release 13's distances from it, next, are its windows' scatter and not
  the line's. So far as five stops say, what told release 12's stops apart was the heat under the bonnet and
  cylinder 2 held lean, nothing else. The first minutes after a drive are the rough
  ones on every image (minutes 2–10 over 20–25: 1.1 to 1.3 on most stops since November).
- **Release 13 against that line**: `140` **−7.0 ± 0.5**, `141` −2.4 ± 0.5, `142`
  −0.8 ± 0.3. By the intake air, release 12 with the four near level against release 13:

  | intake air, °C | 10–20 | 20–30 | 30–40 | 40–50 | 50–60 | 60–70 |
  |---|---|---|---|---|---|---|
  | release 12 | 40.1 | 32.6 | 30.1 | 27.0 | 24.1 | 23.4 |
  | release 13 | 25.5 | 24.9 | 21.6 | 21.5 | 21.3 | 21.6 |

  **Heat-soaked, the two images are nearly the same idle; in cool air release 13 stands
  at once where release 12 came only after half an hour.**
- **The small gains do add up, where they can be counted** (`137` → `141` and `142`,
  24.0 → 21.5): the four's levelness −0.9, the intake air −0.2, 1.4 left — about what
  the twin had for the loop's jump and the trim together. `141` and `142` read 21 and
  not 23 because the car had stood an hour, as `137` read 24.7 for `136`'s 31.
- **The large part is not explained by them** (`136`'s protocol stop → `140`, 30.6 →
  23.4): the intake air +1.3 (cooler on `140`), the levelness −0.9, **7.6 left**. It is
  in the burns themselves — the strokes' scatter about each cylinder's own mean 7 %
  lower, the steps of 8 rpm and more a third fewer — which is why the twin could fit
  `140` only with the burn's scatter at 0.76 (`plan.md`, *After a change*): it has no
  intake air in it.
- **What it can be, none shown**: (a) *the earlier injection in cool air* — its two
  orders ran at 26–57 °C with cylinder 2 lean (`138`) and at 48–63 °C (`141`). By the
  intake air (`abtest.py --intake 30 45`, B less A in `IdleHealth`, ± 95 %): `138` under
  30 °C −3.1 ± 8.4 (five pairs), **at 30–45 °C −3.7 ± 2.8**, over 45 °C −1.3 ± 4.2;
  `141`, all over 45 °C, −0.1 ± 2.5. **Hardly ever under 30 °C**, where the difference
  is, and a port just cooled by a drive is where more time on the valve should tell. (b) *The loop's
  jump*: on `136` the other three cylinders' weak strokes came at 1.9 a thousand with
  the controller on its lean side for 0.6 to 0.7 elsewhere, on `140` at 0.3 throughout;
  no setting switches it. (c) *The quicker trim* beyond what the levelness counts. (d)
  *The evening*: one cool stop on release 13 against two of one evening on release 12 —
  **and the night after, on the display, the drive's warm idle read 35 where `140`'s
  reads 29 by the same rule** (*Release 13's stop*, its last point), the trim begun
  from the image's own four: (d) is not the least of the four.
- **What would tell (a) from the rest, with no write**: one order `tooth48` against
  `tooth48+early30` begun as the car stops after a drive, the intake air still under
  25 °C. **Taken into the plan by him 27/12** (`plan.md`, *Next — the earlier injection
  tried in cool air*; predicted there: one chance in three that it is the injection).

**The injection's end closed** (C20; `141`, 26/12, with `138`; `tools/abtest.py`,
scratch scripts by setting; predicted: with the four level under 3 %). On release 13
the order went the other way round: release 12's idle, `tooth48`, against the image's
own, `tooth48+early30`, 64 blocks, 32 pairs, **the trim holding the four level at 130 /
128 / 139 / 131**, the intake air 48 → 63 °C. B less A, ± 95 %:

| | `138` (2 lean, the trim waiting) | `141` (the four level) |
|---|---|---|
| the steps from stroke to stroke | −3.1 ± 3.4 % | **−0.6 ± 4.6 %** |
| `IdleHealth` | 38.8 → 36.2 | 21.3 → 21.2 |
| falls over 8 rpm, a 1,000 strokes | | 3.1 → 3.0 |
| the slow swing, rpm | | 3.08 → 2.92 |
| the ECU's misfires a minute | | 0.91 → 1.04 (± 0.95) |
| the lambda controller's mean | | +0.17 ± 0.12 % |
| the ECU's roughness, cylinder 1, ± one error | +0.11 ± 0.07 | **+0.12 ± 0.03** |
| cylinder 2 | −0.18 ± 0.07 | **−0.14 ± 0.04** |
| cylinders 3 / 4 | +0.02 / +0.04 | −0.02 / +0.04 |
| the loop's turn, s, ± one error | +0.09 ± 0.03 | **+0.15 ± 0.05** (1.72 → 1.87) |
| the tool's verdict | not enough yet | **no difference** (at 48–63 °C of intake air) |

- The rows by cylinder and the loop's turn are one script's on both captures; `138`'s
  in *The injection's end tried*, above, are an earlier one's, inside their errors.
- **As predicted, and closed for a heat-soaked stop**: with the four level thirty
  teeth earlier does nothing to the idle at 48 to 63 °C of intake air; the two orders together, weighed by their errors, **−2.2 ± 2.7 % of the
  steps**, under the 3 % the rule called "not worth it by itself". `138`'s hint was
  cylinder 2 lean.
- **What it does do, in both orders alike**: cylinder 1 reads 0.12 of a unit rougher
  and 2 0.14 smoother (the crank's own levels the same way: 1 down 0.9 to 1.1 %, 2 up
  0.8 to 1.6 %), 3 and 4 unmoved, the four's sum unmoved. *Reasoned*: the fuel lies
  longer on a closed valve, and how much of it each port gives back is not alike; no
  cause is named by it. **So the four's need stands some two thirds of a step from
  where it was read for the image's centre**, which was read on captures without the
  earlier end — and that is where the trim took them on `140`.
- **The loop turns 0.1 to 0.15 s slower under it**, as on release 12's two orders.
- **For H13 nothing, again**: 3 and 4 gain nothing.
- **Hot air alone** (27/12; the audit's A020 K02.1 — this point said "hot and cold
  both now" until then): `141`'s 32 pairs all ran at 48 to 63 °C, and of `138`'s only
  five under 30 °C. The cold start on `140` was no rougher and counted no misfire,
  which is one start and no order. **In cool air the question is open**, and is the one
  candidate of *What made release 13's stops calmer*, above, that an order can isolate
  (`plan.md`, *Next*). **And `141`'s "no difference" stands near its margin**: the
  steps' 90 % interval reaches 4.4 % for the tool's limit of 5. The pairs of an order
  do not go with their neighbours (the differences of neighbouring pairs +0.07 on `141`,
  −0.04 on the mean of the five orders `135` to `142`), so their errors are not too
  small; but put in twos by chance the interval passes 5 one time in six. `abtest.py`'s
  verdict names the intake air it was read in since.
- **What follows**: nothing is shown for it and nothing against it; it is the image's
  own setting and stays (*the owner* asked whether it is worth keeping: on the data it
  earns nothing, and costs the loop a tenth of a second and the trim's centre two
  thirds of a step on two cylinders). Whether a later image keeps it, with its centre
  read again, or drops it, is `../proposals.md` C60.

**The probe's threshold tried** (`142`, 26/12; `tools/abtest.py`; predicted: the lambda
controller 0.07 to 0.5 % higher, the idle no different in one stop). The image's own idle
against itself with the lambda controller taking the front probe for rich from 550 mV
for 435 (`rich550`), 64 blocks, the trim held at 131 / 128 / 140 / 129, the intake air
63 to 66 °C. B less A: **the controller's mean +0.08 ± 0.13 %**; the steps +1.1 ± 3.2 %,
`IdleHealth` 21.5 → 21.7, falls over 8 rpm 2.4 → 3.4 (± 1.0), over 10 rpm 0.7 and 0.7, the
slow swing 2.46 → 2.52 rpm, the ECU's misfires 1.26 → 0.57 a minute (± 0.86), the loop's
turn −0.04 ± 0.04 s; no cylinder's roughness moved by more than 0.03.
- **As predicted, at its lowest end**: on this probe 115 mV of threshold are the
  crossings' own shift, 0.07 %, and little more — the probe goes through 435 to 550 mV
  in some 10 ms (`refuted.md` C31, *The front probe's shape and speed*), and the rich
  half turns that stop short of 550 mV, one in six on `136`, add nothing that shows.
  The desk's engine had 0.42 %, its probe a model's.
- **Nothing in the idle, and nothing to keep**: a tenth of a per cent of mixture is by
  the network's own figure some 3 % of the weak strokes, which no stop can show. The
  controller nowhere near its limit; 032's idle cell where it was.
- **The misfires halved is not a finding**: 0.69 a minute less with an error of 0.86.
- **Link by link** (27/12, the audit's A019.3: the probe apart from the burn; `python
  lab/held.py order`; standard errors over the 32 pairs, of which two are the intervals
  above): the controller's mean +0.08 ± 0.06 % — the crossings' +0.07 a tenth of an error
  off, **the desk's +0.42 and the twin's +0.53 six and seven errors off: both models of
  the probe are out for this car's, and that is the one link the stop settles.** For that
  shift the burn's network has the weak strokes at −2 % and nothing learnt has 0; read,
  +39 ± 20 % (falls over 8 rpm): the two are not told apart, nor are they by the steps,
  `IdleHealth`, the misfires or the slow swing. `../../lab/README.md`, *Step 5*. **And on
  release 13's three stops, `140` to `142`, which it never saw, the burn's network says
  no more than a line of three numbers in the controller** (27/12, by rules written
  before the score; *Held to captures they never saw* there): what `calm.py` has it say
  of a setting's weak strokes chooses no setting.

**The jumps to 60 and 70** (24/12, *the owner*: at times 30 and lower, at
times still 60 to 70; *measured* on releases 6 to 11, 231 minutes of warm
standing idle of `104`–`132` with the A/C off, by the converter's rule as it
was to 7.4; scratch scripts, the display's figure rebuilt from the strokes).
- **How often.** 60 and over 4.0 % of the time, 50 and over 26, 70 and over
  1.2; the median 45. Nine episodes an hour last three seconds and more, nine
  at the median, up in 8 s and back in 11 — the filter's own time: the engine
  changes faster than the display. **Half of that time is in a stop's first
  minute** (18 % of that minute, 2.1 % of the rest), **and four stops hold 74 %
  of it**: `108`'s first thirteen minutes, `128`'s 91 s, one each of `109` and
  `125`. No release can be told from another by it. A stop's own even scatter
  alone, after the first minute, would bring 60 up 0.12 % of the time for 1.58
  read; 50 is mostly such chance (10.8 for 17.6).
- **What of** (the display run again with one cause made ordinary; its share
  is the mean over every order of taking them out, in brackets 68 % by
  captures):

  | | share of the time at 60 and over |
  |---|---|
  | the scatter common to all four | **48 %** (31–59) |
  | the four not level | **32 %** (17–47) |
  | the slow swing of the speed, two fifths of it the ring at the arrival | 16 % (11–24) |
  | single strokes beyond 15 rpm | 2 % |
  | the last three seconds before moving off | 2 % |

- **The common scatter** wanders over ten seconds to minutes as one thing on
  all four. Of some twenty things set beside it inside the stops, those of the
  load and the speed go with it weakly, and **the lambda controller, the front
  probe, the venting and the spark not at all**; what moves it by a step is an
  electrical load (*The electrical load*, below). `108`, a warm restart, began
  with all four 30 to 45 % rougher than usual for a minute and a half and 15 to
  30 % for five more: *not known* why. **It was the one with the lights off**,
  the lightest load on the alternator on file, and of the three other hot
  restarts `99`, the lights off too, began 15 % rougher for 40 s (25/12, seen in
  passing; *The electrical load*; *this said the other warm restarts do not*).
- **The four not level.** A step of a cylinder's byte moves its own strokes by
  0.23 ± 0.02 rpm (82 changes) and the ECU's roughness by 0.14 ± 0.01 of a
  unit. **What a stop asks for moves by 1.3 steps rms from stop to stop, and
  nothing foretells it**: not the intake air, the load nor the time since the
  start, and the last stop's end worse (1.7) than the image's own centre. Nine
  of 46 stops began more than two steps off; `128`'s four off, and read 59 to
  79 for all its 91 s. His 62 on the display of 23/12, 03:11, the trim having
  taken 4 from 135 to 130, is of this kind: five steps are worth it. The trims
  set against each other: *The trim on release 10*, below.
- **The arrival.** After a write the learnt idle air stands at nought: the
  engine hangs 50 to 270 rpm over the target for up to 25 s and, from 40 over,
  the speed rings at 1.1–1.3 s by ±20–27 rpm: the air regulator alone, the
  spark's stabiliser still waiting (`../../ecu/README.md`, *The learnt idle air,
  and what every write does to it*; *An engine on its crank*). Without the ring 60
  and over would be 3.5 % of the time for 4.0. Otherwise the arrival is soft:
  the lowest speed 21 rpm over the target at the median of 86 warm ones, no
  stall; the three readings under 600 rpm in 40 captures are all at moving off.
  **The venting valve's test**, once a drive, 18 to 26 s into the first long
  warm stand, adds 7.4 ± 1.7 points over some fifteen seconds and passed 60 in
  8 of 14 (the same file, *The venting valve's own test*).
- **The display's own part**: to 7.4 the converter carries the grade from one
  idle into the next, and an idle ends with the clutch taking hold — its last
  four seconds graded 108, 58, 66 and 53 where the idle before them stands at
  37–38. So a stop is pulled up to on 107 (`120`), 82 (`121`), 92 to 104
  (`123`): in its first three seconds the display is over 55 for 44 % of the
  time, on the stop's own strokes 25; after 15 s that is gone. **Of all the
  time at 60 and over that is a tenth (releases 6 to 11) to a fifth (`94`–`132`)**.
  **The converter's 7.5 takes it out, and the arrival's hanging and ringing with
  it** (*How it is measured*, above; on the display since 25/12, with 8.0): by its rule the same idles stand at 60 and over
  2.7 % of the time for 3.9 (`94`–`132` 3.3 for 4.1), in a stop's first minute 7.5 %
  for 17, from then on 2.1 as before, the median 45 as before. **The engine itself is hardly rougher in
  the first minute on the mean** (43 to 51 by the strokes, 42 to 45 from then
  to the tenth minute), only calmer after ten (35.7 ± 0.9): what the first minute
  has beyond the common scatter is that carry, the ring, the test and the stops
  begun off level.
- **What could be done**: for the common scatter and for the test release 12 — **done,
  25/12** (*The last tooth read on the car*, above) —, `plan.md`, *Release 13* (was C48), for the
  trim; a load switched on. **For the arrival after a
  write, one stand is in the plan** (*the owner*, 24/12 late evening; `plan.md`,
  *After every write*; it was C45).

**From the beginning — every capture since 24/9, read again** (2/12, the
fifth research, *the owner's request*; re-read 9/12, the sixth;
`captures.csv`; scripts not kept).
- **The idle moved twice, both in the first three weeks**: **the MAF**
  (24/9: the grade 113 → 91, 4's weakness and the others' weak strokes
  halved) and **the plugs, leads and intake gasket** (10–12/10: 3's weak
  strokes 25–30 → 13 per 1000, 014's misfires about 10 → about 4 a
  minute, the common part 3.2 → 2.9 rpm rms, each p ≈ 0.01–0.02; the
  grade over minutes 2–10 of a warm stop from 73–95 to **45–70 since,
  median 61**, nineteen long stops to `65`).
- **Since 12/10 nothing moves with the date**: the grade over minutes
  2–10, 3's weak strokes, 014's misfires, 3's floor (−6.3 to −9.4 %,
  `58`'s −0.9 apart), the swell's depth (−16 to −24 %) and the common
  part are flat; **no repair since 12/10 stands out**, the four of 4–8/12
  included.
- **The time 3 spends in its swells**: 46 % of the long stops of
  12–21/10, 28 % of 3–17/11's, 6–12 % on five of the seven long stops
  since 26/11, but `60` 42 % and `63` 62 %. The fit of 2/12 (the day's
  mean temperature, the high revs before) fails out of sample (9/12:
  `60` and `63` 6 and 9 standard errors above it); over all nineteen
  long stops nothing stands (the temperature t 1.1, the high revs −1.3,
  the date −1.6). **So the time in swells is not predictable from
  anything measured**: since 26/11 mostly short with two long
  exceptions, not a slope; neither the cold nor a slow clean (H13) is
  shown.
- **The time 3 runs level** (10/12 night, *the owner's question*;
  *measured*: each capture's warm standing idle in 30-s windows, oil 90
  °C and over, the A/C off, "level" 3 at −5 % and shallower; ad-hoc
  script). **Until 17/11 almost never**: 0–7 % on the fourteen captures
  with ten warm minutes or more (`32` 3, `51` 4, `53` 7, `54` 5 %),
  never a minute at a stretch. **Since 26/11** on eight: `55` 9, `56` 1,
  `58` **84**, `60` 3, `62` 0, `63` 0, `65` 12, `66` 4 %; the longest
  stretch 1.5, 0.5, **32**, 0.5, 0, 0, 3.5, 1.5 minutes. **More than
  chance** (permutation test p 0.02; without `58` 0.05) — **a small
  shift, not a cure**: the median 0 → 3.5 %, `58` alone large, `63` none.
  Weakly for H13's slow clean and H1's moving deposit alike; the floor's
  depth and 014 have not moved with it.
- Within the stops: a longer stop reads calmer (about −6 points of grade
  per e-fold of its minutes, t −2.6); high revs before it read rougher
  (+2.6 per e-fold of seconds above 4,000 rpm, t 2.1); 3's weak strokes
  fall with the oil (−1.3 per 1000 per °C, t −2.4), which vanishes on
  long stops.

**When S1 closes** (*the owner's decision*, 26/11 night): **with S3** —
when 014 counts nothing (*When S3 closes*), S1 closes the same day. No
healthy AQY's `IdleHealth` is known and some unevenness is this engine's
own (H0), so `IdleHealth` and `cylscan.py` are recorded beside 014 but
neither is a mark; short of it, the owner may close S1 as *acceptable,
cause known*. On the overrun 014 reads `deaktiv.`, so a test there is by
ear (*owner*, 28/10).

**Load smooths it.** Every consumer at idle makes the ECU open up the air
and the idle calms (loads off about 100, every load on about 50, 19/10); a
higher idle speed does not (`refuted.md` D9). **It is not the charge a
stroke that calms it** (24/12, *The electrical load*, next; *this said that
it was*), nor the volts or the speed. With the
A/C on the ECU sets the learnt idle air aside and corrects live; the A/C
calms most. **Load by load** (12/12, `53`, about 45 s each, three rounds;
*measured*, ad-hoc; b7 is the torque the ECU wishes, not the charge):
nothing on, b7 19.7, 3 −10.5 % (10.3 weak per 1000);
rear window heater 22.9, −15.8 % (12.1); main beam 24.4, −13.7 % (7.0);
blower 3–4 21.8, −11.0 % (10.6); **the A/C 40.9, 3
−7.9 % (6.7), 4 −8.0 % beside it**. By the fuel counter the A/C adds some
30 % to the charge, not twice (*corrected* 24/12), the fan 3 %. The electrical
loads leave 3's own deficit where it was, and in `53`'s 45 seconds of each only
the A/C thinned 3's weak strokes; over 170 turns of the radiator fan they go to
two fifths on 3 and lower on the others (24/12, next). The A/C's calm is not in
step with the charge it adds: 15 to 43 % less scatter for 2 to 45 % of fuel (20
switchings).

**The electrical load** (24/12, read again by a fresh reader 25/12; *measured*
unless marked, on `94`–`132`; scratch scripts, `tools/loadstep.py` since). The
radiator fan throws the switch
by itself, 18 to 20 s in every 75 to 110, inside one stop. Over 170 such turns in
24 captures, *a stroke's scatter* being what its speed misses its forecast by:

| | before | the fan on | after |
|---|---|---|---|
| the grade, the strokes' plain mean | 38.9 | **25.9** | 40.5 |
| a stroke's scatter, rpm | 2.57 | **2.13** | 2.62 |
| strokes 8 rpm and more under the forecast, a thousand | 5.8 | **2.1** | 6.0 |
| fuel a stroke, µl | 10.06 | 10.43 | 10.18 |
| supply, V | 13.44 | 13.29 | 13.44 |

- **−13.7 ± 0.5 points, a step both ways** — the unrest whole again half a second
  after the fan goes off, the calm whole 1.5 to 2 s after it comes on (25/12, 154
  switchings on and 157 off on `94`–`115`, each timed by the supply's own step;
  *this said within a second both ways*) — **on all four alike** (the scatter
  ×0.83 / 0.83 / 0.80 / 0.81 on 1 / 2 / 3 / 4), in 21 of 21
  captures; the same windows moved by 30 or 45 s show nothing. **The ECU's
  misfires 1.32 ± 0.08 a minute with the fan off, 0.80 ± 0.12 with it on.** The
  grade passes 50 in 0.2 % of the time and 60 never with it on, in 9.6 and
  1.0 % with it off.
- **Worked out anew by a second reader**, given the question and none of this
  (24/12; 187 turns in 26 captures): the scatter **×0.836 ± 0.004** (×0.85 / 0.85
  / 0.83 / 0.82 on 1 / 2 / 3 / 4) for the ×0.82 of the table, the grade 39.2 →
  26.0, the ECU's misfires 1.35 → 0.79 a minute, the step within one to two
  seconds both ways (*corrected* 25/12: within half a second off, by 1.5 to 2 s
  on), the moved windows at nought, and neither the charge, the
  volts nor the speed the whole of it. The way the forecast is made moves the
  ratio by itself, 0.826 to 0.852: **it is known to about 0.02**. *What it looks
  like*, below, is corrected by that reading.
- **Any load does it, and once**: the lights −10 to −14 (± 3 to 4); with the
  blower and the rear window heater on the fan adds nothing (three turns on
  `85`; by the second reader ×1.03 ± 0.04 on four, ×0.99 ± 0.06 on `53` with one
  of the two on). So the display's 32, 75, 21 of 23/12, every load switched on
  inside 51 s: the switching the jump (*reasoned*), the load the calm. The 10 to
  21 seen on the display is the loaded engine's alone: in 225 minutes with the A/C
  off it never reached 20 on a capture.
- **On release 13 it is as large, and it goes neither by the supply, nor by the heat,
  nor by the time stood** (27/12 night; `140`–`142`, `tools/loadstep.py`, 45 runs of
  the fan): a stroke's scatter **× 0.857 ± 0.008**, `IdleHealth` **23.6 → 15.4**, the
  falls over 8 rpm 2.22 → 0.69 a thousand, **the ECU's misfires 1.04 → 0.22 a minute**
  (3 for 66; the windows moved by 30 and 45 s: 1.07 and 1.07 — S3, *What is left at
  the idle on release 13*). Over 145 runs of the fan on `120`–`142` (scratch script;
  the scatter with the fan on over that of the 20 s before it):

  | the supply before the fan, V | 12.9 | 13.1 | 13.2 | 13.4 | 13.5 | 13.6 |
  |---|---|---|---|---|---|---|
  | runs | 30 | 12 | 45 | 32 | 20 | 6 |
  | the scatter before, rpm | 2.28 | 2.21 | 2.43 | 2.45 | 2.57 | 2.50 |
  | on over before, ± one error | 0.84 ± 0.01 | 0.88 ± 0.02 | 0.83 ± 0.01 | 0.85 ± 0.01 | 0.82 ± 0.02 | 0.92 ± 0.04 |
  | the supply's step with the fan, V | −0.07 | −0.11 | −0.14 | −0.15 | −0.14 | −0.14 |

  and by the intake air, 20 / 30 / 39 / 50 / 58 / 64 °C, 0.85 / 0.86 / 0.85 / 0.83 /
  0.83 / 0.84; by the minutes stood, 2 / 7 / 15 / 23 / 36, 0.86 / 0.84 / 0.84 / 0.84 /
  0.79. **The calm of a heat-soaked stop and the load's calm are two things, and they
  add**: hot, at 12.9 V, the fan still takes its sixth. **Tried as a reading and
  dropped: the alternator's regulator at the end of its range** — it would have the
  fan add nothing where the supply is lowest, and with the fan on the supply stands
  0.5 V and more over a resting battery's, so the alternator still carries the car
  (*reasoned*). The low supply of a hot stop is the regulator's own way with heat
  (*general*).
- **It did not come nor go with the renewal of 8/12** (the alternator, the
  ribbed belt, the pump): −12.4 ± 0.7 on `19`–`62`, −13.6 ± 0.7 since. **If it is
  the belt's drive, then neither the old belt nor the old alternator was it.**
- **What it is not**: the charge (inside a stop 0.1 ± 0.65 % of scatter for
  1 % of it; the unrest is back within half a second with a third to a half of
  the charge's step still standing — *Not the charge*, below; *this said within
  two seconds with the charge still up*),
  the volts (0.15 V of slow drift is worth 4.7 points, the fan's 0.15 V 13.5),
  the inertia (the same within 2 %), the speed. At the most a quarter goes
  through the spark, which the ECU sets a degree earlier as the engine sags.
- **What it looks like: not settled** (*corrected* 24/12; *this said a noise
  added to the burn's own, 1.5 rpm, none with the fan on, on every spark image
  alike*). One added noise of 1.5 rpm describes all 59 captures better than one
  factor (χ² 98 against 143), and `19`–`80` by themselves (33 against 55); **on
  `81`–`132` the factor does, 32 against 60**; neither fits well. And a noise from
  outside the burn would sit on every stroke: **with injector 4 pulled**
  (`79`–`82`) **the fan takes 0.77 ± 0.27 rpm² off 4's dead strokes, 2.73 ± 0.13
  off a stroke in the same captures with all four firing** — unless the cut's own
  lurch undoes the calm: the three still firing lose 1.8 ± 1.1 in it, too loose to
  say. The cylinders' standing differences shrink with it as well (×0.83 ± 0.025).
- **After a deep stroke the front probe reads leaner by 8.3 ± 1.3 counts a stroke
  with the fan on, by 4.8 ± 0.4 with it off** (the second reader: the same share).
  So **perhaps** two fifths of the deep strokes with it off are no weak burns
  (*reasoned*; *this said about half, and that they were none*): it is two to two
  and a half errors, and it takes every deep stroke with the fan on for a weak
  burn. Stroke by stroke about one in six shows a clear lean dip at all.
- **Read again by a fresh reader, 25/12**, given what was left without a
  conclusion (the fan's cycles as the second reader had them, each switching timed
  by the supply's own step; *measured* unless marked; scratch scripts):
  - **It is real motion, no artefact of the teeth's timing.** One tooth of six
    degrees at the mark, the last tooth's time every 10 ms on `120`–`132`, calms
    as the half turn does: what the tooth has beyond its forecast is 4.01 rpm²
    with the fan off (67,267 strokes) and 2.67 with it on (9,010), **×0.676 ±
    0.044**; the half turn after it ×0.728 ± 0.016, and the two go together. An
    electrical disturbance of the teeth's edges large enough to make the half
    turn's 1.6 rpm² would put 1,400 to 1,800 rpm² on one tooth; the tooth lost
    1.34. So the ECU's misfires falling with the fan are real motion too.
  - **Not the charge** (148 cycles of 16 captures). Against the 8 s before the fan
    came on the scatter stands at 0.859 ± 0.005 with it on, **1.049 ± 0.012 at 0.5
    to 3 s after it goes off** and 1.041 ± 0.008 at 3 to 12 s — **while 0.46 ± 0.03
    of the charge's step (+3.7 ± 0.2 %) still stands at 0.5 to 3 s and 0.35 ± 0.04
    at 3 to 12** (the speed 4.9 ± 0.4 rpm higher in the regulator's dead band, the
    spark 0.95 ± 0.10° later). A scatter that went with the charge would stand at
    0.950 ± 0.006 then: 7.3 errors apart. As the fan comes on nothing can be read
    before 1.5 s (the speed dips 31 rpm, the motor's inrush takes 0.37 V for a
    second). And on `108`, the lights on and 8 % more charge from a later spark in
    warm intake air, the fan still takes its 15 to 20 %.
  - **Not the spark's stabiliser.** The spark's own step from stroke to stroke is
    1.9 to 2.0° in both states, on/off 0.976 ± 0.009 (16 captures); and `94`,
    whose image hardly moves the spark (0.22° a stroke), has the fan's calm like
    the rest.
  - **What goes leaves no trace at the front probe.** The probe answers what a
    stroke misses its forecast by on both sides and in proportion — weaker, lean
    0.40 s later; stronger, rich — by 1.57 ± 0.05 counts a rpm with the fan off and
    2.46 ± 0.13 with it on: **off/on 0.637 ± 0.024, lower with it off in 20 of 21
    captures** (431,614 strokes off, 70,778 on). Burns made more even by the load
    would give 1.00, an engine answering less 0.85, a part the probe cannot see
    taken away 0.717 ± 0.007, the variance's own ratio: the first two are out by
    15 and 8 errors. **So the burns are not simply more even.** The deep strokes'
    4.8 against 8.3, above, had it on a few; this is every stroke. *Reasoned*: no
    trace at the probe is not yet "no burn's" — a burn that is whole but early or
    late leaves none either.
  - **Its shape, by period** (174 cycles of 22 captures; the power of the half
    turns' speeds, on/off, by the period in half turns): over 20, where the lambda
    loop's swing lives, 1.17 ± 0.06 to 0.08, untouched; 10 to 20 0.76; 6.7 to 10
    0.56; 5 to 6.7 0.63; 2.5 to 5 0.67 to 0.75; **2.0 to 2.5 0.48 to 0.53** (each ±
    0.02 to 0.03; the off after against the off before 0.96 to 1.11). Not flat:
    one factor on the burn's scatter would be 0.70 throughout. Of the steps'
    9.72 rpm² 3.11 ± 0.11 go, and what goes is **a push of about 2 rpm paid back
    three to five half turns later** (its autocorrelation +0.35, −0.10, −0.37,
    −0.47, −0.24, −0.08 at one to six half turns; what stays +0.45, +0.01, −0.12,
    −0.20, −0.12, −0.11), and half of the alternate-stroke band with it. The
    paying back goes by strokes, at 4.0 half turns, so it is **no free swing of
    the belt's drive at a rate of its own**. The engine's own pattern, a
    cylinder's next burn answering the one before, stands out more with the fan
    on (0.74 → 1.00), and the four's standing pattern keeps 0.935 ± 0.011 of
    itself.
  - **The supply's ripple is the same**: about its own mean of 2 s 51.9 mV with
    the fan off and 49.5 with it on (smaller on in 12 of 16 captures), its tie to
    the speed alike in both (|r| to 0.06, apart by no more than 0.02 ± 0.012), the
    supply flat through the fan's 20 s (13.27 → 13.30 V). A regulator swinging the
    output by the 1.5 to 2.3 A the missing torque would take is **not seen and
    not excluded**: the cell is too coarse, 0.07 V a step.
  - **The rotor's inertia coming in is out** on a second count: the swing inside
    the turn grows by 0.72 ± 0.06 rpm with the fan on, where more inertia would
    make it smaller (weak, its size at the mark known to a factor of two).
  - **What is left** (*reasoned*, by elimination and not by proof): **a torque
    that is no burn's and that goes with the alternator's load.** Which part makes
    it — the belt and its tensioner, the pulley, the alternator's own output — the
    recordings cannot say: nothing in them measures the belt's drive. **Not
    excluded**: the regulator swinging the output (above), and one cylinder's
    burns alternating from cycle to cycle at an unchanged mixture, which the probe
    would hardly see either; against the second stand only that it would have to
    follow the electrical switch within half a second, the charge and the spark
    saying otherwise and the wrong way round for the volts, and that what goes is
    paid back sooner than that pattern (lag 3 less lag 5 −0.13 ± 0.03, in what
    stays 0.00 ± 0.01). *The size fits the drive* (*reasoned*, an estimate): the
    rotor, geared 2.7 to one, weighs about a tenth of the crank; to follow the
    crank's sharpest slowing costs it 1.5 to 3.6 Nm at its shaft, the everyday
    load holds it with 2.5 to 3.5, and the fan's 0.6 Nm more takes it over —
    which fits a second load adding nothing and the lights doing a part. A
    freewheel in the pulley that works would not allow it. **Not read again**:
    the dead strokes with injector 4 pulled (`79`–`82`, above), which gain a
    quarter of what a firing stroke does and speak against a torque from
    outside the burn; they stand as they were.
  - **Two narrow lines in the spectrum, a by-product** (spectra of 1,024
    strokes, the fan off): one at 0.3945 cycles a half turn (0.789 a turn of the
    crank, or its mirror images 1.211, 2.789, 3.211) in every group of captures,
    and **one at 0.3672 only before 8/12** (×1.49 over its neighbours on
    `19`–`62`, ×1.02 since): something that turned at a fixed ratio to the crank
    and **left with the parts renewed that day** — the old alternator's pulley,
    or a roller (*reasoned*). About 0.1 rpm each: marks, not the noise. The one
    that stays does not move with the fan (+0.00005 ± 0.0002), so what turns there
    slips no more with the load off; which part it is cannot be told without the
    pulleys' diameters.
  - **`108`'s and `99`'s hot restarts, the lights off** (seen in passing, *not
    analysed*). `108` restarted hot with the lights off until 876 s: the supply
    13.72 V, the highest, and the fuel a stroke 9.6 to 9.7 µl, the lowest of any
    warm idle on file — the lightest load on the alternator of all. Its roughest
    stretch, the grade 60 to 80 by five seconds, runs from the start to about 100
    s and **ends with the fan's first run** (103–122 s); after it the idle stays
    rougher, 48 to 53 for 30 to 40, **until the lights come on**. Of the three
    other hot restarts with a standing idle on today's images `99`, the lights
    off, has its steps 15 % higher for the first 40 s; `101` and `103`, the lights
    on from the start, begin calm. Three, and they line up by the lights
    (*reasoned*, a guess: this noise at the lightest load, on an ordinary hot
    restart).
- **Suspected, not proven** (*reasoned*, and a model of the crank and the
  belt): the ribbed belt's drive running loose under a lightly loaded
  alternator, whose rotor the crank's unevenness throws to and fro. A slack
  side that gives way has the step the car shows, a belt held tight or a
  freewheel in the pulley has none. The belt and the alternator were renewed
  on 8/12, the belt's tensioner was not; whether the pulley has a freewheel is
  not on record. *For it*: a second load adds nothing. *Against it*: the dead
  strokes, and the two of its parts that were renewed for nothing. The other way
  to read it, a burn that runs evener as more is asked of it, has against it that
  second load, that more charge by itself calms nothing, **and since 25/12 the
  front probe** (above; *this had only the first two against it*). What would
  tell: the tensioner's arm filmed while the lights and the rear window's heating
  are switched (`plan.md`, *The ribbed belt's tensioner, filmed*) — a still arm
  clears the tensioner alone, not the pulley nor the alternator's output; the
  steering held near its stop and the idle without that belt are proposals
  (`../proposals.md` A8), neither a step. **No hypothesis added, the ranking
  unchanged.**
- **A part of the wandering inside a stop is this**: the fan's cycle carries
  29 % of the grade's variance between quarter minutes, the supply's slow
  drift beside it 17.

**What the ECU can set, against that scatter** (24/12; *measured* between the
sixteen spark images and inside the stops). A degree of earlier spark −2.2 ±
0.4 % of it — with the dates and the air moving along; the burn's own part is
about 1 %, the rest the stabiliser's grip — and −2.0 ± 0.1 % of the fuel; 1 %
richer −2.3 ± 0.3 %; the engine speed not resolved. **Nothing driven stands a
tenth better than today's idle.** Beyond it, at 13°, the slow swing would rise by
half and more, the stabiliser losing its grip (it was `../proposals.md` C46,
**declined by the owner, 24/12 late evening**: the idle's twin has the slow swing
+77 % for it alone); C47 is the spark the ECU takes back in warm intake air.

**Temperature.** Roughest cold, calmest hot, every session on the factory's
maps (*general*); since the fuel images rough only in a cold start's first half
minute (below).
**The cold idle has come down since 21/10** (*owner*); **warm oil alone
does not bring the calm idle, driving does** — warmed at idle the grade
stops at about 90–110 (*owner's reading*: the chambers carry something a
working drive clears, H13, H18).

**The first half minute of a cold start** (24/12; the 93 starts on file since
24/9; *measured* unless marked).
- **Every start is as it should be**: 0.65 to 0.95 s of cranking at 30 °C and
  over, 0.84 to 1.51 under it; one stall (`54`, the rail opened that day).
- **Rough is only the first 30 to 45 s**: 80 to 150 at 5–15 s in seven of the
  twelve starts under 41 °C since `76`, 22 to 65 in the other five. In all
  forty cold starts it goes with one thing, how much air and fuel the engine is
  given: half as rough again for every 0.9 g/s or so, between starts and inside
  one alike. The surplus is the catalyst's heating and, after a write, the
  learnt idle air at nought; the ECU burns it off by a late spark, and which of
  the two the burn feels is *not known*.
- **An unevenness, not misfires**: 1 and 2 strong (+3.3 and +4.0 rpm a stroke
  at 0–25 °C), 3 and 4 weak (−4.1 and −3.4), the scatter smaller than warm.
  Misfires cannot be counted there: until the crank wheel is learnt the ECU's
  coarse threshold stands.
- **Refuted as its cause: the spark fired by time** (`../../ecu/README.md`,
  *The idle's spark is fired by time*). The starts with it on from the run-up
  looked rougher (p 0.01 to 0.04); at the same fuel the two kinds are alike,
  and the moment it comes on changes nothing.
- **From 41 °C the idle is as calm as warm**: 40 to 60 at 41–70 °C since `76`,
  where the factory's maps had 117 to 124. The warm-up's mixture stands within
  −4 and +3 %; driving off cold shows no hesitation and no deeper dip.
- **An ordinary cold start, the learnt air and the crank wheel's kept from the drive
  before** (`136`, coolant 17 °C, release 12): the grade 53 / 75 / 70 at 5–15 / 15–25 /
  25–35 s, inside the milder five's 22 to 65 and a little over; the air about 6.0 g/s, the
  spark from 5° to 2.6° after the dead centre, driven off after some 35 s. **So the
  rough ones are the starts after a write**, the learnt air at nought. One start.

**What comes before a dip, and what a dip is** (`dipcontext.py`,
`dipshape.py`). The ECU has trimmed the charge about 1 % just before a dip
— the governor answering a small overshoot (*Around a weak stroke*); the
dips ride the idle loop's 0.8 Hz swing (the lambda controller's 1.2 s).
**A steady pattern over the cylinders, apart from the dips**: the split of
the grade above. **The radiator fan's cycle** (coolant 92–100.5 °C every
74–90 s) moves the grade by 13.7 points while it runs, on all four alike
(*The electrical load*, above; *this said a little, through b7*).

**Around a weak stroke, by cylinder** (29/11; `tools/weakcontext.py`;
every warm standing idle `19`–`55`, 2,321 weak strokes on 3 and 1,448 on
the others against 39,104 control moments, VCDS from 41 logs).

![Around a weak stroke](weak-stroke-context.svg)

- **Nothing moves in the seconds before** — 3's own strokes, the air,
  throttle, idle regulator, lambda controller, probe, advance — but a
  background charge a few tenths of a per cent smaller, as much after.
- **One cycle before, the engine runs a little fast and the ECU takes
  torque away** (2.8 rpm over the controls 0.1 s before, 26 of 28
  captures; the injection 0.5 % down).
- **The stroke after a strong one is weaker, on every cylinder**: the
  advance follows engine speed at once, −0.20° per rpm; 3 fails because
  it sits nearest its edge. **What makes that gain** (19/12, *read in
  the ECU's code*; `ecu/README.md`, *The idle's spark is fired by
  time*): at a standing idle the spark is fired **at a time after the
  reference, not at an angle** — the angle asked for turned into the
  time it takes at the idle speed asked for — so an engine turning
  faster gets it later and a slower one earlier with no map in it,
  0.08° a rpm, and a curve on the distance from that speed adds 0.09
  above it and 0.14 under it: **0.17 to 0.22° a rpm before any slope
  of the idle rows** (*reasoned*, arithmetic; held to `94`'s 003 in
  the mean). The gain is the ECU's idle spark stabiliser, the same on
  every image; a map's rows only add to it (`70`, `74`, below).
- **After: the ECU catches it at once** (+1° in 0.3 s, speed back within
  0.3 s). 3's weak strokes and the others' look the same, so 3's cause
  is read over minutes, in the floor and the swell.

**Charge or burn — 3 against the spark** (12/12, *the owner's question*;
scratch scripts, not kept).
- **014 does not come at less spark**: at a standing idle (934 rises in
  41 logs) the advance 2–8 s before a rise stood **+0.5° above** the
  log's idle mean — no lack of spark precedes them.
- **Off idle 014 is not 3's.** 362 of the 1,308 while driving, at
  1,000–3,000 rpm, most as the pedal lifts. **Named by `drivescan.py
  --vcds`** (80 logs, 3,078 rises against controls): at a standing idle
  3 has 66 % against 47 % of the controls, **moving to 1,200 rpm 60 %
  against 42 %**, at 1,200–2,820 rpm as chance (28 against 27 %, 35
  against 35 %). **3's misfires are the idle's and the crawl's,
  under 1,200 rpm**; above, the pedal lifting, not a cylinder. Low spark
  or low speed: not told apart, the two rise together.
- **The bus already said it** (*Off idle*, A, above): at a light pedal
  at 1,150–1,600 rpm (b7 20, far earlier spark) 3 is a fifth to a
  quarter of a stroke under 2, as at idle; at part load (b7 62) 3–5 %.
  **The deficit follows the load, not the spark.**
- **Stroke by stroke** (41 captures): 3 is about **11–17 % steeper**
  against engine speed than 1 and 4, but as steep where the spark has
  long been caught — **3 answers everything more, near its edge; nothing
  spark-specific.**
- **Stage Z** (`67`): 3° later and 3 no worse — its calmest stop.

*Reasoned*: what lifts 3 is a larger, denser charge at the same speed
(and the A/C's: *Load smooths it*), and its weak strokes sit in the
lambda controller's lean half — a cylinder short of air would run richer
and improve there. **Both fit dilution**: a fixed amount of residual or
leaked gas that weighs less in a larger charge (H1's seat, H13's deposit
holding the valve off, the exhaust side). **Read on the spark series**
(14/12, *The spark series read*): 3's floor flat with the spark — the
slow burn settled against (`refuted.md` C37), a dilution not told from
nothing.

**The lambda controller's swing and the weak strokes** (1/12;
`weakcontext.py --phase`; 23 logs of 15 captures). In the swing's lean
half 3 has **18.7 weak strokes per 1000 against 9.7 in the rich half**,
the others 3.2 against 1.6 — far outside chance; the common part's spread
only 4 % apart. **The idle sits close to its lean limit, 3 closest**; the
mean is held at λ 1. The effect is all at the lowest load (b7 21 and
under; gone over 25; none on 3 with the A/C on), larger in the swell,
everything weaker cold. *Reasoned*: a low-load, diluted, slow burn on all
four, most on 3; the valve timing (the belt, H24, settled against 8/12:
`refuted.md` C34), the exhaust side, on 3 alone its seat (H1).

**The swing measured, and how much of the weak strokes it holds** (15/12
night, *the owner's question* and the audit's A003.1; *measured* unless
marked; `weakcontext.py`'s `offsets`, `detrended`, `phase_bins`;
**reproduced by `tools/swingscan.py`**: `shape`, `dose`, `phase`,
`scenario()`).
- **Its shape** (the three logs of 001 alone, 0.30 s a sample): a jump
  of about **1.6 %** and a ramp of about 2.6 %/s, **a period of 1.2–1.5
  s**, half-cycle peaks **±1.4–1.6 %** (medians; ±2.3 to ±3.9 at the
  extremes). On the other logs (a sample every 0.9 s) the detrended sd is
  **1.14–1.38 % on every warm stop, original and fuel images alike** —
  no image moved the swing until `85` (*`image` read*).
- **What sets the cycle** (16/12 night, *the owner's question*: a larger
  step, a higher frequency?). *Measured*: the period 1.32, 1.25 and 1.62
  s, the half cycles 0.68–0.76 s and uneven. *Read in the code*
  (`ecu/README.md`, *The lambda controller*, *The hold after a
  crossing*): the probe not read for about 53 updates after a crossing.
  *Reasoned* (*The cycle at the idle*): **the cycle runs on the gas's
  time to the probe, about 0.6 s, not on the hold**; **the swing's height
  is the ramp × that time, the jump over the ramp sets only the period**.
  **A higher frequency is not to be had from a map; a smaller swing is**:
  both gains lower in one ratio (`plan.md` Part 2 at 27bb6c3,
  *A larger step, asked*).
- **The cycle measured update by update** (19/12, `91`'s warm stop,
  the ECU's own frame: the controller's whole word every 10 or 30 ms,
  the front probe every 40 ms; `tools/ecuframe.py --lambda`;
  *measured*): **an update every 10 ms**; the ramp 1.83 %/s, the jump
  0.98 % — `swing6`'s 6 / 20 exactly; **half cycles 0.63 s up, 0.68 s
  down, the period 1.31 s**; peaks +1.14 / −0.96 % about the median;
  **the gas's time 0.55 s** (quartiles 0.44–0.64) — what *What sets
  the cycle* reasoned, now measured: the period as on the factory's
  gains, the swing's height the ramp × the gas's time. **The detrended
  sd 0.86 % over the stop, 0.67–1.15 % by three-minute pieces** (the
  highest in the first three minutes after the pulls), inside the
  0.70–0.91 % predicted for 6 / 20 (`plan.md` Part 2 at 27bb6c3, *A larger step,
  asked*). **The two sides differ**: going richer waits about 90 ms
  after the probe reads lean, going leaner follows the probe reading
  rich at once — about nine updates of wait on the lean side
  (*reasoned*: the rear loop, the rear probe at 0.63 V; `ecu/README.md`,
  *The cycle measured*). The mean −0.18 %, the front probe 0.32 V
  median, over 435 mV in 46 % of its frames. The VCDS logs could not
  give the period at 0.9 s a sample; every capture with the frame gives
  it.
- **On `79` and `80`, named by the cut** (A003.1): each stop alone
  inconclusive. **Pooled**, lean against rich: all four **4.9 against 1.8
  per 1000**, none of 104 shifted controls as high; **2 3.3 ×**; **3 1.55
  ×** (not shown).
- **Dose by the controller's value** (14 captures `29`–`56`, the
  original's maps; per 1000, detrended ≤ −2 / −2…−1 / −1…−0.3 / ±0.3 /
  +0.3…+1 / +1…+2 / ≥ +2 %): **3: 12.7 / 19.6 / 14.3 / 11.1 / 10.5 /
  10.2 / 5.1**; **the others: 0.9 / 3.5 / 2.8 / 2.6 / 2.1 / 1.5 / 2.8**.
  **Steep on the lean side, flat on the rich for 3** — at +1…+2 % still
  10 a thousand, its floor.
- **What a change to the loop could take — scenarios, not predictions**
  (*reasoned*; A004.1, accepted). The lean part (≤ −1 %) holds **24 % of
  3's strokes and 34 % of its weak ones**; those bins at the middle's
  rate would take **about 14 % of 3's weak strokes** — not a ceiling; **a
  swing half as large** about 8–9 % on 3; **a mean 1 % richer** about 15
  % (extrapolated). **None speaks for 2 on the fuel images, nor for the
  seat**; 2 against 3 on `79`–`80` z +1.04, not shown to differ; 2 and 3
  are reported apart (`plan.md` at 27bb6c3, *`fuel134-adv8`*). Not a ranking change.
- **The ECU's own command, off the bus** (16/12, A006.1, accepted;
  `swingscan.py command`): 0x480's counter carries the commanded fuel;
  each warm stroke is put by its mean over 300 ms ending 50 ms before it
  — **a window that holds the stroke's own injection** — against the 4 s
  before (low ≤ −1 %, high ≥ +1 %). **`81`**: 3 **18.3 / 7.0 / 4.6 a
  thousand, ×4.0**; 2 ×2.6, 1 ×1.0, 4 ×0.3. **Nine long stops on the
  factory's fuel** (`--min-seconds 1500`, A007.4): **3 22.2 / 18.0 / 13.3
  (×1.7), 1 and 4 ×1.5** — mild, on all four. **Two references, two
  answers** (A007.1): against the factory's fuel `81`'s high band
  differs, against `79` its low band (×3.0); one stop each cannot say
  which of the spark, the meter's state or the air did it. **Not a
  prediction**: an association within one stop; the counter is all
  cylinders' mean command, not 3's delivered mass.
- **The swing from the ECU's own frame** (21/12, `docs/proposals.md`
  F3; `weakcontext.py --phase` and `swingscan.py dose` / `phase` read
  the controller off 0x6B0, every frame, on a capture with no VCDS
  log; *measured*): the seven captures of `90`–`101` with a warm stop
  the mark names, 270,000 strokes. **Lean against rich at no shift:
  3 6.6 against 3.6 a thousand (×1.8), the others 2.9 against 1.3
  (×2.2)**, none of 104 shifted controls as large for either; the
  middle (±1 %) holds 80 % of the strokes, as the sd of 0.86 % above
  says. **Dose** (the twelve captures, per 1000 as above): **3: 6.1 /
  6.6 / 6.4 / 5.0 / 4.1 / 3.7 / 0**, **the others 8.4 / 2.7 / 2.9 /
  2.6 / 1.7 / 1.2 / 4.0** (the outer bins a few hundred strokes) — 3
  falls steadily from lean to rich, at half the factory's level and
  without its floor of 10; on the fuel images (`97`–`101`) **2 + 3
  and 1 + 4 alike, 4.0 / 3.7 / 3.3 / 2.3 / 1.7 against 3.4 / 3.8 / 3.2
  / 2.3 / 1.7**. **The lean side's share of the weak strokes is all
  four's, not 3's own** (`swingscan.py phase` on `91` and `97`–`101`:
  3 ×1.7, 1 + 4 ×1.9, 2 seven weak strokes against none); what the lean bins
  at the middle's rate would take is **3 % of 3's weak strokes**
  (`scenario()`, not a prediction), where the factory's 14 % was. **Not
  a ranking change**: the swing touches every cylinder about equally,
  as `probecyl.py` reads 3 not leaner at F (H4).
- **What the whole swing is worth** (24/12; 23 warm stops of `91`–`132`, held to
  the change from 10 / 34 to 6 / 20 that was made; *measured*, "none at all"
  *modelled*). The loop is sound: 1.32 to 1.64 s a cycle, never open in a warm
  stop. A quarter of the speed's slow swing (0.5–1.2 Hz) goes with it, at the
  most. **No swing at all would take 14 % off the slow swing, 0.8 % off
  `IdleHealth` and 1.5 % off the weak strokes** — these are 4.6 a thousand at
  its leanest and 2.1 to 2.4 on its rich side, and the halves cancel. The change
  made took 15.8 % off the slow swing (17.5 to 20.5 foretold) and moved neither
  the grade nor the weak strokes. **The jumps to 60 do not go with it** (rank
  correlation with its size −0.15, the wrong way). A weak stroke does turn the
  loop the wrong way, its oxygen read as lean, and nothing follows: another
  comes within three seconds after 20.8 % of them and after 19.7 % of any other
  stroke. The ordinary venting, the rear loop and the probes' heaters have no
  part. What was left of it is release 13's, the jump at 8 (was C51; *Release 13's
  stop*, above: the jump two fifths, nothing in the grade one stop shows).

**Every stroke named: one weak cylinder, and it is 3** (12/11, the third
research; `tools/cylscan.py`; *Naming the cylinder*). Per cent of one
stroke's work against the four's mean, warm:

| captures | 1 | 3 | 4 | 2 | 3's weak per 1000 |
|---|---|---|---|---|---|
| `19` (24/9, the old MAF) | +8 | **−13** | −11 | +16 | 26 |
| `24`–`39` (24/9–18/10) | +4 to +13 | **−10 to −20** | −7 to +3 | +1 to +13 | 6–37 |
| `40`–`54` (21/10–17/11) | +2 to +7 | **−9 to −16** | −3 to +4 | +3 to +10 | 1–22 (the gas 1) |
| `55`–`62` (26/11–2/12) | −2 to +10 | **−7 to −16; `58` −3** | −9 to +4 | −2 to +14 | 4–30 |
| `63`–`64` (8/12, after the belt) | +4 to +9 | **−15 to −19** | +2 to +4 | +2 to +12 | 20–28 |
| `65` (8/12 late evening, `first1`) | −3 to 0 | **−9 to −11** | **+7 to +8** | −3 to +1 | 13 |
| `66` (10/12, `step2`, the ECU reset) | +2 to +7 | **−8.5 to −15** | −2 to +2 | +4 to +10 | 7–16 |
| `69` (13/12, `ecu2b`, Stage Z 4) | +1 to +10 | **−1 to −23** | −5 to +3 | −7 to +14 | 12 |
| `74` (14/12, `ecu7`, the steep spark), the warm stop | +4 to +10 | **−6 to −23** | −6 to +5 | +4 to +16 | **40** |
| `75` (14/12, `ecu8`, the idle at 860), the warm stop | +1.5 to +7 | **−7 to −20** | **−16 to +2** | +11 to +20 | 21 |
| `79` (15/12, `fuel134`: 1, 3, 4 fed, 2 −5.5 %), the warm stop, **named by the cut of 4** | +6 to +11.5 | **−14.5 to +5** | −0 to +8 | **−2 to −15** | 4.7 (2: **6.4**) |
| `81` (15/12 night, `fuel134-adv8`: `79`'s fuel, the spark 8 steps earlier), the warm stop, **named by the cut of 4** | +3.5 to +11.3 | **−2.8 to −8.1** | +1.5 to +6.7 | **−1.1 to −11.9** | 8.9 (2: **5.2**) |
| `82` (16/12, `alt1`: the same image a day on, the adaptations learnt, a full tank), the 57-minute warm stop, **named by the cut of 4** | +3.9 to +14.8 | **−3.1 to +1.8** | −7.8 to +3.7 | **+0.9 to −17.4** | 3.8 (2: **4.0**) |

- **Cylinder 3 is the weak one in every warm idle on the factory's
  fuel**, from 24/9, on three sets of plugs and of leads, two MAFs, both
  maps and both sets of injectors — **but for 32 minutes of `58`'s
  stop** (below). Cylinder 4 was weak on 24/9 and is level warm since
  early October; 2 and 1 give more than the mean — **but on `65`** 4
  gave the most (+8.2 % over the stop, above every capture since 24/9;
  cold the same evening −24 %): one drive, watched. The crank wheel reads
  1 and 4 low (hence "3 and 4 weak" before 12/11). **On the fuel images
  that leave 2 at 128** (`79` on) **2 is the weak one for much of the
  stop** — the image's, not the engine's (*The fuel factor series, read
  by pair*).
- **3's deficit is there in every state** — cold, warm, with the A/C
  (−10 %, its weak strokes nearly gone) and on the provider's gas (−9 to
  −13 %, one weak stroke in 4,400): a load and an easy-burning gas take
  the misfires and leave the deficit. *Reasoned*: 3 gets or keeps less
  charge all the time, and that puts it nearest the edge.
- **Cold, 4 is weak with 3** (weak strokes 3 > 4 > 1 > 2 — the
  borescope's order of deposit, 3 > 4 > 2 > 1, but for the last two);
  what the leads and the MAF cured was mostly 4's.
- **3's deficit moves over minutes, and falls in a step**: "a warm stop
  starts rough and settles" is 3's swell; a cut, a load or nothing seen
  ends it (*The swell's shape*). The grade correlates −0.6 with 3's
  deficit window by window.
- **The small steps are on all four**: each cylinder's scatter about its
  median is 3.5 rpm rms on 1 and 4, 4.2 on 3, 2.9 on 2 — the common
  part; the misfires 014 counts are not in it (S3).
- **What it does not say**: why 3 is short. Not its plug, lead or coil
  (each changed, 3 unchanged), not its injector (C29), not the lower
  gasket (C28). **Left for 3 alone: its valves, seats, guides and lifters
  (H1), the deposit (H13), coolant (H20), and last its injector's wiring
  (H4)** — against the wiring since 10/12 (*Thirty-two minutes level*).
- **Thirty-two minutes level** (1/12 night, `58`; nothing changed since
  `56`): after five pulls, the first six minutes as always (3 −14 to −20
  %); **then 3 came up within one minute and stayed level for 32
  minutes** — its floor −0.9 % (every capture since 24/9 −9.6 to −6.3),
  the floor's grade 36 (the lowest on record), none of 014's ten misfires
  there on 3; 2 fell to −5 to −9 %; **the common part, the governor and
  the lambda controller did not move** (033: −0.49 % before, −0.37 % after
  — **no step**, where fuel short on 3 would have moved it about 3 %;
  *reasoned*; `65`'s 001 the same through its swell). **So 3's deficit is
  not fuel short on 3** — not its injector's wire or driver (H4), nor
  unmetered air at 3 — but what 3 keeps of its charge.
  **What the level states tell apart** (10/12 evening, *the owner's
  question*; *reasoned*, agreed with the owner). **3 has three states**:
  **level** (about two minutes after every swell's fall; 32 on `58`),
  **its floor** (−6 to −9 %) and **its swell**; **a fall lands on level,
  not on the floor**. Real, not a naming slip: 014, named from the
  camshaft sensor, put none of `58`'s level-stretch misfires on 3. **It
  weighs against anything fixed** — a burnt seat face, a worn guide, worn
  or stuck rings (H13's ring form), a coolant weep (H20), oil down a stem
  (H18), the chamber's hard deposit as the floor's cause; **floor and
  swell are one mechanism in two degrees**. **It leaves something that
  moves** — a piece of deposit at a seat's edge (the lump at 3's inlet
  seat, H1 with H13), best fit; a stem that drags and frees (S18,
  `refuted.md` D10); last a tappet's sticking check ball. Why `58` held 32
  minutes: not known. **For the repair**: 3 can give a full stroke for
  half an hour warm, so its compression, seat faces and rings are sound in
  principle — the fault comes and goes, which `plan.md` Step 3 (the soak)
  aims at (`../proposals.md`, *The review of 10/12*, *with the owner*). **Since**: 5/12
  (display) about eight minutes, `65` three; on the fuel image `82` 53
  minutes (*`alt1` read*).
- **The outside air** (1/12; `weather.csv`, Praha-Ruzyně): raw, a colder
  day goes with a calmer idle, but temperature and the captures' order go
  together (ρ −0.90); held for the order nothing is left in the grade or
  the longest floor, **nor, since 9/12, in the time in swells** (*From
  the beginning*).
- **The long view of 1 and 4** (26/11–8/12): 1 less 4 at a warm idle +7
  to +18 % with the old leads, about +3 from the VW leads (21/10), **+12
  on `55`**, back to +3.7 on `56` — **4's spell of 22–30/11 came and went
  with the cleaner's tanks** (6t's reading), an idle matter only, without
  misfires. **`65`** (no cleaner): 1 less 4 about −8 — one drive, watched.
- **The idle over time**: the calmest minutes 25–33 throughout; the
  swells' depth flat since 12/10.
- **The fuel factor series, read by pair** (15/12; `pairscan.py`,
  `scatterscan.py`, `changecheck.py` `weak14` / `weak23`). The ECU's
  per-cylinder fuel factor moved fuel between cylinders (`plan.md` at 27bb6c3,
  *`fuel3`*, *`fuel13`*, *`fuel34`*), and **`cylscan.py`'s naming of
  then did not survive it**: it took the strongest slot for 2, true on the
  original only (it names by the camshaft's mark since 18/12) (`77` unnamed; `78` the strongest slot jumping inside
  pair 2/3 and once onto 1/4). **The wheel names the pair, never the
  cylinder within it**, so the series is read by pair. Weak strokes per
  1000 of each pair's own, the longest warm stop:

  | capture | image | fed (beyond 1.0) | pair 1/4 | pair 2/3 | all four |
  |---|---|---|---|---|---|
  | `55`, `57`, `58`, `60`, `61`, `65`, `56` | the original | 1, 4 (+1.6 %) | 1.4, 8.4, 2.6, 4.1, 3.4, 1.6, 3.2 | 6.6, 14.9, 2.5, 9.7, 6.7, 6.5, 7.7 | — |
  | `70`, `72`, `73`, `75` | the spark images | 1, 4 | 6.9, 2.7, 6.1, 6.3 | 12.4, 9.9, 8.3, 10.6 | — |
  | `76` | `fuel3` | 3 (+15.6 %) | **11.8** | **1.5** | 6.6 |
  | `77` | `fuel13` | 1, 3 (+7.8 %) | **9.1** | **3.5** | 6.3 |
  | `78` | `fuel34` | 3, 4 (+7.8 %) | **7.0** | **2.1** | 4.6 |
  | `79` | `fuel134` | 1, 3, 4 (+1.8 %) | **1.45** | **5.5** | 3.5 |

  (Some at the tracker's default setting, less certain; `56` to 3,460 s,
  before 8ah unplugged the meter.) Over the first 24 minutes alike
  **every fuel image's 2/3 below all four originals and its 1/4 above
  all four**; one drive passes no rule (`check 78 --before 58-66`) —
  **the case rests on the three images together**. **Pair 2/3 calmed on
  every image that fed 3** and 3 swelled on none of the three warm
  stops; **pair 1/4 went to 11.8, 9.1 and 7.0** on every image that took
  the factory's factor from 1 or 4. Within a pair the names are a
  choice (turned by 360°, 2 and 3 swap with 1 and 4; an independent
  review, 15/12). The grade 85 → 83 → 61 (the original's December stops
  59).
  **`fuel134` read** (`79`, 15/12; `plan.md` at 27bb6c3, *`fuel134`*). **The cut of
  4 names the whole warm stop** (`KNOWN_CUTS`; the strongest slot is 1,
  not 2) **and the wheel agrees** (`test_pairscan.py`, *Fuel134*). The
  stop (33 minutes): **1 +9.1 %, 4 +2.6 %, 3 −3.9 %, 2 −7.8 %**; weak
  per 1000 **1 1.3, 4 1.8, 3 4.7, 2 6.4**; **pair 1/4 1.45, pair 2/3
  5.5**. 3 sinks three times (to −12…−14.5 %, two to three minutes each)
  and stands at −1…+5 % for the last ten minutes; **2 is the weak one
  whenever 3 is not**, −10 to −15 % then (the lowest before −2.0). 014's
  58 rises: **3 32, 2 21, 4 4, 1 1**. **So**: (i) **1 and 4 both need
  the factory's share**; (ii) **2 at −5.5 % is past its margin** (held
  at −3.8 % on `77`, `78`); (iii) **3 at +1.8 % sinks again but not into
  a swell** (none at −15 % for a half minute), 3's floor −2.3 % (the
  original's −6.9). **Pair 2/3's 5.5 is 2's as much as 3's.** The grade
  **43, minutes 2–10 41 — the calmest of 36 long stops**; all four's
  scatter (`common_all`; `common` is 2's alone) **3.41, inside the
  original's December 3.17–3.76**. **Creeping** (`drivescan.py
  --cylinders`): **the four evener, 3's deficit about halved, 2's surplus
  gone — the scatter not lower**. *Felt* (*owner*): the calmest drive and
  idle yet.
  **`fuel134b` read** (`80`, 15/12 evening; `plan.md` Part 2 at 27bb6c3,
  *The choice after `fuel134`*). 134 on 1, 3, 4 (2 −3.4 %, the three +1.1 %).
  **The cut of 4 names the stop**; pairs from the cut
  (`pairscan.rates_by_cut()`; A002.1): the whole run **1 +10.2, 4 +5.6, 3 −6.7, 2 −9.1 %**, weak per 1000
  **1 2.5, 4 1.2, 3 6.4, 2 3.4**; the 25.5 minutes to the cut **pair 1/4
  1.82, pair 2/3 4.92**. **Two states, not three sinks**: 3 sank from −8
  to −14.5 % over 18 minutes, **then within 40 s (about 5,855 s) 3 rose
  to +2…+4 % and 2 fell to −16…−18 %**, to the cut and after; the pair's
  weak strokes fell in the late state — 2 lower in output, not
  misfiring more (A002.2). **`79` had the same late state** from its
  20th minute. **Nothing on the bus or in VCDS moved at that moment**;
  the names hold across it. **So the
  weakness lives in pair 2/3 and moves between its two whole.** Against
  `79`, 2 no better (−7.2 against −7.7) **for 2.1 points more fuel on 2**
  — 2's weakness did not answer its fuel. The grade **43, minutes 2–10
  40**. **The fuel images side by side** (levels: *The four against
  their fuel*; the grade 42–67 on the original, 88, 83, 61, 43, 43 from
  `fuel3` to `fuel134b`): **the two 134-family images give the calmest long stops on
  record (minutes 2–10) and are the only ones with 2 weak.** *Felt*
  (*owner*): the queues very calm; at the stop 3's waves still there,
  shallower.
  **`fuel134-adv8` read** (`81`, 15/12 night; `plan.md` Part 2 at 27bb6c3,
  *`fuel134-adv8`*). `79`'s fuel with the spark 8 steps earlier. **The
  cut of 4 names the stop**; pairs from the cut. The whole run **1 +7.9,
  4 +4.8, 3 −5.7, 2 −7.0 %**, weak per 1000 **1 1.1, 4 0.9, 3 8.9, 2
  5.2**; **pair 1/4 1.13, pair 2/3 7.47**. 3 at −2.8…−8.1 % throughout,
  never a swell (its floor unbroken 26 minutes); 2 at −1…−4 % for seven
  minutes, then sinking to −7.5…−10.3 % from minute 12 — **no fourth
  state as on `79` and `80`**: both under the mean, 1 and 4 took the
  difference. Weak strokes ≤ −12 rpm **4.26** per 1000, ≤ −18 **0.34**
  (`79` 3.45 / 0.15, **`72` 6.19 / 1.06**). **The grade 33**, minutes 2–10 38 and 10–25 30
  — **both the calmest of their windows on record**; all four's scatter
  3.18. 2's level does not follow the advance (003 9.3°) minute by
  minute; **the lambda loop's cycle unchanged** (sd 1.16 %). **2 and 3 apart by its phase** (`swingscan.py
  phase 81`, A004.1, A005.2): **2 11/844 lean against 3/870 rich (3.8
  ×), 3 12/840 against 5/868 (2.5 ×)**; 2 against 3 z +0.50, not shown to
  differ; by state left open. *Reasoned*: both of the pair at the lean
  limit on this image, the loop's lever (*The swing measured*) no smaller.
  *Felt* (*owner*, before any figure): the cold idle "completely,
  beautifully calm"; at the stop a slight unrest "heard more than felt"
  while 2 sank; he likes this map, "better in the waves than the classic
  big dips"; IdleHealth describes it best — a slow swing does not
  matter, the fast drop at some weak firings does.
- **`loop1` on the same image** (16/12; VCDS 006 003 and the display, no
  capture): **P0302 stored for the first time**, with P0300 (the lamp not
  lit; S3) — **the map's, not a new symptom** (*the owner's decision*,
  16/12: 138 on 1, 3 and 4 with 2 at 128 leaves 2 the leanest). Cleared
  by the owner 16/12; **it did not return on `alt1`**. **What the code
  says and does not** (A008.3, accepted): which drive stored it and when
  is not known; that the map is its cause is the owner's decision, not
  something the code shows. **2 is watched, the image as it is** (*the
  owner*, 16/12; `plan.md` Part 2 at 27bb6c3, *Which image stays*, *Cylinder 2*): 134
  did not help 2 (`80`), so no change of the fuel before the swing; back
  to 134 with this spark only if P0302 returns with the lamp lit. The
  display at the 27-minute stop: 2 and 3 under the mean (its own names),
  `IdleHealth` 34–50; the gain maps' load `A6` 27–33 (`plan.md` Part 2 at 27bb6c3,
  *Where the idle sits on the gain maps*).
- **`alt1` read** (`82`, 16/12 evening; **nothing changed**:
  `fuel134-adv8.bin`'s second captured drive, 032 cleared at midday, the
  tank full; VCDS 014 006 003). **A 57-minute warm stop, the cut of 4 at
  its minute 53 names it.** The whole run **1 +12.3, 4 +1.3, 3 +0.2, 2
  −13.7 %**, weak per 1000 **1 0.5, 4 1.0, 3 3.8, 2 4.0**; **pair 1/4
  0.76, pair 2/3 3.85**. **3 level throughout** (+1.8 to −3.1 %) — **53
  minutes unbroken, the longest and highest floor of 53 captures**, no
  swell; **2 sinking from −4…+1 % to −15…−17.4 %, under −10 % for 48
  minutes on end**, its lowest on record. **2's deficit is a steady one,
  not rougher strokes** (4–6 weak a thousand at −16 %, where 3 in a swell
  kept 30–50); the fewest deep weak strokes of the four fuel drives.
  **The grade 42**, minutes 2–10 **37, the calmest on record**. 2 sank
  while the advance fell (9.0–9.8° → 4.6°, **the intake air 29 → 67
  °C**) — so not the advance (*reasoned*). **The pair's sum did not
  move** (2 + 3 −13.5 %; `79` −11.8, `80` −13.7, `81` −12.7) — **the
  weakness moved inside the pair, all of it to 2**; over the first 25
  minutes too (A009.6). **What differs from `81`** (which of it moved 2
  and 3 *not known*): adaptations two drives old, a full tank, 55 s above
  4,000 rpm before the stop against 414, the stop twice as long, the
  intake air 30 K hotter. **3 level for 53 minutes is the second such
  stop** (`58`, on the factory's fuel): the fault moves. **`alt2` and
  `alt3` could not repeat it** (no stop).
- **`alt2` and `alt3` read** (`83`, `84`, 16/12 night; **nothing
  changed**; VCDS 014 033 003). **No warm stop and no cut** (*the owner*:
  no time), so **no cylinder is named on either** (`alt3`'s 9½ minutes at
  a part-warm idle unnamed: the strongest slot 0.8 rpm clear, and 138 on
  1, 3, 4 makes it not 2 anyway). So **"2 worse" has no reading from
  these two**. **What they give**: no P0302, the fault memory empty in
  all twelve reads (A010.5), the lamp only at the bulb check; **014's
  rate** (S3); **the swing on learnt adaptations**: `alt3`'s part-warm
  idle 033.1 detrended sd **1.25 %**, half cycle 0.90 s — inside the warm
  stops' range, **a description of one warming idle, apart from the
  1,500 s comparison** (A010.4); **both drives held out of the throttle
  model's fit** (H23, *`alt2` and `alt3` read*). The pulls high (b7 186).
- **`image` read** (`85`, 17/12; **`fuel134-adv8-swing6-throttle.bin`'s
  first drive**, every adaptation reset; VCDS 014 033 003). **A 47-minute
  warm stop, the cut of 4 after 25 minutes names it.** **1 +9.5, 4 +1.9,
  3 +0.9, 2 −12.3 %**; weak a thousand 1 1.3, 3 5.4, 4 1.5, 2 5.9. **3
  level through all of it**, the second such stop after `82`; **2 at −8
  to −16 % from the fourth minute**: `82`'s state on fresh adaptations
  and a different loop. **The loop's swing a third smaller, as built**:
  033.1's detrended spread **0.78 %** (`81` 1.16, every stop before
  1.14–1.38), the period as it was. **The weak strokes as counts**
  (`swingscan.py command 85`): 3 **77 of 11,713** (19 / 44 / 14 low,
  middle, high), 2 **73 of 11,680** (21 / 45 / 7), 1 and 4 26 of 23,384
  — **inside the spread between drives on one image, a description and no
  verdict**; the lean half still holds more. `check 85`: the grade 41
  (3rd of 56); the slow swing 3.75 rpm (`81` 4.76: watched, nobody
  predicted it). The last stop (loads) out of `captures.csv` (`--until
  5270`). *Felt* (*owner*): the warm idle calm, "the odd very
  slight twitch"; the tip-in cleaner and **the hesitation after an
  upshift with the pedal floored again gone** (S32, S30, 17/12); the pulls
  not as willing above about 5,000 rpm (S8, reopened and closed again
  after `wot3`, `refuted.md` D3; H23, *The pulls after the fit*).
- **`gate` read** (`86`, 17/12; **`fuel34b-adv8-swing6-throttle-gate-wot.bin`'s
  first drive**, the factor on 3 and 4 alone at 134, every adaptation
  reset). **Two warm stops, each named by its own two minutes of 202**
  (`name202.py`, the three checks; `cylscan.NAMED_202`, *Naming the
  cylinder*; both removed on 18/12 for the camshaft's mark, in git). **The
  first stop by 202's names**: **1 −0.8, 3 −0.6, 4 +0.2, 2 +1.1 %**;
  weak a thousand 1 4.8, 3 2.7, 4 1.3, 2 1.0 — **the four within 3 % of
  each other in every five minutes**, no swell of 3 (deepest half minute
  −5.4 %); **the first 25 minutes**: 1 −1.1, 3 −0.6, 4 +0.2, 2 +1.6 %,
  pair 1/4 3.16, pair 2/3 2.16, all four 2.66 a thousand. **1 now has the
  most weak strokes** (47 of 106) and the lowest level — the cost the
  model put on 1, a third of its size (−5 % forecast, −1.1 read). **The
  second stop** (at work, after a calmer 40-minute drive): **1 −1.4, 3
  −3.1, 4 +4.5, 2 −0.1 %**, 3's weak strokes 7.5 a thousand; a step at
  about 6,460 s (1 down, 4 up by 2–3 points) **not the engine cover**
  (`changecheck.py add --until 6640`). The grade 40 (3rd of
  57), the common part 2.79 rpm rms ("moved — to watch, better"), the slow
  swing 3.93. *Felt* (*owner*): the first stop calm, the stop at work
  slightly worse.
- **`wot3` read** (`87`, 17/12 evening; the same fuel and gate, only the
  spark's top and its row at 5,000 rpm moved). **One stop of five minutes
  only** (*the owner*: no time for 25), oil 98 °C; **named by its two
  minutes of 202** (`cylscan.NAMED_202`). **1 −1.9, 3 −0.8, 4 +0.9, 2
  +1.8 %**, minute by minute within ±3 %; weak a thousand 1 4.0, 3 5.0,
  4 2.0, 2 0.5 (23 in all); pair 1/4 3.0, pair 2/3 2.8 by the wheel —
  `gate`'s first stop's order again. The grade 50, the common part 3.09,
  the slow swing 3.94, inside their ranges. Nothing here reads the fuel
  apart from `gate`: the 25 minutes came with `88` (below).
- **`wot3b` read** (`88`, 18/12 night, about 1 °C outside; nothing
  changed since `87`). **The 25-minute warm stop**, oil 98–99 °C,
  every stroke named by the camshaft's mark (no cut, no 202): **its
  first 25 minutes 1 −1.5, 3 −3.6, 4 +2.3, 2 +2.9 %**, minutes 21–25
  3 −4.1, 2 +1.7; weak strokes a thousand **pair 1/4 3.5, pair 2/3
  4.0, all four 3.7** (1 45, 3 68, 4 24, 2 11). **By the fuel's rule
  (`plan.md` Part 2 at 27bb6c3, *How it is scored*) every "against" is clear —
  stays**. Over the whole 38 minutes 3 sat −3 to −6 % and drifted
  down by about a point, 4 rose from about +1 to +5, 2 fell from
  about +4 to +1: 3 under the others' mean throughout, never under
  −6.0 % for a minute. **The calmest stop on file by several
  measures** (`changecheck.py check 88`): the grade 40 (4th of 59),
  **3 on its floor for all 38 minutes, no swell — the longest unbroken
  floor of 59**, the common part 2.72 rpm rms, 014 1.04 a minute (8th
  of 49), the fuel 0.98 l/h at 797 rpm. *Felt*: not asked.
- **`wot3tel` read** (`89`, 18/12 late night; the write of
  `…-wot3-tel`, **no map changed**; not driven; VCDS 014 003 020). **No
  warm stop**: 129 s of an idle from a cold start (coolant 28 °C to
  51 °C), so no minute is read. The one run, named by the camshaft's
  mark: 1 +2.8, 3 −3.5, 4 −7.0, 2 +7.6 % — a cold idle, 4 the
  weakest; `IdleHealth` 51 over it, not the everyday state. The ECU's own roughness by cylinder was not in the capture:
  the frame stopped at the start (`ecu/README.md`, *The first write*).
- **`…-tel2` read** (`90`, `91`, 19/12 night; the write of
  `…-wot3-tel2`, **no map changed**; VCDS 014 003 020, and 202 033 036
  and 006 032 204 at `90`'s stops). **The warm stop of `91`**,
  1,463–2,014 s (about nine minutes after twelve pulls, oil 100 °C;
  the driver's door 54 s in it), **named by the camshaft's mark — held
  to the ECU's own counter in 99 % of its frames: 1 −1.1, 3 −3.4, 4
  −0.2, 2 +4.7 %**; weak a thousand 1 6.0, 3 6.8, 4 1.1, 2 0.3; the
  grade 47, 3 on its floor throughout, no swell (`changecheck.py check
  91`). **The ECU's own roughness there** (202's unit, a misfire at 4
  to 5): 1 +0.10, 3 +0.23, 4 +0.25, 2 −0.56 — 2 the calmest as the mark
  has it strongest, the other three within 0.15; at the stop of `90`
  (78 s, cool) 1 +0.39, 3 +0.11, 4 +0.20, 2 −0.69. **The ECU's own
  misfire counts over the stop: 1 4, 3 4, 4 1, 2 0** — the first count
  by cylinder from the ECU itself; 1 as often as 3 on nine minutes
  (S3). **The lambda loop update by update** (*The swing measured*).
  Read on its own; a stop of nine minutes reads none of the figures
  that want 25.
- **`wot4tel3` read** (`94`, 19/12 evening; `…-wot4-tel3`, the maps'
  change at full throttle only, the second frame; VCDS 003 into the
  stop's first 17 s, then 055 004 056, 026 037 030, 070 041 100). **The
  warm standing, 1,805–3,080 s** (21 minutes after fifteen pulls, oil
  98 °C; the driver's door 22 s at its start), **named by the mark —
  held to the ECU's counter in 99 % of its frames: 1 −0.9, 3 −0.8, 4
  +2.3, 2 −0.6 %**; weak a thousand 1 5.4, 3 4.7, 4 0.9, 2 1.1; **the
  grade 35, the calmest minute 23 — the third calmest stop and the
  calmest minute of 61** (`changecheck.py check 94`; a figure nobody
  predicted, watched until a second drive), 3 on its floor throughout,
  no swell. Minute by minute 1 led the deficit for the first nine
  minutes (−5.3 to −1.1 %) and 2 for the last ten (−1.6 to −4.3 %), 3
  within 3 % of the mean throughout. **The ECU's roughness there**:
  1 +0.06, 3 +0.12, 4 −0.14, 2 −0.02 — the four within 0.3, closer than
  on `91`; **the ECU's misfire counts over the stop: 1 13, 3 11, 4 1, 2
  1** (S3). Read on its own: the change touched no idle cell.
- **`wot4tel4` read** (`96`, 19/12 late night; `…-wot4-tel4`, one
  byte of the second frame, no cell of the engine's; the start and one
  standing of five minutes, 116–424 s, **cold** — oil 56 → 70 °C, 790–813
  rpm; no warm stop). **Named by the ECU's counter, the mark holding to
  it in every frame: the ECU's roughness 1 +0.15, 3 +0.34, 4 +0.27, 2
  −0.74** — 3 the roughest; **the mark 1 −0.9, 3 −5.7, 4 +1.2, 2 +5.4 %**,
  3 −5.0 to −6.6 % in every minute, weak a thousand 1 3.4, **3 13.2**, 4
  2.0, 2 1.5 (27 of the 41 weak strokes on 3). **Against `94`'s two
  cold idles of the same evening** (oil 36 and 45 °C, `…-tel3`, 032
  learnt from 0 the same way): there 1 the weakest (−7.0 / −6.6 %, the
  ECU's roughest, +0.90 / +0.95) and 3 at −2.9 / −3.0 %; here 3 again,
  1 level. One cold idle each, both right after a write and before 032
  learnt; read on its own, nothing predicted of it (the change touched
  no cell of the idle's).
- **`cyl2860` read** (`97`, 20/12 early morning; the fuel factor a map
  for each cylinder, 130 / 136 / 134 / 128 on 1 / 3 / 4 / 2 at the
  idle; the capture alone). **The warm standing, 1,537–3,321 s** (29½
  minutes after sixteen pulls, oil 98 °C; the driver's door 51 s at
  its 7th minute), **named by the ECU's counter, the mark holding to it
  in every frame: 1 +3.0, 3 +0.8, 4 −0.1, 2 −3.7 %**; weak a thousand
  1 3.1, 3 4.8, 4 2.9, 2 1.6; the grade 39, the calmest minute 29, no
  dip (the fewest of 62), 3 on its floor throughout. **Against the
  prediction** (`plan.md` Part 2, *`cyl2860`*): every level the way
  `cylfuel.py predict` said; **on the fit's own base** (the six stops
  on `fuel34b`, weighed by length) 1 moved +4.1 points for +2.1
  predicted and 2 −4.8 for −1.7 — about twice and 2.8 times — 3 and 4
  +3.0 and −2.3 for +1.7 and −2.1; on the five captures' pooled windows
  (`--before 86-88,91,94`) +4.3 and −5.7 for 1 and 2 (the audit's
  A012.2: the two bases are not mixed); none past a drive's spread; the
  weak strokes over the four unmoved (3.1 against 3.3; the fit's 12 %
  fewer is a mean of fitted rates, not a pooled count: not compared as
  a number). **The fixed windows** (A012.1; minutes from the stop's
  start, `cylscan.py --minutes`): 0–25 1 +2.6, 3 +0.7, 4 −0.4, 2 −2.8
  %, weak 33 / 54 / 32 / 15; 2 by window 0–5 +1.0, 15–20 −3.9, 20–25
  −5.4, 25–30 −8.5. **Minute by minute 2 sank through the stop** —
  about level for its first five minutes, −3.5 % from the 10th, −8 to
  −9.4 % over the last five — and
  1 rose with it, from −1.4 to +6.2 %; **the ECU's roughness agrees**:
  2's mean from +0.06 to +0.87, 1's from −0.15 to −0.42, 3 and 4 near
  0. `94`'s 21 minutes (`fuel34b`) had 2 leading the deficit over the
  last ten too, −1.6 to −4.3 % — 0–5 +2.8 to 15–20 −3.4, a fall of 6.2
  points against `97`'s 4.9 over the same windows (A012.1): **the
  drift is older than `cyl2860`**. *Reasoned*: 2 now gets 3 % less fuel
  after the loop than the mean, and its fall over the stop is what a
  cylinder near its lean edge would show as the head heats and the
  charge thins; one stop does not tell it from the stop's own drift —
  watched on the next warm stop. The lambda loop's swing the narrowest
  of 43 (sd 0.86 %; period 1.41 s, the jump and ramp the code's).
  `cylfuel.py stops` wrote the stop into `cylinder-fuel.csv`.
  **The intake air rose with the stop** (the audit's A014.3; 0x6B1's
  004.4): 13.8 °C in 0–5, 35.3 in 15–20, 41.8 in 20–25 (`94` 12.8,
  34.9, 38.8) — so 2's sinking runs with the time *and* the heat under
  the bonnet, and a stop after a restart, which starts warm, has little
  of the cool range: **a flat 2 after a restart does not by itself
  credit a set** (`plan.md` Part 2, *What one evening can show*); **so a
  calm drive brings the intake back to the start of the stop before
  ahead of each set's stop** (*the owner*, 20/12; `97`'s drive took it
  from 42 to 10.5 °C in about twelve minutes). By ten
  minutes (A014.3): 3 +0.01 / +1.26 / +1.11 %, its weak strokes 30 /
  17 / 10 of about 4,000, **the ECU's counts on 3 8 / 1 / 1** — 3's
  losses come early in the stop while 2's level moves on. **Each of the
  ECU's 22 counts on `97` follows a weak stroke of the same cylinder
  120–320 ms before it, none 320–520 ms** (`94` 23 of 26; 3's 10 of 10
  and 10 of 11) — the window chosen on the data, so a candidate for the
  next capture, not a rule; a count is not a weak stroke (57 against
  10 on 3). **Read on the `…-tel6` night's four stops** (21/12, a
  scratch script on the frame's page 3 and `cylscan.py`'s weak strokes,
  not kept; the count dated to the frame's 40 ms): **no count with a
  weak stroke of its cylinder only 320–520 ms before it**, but not every
  count with one 120–320 ms before — `98` 12 of 17, `99` 21 of 28,
  `100` 75 of 87, `101` 12 of 12, `97` again 22 of 22. **The window
  stands, the rule does not**: about one count in six on these stops
  follows no stroke of 12 rpm or more.
- **No swell of 3 since the fuel images** (the audit's A014.1;
  `captures.csv`'s `deepest`): on `85`–`97` the deepest half minute of
  3 is −3.0 to −6.3 %, nothing near −15 %, where `65` and `66` on the
  factory split reached −22.3 and −22.7; the audit's search for any
  rise of 3 over 30–90 s, with no threshold, finds 3.9 points at most on
  nine stops (4.9 with the windows shifted) against 18.7 and 17.5 on
  `65` and `66`. **What the fuel images took away is the swell's
  depth, not only its threshold.** **Set F asked whether the factory's
  split at the idle brings it back on today's calibration** (`100`,
  21/12, `plan.md` Part 2, *Set F — why*): **it did not**. 3 stood at
  −8.5 % for the whole 25-minute stop (−7.9 / −8.7 / −9.1 % in 0–5,
  15–20, 20–25), its half minutes −4.7 to −13.0 % (the −13.0 at the
  6th minute, the owner's "deepest half minute −13 %" at the car),
  **none at −15 %, the largest rise within 30–90 s 4.2 points** (the
  base `98` 4.5, A `99` 3.2; `65` and `66` 18.7 and 17.5): a static
  deficit, by A014.3's criteria not the old shape. Its weak strokes 14.4
  a thousand (the base 2.1), **81 of the ECU's misfires on 3 over the
  stop** (the base 2; 3.2 a minute, no fault filed), 202.3 by the frame
  +0.6 to +0.9 minute by minute, the largest +7.0. 2 and 4 in view: 2 +0.5 to +5.9, 4 +2.2 to
  +7.0 by half minute, neither dipping. **What it says** (*reasoned*):
  3's level answers its fuel on this calibration as the fit said
  (−8.8 points for the fit's −8.2) and **lands on the floor 3 had on
  the factory's fuel between swells** (`65`–`75`, −5.7 to −9.4 %), but
  **the swell needs more than the fuel's split** — something the
  images of 14–17/12 changed besides it (the spark 8 steps earlier at
  the idle, `81`; the smaller swing of the lambda controller and the
  throttle model, `85`; misfire detection's gate, `86`, which counts
  and does not act), the stop's history (F's came straight after nine
  pulls, so pulls before a stop are not enough), or the engine itself
  since `75`. One stop; a swell's first minute has ranged 0–17 into a
  long stop, so a calm 25 minutes is weaker evidence than a swell in it
  would have been (Part 2, *The stop in fixed windows*) — and **the
factory's own map left stops without a swell as well** (*the owner*,
21/12: 3 without a swell was seen on the original map): `67` (12/12,
3's floor −7.6 %, no swell in the hour, 1.8 % of its half minutes in
one) and `72` (14/12, −8.5 %, none, 1.8 %), so F's calm stop does not
show that the swell is gone, only that it did not come that night.
**A second F stop** (`113`, 22/12, 20 minutes, no pulls straight before
it): **again none** — 3 at −8.0 %, flat (−7.8 to −8.3 by five minutes),
its weak strokes 11.9 a thousand, 63 of the ECU's misfires on it; two
calm stops of 25 and 20 minutes now. Which change took it is not asked
further (`../proposals.md`, was C12, closed by *the owner* 22/12).
B, two steps
  more on 3 than the base, brought it back to level within the drive
  (`101`, +1.0 % over 0–25, deepest −1.3); on `103`'s 8-minute stop,
  B again on release 3 after thirteen pulls, 3 stood at +5.4 % (its
  deepest half minute +4.4) and **2 at −6.4 %, the weakest by the mark
  and the roughest by the ECU** from the first minute (+0.3 to +0.7 by
  202) — where `101` had it at −1.1 over 27 minutes; the probe's 2 less 3
  as on `101` (−12.2 steps against −11.2), so not 2's mixture moving
  (the table below). One short stop. **4's short dips** (A014.2, read
  again by `cylscan.deviation` on half minutes): `86` first stop
  1:30 −10.2 → 3:00 +1.3 %, `91` 2:30 −9.4 → 3:30 +5.0, `94` 10:30
  −4.0 → 11:30 +3.5; `91`'s with no weak stroke of 4 in it — **4 moves
  by itself with its byte fixed**, so in the `…-tel6` sets it is a
  control only with its own trace beside it, never assumed flat.
- **The mixture by cylinder, from the front probe** (21/12, for *the
  owner's* request to read the `…-tel6` night's stops again at the
  frame's rate; `tools/probecyl.py`, its stops in `probe-cylinders.csv`).
  **What is read** (*measured*): 0x6B0 carries the front probe every 40
  ms, about four samples in one cycle of the engine at the idle (150
  ms). Set against the cycle's phase — the mark's stroke count, 0 at the
  0x280 frame of cylinder 1's stroke — the probe's voltage carries **a
  ripple once a cycle, each cylinder's gas passing it in its turn**: 50
  to 70 mV on the fed sets, 20 mV on the factory's split, to a standard
  error of half a millivolt a stop (differences of frames 40 ms apart,
  so the lambda loop's swing drops out). **The rear probe read the same
  way shows 0.02–0.45 mV through a stop's first ten minutes** (S29 for
  what comes after): it is the gas ahead of the converter, not the
  wiring. The first harmonic of four cylinders a quarter of a cycle
  apart is two contrasts and no more — **1 less 4 and 2 less 3**, each
  inside a pair that fires a revolution apart; pair against pair is the
  second harmonic's, 2–3 mV and the first one's distortion (shown on
  the ring, *The probe at every conversion*, below), not read.
  **Calibrated on the idle's own bytes** (`probecyl.py --fit`; *as read on
  21/12, seven stops; fitted again on fifteen 22/12, 4.03 mV a step at
  63.9°, every figure in steps about a tenth larger and 2 less 3 not told
  from level: One contrast at a time, below*): seven
  warm stops on five sets, ripple = gain × (what the bytes say + what
  the engine adds), give **4.5 mV a step of the fuel factor (1/128,
  0.78 %), the gas 0.82 of a cycle behind a cylinder's 0x280 frame**,
  each stop within 11 % in size (`91`, nine minutes, +22 %) and 7° in
  angle. Any one stop left out moves the gain by 5 % and the engine's
  own part by under half a step — **but F's**: the fed sets lie within
  two steps of each other and two stops on the same bytes stand 10 mV
  apart (`97`, `98`), so without `100` the fit has nothing to hold and
  gives 6.0 mV a step. The calibration is F against the fed sets; F
  itself, read with every gain the fit gives, is −3.1 to −4.3 on 1 less
  4 and −0.8 to −1.5 on 2 less 3. **The one assumption taken out** —
  each contrast given a gain and an angle of its own, no quarter of a
  cycle between the pairs — the seven stops put the two 119° apart for
  the model's 90 and what the engine adds at **−3.7 and −2.4 steps**
  (−3.3 to −4.5 and −1.8 to −3.5 with a stop left out): the same answer
  by another road, 3 if anything a step richer still.

  | stop | bytes 1 / 3 / 4 / 2 | ripple, mV at ° | by the probe, steps: 1 less 4 · 2 less 3 | less the bytes | the strokes' work, points: 1 less 4 · 2 less 3 |
  |---|---|---|---|---|---|
  | `91` (9 min) | 128 / 134 / 134 / 128 | 70.2 at −76 | −12.3 · −9.6 | −6.3 · −3.6 | −0.9 · +8.1 |
  | `94` | the same | 51.5 at −84 | −10.0 · −5.7 | −4.0 · +0.3 | −3.2 · +0.2 |
  | `97` | 130 / 136 / 134 / 128 | 52.4 at −60 | −6.9 · −9.4 | −2.9 · −1.4 | +3.1 · −4.5 |
  | `98` | the same | 62.2 at −61 | −8.3 · −11.1 | −4.3 · −3.1 | +4.9 · +0.1 |
  | `99`, A | 128 / 136 / 134 / 130 | 50.5 at −85 | −9.8 · −5.4 | −3.8 · +0.6 | −8.4 · +5.2 |
  | `100`, F | 130 / 128 / 130 / 128 | 19.6 at −95 | −4.1 · −1.4 | −4.1 · −1.4 | −2.7 · +11.9 |
  | `101`, B | 128 / 138 / 134 / 128 | 63.7 at −62 | −8.7 · −11.2 | −2.7 · −1.2 | −2.6 · −2.6 |
  | `103`, B (8 min, release 3) | 128 / 138 / 134 / 128 | 70.4 at −63 | −9.8 · −12.2 | −3.8 · −2.2 | −0.1 · −11.8 |

  (A negative figure: the second cylinder named is the richer, or gives
  the more work. `probecyl.py FILE --windows 5` prints each stop and its
  five-minute pieces.) **What it says** (*measured*, each contrast to
  about a step and a half to two — `97` and `98`, the same bytes, stand
  1.7 steps apart on 2 less 3):
  - **At the factory's split 3 is not lean.** On F 2 and 3 are fed byte
    for byte, and the probe has 3's gas 1.4 steps — 1 % — richer than
    2's (0.8 to 1.7 in the stop's five pieces; 2.4 with no quarter of a
    cycle assumed; 0.8 through the gain the fed sets give alone), while
    3 gives 12 points of a stroke less than 2. The 1.4 is inside the
    reading's step and a half: **not leaner**, its sign not held.
    Over the seven stops what the engine adds to 2 less 3 is +0.6 to
    −3.6 steps: on none is 3 leaner than 2 by more than 0.6 of a step
    (`99`); **on C14's evening −0.6 on F again, and up to +3.6 on B**
    (`109`, straight after the pulls; +2.4 on the new gain). **3's floor is not fuel short against its
    air: at the mixture 2 burns well on, 3 gives an eighth less.** A
    mixture, not a quantity: 3's fuel and air short together would read
    the same (A015.2) — that is no longer the injector's form (H4), and
    an air-side cause is read on its own hypotheses.
  - **The fuel maps level the work by running 3 and 4 rich.** On B the
    probe has 3 11 steps (9 %) richer than 2 and 4 9 steps (7 %) richer
    than 1, with the four within three points of each other in work.
    **Only the two contrasts are read**: where the four stand against
    their mean they do not say — split evenly inside each pair, 3 and 4
    would be some 4 % rich of the mean and 1 and 2 as lean, but that
    rests on the two pairs' means being equal, which nothing measures;
    with the mean held at nought the steps (1, 3, 4, 2) −4.35, −5.6,
    +5.6, +4.35 and +1.65, −11.6, −0.4, +10.35 give B's same two
    contrasts, 3 on either side of the mean (A015.1). 3 needs a mixture some 9 % richer than
    2's to give what 2 gives.
  - **4 reads the richer of 1 and 4 at equal bytes on every stop**, by
    2.7 to 6.3 steps (4.1, 3 %, on F): injector 4 against 1, less air
    into 4, or air drawn into 1's branch ahead of the probe (H2's first
    zone) — not told apart. The pair's work goes either way from stop to
    stop (1 less 4 +4.9 to −8.4 points; A014.2's "4 moves by itself"),
    so no more is read from it.
  - **2's fall through a stop is not the mixture moving** (*2 against
    3, minute by minute*, below): from a stop's second five minutes to
    its last 2 falls against 3 by 7.0, 9.8 and 7.2 points on `97`,
    `101` and `99` (1.7 to 4.1 on `98`, `94` and F), where F against
    the base puts a step of fuel between them at 1.5 points — some 5 to
    6½ steps asked for; the probe's 2 less 3 moved −0.9, −1.7 and +0.3
    steps there (+3.2, +2.2, −0.1 on the others), **with no common
    direction** (r = 0.12 over the 25 pieces). At most a quarter of
    `101`'s fall and a fifth of `97`'s is fuel. **Each stop's first
    five minutes are not read on this**: on four of the five long stops
    (not `98`) the ripple stands 6 to 8° off and a sixth smaller there,
    the exhaust still hot from the drive, and the work's contrast is up
    to 5 points higher too.
  - **A weak stroke reads lean, 0.4 s later** (`probecyl.py --dips`):
    the front probe after a weak stroke's 0x280 frame, less after an
    ordinary one, dips 93 to 170 mV at +0.36 to +0.40 s and is gone by
    +0.6 to +0.8 s (`97`, `99`, `100`, `101`, 100–191 weak strokes
    each; 3's own 145 on F −80 mV at +0.36 s; `98` has too few). **The
    time is the calibration's own**: the gain's angle, from the fuel
    bytes alone, puts a cylinder's gas at the probe 0.82 of a cycle
    after its frame and whole cycles more — 0.27, 0.42 or 0.57 s, and
    the dip picks 0.42 — as near as 40 ms, a quarter of a cycle, can
    say. So a cylinder that
    burns badly is shown a little *leaner* than it is fed (*reasoned*:
    some 1.4 % of 3's strokes on F at −80 mV, a quarter of a step), not
    richer — and 3 reads the richer of 2 and 3 all the same.
  - **The probe at every conversion** (21/12; the ring on 0x6B3,
    `…-tel7`: `103`'s warm stop of eight minutes and `102`'s cold
    standing idle of seven, both on B; `probecyl.py`, `ecuframe.py
    --lambda`; was `proposals.md`'s F7). The adapter catches 94–95 of
    the 100 conversions a second, 15 to a cycle where page 2 gives 4
    (`ecu/README.md`, *The front probe at every conversion*).
    - **The same ripple, at half the error** (*measured*): the mean
      over the one cycle about each sample taken off, the cycle's
      first harmonic on `103` is **71.9 mV at −62.7°** (standard error
      0.4) for page 2's 70.4 at −62.9 (0.9); on `102` 50.9 at −56.9
      for 51.8 at −56.6. Minute by minute the two stand 2.6 mV apart
      (rms), page 2's own error. **One quantity: one gain
      holds for both, and the calibration stays on page 2**, which
      every capture has.
    - **The ripple is the probe's turn** (*measured*, by the cycle's
      own mean of the probe at each sample):

      | the probe's level, V | of `103`'s samples | 1st harmonic, mV at ° | 2nd, mV | 2nd against twice the 1st's angle |
      |---|---|---|---|---|
      | under 0.185, the lean plateau | 33.5 % | 23.7 at −45 | 3.7 | −43° |
      | 0.185–0.335 | 13.4 % | 135.1 at −76 | 31.6 | −21° |
      | 0.335–0.485, the threshold in it | 14.7 % | 182.5 at −70 | 11.1 | +135° |
      | 0.485–0.61 | 18.1 % | 90.6 at −55 | 20.0 | +171° |
      | over 0.61, the rich plateau | 20.3 % | 23.9 at −35 | 3.4 | +179° |

      (`102`, cold: 20.6, 126.4, 145.3, 101.1 and 19.6 mV, the second
      −17° below the threshold and +177° above.) While the mean
      mixture passes the threshold the probe **switches once a cycle**
      — rich while 3's and 4's gas passes it, lean for 1's and 2's, a
      third of a volt from top to bottom — and on its plateaux, more
      than half of the time, the same gas moves it 24 mV. **A stop's
      figure in millivolts is mostly how much of the time the probe
      stood in its turn** (*reasoned*). Read in the turn alone from
      page 2 (the four frames about a pair at 0.26–0.51 V, a tenth to
      a fifth of the pairs; `probecyl.py` prints it for every stop), the stops on
      one set of bytes stand nearer each other — 189 and 167 mV
      (`91`, `94`), 174 and 188 (`97`, `98`), 191 and 186 (`101`,
      `103`) where the whole stops read 70 and 52, 52 and 62, 64 and
      70 — **but the turn's figure is not straight**: F gives 88 mV
      there for 20 whole, a third of the fed sets' ripple read as
      half. So it calibrates nothing by itself.
    - **The second harmonic is the first one's distortion** (*measured*):
      20 to 32 mV on either side of the threshold, at twice the first's
      angle below it and against it above — the sign of the probe's
      curve, bent up below its turn and down above (a sine through a
      bent curve gives its square) — and **2.2 mV left of the two over
      the whole swing** (1.3 on `102`). A pair fed richer than the
      other would stand at one angle on both sides
      (`test_probecyl.py`); in the turn's middle, where the curve is
      nearest straight, 11 and 5 mV stand at neither. **Pair against
      pair stays unread** (A015.1): the ring shows why the 3 mV were
      distortion, not what the pairs' means are. The third harmonic is
      4.4 mV, the fourth — what every stroke does alike — 1.7.
    - **A stop's first two minutes are half the ripple** (*measured*):
      `103` minute by minute 39, 54, then 73 to 86 mV, the angle from
      −76° to −58…−64°; `102`, from cold, 19, 40, 57, then 60 to 65.
      The first five minutes were already left out of the table's
      readings; on the ring a minute is good to 1.0–1.4 mV where page
      2 gave 2–3.
    - **Cold, the ripple is the bytes' own** (*measured*, one stop):
      `102`'s standing idle from the cold start (the oil at 49 °C at
      its beginning) reads −6.1 and −9.5 steps for the bytes' −6 and
      −10 — nothing of the 4
      steps on 1 less 4 and 2 on 2 less 3 that the warm stops add.
      The gain is the warm stops' and the cold probe's turn is smaller
      (145 mV for 183). A second cold stop: *One contrast at a time*,
      below.
    - **The lambda loop switches on the ripple** (*measured*,
      `ecuframe.py --lambda`): the controller jumps down 11 ms after
      the first conversion that reads rich — the pass after it — and
      up 101 ms after the first that reads lean, nine or ten updates
      of hold; in 24 of `103`'s 72 jumps up seen to a pass the probe
      stood rich again when the jump came — the next cylinder's gas.
      The loop turns round on the richest gas one way and on the
      leanest the other, not on the four's mean (*reasoned*; what that
      does to the mean is not read). The hold itself is the rear
      loop's on the car (`ecu/README.md`, *The rear loop and the
      bias*; S29).
    - **What it changes** (*reasoned*): **the samples' noise was never
      the limit** — a stop is good to half a millivolt and two stops
      on the same bytes stand 7 to 19 mV apart, with the time the
      probe spends in its turn. More samples sharpen a minute, not the
      calibration; what did is one contrast moved against the same
      base (*One contrast at a time*, next).

  - **One contrast at a time** (22/12, C14's evening: six standing stops
    one after another, the car not moved, `109`–`114`;
    predicted on the gain of 21/12 — 4.5 mV at 66° — and judged on it;
    the prediction: `plan.md` at 20ea56a, *C14's evening*). *Measured*:

    | set against the evening's two B's | predicted | read |
    |---|---|---|
    | `110`, 2 less 3 up 8 steps | 8 ± 2, the other within 2; 36 mV at 156° | **+6.5**, the other **+2.9 — a miss**; 32.0 mV at 132° |
    | `111`, 1 less 4 up 8 steps | the same; 36 mV at 66° | **+7.9**, the other +1.0; 35.9 mV at 73° |
    | the two angles apart | 90° ± 15, under 70 a miss | **59° — a miss** |
    | `112`, pair against pair | both within 2; the second harmonic *not predicted* | both within 2; the second harmonic 4.8 mV for B's 1.5 and 1.9, **but at no one angle by the probe's level** — not read |
    | `113`, F | −4.1 / −1.4 within 2 | **−4.3 / −0.6** |
    | `114`, B again | within 2 of the first | −10.9 / −8.3 for −11.3 / −7.2: **held** |

    **What it changes**: the probe answers one cylinder's bytes to the
    size expected, and **the pairs' two axes do not stand a quarter of a
    cycle apart** — the four cylinders' gas does not reach the probe
    evenly spaced (*reasoned*: the branches' lengths, the firing's own
    unevenness). Over all fifteen stops the free fit has 72°. **The gain
    fitted again: 4.03 mV a step at 63.9°**, no one stop carrying it any
    more (each left out: 3.92–4.28 mV, 62.6–65.6°), the residual 14 % and
    7°. **What the engine adds, 1 less 4 / 2 less 3: −4.7 / −1.3** with
    one gain, **−4.5 / +0.2** with each contrast's own (a stop left out
    −4.1 to −4.6 and −2.5 to +0.9): **4 the richer of 1 and 4 by about
    3.5 % either way; 2 and 3 not told apart.**
    **3's lean dip at 10 ms** (`113`, `--dips`; 131 weak strokes, 98 of
    them 3's — short of a hundred for 3 alone, so the four pooled): −118
    mV deepest at **+0.38 s**, as predicted (0.33–0.45).
    **Cold, a second time** (`107`'s first 454 s, B): −4.9 / −12.9 for
    the bytes' −6 / −10 — **1 less 4 the bytes' own again**, as on `102`,
    so 4's extra comes with the heat, twice now; 2 less 3 is not (2.9
    off).
    **The strokes' work drifts without the mixture** (`109` against
    `114`, B both, the probe still): 1 +6.5 and 2 −6.4 points — `109`'s
    stop came straight after the pulls. So a level read on one stop
    carries that much of the stop's own history.

  - **What the audit narrowed in it** (the review of release 6 and C14,
    27/12; `audit-responses.md`, *R6*; every figure made again). **The two
    B's are no one base**: the intake air 13.5–19.5 °C at the first and
    22.5–27 °C at the last, no degree in common, 032 two to three steps
    apart, and before the first some 18 s over 4,000 rpm — so a contrast is
    good where both give it. **Not where cylinder 1 on `110` is asked
    about**: by the mark −3.15 there, −3.92 on the first B and +2.41 on the
    last, its weak strokes 19 of 3,193 for 26 and 10 — up or down by which B
    is taken, *not known*. **The first B did not hold still as the protocol
    asks**: 2 less 3 by the probe goes 1.67 steps off its own mean over ten
    minutes, for 1.5 at most (1.30 over six). **The angle between the axes
    is 72°, 66° or 61°** against the first B, the mean of the two and the
    last, over the whole stops; 58 to 62° in the windows both have — a miss
    of the 90° each time, of the 70° written not by the first B alone. **B
    itself moves with a stop's age**: on `101` 2's work less 3's by 9.75
    points between the minutes 5 to 10 and 20 to 25. **The bytes of five of
    the six stops** are read by the rule for a capture joined with the
    engine running, made after the evening: the status first came 0.07 to
    0.10 s into the file, and matched within 0.3.

  **What it does not say.** Only inside the pairs: a part common to 2
  and 3, or to 1 and 4, is not in the first harmonic. The four
  cylinders' gas is taken to reach the probe alike but for its turn;
  a branch that the probe sees less of would shade its contrast. One
  gain for every stop, which is good to the 11 %: two sets a step or
  two apart are not told from each other, and F against the fed sets is
  what the figures rest on. Warm, standing, closed loop; one evening's
  four stops and three before it. **In the hypotheses**: *The idle's
  candidates, ranked*, *Re-read 21/12, the probe by cylinder*; for
  032's idle cell, `lambda-adaptation.md`, M4.
- **The ECU's roughness is each cylinder's level** (21/12, for *the
  owner's* step: the idle's four bytes trimmed by the ECU itself,
  `ecu/README.md`; `python ecu/cylfuel.py trim --signal` on `97`–`101`
  and `103`, 26 pieces of five minutes of six warm standing stops on
  four sets of bytes). *Measured*: the ECU's signed roughness of each
  cylinder (`CBF0`–`CBF6`, an evaluation a cylinder each 720°, on
  0x6B0), averaged over a piece, against that cylinder's level by the
  camshaft's mark (`cylscan.py`, from 0x280's engine speed) —
  **level = −9.9 × the mean roughness + the cylinder's own offset**,
  1 +0.6, 3 −1.0, 4 +1.8, 2 −1.3 points, **a piece ±1.0 point off its
  line**; without the offsets r = −0.89 and ±1.6. The four's roughness
  sums to nought in every piece, as the levels do. **Two measures of
  the same thing, from the same crank wheel by two routes** — the
  ECU's from its own tooth times, the mark's from the engine speed it
  sends — so their agreeing says the levels of this document are what
  the ECU's misfire code sees, not that either is the cylinder's work
  (*reasoned*). **What it is for**: a rule in the ECU can level the
  four on its own figure. **Replayed** (`cylfuel.py trim --centre 1=128
  3=138 4=134 2=128`; the fuel fit's line of `cylfuel.py model` taken
  as the engine, each stop read as if on B): every 256 evaluations a
  step from the smoothest to the roughest, within 4 steps of B — **the
  four's spread, highest less lowest, 8.5 points held on B and 4.0
  trimmed; the weak strokes a thousand 2.8 and 2.6**. The levels
  answer a step between cylinders; the weak strokes follow each
  cylinder's own fuel, which a trim round B barely changes. **A
  replay, not a reading**: 2's fall through `99`'s stop did not answer
  two steps of fuel on the car, and the line says it does; **the reading
  is *The trim on the car*, below**. *In the
  hypotheses*: nothing — it measures no cause.
  **By the car's state** (21/12 evening, for *the owner's* question
  whether the trim needs a warm engine and a standstill; `94`–`103`,
  the roughness's mean by cylinder, the states taken from the bus):
  *measured* — **the crawl** (above nought, under 20 km/h) **against
  standing in the same capture: +0.19 / +0.06 / +0.15 / −0.43 units on
  1 / 3 / 4 / 2, whatever the bytes, the same sign in 7 captures of
  8** — cylinder 2 smoother, 1 and 4 rougher, more than the trim's
  dead band, and the ECU's own detection counting 65–96 % of it (100 %
  at a warm standstill); some six minutes of crawl in all; **the crank
  wheel's band 1 not learnt** (every cold stretch in these captures,
  each after a write): **1 and 4 against 2 and 3 by 0.27 to 0.73
  units**; from a coolant of about 65 °C the pattern is the warm one;
  colder, one closed-loop minute (`98`, 30–50 °C), 4 the rougher.
  *Reasoned*: the crawl's offset is the driveline's load on the crank
  wheel, not the cylinders — so the image sums standing alone, and the
  band's bit and the detection's stay its conditions (`ecu/README.md`,
  *When it learns*). *In the hypotheses*: nothing.
- **The trim on the car** (`108`, 22/12, release 6 of `…-tel8`; a warm
  standing stop of 41.1 minutes begun on B with the trim running; `107`
  the same evening's stop held on B by a SET, 10.6 minutes; the
  prediction: `plan.md` at 20ea56a, *C18*). *Measured*:

  | minutes | 1 / 3 / 4 / 2 at the end | the ECU's roughness, highest less lowest | the mark's spread, points |
  |---|---|---|---|
  | `107`, held, 0–5 · 5–10 | 128 / 138 / 134 / 128 | 0.89 · 0.78 | 4.4 · 4.1 |
  | `108`, 0–5 | 130 / 136 / 136 / 126 | 0.40 | 0.8 |
  | 5–10 · 10–15 | the same | 0.13 · 0.14 | 4.4 · 4.8 |
  | 15–20 · 20–25 | 129 / 135 / 137 / 127 | 0.09 · 0.19 | 3.5 · 3.4 |
  | 25–30 · 30–35 · 35–41 | 129 / 134 / 137–138 / 127–128 | 0.18 · 0.06 · 0.07 | 4.4 · 3.5 · 3.9 |

  **Against the prediction**: the roughness within 0.3 of the mean from
  the tenth minute — **met**; the mark's spread 5 points or under, 3 and
  2 inside ±3 % — **met, but no smaller than the held stop's**; the
  engine speed, the fuel, the air — unmoved, as predicted; **fewer steps
  than the replay** (four in eight minutes for 5–10, eight in 25 for
  about 20, eleven in all); **a byte at its reach for more than ten
  minutes — the miss as written**: 3 at 134 from 1,530 s to the end
  (15½ minutes), 4 at 138 in three stretches between 991 s and the end.
  **What it says**: the trim brings the ECU's own figure to nought, and
  the levels by the mark then stand at the **offsets the two measures
  have between them** (*The ECU's roughness is each cylinder's level*:
  1 +0.6, 3 −1.0, 4 +1.8, 2 −1.3 — here 1 +1.7, 3 −1.1, 4 +1.5, 2 −2.1);
  which of the two is nearer the cylinder's work is not known
  (*reasoned*: the wheel's learnt band takes a standing part out of the
  ECU's, the mark's carries it) — the owner's question why 202 lies flat
  with 2 at −3 % on the display. **3's weak strokes 4.2 a thousand**
  against 1.6 on the evening's three stops on B; the ECU's misfires 1
  17, 2 7, 3 13, 4 7. The learnt four were kept over the engine off and
  every SET until the RESTORE. The burst as before the trim (the idle's
  mean 10.63 ms; round a step the longest burst's median 13 ms, 20 at
  most, against 18 and 22 half way between steps): as predicted.

  **A second trimmed stop, by the display** (22/12, 03:09–03:43; the MFD
  in, no capture: a short drive and a long standing idle, *the owner*;
  27 minutes of warm idle, 18 photographs, `display.csv`). *Measured*:
  the trim from B again (the RESTORE), CylConfig **5555** at 03:09,
  **6437** four minutes on, **6446** and **7445** in the eleventh,
  **7535** by the 22nd, **7427** in the 34th — on 1 / 3 / 4 / 2 128 /
  138 / 134 / 128 → 129 / 136 / 136 / 127 → 129 / 137 / 135 / 127 → 130 /
  137 / 134 / 127 → **130 / 136 / 134 / 128, the base `cyl2860`'s own
  four** → 130 / 135 / 136 / 127. **Not `108`'s way**: 3 at 135–137 in
  every frame and never at its reach (`108`: 134 for 15½ minutes), 4 at
  134–136 (137–138), 1 two steps over B (one). Page 3's roughness on B at
  the start 1 +0.90, 2 +0.51, 3 −0.50, 4 +0.09; from the fourth minute
  each within 0.3 of nought but once (3 at −0.37). **The drive's page:
  the ECU's misfires 0.8 a minute of warm idle** (DrvMisf; `108`'s
  trimmed minutes 0.78 by the capture; on the display 2.5 and 2.3 on B's
  two drives of 21/12, 2.1 on the base's of 20/12, 1.1 on `fuel34b`'s of
  19/12 — those over 3 to 14 minutes of a drive's idles, this one long
  stop, so not like for like), in a minute at most 1 3, 2 1, 3 2, 4 1;
  **DrvWeakCyl 4 by 0.04** (1 by 0.44 and 0.52 on B); DrvHealth 43 (54
  and 54 on B); `IdleHealth` 53 at the start, 45–50 to the twelfth
  minute, 23–35 from the sixteenth, 37 at the end. Knocks 0 (no pull),
  Fault 0, 032 −6.25 / +7.03. *Reasoned*: the trim has no set it ends
  on — it follows the stop, 2's fall and 4's spells among it, and the
  two stops went two ways; **the four's count stood where `108` had
  it, and this time 3 was not the one that paid**. One stop, no capture:
  no weak strokes by the mark, no count by cylinder over the stop.

  **Two daylight drives, by the display** (22/12, to 12:16 and to 14:00;
  the MFD in, no capture, 26 photographs, `display.csv`). *Measured*, on
  1 / 2 / 3 / 4: the night had ended on 130 / 127 / 135 / 136 (7427); a
  minute into the first drive's warm idle the four stood at **132 / 126 /
  134 / 136 (9317) — 1 and 3 both at the reach**, four over and four
  under B; at that drive's end, seven minutes of warm idle in all, **130
  / 131 / 136 / 131** (7733, then 7832); in the middle of the second drive
  129 / 130 / 137 / 132 (6743), and through its last two minutes 6644 →
  6545 → 6536 → **6437, 129 / 127 / 136 / 136** — the four the night's
  stop passed in its fourth minute, and within two steps of `108`'s
  end. **So inside two hours 4's byte went 136 → 131 → 136 and
  2's 126 → 131 → 127**, the sum 528 in every frame. The drive's page:
  DrvHealth 46 and 40 (43 at night; 54 and 54 on B held), the ECU's
  misfires 1.0 and 1.1 a minute of warm idle over 7 and 2 minutes (0.8
  over the night's 27), DrvWeakCyl 3 by 0.16 and 4 by 0.40, Fault 0.
  *Reasoned*: the trim follows each stop — the short ones, and the ones
  on an engine not yet warm (it sums at any coolant; two steps stand
  between the night's last frame and the morning's first) — so a stop
  begins on the four the stop before left, not on the warm engine's;
  the long warm stops come to about the same place each time. Whether
  that costs the first minutes of a stop anything is not readable off
  the display (was `../proposals.md` C24, closed 24/12). *The owner*, 22/12: CylConfig
  reads −1 now and then at an idle while the four move — the
  converter's rule at each step (a status that differs from the one
  before is "not known" for 160 ms), not the ECU's bytes, which move
  two at once in one status on `108`'s eleven steps; nothing of the
  engine's. Corrected in the converter's code the same day, not in the
  car (canfuel's `frames.md`, *CylConfig*); most of `108`'s −1s are the
  other way to one, statuses missing for over 500 ms, and stay
  (`../../ecu/README.md`, *A run's four are known only while 0x6B2 is
  heard*).

  **The target, were it the wheel's and not nought** (22/12, *the
  owner's* question: 202 holds the crank wheel's own unevenness — S4,
  *The pair's term with the fuel counter standing* — so is nought the
  wrong target, and what would the overrun's figures as the target have
  done to `IdleHealth`; a scratch script on `cylfuel.trim_replay`, not
  kept: every evaluation less the target, +w on 1 and 4 and −w on 2 and
  3, the plant the fit's line, the evaluations put back to B by it; the
  warm standing stops within the reach of B — `98`, `99`, `101`, `103`,
  `107`, `109`, `114`, 120 minutes held, and `108`'s 41 trimmed.
  `IdleHealth` is `idledips.roughness()` on the stop's strokes as the
  bus had them, each cylinder's standing level moved by the fit's line
  and put into the steps by `cylscan.py`'s stroke model: the standing
  part alone, the weak strokes as driven). **The check**: with nought
  on `108` the replay makes 13 steps and ends on 129 / 128 / 134 / 137
  on 1 / 2 / 3 / 4, where the car made 11 and ended on 129 / 127 / 134 /
  138. *Measured*, the seven held stops by their minutes, 1 / 2 / 3 / 4:

  | the target on 1 and 4, 2 and 3 as much under | the stop's mean steps from B | level by the mark, % | highest less lowest | weak strokes a thousand, the four | `IdleHealth` |
  |---|---|---|---|---|---|
  | nought — the rule that runs | +1.4 / −0.4 / −1.7 / +0.6 | +0.7 / −1.9 / −0.4 / +1.6 | 4.0 | 2.27 | 35.1 |
  | **0.15 — the idle's** | +0.7 / +0.3 / −1.0 / 0.0 | −0.6 / −0.7 / +0.8 / +0.5 | 2.4 | 2.36 | 37.8 |
  | 0.22 | +0.4 / +0.7 / −0.7 / −0.4 | −1.3 / +0.1 / +1.3 / −0.1 | 3.1 | 2.45 | 39.3 |
  | 0.5 — the overrun's at 1,500 rpm, as it reads | −0.9 / +1.7 / +0.8 / −1.6 | −3.5 / +2.1 / +3.7 / −2.3 | 7.4 | 2.90 | 46.6 |

  (As driven, held: 40.3.) On `108`: 38.2 as driven and with nought;
  **41.8 at 0.15** — the end 128 / 128 / 135 / 137, the levels +0.3 /
  −0.7 / +0.2 / +0.2 — 45.1 at 0.22, 52.4 at 0.5.

  **What it says.** He is right about 202: the rule that runs leaves 1
  and 4 a point to a point and a half of a stroke over 2 and 3 — the
  levels `108` ended on, above. The idle's target takes that out for
  about **0.7 of a step off 1 and 4 and onto 2 and 3**. **It buys
  nothing that is counted**: the four's weak strokes the same (3's 2.7
  → 2.2 a thousand and 2's 1.0 → 0.8, 1's 3.6 → 4.2 and 4's 1.8 → 2.2),
  and **`IdleHealth` reads 1.7 to 3.6 higher on every one of the eight
  stops** — the grade is made of the bus's raw steps, the wheel's
  alternation whole in them (about 8 of a grade), and 1 and 4 a little
  over 2 and 3 cancels a part of it. So nought on 202 is the target the
  display's own figure likes best, and the wheel's the one that levels
  the cylinders by the mark; a per cent of a stroke between the pairs
  is far under what the strokes' own scatter leaves to feel
  (*reasoned*: the common part is 8–9 % of a stroke rms). **The
  overrun's figures as they read are no target for the idle** — 0.5 and
  over is the term at 1,500 rpm and up, and at the idle it makes every
  figure worse. Nor is it what the trim lacks: the four's count is the
  fuel's own limit (*The four together, set by set*, below).
  *Not checked*: the size of the grade's gain from the trim itself —
  the model has 40.3 → 35.1 where the car's trimmed stop read 38.2
  against 37.6 to 44.6 on B's five; the difference between two
  targets rests on the stroke model alone and is the same sign on
  every stop (`../proposals.md` C25). **The owner, 22/12: nought stays
  the target.**
- **Weak strokes by the cylinder's own byte** (22/12, for *the owner's*
  question whether 4's weak spells answer its fuel; the 18 standing
  stretches of `97`–`114` in `cylinder-fuel.csv`, each cylinder's weak
  strokes a thousand pooled by its byte). *Measured*:

  | cylinder | its byte: weak strokes a thousand |
  |---|---|
  | 1 | 128: 5.5 · 129: 4.4 · 130: 2.8 · 132: 0.7 |
  | 3 | 128: 13.3 · 134: 5.2 · 135: 2.7 · 136: 4.0 · 138: 1.8 |
  | 4 | 130: 2.5 · 134: 2.3 · 136: 2.3 · 137: 0.2 · 138: 0.3 |
  | 2 | 124: 4.7 · 126: 5.4 · 127: 2.4 · 128: 1.1 · 130: 0.1 · 132: 0.0 |

  **Every cylinder has fewer weak strokes on the sets that give it more,
  4 too** (6.6 on `111` at 130 with 18 of the ECU's misfires, nearly none
  at 137–138). **1 and 3 at 1 per thousand or two want about 132 and
  138, 2 is there at 128–130.** The loop holds the four's sum, so not
  all can have it (*reasoned*). A pool of few stops a byte, the stops'
  own drift in it, **and whole sets, not one byte moved alone**: at 4's
  130, `111` has 12 of the ECU's misfires on it and `113` one, in as many
  strokes; on the same B, eight minutes each, they fell 7 / 0 / 1 / 0 on
  `109` and 0 / 4 / 0 / 3 on `114` (1 / 2 / 3 / 4; the audit, 27/12). That
  a cylinder's own fuel is what does it is *reasoned*, from every
  cylinder going the same way. **And the grade does not follow the levels**
  (*the owner's* other question): the calmest of the evening, 34.0, is
  `112` with 2 at −10 %; the trimmed stop 37.6, B 43.7, 41.1 and 36.5, F
  38.7 — a standing difference between cylinders is a small part of
  `IdleHealth` (*What `IdleHealth` is made of*).
- **The four together, set by set** (22/12, for *the owner's* question
  which trim to try next; ad-hoc, not kept; the same stops, each
  cylinder's evaluations of 4 units and over — what the ECU counts —
  and its weak strokes by the mark, a thousand, 1 / 3 / 4 / 2 and the
  four's mean):

  | set (stops, minutes) | counted a thousand | the four | weak strokes a thousand | the four |
  |---|---|---|---|---|
  | F, 130 / 128 / 130 / 128 (`100`, `113`; 46) | 0.11 / 8.03 / 0.24 / 0.06 | **2.11** | 2.1 / 13.3 / 1.6 / 0.7 | **4.43** |
  | the base, 130 / 136 / 134 / 128 (`97`, `98`; 55) | 0.18 / 0.55 / 0.83 / 0.29 | **0.46** | 2.8 / 3.5 / 2.9 / 1.3 | **2.62** |
  | B held, 128 / 138 / 134 / 128 (`101`, `103`, `107`, `109`, `114`; 69) | 1.20 / 0.07 / 0.75 / 0.31 | **0.58** | 5.1 / 1.7 / 2.5 / 1.4 | **2.69** |
  | trimmed (`108` from its fifth minute; 37) | 0.61 / 0.81 / 0.22 / 0.37 | **0.50** | 4.8 / 4.0 / 1.0 / 2.9 | **3.15** |

  **From F to any of the three the four's count falls four times; among
  the three it does not move** — the base, B and the trimmed four stand
  within a stop's scatter of each other (×÷2), and `cylfuel.py suggest`
  says the same ahead: the best set within two steps of B 4 % under it.
  **What differs is who carries it**: on B cylinder 1 has 33 of the 63
  counts and 3 two; trimmed, 3 has more than 1 and 4 under a third of
  what it had. So what the trim took from 3 it gave to 1 and 4, and the sum is
  where it was (*The trim on the car*, above: "what it costs is 3" is
  3's account, not the engine's). **The count is the mean's tail** (S3,
  *A count, stroke by stroke*): a rule that stepped on the counts would
  bring the means to 1 −0.05, 3 −0.13, 4 +0.01, 2 +0.17 units — inside
  the dead band of the rule that runs (0.3), about a step on 3 and one
  off 2 — and on held B the cylinder it would feed is the one the mean's
  rule calls the roughest in 7 of its 8 steps over nine windows of five
  minutes, with one event a minute to go by where the mean has 256
  values in 39 s. The lambda loop's swing does
  not sort them either (`swingscan.py dose` on `101`, `107`–`109`,
  `113`, `114`: 3's weak strokes 3.5 a thousand at the middle, 4.4–5.2
  a per cent out either way; the others' 2.2–3.2). *Reasoned*: the
  fuel's split has given what it has — the fault's own part went with
  F, and what is left is the same tail on all four at the same level;
  no split of the same fuel shows a way under it.
- **Why the trim takes from 3, and a rule that would take less**
  (22/12 night, *the owner's* question: the trim reads about as B in
  the mean but 3's weak strokes are worse — can the learning be shifted,
  3 given up less often or left richer than 202 says, without losing
  what it catches on 2 and 4; a scratch replay on `cylfuel.py`'s plant,
  not kept: the nine warm standing stops within B's reach, `97`–`99`,
  `101`, `103`, `107`, `109`, `114` and `108`, 187 minutes, each
  evaluation put back to B by the fit's line, a cylinder's weak strokes
  by its `fall`; cylinders 1 / 2 / 3 / 4 throughout). *Measured*, the
  ECU's evaluations on B held (five stops, 27,500 a cylinder) and on
  `108` trimmed:

  | | mean roughness less the four's | evaluations of 2 units and over, % | of 4 and over, a thousand | weak strokes by the mark, a thousand |
  |---|---|---|---|---|
  | B held | +0.19 / +0.04 / **−0.27** / +0.04 | 3.9 / 2.1 / **1.1** / 2.6 | 1.20 / 0.33 / **0.07** / 0.73 | 5.4 / 1.5 / **1.6** / 2.6 |
  | `108`, trimmed | 0.00 / +0.01 / −0.05 / +0.04 | 3.0 / 2.4 / 2.6 / **1.6** | 1.04 / 0.43 / 0.79 / 0.43 | 5.5 / 3.5 / 4.3 / **1.3** |

  **Why 3** (*reasoned* on the table): **on B cylinder 3 is the
  calmest of the four by every measure** — B was set by hand to feed
  it — and the rule moves a step from the smoothest mean to the
  roughest, so 3 gives from the first window; by the means alone it
  stops about 1.7 steps under B. **The mean is not the weak strokes**:
  with the four means level (`108`) cylinders 1 and 3 carry two to
  four times 4's weak strokes — their ordinary strokes stand a little
  stronger and their tail is fatter, the same mean — and the rule
  cannot see that. **And 3 pays for 4's spells**: when 4 turns rough
  it takes steps from whoever is smoothest then; on `108` 4 took four
  and 3 gave four, to its reach (in the replay under the rule that
  runs 3 gives 37 steps and gets 16 over the nine stops, 4 gives 35
  and gets 35). The crank wheel's term adds its 0.7 of a step (*The
  target, were it the wheel's*). **Cylinder 1 is the one the rule
  serves worst**: the most weak strokes on B and trimmed alike.
  *Replayed*, weak strokes a thousand on 1 / 2 / 3 / 4:

  | the rule | 1 / 2 / 3 / 4 | the four | highest less lowest | mean bytes | 4's bad pieces (8; 85 weak strokes held) | 2's (3; 26) |
  |---|---|---|---|---|---|---|
  | B held, no trim | 5.8 / 1.4 / 2.0 / 2.5 | 2.90 | 4.4 | 128 / 128 / 138 / 134 | 85 | 26 |
  | the rule that runs | 4.2 / 1.7 / 3.4 / 1.7 | 2.74 | 2.5 | 129.3 / 127.6 / 136.0 / 135.1 | 58 | 18 |
  | 3's target −0.30 units | 4.6 / 1.9 / 2.5 / 1.9 | 2.71 | 2.7 | 128.9 / 127.2 / 137.1 / 134.7 | 63 | 21 |
  | **1's and 3's target −0.30** | **3.5 / 2.1 / 2.7 / 2.2** | **2.65** | **1.4** | 130.1 / 126.9 / 136.7 / 134.3 | 70 | 24 |
  | 1's −0.45, 3's −0.30 | 3.2 / 2.3 / 2.9 / 2.2 | 2.65 | 0.9 | 130.6 / 126.7 / 136.5 / 134.2 | 73 | 24 |
  | 3 never under 136 · 137 | 4.3 / 1.8 / 3.0 / 1.8 · 4.6 / 1.9 / 2.5 / 1.9 | 2.72 · 2.71 | 2.6 · 2.7 | 3 at 136.4 · 137.1 | 59 · 63 | 19 · 20 |
  | the count of evaluations of 2 units and over, levelled | 3.9 / 1.9 / 3.0 / 1.6 | 2.60 | 2.2 | 129.8 / 126.8 / 136.3 / 135.1 | 56 | 22 |

  (A bad piece: five minutes in which the cylinder would have 8 weak
  strokes and more held on B. A target of −0.30: the rule levels that
  cylinder's mean 0.3 units under the others', about 1.7 steps of its
  fuel.) **What it says**: the four's sum is the fuel's own limit under
  every rule (2.6 to 2.7; *The four together*, above) — a rule only
  moves who carries it. **A target of 3's own brings its weak strokes
  from 3.4 to 2.5 a thousand, B's 2.0 nearly, and the catch on 4 and 2
  stays** (63 and 21 for 58 and 18, of 85 and 26); **with one for 1 as
  well the four stand within 1.4 a thousand of each other** for 2.5
  today and 4.4 on B, 4's catch at 70. A floor under 3's byte does
  the same as its target and no more; a rule on the tail's count needs
  no constant of a cylinder's but makes more steps for a little.
  *Not known*: the engine itself — the plant is the fit's line, the
  nine stops are few, and `108` alone is a trimmed stop.
  **Taken up by *the owner* the same night** (C31, "and straight into
  release 7"): **1's and 3's target of −0.30 is built into release 7**
  — four words of the image added to a window's sums before the rule
  reads them, the rule itself and the roughness the ECU sends as they
  were (`../../ecu/README.md`, *The trim's target*); in the ECU since
  22/12 night, its first stop next. The
  replay is in the tool now, `cylfuel.py trim … --centre 1=128 2=128
  3=138 4=134 --target 1=-0.3 3=-0.3`: over the same nine stops, in 35
  whole pieces of five minutes and with `108` read as if held on B (the
  tool puts no evaluation back), **4.2 / 1.7 / 3.5 / 1.7 by the rule
  that runs and 3.5 / 2.2 / 2.8 / 2.1 with the target** — the scratch
  replay's rows within 0.1. What its first stop was read on:
  [`plan.md` at 0b529d9](https://github.com/PoJD/aqyecu/blob/0b529d9/docs/engine-health/plan.md),
  *The target, predicted*.
- **The trim with its target** (`115`, 22/12 night, release 7; a warm
  standing stop of 26½ minutes begun on B; 1 / 2 / 3 / 4 throughout;
  `108`, release 6's trimmed stop, beside it). *Measured*: from the
  fifth minute the ECU's mean roughness **−0.13 / +0.16 / −0.15 / +0.14
  units — 1 and 3 0.28 to 0.30 under the mean of 2 and 4, the target
  met** (0.3, within 0 to 0.6); eighteen steps, from 128 / 128 / 138 /
  134 to 129 / 130 / 136 / 133 at the end, the stop's mean 130.0 /
  129.2 / 136.4 / 132.3, the sum 528; **3 at 136 or 137, never at its
  reach** (`108`: 134 for 15½ minutes). **Weak strokes by the mark,
  minutes 0–25: 1.8 / 0.6 / 2.0 / 1.6 a thousand** (18, 6, 20 and 16 of
  about 9,980 each) for `108`'s 5.5 / 3.4 / 4.3 / 1.3 and the replay's
  3.5 / 2.2 / 2.8 / 2.1; the four together 1.6 for 3.5, the second
  lowest of 75 stops. The levels by the mark +2.8 / −2.7 / +0.4 / −0.5
  %. No spell on 4, no swell of 3 (its deepest half minute −3.0 %). The
  ECU's misfires 0.52 a minute, the lowest of 17 (`108` 1.07). **The
  grade 34 in minutes 2–10, the calmest of 59 stops; 31 in minutes
  10–25, the third of 37; 33 over the whole stop, the third lowest of
  77** (`108` 38). **What it says**: who carries the weak strokes moved
  as the target meant it to; that all four have fewer was not predicted
  (the replay's sum 2.6 for 2.7) and is one stop, where a stop's weak
  strokes move by a factor of two between days whatever is done. By the
  front probe nothing is read: the four's bytes moved inside the stop.
  **A drive on release 9 by the display** (23/12, to 03:32; the MFD in,
  no capture, 34 photographs, `display.csv`; the converter's 7.0).
  *Measured*, on 1 / 2 / 3 / 4: at the first standing idle the four stood
  at 132 / 125 / 136 / 135 (9236) and **2 was the roughest by far**,
  Rough +0.8 to +1.4 with 4 at −0.6 to −1.1; in seven and a half minutes
  the trim gave 2 four steps and took three off 1 — 129 / 129 / 136 / 134
  (6635) — and the four stood within 0.4 of each other. At the second,
  thirteen minutes later, it went back towards 1: 131 / 127 / 138 / 132
  (8453) at the end, 0.5 apart. *The owner*: the start of the idle was
  worse, before the trim had learnt properly. The roughness by cylinder
  says so; IdleHealth does not on the first stop (45–62 throughout, 39
  only at its last photograph) and does on the second, 53 → 32 in two
  minutes. **It is the same as on 22/12**: a stop begins on the four the
  one before it left (was `../proposals.md` C24 and C39, both closed 24/12). **With every electrical
  load on for about half a minute** (*the owner*; EcuVolt 12.2)
  IdleHealth fell 21 → 10, and stood at 45 with them off again — S1 ↔
  load, as ever; it moves the drive's mean a little, not in essence
  (*owner*). The drive's page: DrvHealth 47, the ECU's misfires 1.0 a
  minute over 20 minutes of warm idle and 21 in the whole drive,
  DrvWeakCyl 2 by 0.18, Fault 0.
- **The trim with its target, four stops together** (24/12, *the owner's*
  question whether 3's 4.2 a thousand still holds; every warm standing stop
  of ten minutes and more on file since release 7: `115`, `120`, `130`, `132`; whole
  stops, 63 minutes; 1 / 2 / 3 / 4 throughout; ad-hoc, not kept). *Measured*:

  | the idle's four | stops, minutes | weak strokes a thousand by the mark | the four | the ECU's counts a thousand evaluations | the four |
  |---|---|---|---|---|---|
  | B held | `101`, `103`, `107`, `109`, `114`; 69 | 5.1 / 1.5 / 1.7 / 2.4 | 2.7 | 1.20 / 0.29 / 0.07 / 0.73 | 0.57 |
  | trimmed, no target | `108`; 41 | 5.4 / 3.4 / **4.2** / 1.2 | 3.5 | 1.04 / 0.43 / 0.79 / 0.43 | 0.67 |
  | **trimmed to the target** | `115`, `120`, `130`, `132`; 63 | **2.2 / 2.4 / 2.6 / 2.0** | **2.3** | 0.16 / 0.72 / 0.56 / 0.40 | **0.46** |

  **3's 4.2 is release 6's one stop; with the target 3 stands at 2.6 and
  the four within 0.6 of each other**, as the replay had it (3.5 / 2.2 / 2.8 /
  2.1) but for 1, which has fewer. By stop 3 has 1.9, 2.5, 2.7 and 4.4: the last is
  release 11's ten minutes, where the other three had 3.2 to 3.9. With the
  night's three stops of about five minutes (`121`, `122`, `124`) added, 78
  minutes, 2.2 / 2.7 / 2.8 / 1.9 and 0.49 counted. The four
  together are a little under B, inside what a stop's weak strokes move by
  from day to day. (`108`'s 0.50 in *The four together* is from its
  fifth minute; the counts here are of whole stops.)
- **The trim on release 10 — too small a reach, or a rule chasing chance?**
  (*the owner's* question at the car, 24/12: 1 at 132, 2 at 124 and 4 at 138
  too often, the idle restless after some of the night's drives; `120`–`130`,
  and every warm stop with the ECU's roughness since `97`: 34 stops, 536
  windows of 39 s; scratch scripts). *Measured*, on 1 / 2 / 3 / 4:
  - **Not chance.** A window's mean roughness is good to 0.08 of a unit, so the
    rule's 0.3 is 2.7 times the error of a difference; the stops begin with the
    four 1 to 2.3 units apart. A step of a byte moves its own cylinder by
    0.15 ± 0.015 (the replay's line 0.17–0.195).
  - **A stop asks for another four than the last one ended on.** From its first
    two minutes to minutes 7–15 the need moves by **−0.5 / +1.6 / +0.2 / −1.4
    steps** (16 stops, ± 0.4 to 0.5; on stops held on one set +1.2 and −0.7 on 2
    and 4): 2 weakens and 4 gains as a stop goes on. The trim keeps the end's
    four, the next stop's beginning wants the other, and each step takes 39 s:
    **three to five steps to get back, which is the restlessness after `121`,
    `125` and `128`** (IdleHealth 42, 49 and 53 for `130`'s 33 after its
    sixteen minutes). After full-throttle pulls it differs again (`128` ended
    on 128 / 128 / 133 / 139 asked for).
  - **The reach is narrow on one side.** On `130` cylinder 1 stood at 132, its
    reach, for thirteen of the sixteen minutes with 0.3 to 0.84 of a unit left;
    17 % of the night's windows ask for a step the reach forbids. **What the
    windows ask for is 131 / 127 / 136 / 135 at the median of the night and 130
    / 127 / 136 / 133 of all 34 stops, not B's 128 / 128 / 138 / 134**: the
    centre stands beside it, 1 by three steps.
  - **Replayed** (the four's distance from their targets, units, the mean of
    the windows: the night, its stops' first four windows, the later ones, all
    34 stops):

    | rule | night | first | later | all |
    |---|---|---|---|---|
    | as it is | 0.65 | 0.86 | 0.45 | 0.39 |
    | reach 6 | 0.62 | 0.85 | 0.39 | 0.37 |
    | two steps at once from 0.9 | 0.62 | 0.80 | 0.44 | 0.37 |
    | reach 6, two from 0.9 | 0.57 | 0.75 | 0.38 | 0.35 |
    | reach 6, two from 0.6 | 0.55 | 0.74 | 0.37 | 0.35 |
    | **centre 131 / 127 / 136 / 134, reach 4, two from 0.9** | 0.58 | 0.77 | 0.38 | 0.36 |
    | the same, each stop begun on the centre | 0.50 | 0.66 | 0.35 | 0.33 |
    | held on B, no trim | 1.30 | 1.42 | 1.17 | 0.98 |
    | held on the new centre, no trim | 0.84 | 0.92 | 0.76 | 0.75 |

    **Each is worth a tenth of a unit; the trim itself is worth six.** A
    centre put where the engine asks does what a wider reach does. Two steps
    from 0.6 gain no more than from 0.9 and take more of them back. A replay on
    the fit's line, not the engine. **The bold line is in release 11** (his word,
    24/12; `../../ecu/README.md`, *Release 11*); the one under it was
    `../proposals.md` C39, **closed by the owner, 24/12 late evening**, on the
    run below.
  - **Run again through the display** (24/12; 241 minutes of `102`–`132`, the
    strokes and the ECU's roughness as recorded; *modelled*): the mean and the
    time at 60 and over held on the centre 44.7 and 4.4 %, on release 10's rule
    43.1 and 3.2, on release 11's 43.1 and 3.1, **each stop begun on the centre
    besides 43.1 and 3.0** — +0.06 ± 0.09 and −0.1 ± 0.4, nothing to be had from
    it (C39 then) — and with a trim four to eight times as quick 42.9 and 2.3 to 2.5
    (C48). All four dead level would be 2.0 %: **the trim takes most of what a
    trim can.**
  - **On release 11** (`132`, ten minutes): 131 / 127 / 136 / 134 → 131 / 126 /
    138 / 133 in three steps at the stop (two more at a stand in traffic), never
    over two steps from the centre; the four's distance from their targets in
    the first four windows 0.10 of a unit, `120` 0.29, `130` 0.12 (the mean of
    the four's distances from their own mean, a smaller figure than the
    table's). The four stood 0.58 apart at most, so **the step of two was not
    called for**. Weak strokes a thousand 3.2 / 3.6 / 4.4 / 3.9. A calm drive
    before it, not pulls: a harder beginning is still to be read.
  - **The weak strokes of the night's long stops by the mark, a thousand**:
    `120` (10 min) 2.8 / 2.8 / 2.5 / 3.0, `130` (16 min) 1.6 / 4.1 / 2.7 / 0.9;
    the ECU's misfires 1.1 and 0.9 a minute; the grade 40 and 33, `130`'s
    minutes 2–10 at 34, level with the calmest on file. `125`'s stop, a minute
    and a half after its drive, 24.5 on 1.
- **The four against their fuel** (17/12, for *the owner's* question how
  to level the cylinders; every stop a cut names, `78` turned by 360°;
  `captures.csv`'s levels over the longest warm stop). After the loop a
  cylinder's fuel is its factor over the four's mean:

  | image (stop) | fuel after the loop, 1 / 3 / 4 / 2, % | level, 1 / 3 / 4 / 2, % | pair 1/4 · pair 2/3, means |
  |---|---|---|---|
  | the original (the median of its stops) | +0.8 / −0.8 / +0.8 / −0.8 | +5.5 / −12.7 / +0.2 / +7.3 | +2.9 · −2.7 |
  | `fuel34`, 138 on 3, 4 (`78`, turned) | −3.8 / +3.8 / +3.8 / −3.8 | −9.7 / +0.1 / +8.9 / +0.7 | **−0.4 · +0.4** |
  | `fuel134b`, 134 on 1, 3, 4 (`80`) | +1.1 / +1.1 / +1.1 / −3.4 | +9.5 / −6.5 / +4.3 / −7.2 | +6.9 · −6.9 |
  | `fuel134`, 138 on 1, 3, 4 (`79`) | +1.8 / +1.8 / +1.8 / −5.5 | +9.1 / −4.1 / +2.7 / −7.7 | +5.9 · −5.9 |
  | the same, the spark +8 (`81`) | as `79` | +7.9 / −5.7 / +4.8 / −6.9 | +6.3 · −6.3 |
  | the same (`82`) | as `79` | +12.3 / +0.2 / +1.2 / −13.7 | +6.8 · −6.8 |
  | the same, the swing and the fit (`85`) | as `79` | +9.0 / +0.5 / +2.2 / −11.7 | +5.6 · −5.6 |
  | **`fuel34b`, 134 on 3, 4, by 202** (`86`, the first stop; *added after the table was read*) | −2.3 / +2.3 / +2.3 / −2.3 | −0.8 / −0.6 / +0.2 / +1.1 | **−0.3 · +0.3** |
  | **`cyl2860`, 130 / 136 / 134 / 128 by the ECU's counter** (`97`; *added after the table was read*) | −1.5 / +3.0 / +1.5 / −3.0 | +3.0 / +0.8 / −0.1 / −3.7 | +1.5 · −1.5 |

  **A pair's level follows the pair's fuel** (*measured*): about 3 to 3.5
  points of level for a per cent of fuel; **fed alike on `78`, the pairs
  level to under a point**. **Inside pair 1/4** the same slope: fed
  alike, 1 stands 3 to 11 points over 4 (median 6); level at about 4 some
  2 % over 1. **Inside pair 2/3 it does not sit still**: fed alike 3 is 20
  points under 2; with 3 4.5–7.5 % over 2 within 4 points (`78`–`81`), and
  `82`, `85` 3 12 to 14 points over 2. **What the pair lacks against 1/4
  sits on one of the two** (sum −11.2 to −13.7 % on all five
  three-cylinder stops): *134 against 138, state for state*. So
  (*reasoned*) **2's −12 % is not 2's own shortage but the pair's**, and
  **the one free number a mask and a factor give cannot serve three
  needs**: the pairs alike, 3 some 5–7 % over 2, 4 some 2 % over 1 (after
  the loop about 1 −1, 4 +1, 3 +3, 2 −3 %). The nearest two-level image is
  the factor on 3 and 4 alone, at the cost of 1 under 4 (`plan.md` Part
  2 at 27bb6c3, *`fuel34b` — the four cylinders by pair*). The levels move 3–7
  points between drives of one image: the model is a guide, not a
  measurement.
- **2 against 3, minute by minute** (17/12, for *the owner's* question
  why 2 and 3 trade; scratch scripts on `cylscan.py`'s minutes). **The
  arithmetic first**: 2 + 3 is −(1 + 4) by construction, so when 3 gains
  a point the other three lose a third each. Points of 2 / 1 / 4 for a
  point of 3:

  | stops | 2 | 1 | 4 |
  |---|---|---|---|
  | `58`, `65`, `69` (the original), `77`, `78` | **−0.67 to −1.23** | +0.08 to +0.47 (`65` −0.23) | −0.11 to −0.29 |
  | `79`, `80` (the three-cylinder images) | −0.57, −0.57 | −0.04, −0.16 | −0.39, −0.27 |
  | `50`, `53`, `60`, `71` (the original, the spark) | −0.23 to −0.40 | −0.14 to −0.24 | −0.42 to −0.64 |
  | `63`, `66` | +0.19, −0.17 | −0.58, −0.77 | −0.61, −0.06 |

  (`81`, `82`, `85`, `76`: 3 moved about a point, no slope read.) **On
  five stops of thirteen the exchange is between 2 and 3 alone; on four
  the arithmetic's third** — 3's own rise and fall, and something that
  moves between 2 and 3 only. **It is on the original too**: `58` ended
  at 1 +7, 3 0, 4 0, 2 −7, **the picture of `82` and `85`**, with 2 and 3
  fed alike; the image adds its 3.7 % to it. **Not the count** (the
  wheel and the cut agree on `79`, `85`), **not the governor's spark**
  (its answer lands a cycle on, not on the cylinder 360° on), **not fuel
  moved between them**. *Reasoned*: what 2 and 3 share is one coil (SSP
  233 p. 5), the middle of the head and the wall between their bores;
  *not known*: which. The coil's form was set aside 17/12 (*the owner*):
  H4, `refuted.md` A3. **21/12, the front probe by cylinder** (*The
  mixture by cylinder, from the front probe*, above): the mixture
  between 2 and 3 read directly — 2 falls 7 to 10 points against 3
  through `97`, `99` and `101` after their first five minutes and the
  probe's contrast between them holds to a step or two with no common
  direction, a fifth or a quarter of the fall at most: **not fuel, and
  not air to one of them, measured**. What it is stays *not known*.
- **134 against 138, state for state** (16/12 evening, for *the owner's*
  question whether 136 is worth a try for 2; **3 level** a minute with 3
  at −3 % or above, **3 down** at −5 % or under; means of the minutes):

  | | fuel on 1, 3, 4 | 3 level: minutes · 2 · 3 | 3 down: minutes · 2 · 3 | whole stop: 2 | minutes with 2 under −10 % |
  |---|---|---|---|---|---|
  | `79` | 138 | 15 · −10.7 (to −14.7) · +0.4 | 12 · −4.8 · −9.6 | −8.0 | 10 of 29 |
  | `80` | **134** | 8 · **−16.5** (to −18.1) · +2.5 | 18 · **−6.6** · −11.6 | −9.6 | 9 of 26 |
  | `81` | 138, spark +8 | none | 22 · −6.7 · −6.2 | −7.3 | 3 of 27 |
  | `82` | 138, spark +8 | 52 · −14.4 (to −17.4) · +0.4 | none | −14.2 | 50 of 53 |

  **The four stops are two states of the pair in different shares.**
  **State for state, 134 read no better for 2 than 138** — lower by 2 to
  6 points with 3 level, 0 to 2 with 3 down — for 2.1 points more fuel on
  2. *Reasoned*: 2's level does not follow its own fuel between −3.4 and
  −5.5 %; what sets it is the pair's state, *not known*. 136 has no
  drive; **138 stays** (*the owner*, 16/12 night).
- **2 and 3 by the fuel command, the four fuel drives** (16/12 night,
  for *the owner's* question whether 2 is weak in the loop's lean phase
  too; `swingscan.py command 79 80 81 82`, weak per 1000 with the command
  low / middle / high, the ratio low over high):

  | | 2 | 3 | 1 and 4 |
  |---|---|---|---|
  | `79` (138) | 9.2 / 5.0 / 4.0 (× 2.3) | 6.1 / 4.7 / 4.3 (× 1.4) | 1.4 / 1.4 / 1.5 |
  | `80` (134) | 5.0 / 3.4 / 2.3 (× 2.2) | 8.9 / 6.4 / 3.0 (× 3.0) | 2.3 / 1.9 / 1.3 |
  | `81` (138, +8) | 6.5 / 5.9 / 2.5 (× 2.6) | 18.3 / 7.0 / 4.6 (× 4.0) | 0.7 / 1.1 / 1.1 |
  | `82` (138, +8) | 3.9 / 4.6 / 2.9 (× 1.35) | 5.1 / 3.7 / 2.4 (× 2.1) | 0.8 / 0.7 / 0.7 |
  | the four | **5.7 / 4.7 / 2.9 (× 1.9)** | **8.6 / 5.1 / 3.4 (× 2.5)** | 1.2 / 1.2 / 1.0 |

  **2 is weak in the lean phase too, on each of the four drives**, 1 and
  4 not at all. **Level and weak strokes are two things** (*reasoned*):
  2's level did not follow its fuel, its weak strokes do — fewest at 134
  (3.5 a thousand against 5.8, 5.1 and 3.9). **The scenario**
  (`scenario()`, not a prediction): 2 232 → 218 weak strokes, 3 289 →
  239; what the smaller swing is and is not expected to do is in
  `plan.md` Part 2, *After a change*.

**The idle speed target** is fixed warm at 780 rpm; the engine sits 15–18
above it; the actual speed does not tell a calm idle from a rough one (r
0.07). Not a symptom, not a test.

**After high revs, and the rough start of a warm stop** (`afterpull.py`):
after a drive with high revs a long warm stop usually starts rough and
settles within 5–8 minutes; **the rough minutes are 3's swell**. How a
stop starts is not predictable from the drive before it (*the owner*,
19/11; not split by a test, *his decision*). **The captures go both
ways**: **`63`**, after eighteen pulls, **did not start rough** (minutes
2–10 graded 45) and swelled from the 10th to the 25th minute; **`65`**,
after seventeen, began as the rule has it, then a floor, a swell and
three minutes nearly level — the third calmest of 37. **The owner's
blips** (`63`): a few to 2,300–4,200 rpm lifted the swell for about
three minutes, as the sweeps before `55`'s and `62`'s calm stops (S3);
one try, watched. **The display, 11/12**: two drives (**110 / 9.0 a
minute / −19.5 %** after a gentle drive, **98 / 13.9 / −14.5 %**) —
**its two highest `DrvHealth` of 17**, 3's swell both times, not Step
2's. Repeated, so not one drive's chance — **but
nothing measured predicts the time in swells** (*From the beginning*),
and a display drive does not split 3's part from the common one; a
capture would.

**On Stage Z, four pulls and a calm stop** (`67`, 12/12; `cylscan.py
--minutes`): four pulls (40 s above 4,000 rpm in the 15 minutes before
against `66`'s 277), then **26.5 minutes with 3 on its floor
throughout**, **no swell, the first long stop on record without one**;
on the gentle drive home and in the garage (`68`) 3 swelled at once — the
calm was the stop's. **`69`** (13/12, `ecu2b`): **not repeated** — after
ten pulls **a swell from the fifth minute to −23 % in the tenth** (graded
92 over minutes 2–10), then **−1 to −7 % for the last 17 minutes**; for
the last eight 1 rose to +7 to +10 % and 2 fell to −3 to −7 % (watched).
So Stage Z 4 has a swell like the original's.

**003's throttle at `69`'s stop** (*the owner's observation*, 13/12): its
values are 003's adjacent steps of 0.4°, not states; it rose 2.6 → 3.0
through the swell — the air the governor needs follows 3's state.

**The cold idle's step, on Stage Z** (13/12, *the owner's idea*;
*measured*, ad-hoc): every cold start standing split at 880 rpm, the
settled grade over the raised: **on the original map** (19 starts)
**0.86–2.13, median 1.45**; **Stage Z 4: `67` 1.37, `69` 1.33 — the step
did not move**. Cautions (*reasoned*): Stage Z's rows reach 1,280 and
1,520 rpm (`ecu/README.md`), so both parts got the later spark; one
start's ratio scatters by about a third.

**What Stage Z 4 changed, measured** (13/12, *the owner's question*;
*measured*, 30-s windows of warm standing idle against **December's eight
long stops on the original map** (`55`–`66`); scratch scripts):

| at the warm stop | original (`55`–`66`) | Stage Z 4 (`67`) | change |
|---|---|---|---|
| advance, 003 | 3.3° (± 0.3) | 0.4° | −2.9° (the image −3.0°) |
| the governor's spark about its base | −0.9° | −0.8° | none; its gain −0.21°/rpm as before |
| air, 003 | 3.07 g/s (`63`, `65`, `66`) | 3.18 | **+3.8 %**, 116 → 120 mg a stroke |
| fuel, the counter | 1.10 l/h (`65`, `66`) | 1.14 | **+3.8 %** (+4.6 % against all eight) |
| throttle, 003 | 2.49° (± 0.12) | 2.70° | +0.2° |
| lambda controller, 001 | −0.33 % (± 0.07) | −0.39 % | none; its swing 1.37 against 1.34 |
| b7, b4, b1 on 0x280 | 21.7, 21.8, 21.5 (b7 ± 0.08) | 21.2, 21.3, 20.8 | **−2 to −3 %** |

**The charge grew 3.5–4 %**; **the ECU's torque bytes fell while the
charge rose** (its torque model counts the late spark as some 6 % less
work a charge; *reasoned*).
- **A curve fitted to it** (*reasoned*: work falling with the square of
  the spark's distance from its best): 8 steps later **+7 to +11 %
  charge**, 4 earlier −2.5 to −4 %, 8 earlier −4.5 to −7 %; **the torque
  one degree buys, the governor's lever**: +15–22 % on Stage Z 4, +33–48 %
  at 8 later, −14 to −21 % at 4 earlier, −27 to −39 % at 8 earlier.
- **The curve checked on the cold starts** (13/12, *the owner's idea*):
  the air a stroke **median +19 %** for 5–12° against the fit's +14 % —
  the shape holds; on the warm idle 8 later (`71`) gave +12 %, 10 later
  (`73`) +16 % (*The spark series read*).
- **The slow swing of engine speed (0.5–1.2 Hz) fell with the lever**:
  `67` 3.07 and `68` 3.25 rpm rms, 12–14 % under what 3's level predicts
  (r −0.74 over nineteen long stops); **`69` 3.02** with 3 at −9.2 %: the
  fall holds (the owner felt the rocking smaller).
- **The common part did not move** (`67` +1 % ± 4 %): **at most about
  half of it is the burn's timing, most likely little** (*reasoned*) —
  **the scatter is more in how much of a charge burns than in when**; a
  deposit that only slows the early burn fits it less, a weak against
  (A2).
- **What 3's swell costs**: the fuel rises 0.15 % for each point 3 sinks
  — **3's deficit is work lost and made up by the governor on all
  four**; a swell of −25 % burns some 2.5 % more fuel; the slow swing
  follows 3 for the same reason.
- **3 against the spark, sharpened** (the prediction of 13/12, `plan.md`
  as of [`8a72062`](https://github.com/PoJD/canfuel/commit/8a72062),
  *The spark series*; **read 14/12 in *The spark series read*: −0.13 ±
  0.09 a degree, the slow burn settled against**): **a dilution** moves
  3's floor about 0.08 points a degree, flat within the error; **a slow
  burn on 3** about −0.4 a degree. **So the series tells a slow burn from
  no slow burn; a dilution reads as flat.**

**The spark series read** (14/12, `70`–`73`; *measured*, `captures.csv`,
a straight line through every long warm stop since 26/11 with the advance
beside it). Settings at the warm stop: **−4.4°** (`73`, 10 later in every
row), **−2.8°** (`71`, 8 later), **0.4°** (`67`, `69`, Stage Z 4),
**2.8°** (`70`, `ecu3`: the warm idle left on the original's rows,
`ecu/README.md`, *Which rows the idle runs on*), **3.3°** (the original,
seven captures) and **+9.8°** (`72`, 8 earlier) — 14° in all.

| per degree of advance (earlier) | slope ± its error | r | read |
|---|---|---|---|
| air, 003 | −0.055 g/s (−1.7 %) | −0.98 | the charge, as reckoned (+7 to +11 % at 8 later: +12 % on `71`) |
| fuel, the counter | −0.023 l/h (−2.0 %) | −0.97 | 0.99 l/h at +9.8°, 1.31 at −4.4° |
| **3's floor** | **−0.13 ± 0.09 points** | −0.4 | **flat**; a slow burn +0.4 (six errors away), a dilution −0.08 |
| 3 over the stop, its weak strokes, its swells' share, 014 | within one to 1.2 errors of 0 | | flat |
| the common part (all four) | −0.046 ± 0.010 rpm rms | −0.80 | **later spark, rougher strokes** — on 1, 4 and 2, not on 3 (*cylinder by cylinder*, below) |
| the grade (`IdleHealth`), on 3's floor | −3.6 ± 1.1, −4.7 ± 1.1 | −0.7, −0.8 | the same: earlier calmer — on the images after top dead centre most of it a steady pattern, not scatter (below) |
| the slow swing of engine speed | +0.11 ± 0.03 rpm rms | +0.79 | earlier, a weaker lever: the swing larger |
| 2's level | −0.9 ± 0.25 points | −0.74 | 2 above the mean with later spark — read 14/12 night: 2 over and 4 under on 3's floor (*cylinder by cylinder*, below) |

(Thirteen captures, `58` left out of the floor; with it −0.08 ± 0.18.)
- **Not a slow burn on 3.** **H13's slow-burn form for 3 settled
  against** (`refuted.md` C37). **A dilution fits but so does nothing.**
- **The spark is the others' and the governor's lever.** Later spark:
  more charge and fuel, a stronger lever, a smaller slow swing (`73`
  felt calmer, "no jerking in the seat"), but rougher strokes on the
  other three; earlier (`72`): the finest steps (graded 47) under a slow
  swing half as large again (4.68; more unrest felt). **A spark into a
  falling pressure burns less evenly** (*general*; `plan.md`,
  *the edge of stability*).
- **3's swells and 014.** No trend with the spark (r −0.04). 014 12.4,
  0.53, 4.4 and 1.0 a minute on `70`–`73` — **with the air mass meter
  low, high, low, high** (S3, *What 014 counts, by cylinder*), so the
  night cannot tell the charge's share in 014 from the meter's.
- **What it costs**: about 2 % more fuel a degree later (1.31 l/h on
  `stagez-10.bin`, 1.10 on the original); the exhaust warmer by tens of
  kelvin (*reasoned*, `plan.md`, *Safety past top dead centre*); the lamp
  never lit, 014 no higher.

**`70` read as what it was** (14/12, *the owner's request*;
`ecu/README.md`, *How an axis is stored*). `ecu3`'s image kept the 600
and 760-rpm rows and lowered every row from 960 up by 6°: **not a sixth
level of spark but the one stop with the spark made steeper against
engine speed** (gain −0.28° a rpm against −0.21 to −0.22), air and fuel
the original's.
- **Its slow swing 2.98 rpm rms, then the lowest of 54 — had without the
  later spark, air or fuel**: it follows how hard the spark answers
  engine speed. **Its strokes were rougher on all four** (the common part
  3.16): a spark that answers each stroke harder over-corrects
  (*reasoned*).
- **What the owner felt on `70`** (*owner*, 14/12, from memory): certainly
  not rough, not as bad as `72`; **on the +8 image he "certainly felt a
  rough idle, though IdleHealth was low"** — the seat goes with the slow
  swing, not the grade; `ecu7` was to tell (*the owner*, 14/12) — **it
  told otherwise** (`74`): the seat follows more than the slow swing.
- **The crank**: not lengthened by the spark images (`67` 1,120 ms,
  `69` 1,440 at 4.5 °C, `74` 1,152 at 22 °C; the original's 1,152–1,376
  at 13–20 °C).

**`74`, the steep spark, read** (14/12, `ecu7`, `steep.bin`; one drive, a
28.5-minute warm stop, the meter high).
- **What was predicted, met**: the spark's gain −0.33° a rpm, the advance
  2.0°, air and fuel the original's; **the slow swing 2.71 rpm rms, the
  lowest of 45**.
- **What it cost, more than reckoned: the swing moved up in frequency**
  (rpm rms, median of the minute windows):

  | | 0.2–0.5 Hz | 0.5–1.2 (the slow swing) | 1.2–2 | 2–3 | 3–4 | 4–5 |
  |---|---|---|---|---|---|---|
  | original, `61` / `64` / `66` | 2.0–2.1 | 3.3–4.0 | 2.7 | 2.1–2.2 | 1.1–1.25 | 0.5–0.6 |
  | `73` (−10, flat) | 1.46 | 3.05 | 2.37 | 2.37 | 1.40 | 0.59 |
  | `70` (half the tilt, above only) | 1.79 | 2.98 | 2.56 | 2.76 | 1.77 | 0.64 |
  | **`74` (the steep spark)** | **1.55** | **2.71** | 2.51 | **2.96** | **2.00** | 0.72 |
  | `75` (860), raw | 1.60 | 2.79 | 2.06 | 2.16 | 1.54 | 0.71 |
  | `75`, the tenth back | 1.76 | 3.07 | 2.27 | 2.38 | 1.69 | 0.78 |

  With it every figure of over-correction at its extreme: a stroke
  against the one a cycle before −0.47, **the common part 3.71**, **3's
  weak strokes 43 per 1000 and the others' 9.8** (the most of 46).
  *Reasoned*: the over-correction lands on 3 — "the gain past what the
  governor bears", at a faster beat.
- **The seat** (*owner*): **"now it rocks really unpleasantly"** in 3's
  swell; **more unpleasant than nearly all of the night's images**. **So
  the seat follows the 0.5–3.5 Hz swing, not the slow swing alone.**
- **3's floor −9.4 %** (the original's −6.9; `floor_d3=@H1` against): the
  faster swing's weak strokes counted into it (*reasoned*), the image's.
- **014** 9.5 a minute at the stop (82 % on 3) — **the most of any drive
  with the meter high**; S3. Off idle 51 an hour, inside the original's.
- **The A/C's two minutes**: 3 at −13 and −10 %, 003 −3° against 1.2°;
  **`75` says** `0x0B87B` does not run under the A/C (*`75`, the idle at
  860 rpm, read*).
- **Read**: `steep.bin` does not stay (`plan.md` at 27bb6c3, *`ecu7` read*). A later
  level calms the slow swing at a cost in fuel; steepness too, but past
  `70`'s it moves the swing up where the seat feels it worse.

**`75`, the idle at 860 rpm, read** (14/12 evening, `ecu8`,
`idle860-z10.bin`; one drive, a 31-minute warm stop, the meter low). Every
rpm figure with the tenth it loses at 860 taken back (`plan.md` at 27bb6c3,
*The tools at 860 rpm*; ×1.10).
- **What was predicted, met** (against `73`): the idle **878 rpm**, the
  air **4.02 g/s**, the fuel **1.50 l/h**. **Against it: the advance
  −6.1°**, not −4.4 — the ECU's own 1.7° on top at 860, *not known* why.
- **The swing, band by band** (the table in *`74`, the steep spark,
  read*): with the tenth back `75` is `73`. **The seat** (*owner*): **better than
  `74`, about the same as `73`**. So **by the rule written before it, the
  flywheel was not the lever** (`plan.md` at 27bb6c3, *`ecu8` read*).
- **Cylinder 3**: its floor −9.0 %, over the stop −12.9 %; **4 low
  beside it** (−6.4 %), the two trading places; 014 1.2 a minute — not
  up (the first log's 014 read 0 for an hour, `aktivováno`: *not known*
  why; the second log's alone).
- **The A/C's two minutes and `0x0B87B`** (*the owner's idea*): `74`
  **1.2° → −1.8°**, `75` (`0x0B87B` 7.5° lower) **−7.7° → −9.6°** — they
  part by 1°, not 7.5° (*reasoned*). **So the A/C's two minutes run on
  `0x0B850` too; where `0x0B87B` runs stays not known** (`ecu/README.md`).
- **The warm stop's temperatures** (*the owner's question*): **the
  coolant to 101.9 °C, the highest of 47**; **the oil 104 °C, 106 at its
  highest** — the later spark's heat, not a fault (*reasoned*); warmer
  oil over 92–102 °C goes with no worse idle, for 104 *not known*.
- **Read**: the 860 idle calms nothing `73` had not, and costs fuel and
  heat. **The proposal was `stagez-10.bin` back**; the owner chose `ecu9`,
  4 earlier.

**The spark series, cylinder by cylinder** (14/12 night, *the owner's
question*: the images showed the opposite of what was expected, what is
missed; `cylscan.deviation()` minute by minute on every warm run of eight
minutes or more since `40`; "3's floor" the minutes with 3 above −11 %).
- **On 3's floor**, per cent of a stroke against the four's mean:

  | the advance at the stop | 1 | 3 | 4 | 2 |
  |---|---|---|---|---|
  | +9.8° (`72`) | +5.2 | −8.8 | +0.7 | +2.9 |
  | 3.3–3.5°, the original (`60`, `63`, `65`, `66`) | −1.3 to +6.2 | −6.8 to −8.6 | −0.7 to +8.3 | −0.9 to +7.5 |
  | 2.0° (`74`, the steep spark) | +5.0 | −9.4 | −1.9 | +6.3 |
  | 0.3–0.4° (`67`, `69`) | +4.0, +5.1 | −8.1, −5.2 | −2.5, −2.5 | +6.6, +2.7 |
  | −2.8° (`71`) | +1.7 | −8.1 | **−8.4** | **+14.8** |
  | −4.4° (`73`) | −0.9 | −8.7 | **−7.0** | **+16.5** |
  | −6.1° (`75`, 860 rpm) | +3.1 | −9.4 | **−11.9** | **+18.1** |

  **3's floor is where it was on every image; what the late spark moved
  is 2 and 4** (a degree earlier over 23 captures: 2 −1.07 ± 0.31, 4
  +0.80 ± 0.25, 1 +0.36 ± 0.20, **3 −0.10 ± 0.28**).
- **3 and 4 trade places on the late images** (+0.8 to +1.2 on 4 for a
  point down on 3); the original's mild form seen 18/11 (*Every cylinder
  at 3's floor and in its swell*). **Not the spread's doing**, nor the
  wheel's.
- **What the grade is made of on these images** (the longest warm stop,
  the A/C off):

  | | measured | scatter alone | pattern alone |
  |---|---|---|---|
  | the original (`58`, `60`, `63`, `65`, `66`) and `72` | 39–63 | 28–40 | 0–16 |
  | `67`, `69` (0.3–0.4°) | 53, 62 | 32, 38 | 8–10 |
  | `71` (−2.8°) | 81 | 48 | 25 |
  | `73` (−4.4°) | 97 | 52 | 36 |
  | `75` (−6.1°, 860 rpm) | 102 | 52 | 42 |
  | `70`, `74` (the steeper spark) | 80, 99 | 52, 73 | 17, 20 |

  **The rest is the steady pattern lifted over the grade's dead band —
  2's surplus, every fourth stroke.** The scatter on the late images: **1
  rougher by a fifth, 4 by over a quarter, 2 by a seventh, 3 by a
  twentieth**.
- **The cranking speed by cylinder, tried and not readable** (3's slot
  −3 ± 7 rpm over 44 starts): no reading of compression from the bus.
- **Read** (*reasoned*; the lists' order not touched):
  - **C37 stands, and not by the mean's luck**: against 1 alone and with
    each image's own spread 3's floor is as flat.
  - **"Later spark, rougher strokes on all four" was half of it**: rougher
    on 1 and 4, a little on 2, not on 3. **`IdleHealth` compared across
    images overstates the late ones**; the seat said as much.
  - **The charge is not what helps** (*corrected* 24/12; *this said the
    series never made the charge that does*): 12–16 % more air (b7 21.7 →
    23.0) left 3 as it was, and the load that thins 3's weak strokes does it
    with 3 % (*The electrical load*); the A/C adds 30, not twice.
  - **3's floor has lost both readings it was given on 17/11** (*The
    floor and the common part read apart*) — the first to the mixture's
    mean (10/12), the second to C37. What stands: an amount of the order
    of a tenth of an idle stroke's work that the fuel, 14° of spark, the
    charge from −9 to +16 %, the idle speed and an easy-burning gas all
    leave alone; able to leave for 32 minutes (`58`) — **short of mixture
    at the spark, air and fuel together**.
  - **Which of H1's forms that favours**: a valve late onto its seat (a
    stem dragging in its guide) loses an amount, burnt gas drawn back
    slows the flame and answers the spark — so **the form that loses
    charge in the compression fits the flat floor better than the one
    that dilutes**; S18's valve of 3 its extreme (`refuted.md` D10). Not
    measured. **B1's wording follows it** (*agreed with the owner*, 14/12
    night; *The idle's candidates, ranked*).
  - **For the leak-down, whenever it is made** (`../proposals.md`, *Stage
    1*): such a
    valve is pressed shut by the tester's several bar — 3 read at the
    lowest pressure the tester holds first.
  - **2 over and 4 under at a late spark is not explained**; an image's.
    **Not a symptom** (*the owner's decision*, 14/12 night).

**After the pulls and after a calm drive, one night** (`66`, 10/12,
`step2`; *the owner's question*). **The stop after twenty pulls**: **3
at −10 to −16 % from the third minute**, a swell to −17 to −23 %; **a
restart** did not lift it; **after five minutes of calm driving a second
stop: 3 at −7 to −10 %, on its floor**, the night's calmest. **What
differs is 3's state alone**: air, advance, supply, coolant and oil
alike; **nor the air's temperature at the meter** (G42, 004; 69 windows,
13–60 °C: within a stop about 4 points *lower* per 10 K). **What it fits**: *How the symptoms
relate*'s S1 ↔ the drive before; **driving lifts a swell for a few
minutes, a restart does not**. **What it cannot say**: whether the pulls
made the swell — over nineteen long stops the high revs before predict
nothing (*From the beginning*); and the first stop was the first warm
idle on fresh adaptations (032, 055 from zero; 001 not logged). **What
would tell**: a 25-minute warm stop after a calm drive with no pulls —
was `plan.md`'s `calm1`, taken out by the owner 21/12 (`../proposals.md`,
E5's *What the drive was before its stops*).

**3's swells more frequent since 8ae?** (*owner*, 3/12): the swells an
hour and time in them on `60`, `62`, `63`, `65` (11.8 / 42 %, 5.5 / 6 %,
2.4 / 62 %, 4.2 / 10.5 %) lie **inside November's range, not a step at
8ae**. The display (`compare`, 3/12, two drives a side): `DrvHealth` 64 →
76, `DrvMisf` 4.8 → 9.2, `DrvWeak` −9.5 → −15.3 % — the owner's
direction. Watched, not read as 8ae's.

**The first captured stop on the canister** (12/11, `49`): the swell as
before (3 to −23 %), then a floor fourteen minutes — the canister did not
take away what tips 3.

**The swell's shape, and what the common part follows** (12/11–17/11;
`tools/swellscan.py`).
- **A sawtooth**: 3 deepens by 1.5–3 % of a stroke a minute for 3–8
  minutes, then **falls in 30–45 s**; up to three times a stop; **a load
  masks it and does not end it**; straight after a fall 3 is nearly level
  (−1 to −5 %) for about two minutes. **Nothing on the bus shares the
  fall's time, and the mean mixture does not move with it.**
- **What the shape allows** (*reasoned*): a relaxation of **something
  physical** (it survives a warm engine-off), **driven by the idle's
  vacuum**, **that slows 3's burn** and **adds neither air nor fuel the
  MAF misses** — a seat holding burnt gas, fouling and burnt clean, or
  the inlet seat's crust (H1, H13); **electrical causes fit the swell
  badly**. Not the purge (`refuted.md` C25). Left to tell them apart: the
  leak-down (9, *Kept for later*).
- **The common part**: 2.6–3.2 rpm rms at every warm idle since 24/9; it
  does not follow 3's swell; **three things move it — a load, the
  provider's gas and temperature** — no repair and no day; what H0
  predicts and what a fixed fault on all four gives (the belt a tooth
  out). **The belt's renewal is its test.**

**The queue drive, and what the ECU sees through a swell** (12/11, `50`):
three swells and two falls in 14.8 minutes; the air mass 3.02–3.12 g/s,
the lambda regulation's swing the same at −23 % and at −5 % — no mixture
moving under all four.

**The phone at the tailpipe through a swell and a fall** (`50`): **a weak
stroke is a louder pulse**, +15 to +22 %, so S1's dips and S2's sound are
one event; the loudest, +77 %, came two firings after 3's deepest stroke.
**The phone on the cam cover** (`52`): no once-per-cycle tick at 3's
place (H1's lifter form, against).

**The first drive on the new N80** (14/11, `51`) and **the second drive on
the new N80** (15/11, `52`): 3 swelled as on the old valve; the purge's
phases did not time the swell, here or on 15 older stops (`refuted.md`
C25).

**8h's plain idle and its loads** (15/11, `53`): ten minutes of plain idle
with no swell, then three swells with the loads; neither the rear probe
(036) nor the idle regulator (055) moves through a swell.

**The first stop on the new gasket** (17/11, `54`; injectors 2 and 3
swapped the same night): **the deficit stayed on 3** — not the injector
(`refuted.md` C29); **3's floor −8.6 % and its swell to −21.9 % as
before** — not the gasket (C28).

**The advance, the cold fast idle, a warm engine-off and a coast-down**
(17/11, the fourth research).
- **3 gains 1.2–1.4 times what the others gain from the governor's
  spark** (clear in a swell, borderline on the floor).
- **The cold fast idle keeps 3 level, and its end drops 3 within a
  minute** (−5.6 % against −15.4 %, 8 of 9 cold starts); *reasoned*: a
  mixture or dilution limit, not a fixed loss of compression.
- **A warm engine-off does not reset 3** (four restarts).
- **Nothing of 3's own after a coast-down.**

**The floor and the common part read apart** (17/11 evening).
- **The floor is a fixed amount at idle speed, not a share**: step 3 less
  2 is −6.8 to −8.3 rpm from b7 18 to 60; **the swell is the other kind**
  — a load removes it. (Its two readings, fuel short by a fixed amount or
  a deposit-slowed burn, have both fallen: *The spark series, cylinder by
  cylinder*, *Read*.)
- **The floor's level has not moved since 24/9** (−6.3 to −9.4 % but
  `58`); **what moved is the time spent on it** (0–20 % of warm windows
  before 3/11, 21–81 % since).
- **About two fifths of the common part's variance is the bus's own
  measurement** (1.7–1.8 rpm rms on the overrun): the engine's own about
  2.3–2.4 rpm rms, near 7 % of a stroke, early-flame variation on all
  four that an easy-burning gas cures.
- **The common part by cylinder**: 3 > 4 ≈ 1 > 2 at every capture
  (`cylinders-share.svg`).

**Every cylinder at 3's floor and in its swell** (18/11): against the mean
of 1, 2 and 4, **on the floor 3 −9.7, 4 −4.4, 1 +1.6, 2 +2.8 %; in the
swell 3 −25.1, 4 −2.6, 1 −0.2, 2 +2.7** — **only 3 swells**. **2 and 4
change places on 3's long floors**, over minutes (`47`, `49`; not
explained); 1 and 2 drift about 2.5 % against each other: part of the
common part.

**Before and after the canister and the new valve** (14/11): nothing in
the common part, the swell or the dips moved; 3's floor two points
shallower on `49`–`51`, back at −8.2 % on `52`.

**Every capture against every capture since 24/9** (29/11;
`tools/changecheck.py`): about sixty figures a capture in `captures.csv`,
each set against every earlier one and against the captures before the
last change in its own drive-to-drive noise; a change is read on the
prediction `plan.md` writes down before it (`predictions.csv`,
`changecheck.py score`).

![Every capture since 24/9](captures.svg)

**Before and after each repair, 24/9 to 26/11** (14/11, by hand;
`swellscan.py --floors`):

| | the grade | 3's weak per 1000 | the others' | the common part | floor, share |
|---|---|---|---|---|---|
| `19`, the old MAF | 113 | 25 | 14 | 3.28 | 10 % |
| `24`–`30`, the new MAF | 83 | 23 | 4.2 | 3.08 | 2 % |
| `31`, `32`, the NGK plugs and leads, the intake gasket | 65 | 12 | 3.2 | 2.84 | 15 % |
| `36`–`38`, `40`, the DFI can, the VW plugs and leads | 61–65 | 13–18 | 1.6–3.2 | 2.66–2.82 | 0 |
| `42`–`54`, the 44K tanks, the oil, the map, the hydrogen, the canister, the gasket | 61–67 | 7–19 | 2.0–3.7 | 2.72–3.09 | 24–58 % |
| `55`, the earth brushed, the probes' sockets | 55 | 10 | 1.4 | 2.83 | 50 % |

- **The idle moved twice, both times at a repair**: the MAF and the
  plugs, leads and intake gasket of 10/10 (cannot be told apart).
- **Since 12/10 the mean has not moved**; what moved is how the idle is
  made up.
- **The DFI can, the hydrogen**: a day's relief at most; **the 44K week**
  (23–27/10) cannot be read apart, but 014's share of combustions halved
  inside it and held. **No cleaner shows on the bus** beyond that.

**Each cylinder against the idle's 0.8 Hz swing, and how the weak strokes
follow each other** (11/11–14/11): 3 answers the swing no more than the
others; **a weak stroke comes in a spell of seconds on one cylinder** (the
same cylinder two to six cycles later 1.9–2.5 × as often weak).

**Why the idle got worse in October** (19/10, *reasoned*): the rise of
16–17/10 came with the cleaner and the hard driving, and passed.
### S2. An occasional puff from the exhaust

*Owner*, at idle, long-standing — before the exhaust work, the injectors and
the MAF. Much weaker than S14's bangs, and in the owner's reading the same
thing smaller: **a misfire's unburnt charge going off in the exhaust**. On
12/10 he heard the puffs **come with the dips** (by ear). It outlived the
resealed joint behind the converter (S6, closed), and 8z's lower gasket and
swapped injectors (17/11, `54`'s warm stop: heard as before, as 3's swell
was; S1, *The first stop on the new gasket*). Heard also 26/10 (a phone
recording, 48 s: no single stroke stands out; four moments where the
exhaust note weakens about 20 % and the speed dips 15–20 rpm, never
confirmed as the puffs) and 9/11 night (no capture).
**12/11 evening, about 17:20** (*owner*, at the tailpipe at `50`'s last
stop, 6p's phone beside it): **the first puff inside a capture**, in the
minute of cylinder 3's second swell at its deepest (S1, *The queue drive,
and what the ECU sees through a swell*). Read (S1, *The phone at the
tailpipe through a swell and a fall*): **every weak stroke on the bus is
a louder pulse at the tailpipe**, +15 to +22 % for a stroke 12 rpm down;
**the loudest pulse of the four minutes, +77 % at 17:19:48.9, came two
firings after cylinder 3's deepest stroke, −27 rpm** — the owner's
reading of S2, seen once. The puff he heard was this symptom (*owner*,
12/11 night); whether it was that very pulse he has not said.

**After a puff the idle calms** (*owner*, 10/12, on the drive home, no
capture; added to S2 and S1 at his decision): every time, for a few
seconds up to minutes. That stop's display photographs (16:41–16:54,
`display.csv`): 3 at −9.5 to −14.5 for ten minutes, **a swell to −22.5
at 16:51:17 and −26.0 at 16:51:37** (his report at 16:51), **−16.0 by
16:53:02 and −3.0 by 16:53:46**. **Read against the captures** (10/12,
*measured*; every warm, named, A/C-off standing idle since 24/9, `56`
out; 3's deepest strokes as the puff's stand-in; the script not kept):
**no calm after them** — 46 strokes of 22 rpm or more (18 captures) are
followed by a grade **4, 6 and 12 points rougher** than expected over
2–15, 15–60 and 60–120 s (ordinary weak strokes 3, 2, 5; random moments
0–3); inside a swell the deepest are followed by the same fall as any
moment of a swell. **So the bus does not show a deep stroke ending a
swell or calming the idle**; the calm he hears is a swell's ordinary end
(S1), which a puff comes near because both come at a swell's deepest
(*reasoned*). Untested: whether every puff is 3's deepest stroke — a
phone at the tailpipe beside a capture would tell.
**It all but went with the fuel maps** (*owner*, 21/12/2026): from
`fuel3` on 15/12, the first image to feed 3 more at the idle, S2 was
hardly heard — the last puffs on record before them are 10/12's. *Not
measured*: no phone at the tailpipe on the fuel images.
**21/12, set F's stop** (*owner*, at the car, `100`): **a puff from the
exhaust at 01:46, another at 01:49 — S2, no stronger than it was**
(*the owner's reading*, 21/12) — on the one stop with 3 underfed on
purpose (the factory's split at the idle) and **81 of the ECU's
misfires on 3**, 3.2 a minute (the base's stop 2). By the capture's
clock (its first frame 01:14:36) the ECU counted misfires on 3 at
01:46:01.5 and 01:46:03.2, and at 01:49:00.0 and 01:49:04.2 — but on
that stop it counted one every 16–20 s, so a count beside each puff
says nothing by itself; the minutes come from his messages, not from
an event the capture holds. No swell, so these puffs came off a static
deficit with frequent misfires, not off a swell's deepest strokes.
**So S2 answers 3's fuel**: gone with 3 fed, back the evening 3 was
underfed to the factory's split, and with no swell under it
(*reasoned*, on the owner's two readings: the dose takes the puff
away and gives it back; the swell is not needed for it). That moves
S2 off the swell (S1) and onto 3's static deficit — the columns of
the fit tables read so (*The idle's candidates, ranked*). **"Underfed"
is against what 3 needs, not against 2** (21/12, S1, *The mixture by
cylinder, from the front probe*): on that stop the front probe has 3's
gas level with 2's or a per cent richer, and each weak stroke leaves a
lean dip at the probe 0.4 s on — the unburnt charge a puff is made of
passing it (*reasoned*; 3's own 145 weak strokes there, −80 mV).

### S3. Misfires counted by the ECU at idle

*Condensed 2/12/2026 at the owner's request; every session's counts and
tables as they stood are in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md),
under the same headings.*

**VCDS group 014**, 12–120 against VW's 0–5, on every drive since it was
first logged. No code is stored as a rule (P0300 only above 2 % over 1000
revolutions, `vcds.md`); **P0300 with P0303 was stored twice with no
cut** (12/11 night and 16/11, the lamp not lit), and P0304 with P0172 in
an old scan of 5/2019 (`vehicle-history.md`). On this car the lamp has
come on the drive after a static code and not for a sporadic one
(*owner*, 22/11). **P0300 with P0302 stored on 16/12** (`loop1`'s fault
memory, 35-00, on the morning's drives on `fuel134-adv8`, the lamp not
lit; **not stored on `alt1`**, 110 minutes with a 57-minute stop in
which 2 took 69 of 014's 91 rises): **the first cylinder-2 code on
record — the map's, not a new symptom** (*the owner's decision*: 2 the
one cylinder left at 128, S1, *`loop1` on the same image*). *Not
known*: whether 014's recognition gate reads `A6` or the displayed load
256 × `A6` / D; if the latter, the altitude factor `C00D` (D about 117
on `81`, 95–99 on `loop1`; `plan.md` Part 2 at 27bb6c3, *Where the idle sits on the gain maps*)
moves the recognition's coverage between days (A005.1's 43 % on `81`).

**When S3 closes** (*the owner's decision*, 12/11; **S1 closes with it**
since 26/11 night): **014 at 0 at a warm idle in the everyday state, on
three drives on different days, after the adaptations have settled**,
oil 95–100 °C, the whole idle long; not one rise on any cylinder. The
counter steps in twelves, so zero is the only reading inside VW's
specification. **Each of the three with the air mass meter's state
written beside it** (*the owner*, 9/12: `changecheck.py`'s `wot_b7`,
b7 at full throttle brought to 4,500 rpm — high from 180, low under
174): 014 counts a weak stroke of 3's about twice as readily in the low
state (*Against the air mass meter's state*, below), so a zero counts
only on a drive whose state is known, which takes a few pulls in 3rd or
4th, and the state is said with it. **Only the minutes after the first
count are 014's reading**, and a drive that never counts is no zero
(*When it starts counting*, below).

**The roughness under the last tooth's law** (25/12, release 12, `135`; *measured* on
the ECU's own frame, scratch scripts; the order's blocks, their first 5 s left out,
546 s on release 11's idle and 551 s on `tooth48`, then 1,158 s on the law with the
trim running). **The crank runs calmer under the law and the ECU's roughness reads
rougher**:

| | release 11's idle | `tooth48`, the trim held | `tooth48`, the trim running |
|---|---|---|---|
| the roughness's scatter, units, cylinders 1 / 2 / 3 / 4 | 0.85 / 0.89 / 0.78 / 0.80 | 0.97 / 1.09 / 0.93 / 0.95 | 0.97 / 1.01 / 0.95 / 1.02 |
| its mean | +0.22 / +0.39 / −0.46 / −0.13 | −0.18 / +0.71 / −0.38 / −0.12 | −0.15 / +0.16 / −0.13 / +0.14 |
| evaluations over 3 units, a 1,000 | 5.5 / 7.4 / 1.1 / 1.4 | 5.7 / 25.9 / 1.4 / 2.2 | 4.8 / 6.6 / 1.3 / 7.0 |
| misfires counted | 3 / 5 / 0 / 0 | 1 / 15 / 0 / 0 | 6 / 3 / 0 / 5 |
| a minute | 0.88 | 1.74 | 0.73 |

- **The scatter is 19 % larger on every cylinder, the four level or not** (0.83 → 0.99
  with each cylinder's own mean off). *Reasoned*: the roughness is made of the
  differences of seven segment times (`../../ecu/README.md`, *Misfire detection*) — how
  sharply the speed turns; under the law a weak stroke is answered at once, the fall
  no longer runs on (S1, *The last tooth read on the car*), and the turn behind it is
  sharper though the fall is shallower. The crank's own second difference 3.22 → 3.34
  rpm, its first 2.93 → 2.52.
- **A weak cylinder reads weaker, the one that fires after it smoother**: 2, lean
  while the trim waited (130 / 127 / 136 / 135, its level −7 %), went from +0.39 to
  +0.71 and 1 behind it from +0.22 to −0.18 — the cylinder after a weak one gets the
  earlier spark every time. Hence 2's fifteen counts.
- **The trim, which levels those means, so goes elsewhere under the law**: 131 /
  130 / 135 / 132 nineteen minutes on — nine steps, the last two in the stop's last
  five minutes, so not yet at rest —, 2 three steps richer, and the means at their
  targets (1 and 3 0.29 under 2 and 4). The counts then 0.73 a minute.
- **No fewer misfires are counted under the law** — the desk's replay had said three
  to five times fewer (`../../ecu/README.md`, *The last tooth — why*) — **and the
  counts on either side of release 12's write are not one yardstick**: the ECU's own
  (0x6B4), 014, the display's DrvMisfIdle, Rough1–4, DrvWeakCyl and DrvWeakBy. *Reasoned*:
  for the same burns the count is the same or somewhat higher; a burn that fails
  altogether counts as before.
- **With the four not level it counts more** (25/12, `136`): 2.35 a minute over the
  protocol's stop, 5.9 on 2 alone while `138`'s order held it lean.
- **With the four held inside the trim's room it counts fewer** (26/12, release 13,
  the same law): 1.14 a minute over `140`'s warm stop, 0.80 and 0.71 on the two stops
  after it; 12 % of `140`'s on 3. The first cold start on the earlier injection counted
  none in nine minutes (S1, *Release 13's stop*). With the car moving 8 on `140`, six
  of them within 0.6 s of a turn of the closed throttle's flag, as before.
- ⚠ **S3's closing rule reads 014**, which counts on this roughness: under the law the
  same engine stands a little further from a zero. The rule is the owner's.

**What is left at the idle on release 13 — taken apart** (27/12 night, *the owner's*
request: all the symptoms read anew, S1 and S3 first, with the simulators; `140`–`142`,
81 minutes of warm standing idle, 71 counts of the ECU; `lab/strokes.py`'s tables,
`tools/loadstep.py`, `tools/misfthreshold.py`, the original's listing and the desk,
scratch scripts; *measured* unless marked).

- **The counts come at random, and go with nothing the ECU does.** In windows of 30 s
  their variance over their mean is 0.90, 0.82 and 0.99 on the three stops, a plain
  chance's 1 (release 12's three: 1.22, 1.34, 1.42). A minute of warm idle with the
  fan off: with the tank's venting shut 1.08, opened to a fifth 1.17, wider 0.91; by
  fifths of the idle regulator 0.86, 1.40, 1.07, 1.11, 0.60; by quarters of the load
  0.71, 1.30, 1.42, 0.80; in a stop's first minute 1.00, its second and third 0.88,
  to the seventh 0.87, to the fifteenth 1.08, to the twenty-fifth 1.04. Fan on or
  off: with the lambda controller on its lean side 0.74, on its rich 0.98 — **the
  lean half's surplus is gone** with the jump of 8 (release 12: 3.78 and 2.58). Only
  the air under the bonnet still tells: 1.23 with the intake air under 30 °C, 0.90 at
  30 to 50, 0.79 over 50.
- **The electrical load takes four fifths of them.** With the radiator fan off **1.04
  a minute** (66 in 63.7 minutes), with it on **0.22** (3 in 13.9); the same windows
  moved by 30 and 45 s read 1.07 and 1.07 for 0.85 and 0.79. Evaluations of 4 units
  and over 0.71 → 0.13 a thousand, the roughness's scatter 1.00 → 0.85 of a unit.
  By `loadstep.py`, 45 runs of the fan: a stroke's scatter **× 0.857 ± 0.008**,
  `IdleHealth` **23.6 → 15.4**, the falls over 8 rpm 2.22 → 0.69 a thousand (S1, *The
  electrical load*). It was 1.32 → 0.80 a minute on `94`–`132` and 3.58 → 1.51 on
  release 12: **as the images took the other parts away, what the load takes became
  most of what is left.** With a load on at all times this image would count some 0.2
  a minute — five in a stop of the protocol, **and not nought**.
- **By cylinder, 1 / 2 / 3 / 4: 30 / 24 / 5 / 12 counts**, the crank's own strokes 8
  rpm and more under their forecast 2.95 / 2.03 / 0.95 / 1.11 a thousand, the bytes
  131 / 128 / 139 / 131. **3, the cylinder this file is about, is the calmest of the
  four at seven per cent more fuel than the others' mean; what is counted is 1's and
  2's.** Another four would not mend it: by the fuel's own fit (`cylfuel.py model`: a
  per cent of fuel takes 18 / 38 / 40 / 22 % of a cylinder's weak strokes) the best
  four, 1 and 2 some 1.2 and 1.9 % richer for 3 and 4 some 1.2 and 1.8 % leaner, would
  count 13 % fewer, less than a stop's own scatter (*reasoned*). **That the counts
  are 1's and 2's now stays a note here, no symptom of its own** (*the owner*, 27/12).
- **The threshold is 4 units flat** (`misfthreshold.py`, `140`, `A6` 24–31): 20 of 20
  evaluations of 4 units counted, 4 of 4 of 5, none of 153 of 3 — the second level
  (× 0.45 while the engine shakes) is never in force at the warm idle.
- **What the roughness is, exactly, and what the last tooth's law does to it**
  (`../../ecu/README.md`, *Misfire detection*, *The roughness itself*: the listing, and
  held at the desk to 0.6 of a word). A stroke's reading is its segment's time less
  the one before, less a quarter of what the segment two after has over the one two
  before; a segment the 180° from 42° after a dead centre. **A fall that stays reads
  three quarters of itself, one made good by the next two strokes all of it** — and
  to make it good at once is what the law is for. On the car, each evaluation set on
  its own stroke (in the tables it shows eight half turns later), fan off:

  | | release 11's idle (`120`–`132`) | the law, release 12 (`136`, `137`) | release 13 |
  |---|---|---|---|
  | strokes 8 rpm under their forecast, a 1,000, cylinders 1 / 2 / 3 / 4 | 6.2 / 7.5 / 5.6 / 3.9 | 5.6 / 3.8 / 4.9 / 3.2 | 3.0 / 2.2 / 0.6 / 1.1 |
  | of those, read 3 units and more over the cylinder's mean | 30 / 33 / 38 / 38 % | 66 / 32 / 63 / 65 % | 68 / 46 / 62 / 48 % |
  | evaluations 3 units over the mean, a 1,000 | 4.4 / 5.1 / 3.7 / 3.5 | 12.6 / 6.0 / 9.3 / 6.1 | 8.8 / 6.3 / 2.9 / 2.7 |
  | all four, the fan on too: the scatter about the mean, units | 0.87 | 1.03 | 0.96 |
  | … 4 units over the mean, a 1,000 | 0.66 | 1.27 | 0.59 |

  **Under the law a deep stroke is read over the line about twice as readily** — a
  third of them before, a half to two thirds since — **so fewer deep strokes are no
  fewer counts** (*The roughness under the last tooth's law*, above, had it as
  *reasoned*: "the turn behind a fall is sharper"; it is the formula's trend). On
  release 13 the deep strokes are a third of release 11's, and what is read over the
  line is back where it was on 3 and 4, and still twice it on 1.
- **A weaker law would not buy the counts back** (*modelled*; `tools/idletwin.py`, which
  reads its own crank by the ECU's formula since this day): at 32 / 48 / 64 µs a rpm the
  roughness's scatter + 8 / + 13 / + 19 % and the evaluations four units over the mean
  × 1.19 / 1.25 / 1.27 of release 11's, for steps 11 / 14 / 16 % smaller. From 48 to 32
  a twentieth fewer counted for a fifth of the calm; the twin has two thirds of the
  car's price (+ 19 %, and nearly twice the evaluations four over on release 12), so
  the car's own saving would be under a tenth. `tooth32` stays what it was, a setting
  with no reason to try it.
- **So, at the warm idle, S3 stands on two things no map holds** (*reasoned*): the
  torque that goes with the alternator's load (S1; `../proposals.md` A8, the film of
  the tensioner in `plan.md`), four fifths of the counts; and under it burns that fall
  short at random on 1 and 2, a fifth, which the fuel, the spark's place, the swing,
  the venting and the injection's end have each been tried on. **Nothing found in the
  ECU that would take either without touching the detection**, which is no cure (*the
  owner*, 27/12).

**The misfires counted while driving** (25/12, *the owner's* question: could the
last tooth in the spark help in driving too — the misfires, the knock; every capture
with the ECU's frame, `90`–`134`, 46 of them, 355 minutes with the car moving;
*measured*, a scratch script on `closedflag.py`'s rows and `misfthreshold.rises()`).
**148 counts, 0.42 a minute, and they are the pedal's:**

| where | counts | cylinders 1 / 2 / 3 / 4 | |
|---|---|---|---|
| within 1 s after the closed throttle's flag turned on (the pedal let go) | 91 | 27 / 5 / 5 / 54 | 0.18 s after it at the median, 70 of them within 0.3 s; 2,065–2,250 rpm, `A6` 35 |
| within 1 s after it turned off | 19 | 5 / 0 / 3 / 11 | |
| the pedal up, later (coasting, a crawl) | 20 | 12 / 3 / 2 / 3 | 970–1,390 rpm |
| a steady open pedal | 18 | 2 / 0 / 1 / 15 | 1,860–2,400 rpm, `A6` 33–49 but one; one in 20 minutes |

- **Three of four follow a turn of the flag within a second**: 1.6 a minute of such
  seconds for 0.13 elsewhere; two counts a hundred releases. **87 % are 1's and 4's**,
  the pair behind the wheel's gap. **Eight of the 148 came under 1,024 rpm**, where the
  last tooth's law works.
- **The steady pedal's are 4's at a light load** — 11 in the 315 minutes before
  release 11 and 3 in `132`'s 26, none in `134`'s 13 (`plan.md`, *Release 13*).
- **What a law on the crank's speed could do with them** (*reasoned*, and *measured*
  where it says): nothing. It does not make a burn — it gives the next strokes more
  after a weak one, which is what the standing idle wants, where the speed is the
  engine's alone and the spark stands far after its best (*general*), a degree of it
  worth torque. In gear the steps from
  stroke to stroke are 0.10–0.17 % of the speed for the idle's 0.38 (`120`, `132`,
  `116`, `drivescan.py`'s windows), and a step goes with the one two before as well
  (+0.26 to +0.30; at the idle +0.02): the speed there moves slowly, with the
  driveline, not stroke by stroke. At a release the fall of the speed is what the
  driver asked for, and a spark that answered it would hold against him.
- **The crawl with the pedal up, under 1,024 rpm, has the law already** (the
  stabiliser comes on there as at a standstill): on `134` the speed shook by 11.6 rpm
  about its second's mean there (25 s), inside the 9.1–18.6 of the twenty drives
  before. Nothing seen of it in S30. `136` and `137` by a scratch script of another
  measure, 24.6 and 15.3 rpm beside 23.1 on `120`, 30.3 on `132` and 14.1 on `134`:
  nothing there either.
- **The knock**: `../proposals.md`, *Declined* — the law gives spark to a slowing
  crank, a knock wants it taken; at full throttle the spark is set by angle off single
  teeth already, and a step of it is 0.1–0.6 % of torque.

- **Only at idle, and that is the car.** Detection switches off below
  about 20 % load (22–25 % at 1,400–3,000 rpm, 27–30 % above) and while
  speed falls faster than about 100 rpm/s; driving, new counts are rare
  and just above the cut-off (not the pedal's; `refuted.md` D6). The odd
  values (13, 15, 16 …) are **one misfire at a higher speed** — the
  weight grows with engine speed — or one caught where detection
  switches off at a lift.
- **Off the idle on the frame — the lift's, and 1's and 4's** (22/12,
  *the owner's request*: the misfires through the whole drive, not the
  idle alone; *measured*: `misfthreshold.py` pooled over `97`–`99`,
  `101`–`103`, `107` and `109`, and every count on those and `100` with
  the pedal, the fuel and the gear round it by a scratch script on
  `misfthreshold.rises()`, not kept). Of 293 counts on the nine drives
  229 came at a warm standing idle (1 64, 2 13, 3 106, 4 46) and **64
  with the car moving: 1 25, 2 4, 3 12, 4 23. Not one at `A6` 48 or
  over**: warm and under load the frame caught 7,845 evaluations of 2
  units and more — to 12 at full throttle — and none was counted
  (the threshold grows with the load). Of the 64, **30 came within 1.2 s
  of the pedal's release** in gear, at 1,800–2,900 rpm, `A6` falling
  through about 30–42 and the fuel still injected (20–25 µl a
  revolution; the cut, where it came, a second on), 21 with the pedal
  lightly on or back within a second, eleven with the engine drawn down
  to 800–930 rpm in gear (eight of them on `100`, set F, seven cylinder
  3's: the idle's own), two others. **Outside `100`, 1 and 4 hold 47 of
  53** — the pair the roughness reads over nought with nothing burning
  (S4, *The whole range on the frame*: +0.6 to +0.8 of a unit at
  2,000–2,500 rpm), against a threshold of 4 to 5 at that load and a
  stroke's scatter of 1.1–1.2 (0.6–0.75 at `A6` 40–90). *Reasoned*: off
  the idle the count is the detection's margin at the load gate while
  the torque turns over, nearer on 1 and 4 by the wheel's pair — not the
  fuel's pair (off the idle these images feed 3 and 4) — and no cylinder
  fails under load. **The display's `DrvMisf` is the idle's**, four
  counts in five (`../proposals.md` C25).
- **The same 64 against the closed throttle's flag** (22/12 evening,
  *the owner*: could the counts off the idle be the jerk; scratch
  scripts then, `tools/closedflag.py` since — 34 of the 52 over 900 rpm
  by it: 0x280's throttle byte at its floor is the flag,
  0x6B1's ignition byte and plate beside it; `refuted.md` D19, *The closed
  throttle's flag at a held pedal*). **35 of the 64 follow a flip of
  the flag within 0.6 s, 24 of them inside a run of flips** with the
  pedal held and the plate still (`98` at 650–652 s: three counts in
  two seconds at 2,230 rpm in 3rd, the plate at 11.3° throughout, the
  spark 14.25 / 27.0 / 14.25 / 27.0°); the other eleven after a real
  release — four of them a hard lift from `A6` 66–110, the roughness
  16 to 26 units, the only counts over 9. **Eleven at 800–930 rpm in
  gear** (above) and the rest, 18 or so — most moving off or drawn
  along at 1,000–1,450 rpm in 1st and 2nd with the flag set (the spark
  9.75–12.75°, the roughness 4.0 to 5.2), a few at a steady pedal. **The reading above
  corrected**: the wheel's pair is not what brings 1 and 4 to the
  threshold — with the fuel on it is +0.25 to +0.36 of a unit at these
  speeds, the correction applied (S4, *The pair's term*, *by the
  code*); what does was read as **the spark's step of 11 to 13° at the flip** (upheld in the main, below), a
  stroke's work gone and back between two firings at a load where the
  threshold is 4 to 5. *Not explained*: why 1 and 4. **A count here is
  a real step in the engine's work, and no misfire.**
  **Corrected on `115`** (22/12 night, release 7: the flag turning as
  before and the spark not stepping with it): **21 counts with the car
  moving, 19 within 0.6 s after a flip, where two or fewer were
  predicted — the spark's step is not what brings them.** *Measured*
  over the load and speed they come at (`A6` 28–42, 1,450–2,500 rpm):
  within 0.6 s of a flip **3.0 a minute on `115`** (19 in 6.3 min),
  **3.7 on the nine drives with the step** (28 in 7.6); away from a flip
  0.7 (1 in 1.5) and 1.6 (8 in 4.9). `115` has the most of them because
  it was driven at a light held pedal, as asked — more of such driving
  than on the other nine's best four together. At the counts nothing the
  ECU commands moves: the spark, the load and the fuel stand, no fuel
  cut within a second. On 1 nine, on 4 ten, on 3 and 2 one each. What
  the cause is is open: something of a pedal at that place that is not
  the spark — the lever on the actuator's rod, the plate's own small
  moves — or the detection's margin there (*reasoned*, neither shown);
  how it was looked for is below.
  **Read again at the desk** (23/12, the same ten captures and the
  original's listing; scratch scripts): *this said "the spark's step is
  not what brings them"; it brought most of what they were made of.*
  *Measured*, warm, moving, 1,450–2,500 rpm, `A6` 31–42, with the flag
  set or within 0.6 s of a turn, a minute of detection running:

  | | roughness over the threshold | by cylinder 1 / 2 / 3 / 4 | counted |
  |---|---|---|---|
  | the nine drives, 4.4 min | **15.1 a minute** | 26 / 2 / 7 / 31 | 6.6 ± 1.2 |
  | `115`, 4.5 min | **4.0 a minute** | 7 / 1 / 1 / 9 | 4.2 ± 1.0 |

  and with the flag clear for longer 0.7 a minute (two in 2.7 min; none
  in `115`'s half minute). **Three quarters of them went with the
  step.** Why: the engine speed's shake at a steady load, over 0.6 s and
  the wheel's pair averaged out, was 32 rpm peak to peak at the median
  in the nine drives' chatter for 15 with the flag clear, and is 13 for
  13 on `115` — **the step shook the car on its driveline, and the shake
  read as roughness**. That the counts fell less than what they are made
  of (a third, hardly past the drives' scatter): on the nine drives the
  ECU counted 25 of 68, on `115` 14 of 18. *Reasoned*: detection steps
  aside while the engine speed or the load jumps (`../../ecu/README.md`,
  *Misfire detection*), which the shake did for it; not shown.
  **What is left, 4 a minute, and mostly on 1 and 4: real weak strokes,
  at the lean end of the lambda loop's swing, at a light load** (23/12,
  asked by the owner; the same ten captures; scratch scripts). *This said
  "stands on the flag's state", and its cause not found.*
  - **The loop.** The controller's half cycle there is 0.44 s, its jump
    about 3 %. On `115`, by the time since the jump (no fuel cut in the
    1.5 s before): **13 of the 18 evaluations over the threshold came in
    the 0.24 s after the jump back to rich, 12.8 a thousand, and 5 in all
    the rest, 1.9 a thousand** (p 0.0001) — a stroke fuelled at the end
    of the lean half is burnt, evaluated and sent 0.1 to 0.2 s later.
    With the milder spikes in, on 1 and 4 (2.3 units over the cylinder's
    own middle), the same, and never as uneven in 200 draws with the loop
    displaced by 3 to 40 s. The nine drives before: 17.7 against 8.8 a
    thousand (p 0.007), the spark's step over it. The front probe (`115`,
    0x6B3) stands 0.18 V lower 0.1 s after such a stroke, and again a
    second before and after it: the loop's phase, not the stroke's own
    oxygen alone.
  - **The load.** The lower, the more: on `115`, flag set, 1 / 2 / 3 / 4
    16.4 / 2.0 / 7.9 / 11.8 a thousand at `A6` 29–32, 10.3 / 0 / 2.2 /
    3.8 at 32–35. **The switch itself adds nothing that shows**: at the
    same load the flag set against clear for longer ×1.04 on `115` (40
    of 2,220, 10 of 661: a half to a doubling is not excluded); on the
    nine drives ×6, where the switch still changed the spark.
  - **Not the measuring**: with the fuel cut in force (19,110
    evaluations at 1,450–3,500 rpm, nothing burning) such spikes all but vanish, under one a
    thousand on every cylinder, and the four scatter alike.
  - **Why 1 and 4.** *In part the crank wheel's pair*: with nothing
    burning it lifts 1 and 4 by 0.6 to 0.8 of a unit below 2,500 rpm and
    lowers 2 and 3 by as much; with the fuel on 1 and 4 stand half a unit nearer the
    threshold. The middles levelled, `115`'s 7 / 1 / 1 / 9 are 5 / 1 / 1
    / 7, the nine's 27 / 2 / 7 / 32 are 23 / 3 / 8 / 22. *The milder ones
    are 3's as well*: over its own middle by 2.3 units 8.4 / 0.4 / 4.8 /
    4.8 a thousand — **2 is the one that burns evenly there**. *Not
    explained*: why the strongest fall on 1 and 4. **Not their common
    ignition coil**: a spike on 1 and one on 4 come within 0.4 s of each
    other no oftener than any other two cylinders' (these ten captures and `90`,
    `91`, `94`: ×2.8 what chance gives, the others ×3.4 to ×5.5).
  - *Ruled out before*: each cylinder's own spark (0x280's b4 − b1 moved
    a bit or more in 13 % of `115`'s evaluations at a spike, 10 % at the
    others; the knock control's retard nought on all four with the switch
    closed on `98`, `102` and `115`, the three looked at); the plate
    (still within half a degree); the fuel factor's map, which feeds 1 as
    2 and 4 as 3 there. *Not ruled out*: what a cylinder is fed beyond
    that factor, since no frame carries it.
  - **On release 9** (`116`, 23/12 night; the same scripts, which give
    `115`'s figures again). Flag set or just turned, `A6` 31–42: **2.9
    counts a minute** (9 in 3.1 min: 0 / 1 / 1 / 7) for 3.9, what is
    over the threshold 2.9 for 3.5 — **not moved by the cut, as
    predicted**. **The lean end is not repeated for the strong ones:
    three of nine in the 0.24 s after the jump** (24 % of the
    evaluations stand there), where most were expected; the milder
    spikes still gather there, 8.0 a thousand for 4.4 (36 of 98, never
    in 400 draws with the loop displaced), less than on `115` (10.5 for
    3.0). So the swing is a part of it, and how large a part of the
    counted ones is open. **The switch against a touch over it, at one
    load**: the drive gave little of it, since the switch turns where
    the load is 31 to 35 and over it the load is higher. At `A6` 33–38
    the milder spikes 7.6 a thousand at the switch and 3.2 over it (53
    of 6,936, 8 of 2,484), the counts three and one: **alike was
    expected, and this leans the other way**; levelled for the load
    inside that band 8 where 14 would be alike — not settled.
  - **What could be done**: a smaller swing of the loop at a light load,
    as the idle has had since `85` (was `../proposals.md` C35, closed by the owner 24/12). No fault, and
    nothing he feels is tied to it.
- **The counts by what the car is doing** (24/12; the ECU's own, warm, on 22
  captures of `94`–`132`; *measured*, scratch scripts):

  | | a thousand firings | counted on 1 / 2 / 3 / 4 |
  |---|---|---|
  | standing at the idle, 316 min | 0.72 ± 0.13 (1.15 a minute) | 91 / 56 / 142 / 74 |
  | **the pedal shut in gear, the fuel on** | **1.29 ± 0.13** (4.63 a minute) | 26 / 3 / 6 / 54 |
  | three seconds after the fuel's return at a shut pedal | 2.0 ± 0.7 | 6 / 2 / 1 / 3 |
  | the pedal taken up from shut | 0.21 ± 0.05 | 7 / 0 / 2 / 6 |
  | a steady load, `A6` 30–60 | 0.034 ± 0.009 | 0 / 0 / 1 / 11 |
  | the same, 60–100, and over 100 | 0.015, and none | |

  Of the 89 at a shut pedal 59 came within 0.3 s of the closing. The chatter of
  a light held pedal brought 54 counts in 3,011 closings, a pedal let go with
  the gear kept 39 in 1,049. **Some of the standing idle's counts may be no
  misfires** (*reasoned*): with the radiator fan on the ECU counts two fifths
  fewer, and the strokes 8 rpm and more under their forecast leave two fifths
  less unburnt mixture at the front probe with it off than with it on (two to two
  and a half errors; S1, *The electrical load*; *this said that about half of them
  left none*). **On every stroke, 25/12**: the probe answers what a stroke misses
  its forecast by with 0.637 ± 0.024 as much with the fan off as with it on, in 20
  of 21 captures, and one tooth at the mark calms as the half turn does — the
  motion the ECU counts on is real, and a part of it leaves no trace of a weak
  burn. How large a share, and on which cylinder, is *not known*.
- **A stroke lost at a quick closing** (24/12; 799 closings in gear, 40 °C and
  up, on every capture with the ECU's frames; *measured*, "lost" being one
  cylinder's roughness 8 units and more over its own middle; scratch scripts).
  The pedal let go quickly from 2,000 rpm and over, `A6` falling by ten and
  more in the first tenth of a second: **125 of 387, 32 %, lose one stroke**, 62
  ms after the flag. None in the 0.3 s before, 2 of 32 from under 2,000 rpm, some
  2 % at a gentler closing. The crank gives up 24 to 28 rpm in it, a whole
  stroke's work; that it did not burn is suggested by the probe (leaner after it
  by 2.3 standard errors), not shown. On every image alike, so *reasoned* the
  factory's own; 24 / 27 / 14 / 37 on 1 / 2 / 3 / 4 of the 102 warm ones. **Not
  shown to be felt**, and not the jerk at a release (S31). **A note here and no
  symptom of its own** (*the owner*, 24/12/2026).
  - **Refuted as its cause: the mixture thinned** by the transient fuel taken
    back too fast. The lambda loop stands at a random place in its swing as the
    foot lifts, and the lost strokes do not follow it (382 closings: −0.009 ±
    0.046 a per cent, for the −0.37 it would take). **Nor the ECU's schedule**: at
    the desk no pulse and no spark is missing, doubled or out of order through
    such a closing.
  - The more torque is let go, the more often — of thirteen things looked at,
    none strong enough for that many. The cause is *not known*.
- **The events are the S1 dips** (`tools/s3align.py`): half of 014's rises
  sit on a dip in the 1.5 s before (22 % by chance). **Whether it counts
  is decided by the load** (`refuted.md` C19): the A/C silences it, partly
  by the detector's own threshold.
- **What the number is** (5/11; `vcds.md`): **the misfires counted in the
  current window of 200 crank revolutions, times a weight**, reset at the
  window's end — about 15 s at idle; the weight 12 per misfire at idle
  below about 34 % load, 13 above. So **12 is one misfire in the last ~15
  s**, the usual 12–48 one to four in 400 combustions (0.25–1 %). Only
  its rises are read (`MISF_WEIGHT`), never its level. **The code has
  it so** (18/12; `ecu/README.md`, *The misfire code's cells*): 014.3
  is `CC18`, to which every counted misfire adds a map's value, cleared
  after 100 evaluations — 200 crank revolutions; **and beside it a
  plain count for each cylinder** (`CC06` …, cleared every 1,000
  revolutions), which VCDS does not show on this car (015 and 016 are
  not answered) and the ECU's own frame carries (0x6B0's page 3; with
  the engine running from `…-wot3-tel2` on, `90`; `ecuframe.py`).
- **What it costs the converter** (*reasoned*): a misfire rate f heats it
  by about f × 2,500 K — **this car's idle 6–25 K, 33 K at the worst
  minute**, against the hundreds that melt a substrate. Not limited for
  the converter (*the owner*, 6/11).
- **What it counts** (5/11): **one stroke's loss against the one before**,
  a threshold of about 19 rpm at 28 % load rising 0.33 rpm per % of
  load; isolated weak strokes are counted, clusters and sags mostly not.
  **After a reset it may not count at all** — the detector's state, not
  the engine (`refuted.md` C19; *Misfire detection in the code*, below):
  `42`; fresh adaptations 17/11; **5/12** (the battery out 4/12) zero the
  whole session while the display's `Misfires` read 8–13 a minute;
  **10/12** (`66`, the ECU unplugged) zero at every standing idle, 34
  minutes, `aktivováno`, 3 at −8 to −23 % — off idle six counts, among
  them **84 in five seconds at a steady 42 km/h, 2,080 rpm, b7 31–37**,
  no stroke 15 rpm down on the bus: not named, watched. None of these is
  a reading for *When S3 closes*.
- **When it starts counting** (15/12 evening, *the owner's question*):
  on `80` **014 read zero for the first 72 minutes**, then 61 rises in
  28, the bus's weak strokes 3.5 per 1000 before and 3.2 after — the
  detector's silence. Within about 10 minutes of the start on most
  captures; **later** on `43`, `47`, `49`, `54`, `67`, `70`, `71` (50
  min), `74`, `75`, `78`–`81`; **never at idle** on `42`, `66`, `77`.
  Neither a long overrun nor a restart turns it on; **a flash or an
  unplugged ECU makes a late start likely, not certain** (`72`, `73`,
  `76` counted within six minutes) — the crank wheel's adaptation, read
  in the code since.
- **`80` by the meter's state** (high): 2.1 misfires a minute standing,
  1.1 moving; `79` (high) 1.8 and 1.2 — inside the high state's
  long-stop range (1.0–1.9) or just above it.
- **`81` in the low state** (`LLLLLLLL`, b7 160): **4.07 misfires a
  minute at the warm stop over the time recognition was on** — **on for
  only 43 % of the warm idle** (`changecheck.py`'s `cover014`; A005.1;
  `82` 56 %, on more as the load rose), against 1.85 on `79` and 2.1 on
  `80` with it on throughout. The rate is the ECU's own sample of the
  stop — neither extrapolated nor read as zero for the rest. Against
  `79`/`80` it is the low state's long-stop figure (4.5 against 1.4),
  with **the load lower** (25.4 % against 27.3, the spark's: a lower
  threshold), as `plan.md` Part 2 reckoned ("not lower, possibly
  higher"); which of the two made it one drive does not tell.
- **The depth of a weak stroke and whether 014 counts it** (*the
  owner's question*, 15/12 night). Every pair of 014 samples on the
  long warm stop to 5 s before the padded cut mask (recognition on at
  both, at most 2.5 s apart, 600–1,000 rpm, the count not falling, five
  strokes or more), the deepest stroke on the bus in
  `cylscan.misfires_014()`'s window (A005.1):

  | | intervals | above −8 rpm | −8…−12 | −12…−18 | −18…−25 |
  |---|---|---|---|---|---|
  | `79` | 1,890 | 2/977 (0.2 %) | 21/740 (2.8 %) | 28/166 (17 %) | 5/7 |
  | `80` | 1,681 | 2/864 (0.2 %) | 20/667 (3.0 %) | 32/138 (23 %) | 5/12 |
  | `81` | 705 | 3/394 (0.8 %) | 13/238 (5.5 %) | 25/68 (37 %) | 4/5 |

  **The chance of a rise climbs steeply with depth on all three** (minute
  by minute r 0.64, 0.48, 0.70). **So it is depth that 014 counts** —
  but not depth alone: most strokes of −12…−18 rpm go uncounted, and
  `81` counted about twice as often there (its lower load and the low
  state). *Reasoned*: 014, `IdleHealth` and the seat's "strong jolts"
  read one thing from three sides; the slow swing is none of them
  (*owner*: it does not matter in the seat).
- **What 014 counts, by cylinder** (12/11; `tools/cylscan.py --vcds`):
  each rise put to the cylinder of the weakest stroke before it.
  **014's count at idle is cylinder 3's misfires, with 4's beside them
  until the leads of 10–21/10, and 1 and 2 next to never.**
  Against chance (the same pick 5 s before and after each rise; repeated 14/12
  at ±3–11 s over every capture since `42`): `42`–`66` **86 % against
  52 %**, `70`–`75` **85 against 51 %** — a lean on 3 of some 35 points
  over what the pick gives anyway, not a share of misfires: how many of
  014's counts are 3's own is *not known* from the bus and 014 alone.
  **`share014`, frozen at the last capture on the factory fuel mask
  (18/12, *the owner*): the 30 days to 14/12 (`52`–`75`): 3 85, 4 10, 1
  4, 2 1 %** of 20,856 counts. From `76` the per-cylinder fuel factor
  feeds 3 and masks the fault the share is quoted to show, so the
  fuel images' rises are read capture by capture, not pooled: the 30
  days to 17/12 over them (`55`–`87`) gave 3 69, 4 15, 1 9, 2 8 % of
  26,460, `76`'s and `78`'s named by the camshaft's mark (`76` 4 1,752
  of 2,292, `78` 1 1,020 of 1,116); before the mark named them, A011.1,
  3 79, 4 9, 1 4, 2 7 % of 22,764.
  By capture since the fuel factor (S1, *The fuel factor series, read by pair*),
  the rises at the stop:
  - **`79`** (`fuel134`, named by the cut of 4): **3 32, 2 21, 4 4, 1 1**
    of 58, 1.9 a minute; **`81`** (`fuel134-adv8`): **3 30, 2 16, 1 1, 4
    1** of 48, 4.1 a minute of recognition.
  - **`82`** (`alt1`): **2 69, 3 18, 4 4, 1 none** of 91, **3.1 a minute
    over the 56 % of the stop recognition was on** — **the first stop
    where 2 takes most of them**, as the bus puts the weakness on 2 (S1,
    *`alt1` read*). Off the standing idle (A008.3): 1.1 a minute, at
    760–800 rpm and at 1,240–2,280 rpm at 25–30 % load — about a third
    of the stop's rate.
  - **`alt2` and `alt3`** (`83`, `84`, no stop and no cut — no names):
    **`alt3`'s 9½-minute part-warm idle 3.6 a minute** (A010.3); off the
    standing idle 0.25 and 0.26 a minute. At 1,700–2,900 rpm and a light
    load (b7 under 45) the counter rose **with recognition on** once on
    `alt3`, seven times on `alt1` (88 s), never on `alt2` (14 s)
    (*corrected 17/12, A010.3*). No P0302 on either.
  - **`image`** (`85`, 17/12): **no rise through the drive out, the
    pulls or the 47-minute stop** (recognition on 74 %) — **not a
    reading of zero**: the write had cleared the crank wheel's
    adaptation; `misf014` is left out of `captures.csv` for it
    (`changecheck.WHEEL_UNLEARNT`). The first rises came on the way home,
    9 minutes after 204.1 showed the first band learnt.
  - **`gate`** (`86`, 17/12, the gate at 26, the wheel learnt at about
    11:29): recognition on **through 100 % of both stops**. **First stop
    26 rises in 25 minutes**, by 202's names **1 11, 3 8, 4 7, 2 0** — 1
    the cylinder with the most weak strokes on the bus; **at work 34, 3
    27, 1 6, 4 1**. **The gate's own reading** (`plan.md` Part 2 at 27bb6c3,
    *Misfire detection's load gate*; each rise by 014.2 of the sample
    before it): in the band only the new gate counts (17–19.5 %) **9
    rises over 464 s, 1 with no weak stroke on the bus**, and 15 over
    550 s, none without; in the band both count 17 over 1,041 s (4
    without) and 19 over 965 s (3 without) — the new band 1.2 and 1.6 a
    minute against 1.0 and 1.2: no more than the shared band's twice,
    and far from three unmatched rises. One drive of the two the rule
    needs.
  - **`wot3`** (`87`, 17/12 evening, the same gate; the wheel learnt at
    about 16:50:30): **no 014 at the five-minute stop** (202 203 204 and
    032 055 006 there), so the stop is not read; **the gate's second
    drive came with `88`** (below). One rise in the stop's first 26 s, on 4;
    through the queues and idles 014 rose 12 at a time and fell back
    within a minute, recognition on — the four at a standing idle 1 2,
    3 1, 4 1, 2 0, the six moving under 1,200 rpm 3 5, 1 1 (the pick
    5 s around: 3 3 of 7).
  - **`wot3b`** (`88`, 18/12 night; the wheel learnt since `87`, no
    write between): **the gate's second drive.** The stop's 38 minutes
    (to 3,975 s), recognition on 100 %: **the new band 20 rises over
    1,134 s, 4 with no weak stroke on the bus; the shared band 18 over
    1,065 s, 3 without** — 1.06 and 1.01 a minute. The new band's three
    or more unmatched rises are there, its rate twice the shared band's
    is not: **by the rule (`plan.md` Part 2 at 27bb6c3, *Misfire detection's load
    gate*) the gate stays**, on both drives. **014 by cylinder** (`cylscan.py
    --vcds`, named by the mark): **38 rises at a standing idle, 3 29, 1
    6, 4 2, 2 1 — 76 % on 3** (74 % of those with a weak stroke of
    12 rpm or more); a rise always 12 counts. Read on its own, not pooled
    into the frozen 30 days (a fuel image).
  - **`wot3tel`** (`89`, 18/12 late night; the write of `…-wot3-tel`,
    the wheel's adaptation gone with it): **no rise of 014 in 129 s of
    a cold idle** — recognition off throughout (014.4, and the frame's
    own bit before the start), as after every write until band 1 is
    learnt. Not a reading of the misfires.
  - **`wot3tel2`** (`90`, `91`, 19/12 night; the write of
    `…-wot3-tel2`, the wheel forgotten again; band 1 learnt at 383 s of
    `91`, 204.1 by the frame): **the warm stop of `91`, nine minutes,
    recognition on 100 %: 014's seven rises 1 4, 3 3** (`cylscan.py
    --vcds`, named by the mark), **and the ECU's own counts — page 3 of
    0x6B0, the cells 015 and 016 would show — 1 4, 3 4, 4 1, 2 0**: 014
    a weighted total of the same counts (`ecu/README.md`, *The misfire
    code's cells*), each of its rises within a second of the frame's
    count on the same cylinder (the laptop's check over the drive: each of 014's twelve rises; one count
    of 4 at 1,647 s that 014 does not show, not explained). Over the
    whole drive by the frame 1 6, 3 5, 4 3, 2 0. *Reasoned*: on
    `fuel34b`'s mask 1 has lost the factor 3 and 4 keep; nine minutes
    are too few to say 1 now misfires as often as 3. Read on its own,
    not pooled into the frozen 30 days (a fuel image).
  - **`wot4tel3`** (`94`, 19/12 evening; the wheel forgotten by the
    write, band 1 learnt at 675 s by the frame): **no 014 logged** (VCDS
    read 003 and the three sets the second frame carries); **the ECU's
    own counts over the 21-minute standing 1 13, 3 11, 4 1, 2 1**, 1.2
    a minute, 42 % of them on 3; over the whole drive 1 13, 3 11, 4 2,
    2 1. 1 again as often as 3, now over 21 minutes (*reasoned*: on
    `fuel34b`'s mask 1 has lost the factor 3 and 4 keep, as on `91`).
    Read on its own, not pooled into the frozen 30 days.
  - **`wot4tel4`** (`96`, 19/12 late night): **nothing to read** — no
    014 logged, band 1 not learnt after the write and no overrun to
    learn it, so the ECU's counts of 0 say nothing (014.4 counting in
    74 % of page 0's frames all the same).
  - **`cyl2860`** (`97`, 20/12 early morning; band 1 learnt at 512 s
    by the frame, no VCDS log): **the ECU's own counts over the
    29½-minute standing 1 0, 2 5, 3 10, 4 7**, 0.75 a minute (`94`
    1.2), 45 % on 3; over the whole drive 1 3, 2 5, 3 11, 4 11.
    *Reasoned*: 1, fed 1.5 % more than on `fuel34b`, went from as
    often as 3 (`91`, `94`) to none; 4 and 2, fed less, gained. One
    stop. Read on its own, not pooled into the frozen 30 days.
  - **The `…-tel6` night** (`98`–`101`, 20–21/12; band 1 learnt on
    each, no VCDS log): **the ECU's own counts over each 25-minute
    stop, 1 / 2 / 3 / 4**: the image's own four (`98`) 3 / 1 / 2 / 10,
    A (`99`) 15 / 0 / 6 / 4, **F (`100`) 2 / 1 / 81 / 2**, B (`101`)
    9 / 1 / 0 / 1. 1 counted most where it had two steps
    less (A, B), 3 counted 81 on the factory's split at the idle and
    none with two steps more (B); no fault filed on any. Each set is
    read on its own bytes, never pooled (`plan.md` Part 2).
  - **Release 3, B again** (`103`, 21/12; band 1 learnt from its first
    frame, `102` having learnt it at 873 s after the write's reset):
    over the 8-minute stop 1 / 2 / 3 / 4 **3 / 3 / 0 / 5**, 1.4 a minute
    — 3 none again on B; over the whole capture 4 / 4 / 0 / 5. No fault
    filed.
  - **Release 6's evening** (`107`–`114`, 21–22/12; band 1 learnt at
    819 s of `107`; whole captures, no fault filed), 1 / 2 / 3 / 4: B
    `107` 11 / 1 / 0 / 13, `109` 13 / 0 / 2 / 3, `114` 0 / 4 / 0 / 4;
    **the trim, 41 minutes (`108`) 17 / 7 / 13 / 7**; `110` (3 at 134)
    6 / 0 / 9 / 0; `111` (4 at 130) 0 / 0 / 2 / **18**; `112` (3 at 134,
    2 at 124) 0 / **19** / 7 / 0; **F (`113`, 20 minutes) 0 / 0 / 63 /
    2** — each count goes to the cylinder short of its own fuel (S1,
    *Weak strokes by the cylinder's own byte*).
- **Misfire detection in the code** (17/12; `ecu/README.md`, *Misfire
  detection*). Three things decide whether 014 counts, and none is the
  engine's: **the crank wheel must be learnt** — on the overrun fuel cut
  at 1,520–2,520 rpm, some 380 slow cycles, forgotten by every write;
  until then the idle's threshold is 10 where it is 4 to 5, and a dead
  cylinder (about 7) stores nothing, as `85`'s cut of 4 did not; **the
  load must be at or over the gate** — `A6` 30 at 800 rpm, 32 at 1,000
  — and the idle's `A6` runs 27–33 since the spark went 8 steps earlier
  (recognition on for 31 % of `72`'s stop, 43, 56 and 74 % of `81`'s,
  `82`'s and `85`'s; 98–100 % on every image before); and the coolant's
  term, nothing warm. **So 014's rate on the +8 images is a rate per
  minute of recognition, over the part of the idle with the larger
  charge** — the weaker minutes are the ones it leaves out — and is not
  compared with the images before as it stands (*reasoned*). **The gate
  went to 26 at 800 and 1,000 rpm with `gate`** (`86`; *the owner*,
  17/12), and has left the idle out almost never since (below). VCDS blocks **202** (each cylinder's last
  roughness), **203** (the wheel's residual) and **204** (what is
  learnt) read it directly (`vcds.md`).

  **The threshold read on the car** (21/12, *the owner's question* at
  the car: does the ECU count by the roughness it sends, and from what
  value; `tools/misfthreshold.py` on `90`–`101`, every evaluation the
  adapter caught against the counts that followed it). **Yes, and the
  line is sharp: at a warm idle a cylinder is counted at 4 units of
  roughness and over, never under** — 3 units 0 of 1,266 evaluations, 4
  units 198 of 218 (91 %), 5 and over 28 of 29, at `A6` 24–39; the
  code's row at 800 rpm, 4 at `A6` 24 and 5 at 36, read as 4 through
  that range. **Cold the line is far higher** — 10 to 11 units at `A6`
  40–55 (`92`'s cut of injector 4: 2 of 39 counted at 9, 57 of 63 at
  10, every one from 11), the coolant's term on top; nothing under 9
  counted cold. **Moving it rises with engine speed and load**: from
  1,100 to 2,000 rpm 4 units counted 10 times in 20 at `A6` 24–39 and
  never above; over 2,000 rpm almost nothing is counted at the
  roughness the drive gives (12 of 1,513 evaluations of 4 units and
  over, every one at 2,000–3,500 rpm and `A6` 24–39). **Nothing is counted with detection off**
  (014.4): 1,394 evaluations of 4 units and over in `90`–`101`,
  nearly all driving (*reasoned*: on the overrun cut, where the
  roughness is no combustion's), 17 at a warm idle on the seven long
  captures (`91`, `94`, `97`–`101`) — **the gate at 26 since
  `gate` leaves the idle out almost never**. **On F (`100`) 94 of the
  100 counts are 3's**, 98 of them on an evaluation of 4 units and over
  (the other two given to a low one where the adapter lost the frame
  that made them). So the ECU's misfire counts are its roughness past
  a fixed line, and **a count is no more than a roughness of 4 at the
  idle**: what the converter shows as the ECU's misfires is the
  roughness's tail. *What it leaves open*: whether the 9 % at exactly 4
  units not counted lie under a threshold that is not a whole number
  (the map interpolated between 4 and 5), or are frames the adapter
  took out of order — the word's low byte would tell, and the tool
  reads only the high one.

  **A count, stroke by stroke** (22/12, *the owner's question*: are
  014's misfires to be trusted; ad-hoc, not kept; the warm standing
  stops of `97`–`114`, 414,362 evaluations of a cylinder each paired
  with that cylinder's stroke by the camshaft's mark, 386 of them
  counted). *Measured*: **a count is a real dip of the cylinder it
  names** — in 372 of the 386 the deepest step of the four strokes
  round it is the counted cylinder's own, a median of 14 to 15 rpm under
  that cylinder's usual step (a tenth past 18–20, a tenth short of 10),
  the stroke before −5.4, the next +3.6; 20 show no dip on the stroke
  paired with them (the pairing's, not looked into). **It is a half
  stroke, not a misfire**: that is about 55 % of a stroke's work
  (the step over 0.77 × 34 rpm); of the 414,362 strokes two fell 25 rpm
  and more, where a dead stroke falls about 26, and 33 fell 20 and more
  (23 of them 3's, 28 counted). **And the count follows the cylinder's
  mean roughness over the stop**: ×1.33 for a tenth of a unit (×18 a
  unit), a stop ×÷2 off that line; **at the same mean the four count
  nearly alike** — per thousand evaluations at a mean of nought 1 0.47,
  3 0.60, 4 0.41, 2 0.25, so the four would count alike with their
  means at 1 −0.05, 3 −0.13, 4 +0.01, 2 +0.17 units. A step of a byte
  moves a cylinder's mean 0.13–0.16 units (4's 0.07), its count about
  half as much again. *Reasoned*: the counts are to be trusted as
  events and as names, and read as **which cylinder stands low in this
  stop** — the tail of a level, steep at the line — never as misfires
  counted: 0 against 4 in ten minutes on one set is the scatter (2 on
  B: 1, 3, 0, 0, 4 a stop; 1: 0 to 12), 2 against 81 is not. *In the
  hypotheses*: nothing new — it measures no cause.

  **The four fuel drives whole, by cylinder** (16/12 night, *the
  owner's question*; `drivescan.py --vcds`, each run named by its cut of
  4, the cut's own rises out, each rise against the same pick 5 s before
  and after — the last column is what chance gives). **The names hold
  through each drive**: at all 20 standing idles of 25 s or more in the
  cut's runs 1 is the strongest, and the wheel's parity agrees with the
  cut in all four.

  | | rises | 1 | 3 | 4 | 2 | by chance: 1 / 3 / 4 / 2, % |
  |---|---|---|---|---|---|---|
  | every standing idle of `79` | 69 | 3 | **34** | 5 | 27 | 23 / 33 / 20 / 24 |
  | of `80` | 61 | 6 | **40** | 2 | 13 | 21 / 39 / 16 / 24 |
  | of `81` | 48 | 1 | **28** | 3 | 16 | 12 / 32 / 14 / 42 |
  | of `82` | 118 | 3 | 28 | 15 | **72** | 18 / 26 / 19 / 36 |
  | moving, to 1,200 rpm, the four drives | 15 | 1 | 3 | 6 | 5 | 26 / 21 / 21 / 32 (of 38) |
  | 1,200–2,820 rpm, b7 under 45 | 16 | 6 | 7 | 2 | 1 | 4 / 39 / 14 / 43 (of 28) |
  | 1,200–2,820 rpm, b7 45 and over | 3 | 1 | 0 | 1 | 1 | 9 / 36 / 9 / 45 (of 11) |
  | over 2,820 rpm | 0 | | | | | |

  **At a standing idle 014 follows the weak one of the pair** — 3 on
  `79`, `80` and `81`, 2 on `82` — and 1, the strongest, is counted far
  under chance (13 of 296, chance a fifth). **Off the standing idle it
  counts little, and nobody's** (none over 2,820 rpm in 14.6 minutes of
  recognition). **Moving at up to 1,200 rpm 3 no longer leads** (3 of 15; on
  the original two thirds, *Off idle*, C). **At 1,200–2,820 rpm with a
  light pedal 2 has 1 of 16** — *provisional* (A009.8): the table's
  chance took 8 of its 28 picks outside the band; with the rise and its
  pick both in the band 2 has 7 of 20 at ±5 s and 4 of 29 at ±2 s (the
  tool now asks for both); so 014 does not show by itself that 2's
  weakness ends at the standing idle; on the bus at a light pedal 3 is
  still 7.3 % of a stroke under 2 on `82` (`changecheck.py`'s
  `light_32`). **1 has 6 of those 16**, as on the original — *watched*,
  not a finding. *Reasoned*: the fuel factor moved what 014 counts at the
  idle and at the crawl, and left what it counts above 1,200 rpm.

  | captures | rises | 1 | 3 | 4 | 2 |
  |---|---|---|---|---|---|
  | `24`–`39` (24/9–18/10) | 840 | 26 | **544 (65 %)** | 252 (30 %) | 18 |
  | `40`–`54` (21/10–17/11) | 406 | 17 | **324 (80 %)** | 55 | 10 |
  | `55`–`62` (26/11–2/12), cold idles included | 507 | 18 | **384 (76 %)** | 96 | 9 |
  | `63`–`64` (8/12, after the belt), cold idles included | 310 | 8 | **291 (94 %)** | 7 | 4 |
  | `65` (8/12 late evening, `first1`), the cold idle with none | 87 | 6 | **79 (91 %)** | 2 | 0 |
  | `66` (10/12, `step2`), every adaptation reset | 0 | — | — | — | — |
  | `67` (12/12, the first on Stage Z, every adaptation reset), the warm stop | 14 | 2 | 4 (29 %) | **8** | 0 |
  | `68` (12/12, the garage after it, 014 for 2.6 minutes) | 1 | 0 | 1 | 0 | 0 |
  | `69` (13/12, `ecu2b`, Stage Z 4), every standing idle | 93 | 6 | **78 (84 %)** | 9 | 0 |
  | `70` (13/12, `ecu3`, the original's idle spark), the warm standing idle | 151 | 4 | **132 (87 %)** | 14 | 1 |
  | `71` (13–14/12, −8 every row), the same | 23 | 0 | **21 (91 %)** | 2 | 0 |
  | `72` (14/12, +8 every row), the same | 29 | 0 | **24 (83 %)** | 5 | 0 |
  | `73` (14/12, −10 every row), the same | 32 | 1 | **28 (88 %)** | 2 | 1 |
  | `74` (14/12, `ecu7`, the steep spark), the same | 244 | 13 | **199 (82 %)** | 24 | 8 |
  | `75` (14/12, `ecu8`, the idle at 860), the second log only | 43 | 2 | **38 (88 %)** | 3 | 0 |

  Exceptions, each one stop: `46` (its cut on 4); **`58`'s level floor — ten single misfires in 34 minutes, none
  of them 3's**, so **S3's count is 3's swells and floor, not a floor of
  its own**; `60` and `61` — 4 ahead at short or cold stops, watched; **`67`'s calm warm stop on Stage Z, 14 rises, 8 on 4** — a
  stop with 3 never in a swell counts others', as `58`'s did. **By 3's
  state, 30-s windows of warm standing idle** (13/12–14/12, *measured*,
  ad-hoc, not kept; 014's count a minute; swell under −15 %, floor −15
  to −5, level above −5): **the original map's December stops** (`55`,
  `56`, `58`, `60`, `62`, `63`, `65`) **swell 128, floor 31, level 3.0**
  — the floor 12–50 stop by stop, never zero; `69` (Stage Z 4) as the
  original (117 / 28 / 2.0); `67` floor 6.3; **the spark series**: `70`
  (`ecu3`, low) swell 194, floor 39; `71` (−8, high) **floor 7.4 over 34
  minutes**, swell 3.5; `72` (+8, low) floor 54 over 6.5 minutes; `73`
  (−10, high) **swell 20, floor 8.6**. **So the floor near 7–9 on both
  later images, as on `67`** — but all three in the meter's high state,
  in which the only original stop with a floor long enough, `62`, read
  16 (S1, *The spark series read*); the swells' 3.5 and 20 a minute are
  under every stop before.
- **How deep a stroke is counted**: at 20–28 % load a stroke 20 rpm and
  more under its median about two times in three, 11–14 rpm one in seven;
  at 31–36 % load one in three at best.
- **014's own load at a warm idle** (*the owner's observation*, 8/12
  night; *measured*, ad-hoc): **23.8–26.5 % in October, 28–31 % in
  November, 33.5 on `65`** (8/12) — a slow climb, with **the air not
  climbing** (003's 3.06–3.19 g/s): the load a gram of air from 7.7–9.1
  to 11.0. **The reset took it back** (`66` 28.9 %, flat while G42 went
  from 11 to 45 °C — **a learnt factor fits, the intake's temperature
  does not**, *reasoned*; 25.8–27.0 % on the drive home of 10/12). **Why it
  matters to S3**: the threshold rises with load (*What it counts*), so
  the same weak stroke counts less often at 33 % than at 24 %
  (*reasoned*). **Part of S3, not a symptom of its own** (*the owner's
  decision*, 9/12). A count of 12 is a real, nearly whole misfire of
  one cylinder; **S3 closes when cylinder 3 stops misfiring**.
- **On `steep.bin`** (`74`, 14/12, the meter high; S1, *`74`, the
  steep spark, read*): **9.5 a minute at the warm stop, the most of any
  high drive** (0.5–5.1 before), 82 % of 244 rises on 3 — the steep
  table's over-correction multiplied 3's weak strokes (43 per 1000), so
  the image's. Cruising at a light throttle 51 rises an hour off idle —
  **the original's rate** (33–96 an hour on `58`–`66`; the series'
  images 5–20). **Not a change to S3** (*the owner*, 14/12).
- **On `idle860-z10.bin`** (`75`, 14/12, the meter low; S1, *`75`,
  the idle at 860 rpm, read*): **1.2 a minute at the warm stop**, 88 %
  of 43 rises on 3 (`73` 1.0) — not raised by the faster idle; none in
  the hour before a restart. Not a reading of zero.
- **On the fuel factor's images** (15/12, `76`–`78`; S1, *The fuel
  factor series, read by pair*): **`76` 8.6 a minute at the warm stop,
  the meter low**, **`78` 3.6, high** — the rises on the weak one of
  pair 1/4, not 3: 014 follows the weak stroke wherever the fuel leaves
  it (their stops have no names since A011.1). **`77` counted once in
  the whole session** (12, at 1,880 rpm) and nothing at its 22-minute
  stop, `aktivováno` throughout, though the bus holds as many weak
  strokes as `76`'s — the detector's state after the flash suspected.
- **Against the air mass meter's state** (9/12, *the owner's question*;
  H23, *The idle in the two states*): on the original map **4.5 a
  minute at the warm stop on the eight drives whose meter read low at
  full throttle, 1.4 on the six high** (p 0.013; 3's share 91 against
  71 %), holding with the high revs before the stop and the date held
  out (`42`, the detector's state, left out: p about 0.03); on the stops
  of nine warm minutes and more **every low drive counted more than
  every high one** (2.7–11.2 a minute against 1.0–1.9); over all 24
  drives, the remap's included, no link. A lead, not a finding; the low
  drives had more high revs before the stop (*Weighed*, H23), the other
  reading. **Per weak
  stroke of 3's on the bus** (`captures.csv`, `42` out): the bus reads
  the low drives somewhat rougher (3's weak strokes 13.6 against 6.7
  per 1,000, p 0.13), and **014 counts 0.82 on 3 for each of them
  against 0.39** (p 0.003), the other three alike — about half the
  fourfold the ruler, half a rougher 3 the bus cannot prove: **the ruler
  as on 24/9** (`refuted.md` A11; *reasoned*). Reservations: 014's own
  load is not lower on the low drives, and **the remap's drives, all
  high, counted 0.34–0.83 per weak stroke**, like the low ones. **The drive home of 10/12** (VCDS
  only, **all thirteen pulls high**) **counted 5.0 a minute at its
  13-minute warm stop** — above the high range — with 003 at the stop
  like a low drive's (3.06 g/s, 3.6°): 014 went with **what the ECU
  reckoned at idle**, not the state at full throttle (*reasoned*, one
  drive). Since 16/12 the low state is the ECU's cap on the load (H23,
  *The low state is the load's cap*).
- **014 on 3's floor and in its swell** (18/11): on the floor about 0.5
  rises a minute (0.03 % of combustions), in the swell about 8 (0.5 %).
  **How deep 3 must be for 014 to count** (26/11): **no edge at −15 %, a
  steady climb from about −7**, doubling with every 3–4 points deeper
  (about one a minute at −7 to −11, 12 at −20 to −25); the deficit is
  mostly strokes that burn short, the misfires its tail. 4 counts hardly
  at all at the deficits it shows.
- **Three properties to keep in mind** (`refuted.md` A11, A12): steps of
  12; off below about 20 % load; its sensitivity per dip moved five- to
  fiftyfold with the MAF. **014 is a yes/no witness, not a ruler.**
- **An estimate of it on the display since 4/11** (`Misfires` on 0x604):
  no minute in which 014 counted read zero on it. Stroke by stroke (*the
  owner's question*, 8/12 night; `65` and `63`, `idledips.misfires()`
  replayed; ad-hoc): **the count** — `65` 110 on the bus, 92 on 014,
  `63` 168 and 285; **the minutes** r 0.69 and 0.80, 014 more in 3's
  swells, the bus more on its floor; **the strokes** — only 26 of `65`'s
  87 rises (96 of `63`'s 265) have a bus event in the second before,
  against 7 (34) by chance: the two count mostly different strokes;
  **the cylinder** — 014's rises 91 % on 3 (94 %), the bus's events
  62 % (73 %). They agree in the minute and the cylinder, not stroke by
  stroke.
- **The clearing of 24/10** reset 032 and left 055: read 032 before any
  clear.
- **By era** (`misfshare.py`; warm standing idle, share of combustions):
  0.38 % from 11/9 to 18/10, 0.17 % from 21/10 to 10/11, the canister's
  days 0.35 % with the longest silences (12.2 min), the new valve
  0.08–0.31 %; at the long warm stops since 26/11 **0.23 % (`55`), 0.27
  (`56`), 0.09 (`58`), 0.52 (`60`, after fourteen pulls) and 0.09
  (`62`); after the belt 0.71 (`63`, after eighteen pulls); `first1`
  0.20 (`65`); `step2` 0 (`66`, the reset's)** — 014's misfires a minute
  about 10 before 10/10 and about 3–4 since, no trend since 12/10 (S1,
  *From the beginning*). **No repair since 10/10 stopped it.**
- **At the limiter, 17/11** (`54`): 014 rose nowhere under load; with 3
  level at full load the owner reads the P0303s as not set high in the
  revs (*reasoned*, it fits). On the pulls of every capture since, no
  rise.
- *Reasoned* (2/12): the calmest stops of a drive came after two sweeps
  in neutral to about 3,500 rpm twice (`55`, `62`) — two stops, not a
  rule; watched.

### S4. Knock retard on 020's field 4 (cylinder 2 by the code) — near the limiter on field 2 (cylinder 3) beside it — and cylinder 4 a little short under load

*Condensed 2/12/2026 at the owner's request; every log's figures as they
stood are in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md), this heading.
Widened 12/11 (the owner's decision) by 2 at the limiter and by what 4
gives under load.*

⚠ **"Cylinder n" in this symptom's text is 020's field n — and the
fields are cylinders 1, 3, 4, 2** (*Which cylinder a field is*,
below): **field 4, the one that has retarded since September, is
cylinder 2; field 2, the one that knocks at the top, cylinder 3;
field 3 is cylinder 4.** Read in the code 17/12 night and **taken as
it stands at the owner's word** — the code is trusted over VCDS's
label; no check on the car is planned. The text below was written by
field and is left so; what 4 gives under load, from the bus, is the
real cylinder 4. **The sound above about 6,000 rpm at full throttle**
is no longer read here (*the owner*, 17/12 evening, after `wot3`: he
can hardly tell it apart, probably the engine's general noise at those
revs; S8 closed, `refuted.md` D3).

**What is seen.** Groups 020 and 022/023: cylinder 4 retards in steps up
to 13.5–15 °CA, on tip-ins after a coast or a gearchange and on hard
pulls, **never at idle**; within VW's 0–15 while driving (15.0, VW's
limit, on 26/11 on tip-ins right after the pulls). Cylinders 1–3 read
zero in almost every sample below 5,300 rpm. **The same on both maps**
(3/11; the advance at 3,500 rpm 19.5° on both, `refuted.md` C33), on
every set of leads and with the injectors swapped (17/11).

**By speed** (full load, 014 at 80 % and over; the share of samples that
retard — each knock's decay counted several times, *By events* below):

| drive | 3,000–4,700 rpm | 4,700–5,300 rpm | above 5,300 rpm |
|---|---|---|---|
| 21/10 (`40`, the remap) | 4 31 %, to 11.2; 1 17 % | 4 40 % | 4 11 %, 1 22 % (few) |
| 3/11 (the original map, two drives) | 4 in 1 of 72 | 4 46–47 %, to 6.0 | 4 45–93 %; 2, 3 under 10 % |
| 12/11 (`49`) | **4 29 %, to 12.7** | 4 53 % | **4 84 %, 2 57 %** |
| 17/11 (`54`) | 4 19 % | 4 30 % | **4 96 %, 2 44 %**, 1 28 %, 3 16 % |
| 26/11 (`55`) | 4 24 %, to 12.0 | 4 40 % | **4 51 %, 2 51 %**, 3 22 %, 1 never |
| 1/12 night (`58`) | 4 1 of 29 | none | 4 38 % |
| 2/12 (`62`, eight pulls) | **4 28 %, to 9.0** | 4 26 % | **none in 24** |
| 10/12 (the drive home, VCDS only, thirteen pulls, all high) | 4 5 %, to 2.2 | none in 27 | 4 16 %, to 4.5 |
| **17/12 (`86`, `gate`: the corner +2.25–3° to 6,000 rpm, +1.5° above; the bus' throttle, not 014.2, sixteen pulls, all high)** | — | 4 21 %, 2 15 % (to 6.0), 1, 3 under 5 % | **5,300–6,000: 4 17 %, 2 8 %, 1 4 %; above 6,000: 2 90 % (to 6.0), 1 30 %, 4 25 %** |

- **4's retard at 3,000–4,700 rpm stays on every drive**; **the top
  band's retard on 2 and 3 comes and goes between drives** with nothing
  changed at the sensors — *reasoned*: charge, fuel and air temperature
  on the day rather than a fault, or the meter's state (below).
- **Against the meter's two states** (9/12, *the owner's question*;
  H23, *What the maxima follow*): above 5,300 rpm the four drives in the
  low or middle state (`43`, `49`, `54`, `55`) retarded 1.7–8.7 °CA
  summed (the four fields' mean retard), the four high ones (`40`, `42`,
  `58`, `62`) 0.0–1.4 — apart, but four against four (p 0.03) with the
  weather mixed in (`58` and `62` the two coldest drives; on 3/11 `42`
  high and `43` low 1.4 against 1.7). *Reasoned*: a meter reading low
  gives a lower load and the map more advance (003 at full throttle
  1–2.5° more on the low drives, H23), so more for the knock control to
  take back. The drive home of 10/12 (all pulls high): **0.60 °CA
  summed** above 5,300 rpm, inside the high range. **The low state —
  the ECU's cap on the load since 16/12** (H23, *The low state is the
  load's cap*) — **has not been logged with 020 and will not be**:
  `first3` left the plan 17/12 with the cap itself (`plan.md` Part 2 at 27bb6c3,
  *The spark at the top*). **Read from the bus instead, 18/12** (*The
  pulls 020 never rode*, below): a retard in 28 of 33 pulls on the
  cap against 6 of 40 at the true load, on the images of 12–16/12.
- **`gate` (`86`, 17/12), the first 020 on the fitted model and on the
  spark's corner** (`plan.md` Part 2 at 27bb6c3, *The spark at the top*; every 020
  sample set on the bus by its log's own offset, 768.4 and 3,810.9 s;
  151 samples; 5–10 °C outside): by share, **4,700–5,300 rpm 1.1 °CA
  summed**, **5,300–6,000 0.5**, **above 6,000 4.7** (2 in 18 of 20
  samples, 2.2–5.2 °CA, 6.0 once); no cylinder near 12. The rule's
  verdict on these shares ("2 above half the samples above 6,000 and 2
  at 6 °CA twice — back by half") was **withdrawn 17/12 night**: shares
  count each knock's decay, and both 6.0s were transients (*By events*).
  003.4's medians by band 23.3 / 24.8 / 27.8 / 33.0° against 24.0 /
  25.5 / 27.3 / 33.8 predicted (less the retard) — the corner reached
  the engine. *Felt* (*the owner*, 17/12 night): the car pulled well to
  the top, much like the earlier maps.
- **By events — `gate` read again at the owner's objection** (17/12
  night; *the owner*: up there it always retarded, on the original map
  too. `tools/knockscan.py`; the code in `ecu/README.md`, *Knock
  control*). **One detected knock is one step on its field — 3.0 °CA
  from 5,000 rpm, 4.5 at 2,520–5,000 — given back 0.75 °CA about
  every two seconds** (the logs agree: the commonest rise is 3.0 from
  5,000 rpm, 85 of them, and 4.5 below, 50), so the shares above count
  every knock four to six times. Counted instead as **rises** — a
  field's retard higher than in the sample before, at full throttle
  (003's throttle at 80° or over; the logs without 003 by the load field
  at 75 % or over) — for fields 1 2 3 4, then the seconds of full
  throttle in the band and all four fields a 10 s:

  | day | 3,000–4,700 rpm | 4,700–5,300 | 5,300–5,900 | 5,900 and over |
  |---|---|---|---|---|
  | 21/10 (the remap) | 2 0 0 6, 47 s, 1.7 | 0 0 0 2, 12 s, 1.7 | none, 4 s | none, 1 s |
  | 3/11 (the original map, two drives) | 0 0 0 1, 40 s, 0.3 | 0 0 0 8, 58 s, 1.4 | 0 0 0 2, 65 s, 0.3 | 0 1 1 1, 19 s, 1.6 |
  | 12/11 | 1 0 0 12, 173 s, 0.8 | 1 2 1 14, 68 s, 2.6 | 1 8 1 11, 49 s, 4.2 | 1 3 2 3, 20 s, 4.5 |
  | 17/11 | 2 0 1 5, 69 s, 1.2 | 3 5 1 8, 40 s, 4.3 | 1 2 2 3, 16 s, 4.9 | 1 4 0 1, 9 s, 6.7 |
  | 26/11 | 0 0 0 14, 167 s, 0.8 | 0 5 2 8, 81 s, 1.9 | 0 3 1 4, 48 s, 1.7 | 0 7 4 4, 26 s, 5.7 |
  | 1/12 | 0 0 0 1, 39 s, 0.3 | 1 1 0 1, 16 s, 1.9 | 0 0 0 1, 11 s, 0.9 | 0 0 0 4, 5 s, 7.4 |
  | 2/12 | 0 0 0 4, 22 s, 1.9 | 0 0 0 1, 17 s, 0.6 | none, 18 s | none, 5 s |
  | 10/12 | 0 0 0 2, 38 s, 0.5 | 0 0 0 1, 27 s, 0.4 | 0 0 0 1, 19 s, 0.5 | 0 1 0 0, 6 s, 1.6 |
  | **17/12 (`gate`, three logs)** | **none, 41 s** | 1 3 1 4, 53 s, 1.7 | **0 0 0 2, 64 s, 0.3** | **1 9 1 1, 25 s, 4.8** |

  **Read**: to 5,900 rpm `gate` — 2.25–3° over the original at the
  pulls' load — knocks **no more than the original map did on any
  day, and less than on most** (5,300–5,900 rpm 0.3 a 10 s against
  0–4.9; none in 41 s at 3,000–4,700 is no finding on one drive).
  **From 5,900 rpm its 4.8 a 10 s stands inside the original's 0–7.4**
  (all with the load on its cap). What is `gate`'s own: **nine of its
  twelve are field 2's and they come in five of the six pulls carried
  there**, the first at 5,980–6,220 rpm with 003.4 at 30–34.5°; on the
  original field 2 rose there 16 times in about 90 s over seven days.
  **The two readings of 6.0 °CA were no knock at the top**: one the
  first full-throttle sample after an upshift, at 5,040 rpm (a tip-in);
  the other a full-throttle launch from a standing idle, 5,760 to 6,160
  rpm inside one sample. *Reasoned*: the factory's map climbs about 7°
  between its rows at 5,600 and 6,200 rpm, and this engine meets its
  knock limit on field 2's cylinder on that climb, on the original map
  and on `gate` alike — normal for this car, as the owner said; the
  +1.5° of the rows at 6,200 and 6,520 rpm brings it about 130 rpm
  sooner and into every pull, and the ECU then takes 3–5 °CA back from
  that one cylinder, so those two rows buy nothing on it. Nothing in the
  rows to 5,600 rpm asks for less spark (`plan.md` Part 2 at 27bb6c3, *The spark at
  the top*).
- **⚠ Which cylinder a field is — read in the code 17/12 night and
  taken as it stands at the owner's word.** In the code the four
  knock slots run **in firing order** and neither group re-orders
  them, where block 202's handlers do re-order theirs: by the listing,
  and by the sensor each slot is given (fields 1 and 4 on the sensor
  whose fault is P0327, fields 2 and 3 on P0332's; G61 hears cylinders
  1–2 and G66 3–4, *general*), **fields 1 to 4 are cylinders 1, 3, 4,
  2** (`ecu/README.md`, *Knock control*). So **the cylinder that has
  retarded since September is 2**, the strongest at a warm idle — not
  odd for knock (*general*: the cylinder that fills and burns best
  knocks first); **the one that knocks on the climb past 5,950 rpm is
  3**, the idle's weak cylinder (S1, S3) — odd by that reasoning, and
  what fits it is something of 3's own: the most deposit of the four
  (the borescope's 3 > 4 > 2 > 1; H13) or a valve of 3 that runs hot
  because it does not seat cleanly (H1; *general*, weak); not shown — 3
  knocks only from about 5,900 rpm, where no other reading looks at it.
  **Cylinder 4 (field 3) and cylinder 1 almost never retard**, so 4's
  2–4 % short under load (below) stands apart from knock; **S5's high field is cylinder 2's**, on G61 with cylinder
  1, and G66 — looked into and torqued for "4" (8w) — hears fields 2
  and 3. *Against it*: VCDS's label calls 022's fields cylinders 1–2
  and 023's 3–4. An injector off would not check it (*measured*, 17/12
  night: 026's levels follow engine speed, not the charge); one knock
  sensor's plug off would (`plan.md` Part 2 at 27bb6c3, *The spark at the top*).
  **It is not checked, and the code is taken as it stands** (*the
  owner*, later the same night): which cylinder knocks changes nothing
  on the map — one spark map serves all four, and the control holds
  each cylinder by itself — and the label has misled before; no knock
  sensor test, no check of the order. **From 17/12 night the documents
  name the fields' cylinders by the code**; the fit tables and the
  ranking untouched (S4 stands outside the idle's ranking).
- **The owner's aim, and what he hears — his second word, 17/12
  night.** The ECU is to be made right for this car on this petrol;
  the original map is no yardstick: where it knocked above 6,000 rpm
  the spark comes out, under the original, until nothing knocks. **His
  third word, the same night**: no knock anywhere, and the whole range
  of engine speed made right, even where that is consumption more than
  power; which cylinder knocks does not matter to him. The sound above
  about 6,000 rpm he took that night for probably pinking; **on `87`
  the rises at the top went with the spark** — none from 5,900 rpm over
  eight pulls — so it was knock, but his ear could not tell the sound at
  speed (*`wot3` read*, below), and **17/12 evening** he can hardly tell
  a difference — probably the engine's general noise; no longer part of
  this symptom. **21/12, on release 3's drive** (*owner*): above 5,000
  rpm it pulled as before, **the sound probably cleaner** — so he now
  thinks he knows what knock sounds like at high revs; on that drive
  (`103`) full throttle at 4,800–5,900 rpm held no knock by the frame
  (*Release 3 read*, below). **The sound stays out of this symptom**
  (*the owner*, 21/12: no need; the knock is read on the frame and the
  MFD).
- **The whole map by cell — where it knocks at all** (17/12 night.
  `tools/knockscan.py --cells`: every pair of 020 samples in a cell
  of engine speed by the spark map's load `A6`, the load from 003's
  air; **a rise is a knock only when the control was awake before it
  and the next sample still holds it** — a value gone by the next
  sample is the region's stored retard put back, and a rise as the
  throttle opens is what the cylinder still held, shown again:
  `ecu/README.md`, *Knock control*). **`gate`, 110 min of 020 beside
  003 on its three logs**: 20 knocks, by field 2 / 10 / 1 / 7, one
  value put back, seven re-entries.

  | full throttle (`A6` 110 and over) | s | knocks 1 / 2 / 3 / 4 | a 10 s |
  |---|---|---|---|
  | 3,800–4,300 rpm (the map's row at 4,000) | 19 | none | 0 |
  | 4,300–4,800 (4,600) | 18 | none | 0 |
  | 4,800–5,300 (5,000) | 50 | 1 / 1 / 0 / 3 | **1.0** |
  | 5,300–5,900 (5,600) | 66 | 0 / 0 / 0 / 2 | 0.3 |
  | 5,900 and over (6,200, 6,520) | 27 | 1 / 9 / 1 / 1 | **4.4** |

  **Under 4,800 rpm, with the control awake (`A6` 50 or over): 13.1
  minutes and one knock** (field 4, 1,880 rpm, `A6` 57). So on `gate`
  the engine knocks at full throttle from about 5,000 rpm and nowhere
  else — in air of 5–10 °C, on one day. **Before the fit** (the seven
  logs that hold 003 beside 020, from 25/9 on, 163 min): 36 knocks, 5 /
  2 / 1 / 28; under 4,800 rpm above the gate 16 in 29.7 min, **5.4 a 10
  min**, eleven of them field 4's and five field 1's — the two fields of
  one sensor — and 71 re-entries on those two. *Reasoned*: under the cap
  the fit does not move `A6`, so at part load the map is read where it
  was; what differs is the season and the repairs since. The low and
  middle speeds are not short of spark against this car's knock limit —
  in the autumn they stood on it, on field 4 — and **nothing is added
  there** (`plan.md` Part 2 at 27bb6c3, *The whole map by cell*). **Under `A6` 50
  the control is deaf** (the code), so nothing on the car shows a better
  spark there.
  **`wot3`** (the same night, *the owner*: written before the drive
  home) takes the two stretches that knock: the cap at the top and
  the row at 5,000 rpm two steps back.
  **`wot3` read** (`87`, 17/12 evening; 52 min of 020 beside 003 on
  two logs, nineteen pulls by the bus' count, the intake air 9–32 °C,
  9 °C in the pulls to the top): **three knocks in all** — field 1 at
  1,500 rpm `A6` 52, field 3 at 2,940 rpm `A6` 108, field 2 at 5,860
  rpm `A6` 126 — one re-entry, nothing put back.

  | full throttle (003's throttle 80° and over) | s | pulls | knocks 1 / 2 / 3 / 4 | a 10 s | `gate` | forecast |
  |---|---|---|---|---|---|---|
  | 1,500–3,800 rpm | 58 | 14 | none | 0 | none in 38 s | none |
  | 3,800–4,300 | 17 | 9 | none | 0 | 0 | — |
  | 4,300–4,800 (the row at 4,600) | 21 | 14 | none | 0 | 0 | none |
  | 4,800–5,300 (5,000) | 38 | 12 | none | **0** | 1.0 | 1, 2, 3 silent; 4 0.4–1.0 |
  | 5,300–5,900 (5,600) | 47 | 12 | 0 / 1 / 0 / 0 | 0.2 | 0.3 | 0.5 or under |
  | 5,900 and over (6,200, 6,520) | 31 | 8 | none | **0** | 4.4 | under 1; 2 in one pull at most |

  Under 4,800 rpm with the control awake, two knocks in the drive
  (forecast two or fewer). **Every figure met or better**; field 4 on
  the row at 5,000 rpm, forecast to stay, was silent — 38 s, under
  the 40 s the rule judges. **003.4 at full throttle**: 21.2 / 24.3 /
  27.6 / 30.3° at 4,500–5,000 / –5,500 / –6,000 rpm and over (`gate`
  22.8 / 24.9 / 28.2 / 33.0; forecast 22.6 / 23.9 / 26.8 / 29 or
  under), **flat at 30.75° from 6,200 rpm** in every pull — the cap's
  shape, 1.75° over its 29.0 by `ecu/README.md`'s rule (0.75 × the map
  less 22.0°); at 5,600 rpm and `A6` 131 it reads 26.25°, 1.2° under
  the rule. **Why, by the code** (`ecu/README.md`, *What 003.4 is, by
  the code*): 003.4 is 0.75 × (the map + a curve on engine speed − 60),
  the curve `0x0B6A6` 30 / 31 / 32 / 33 at 640 / 2,000 / 4,000 / 6,000
  rpm, less the firing cylinder's knock retard, each lookup floored to
  a step — **the map's 68 plus 33 is 30.75° exactly**, and every
  full-throttle sample from 5,900 rpm on `87` reads it to the step; the
  fit's −22.0° is the average below 6,000 rpm, where the samples stand
  1–2 steps under the code's sum on `85`–`87` alike — **the load, as
  `91` settled** (19/12: read at the ECU's own `A6` from the frame,
  121 of 177 full-throttle samples with no retard stand on the sum
  and 176 within a step; `A6` reckoned from 003's air reads 6 under
  the ECU's own there and puts the same samples one or two steps
  under; `ecu/README.md`, the same section). Nothing on the car is other than written: the cap
  holds, its level is 30.75°, and the knock is gone at it. **His ear**:
  the pull cleaner, a hair less power about 5,500 rpm, the sound above
  6,000 rpm hard to tell at speed — no answer pull by pull (*owner*,
  17/12 evening). So by the rule (`plan.md` Part 2 at 27bb6c3, *`wot3` read*)
  **nothing steps; `wot3` stays**, and 020 rides once more at about
  20 °C.
  **`wot3b` read** (`88`, 18/12 night, about 1 °C outside; 62 min of
  020 beside 003 on one log, twelve pulls, all high): **by `--cells`
  ten rises in all — five knocks, one value put back, four
  re-entries** — every knock on field 4 (cylinder 2) but one, field
  3's 0.7 °CA cold.

  | full throttle (003's throttle 80° and over) | s | pulls | knocks 1 / 2 / 3 / 4 | a 10 s | `87` | forecast |
  |---|---|---|---|---|---|---|
  | 1,500–3,800 rpm | 23 | 5 | none | 0 | 0 | none |
  | 3,800–4,300 | 14 | 6 | none | 0 | 0 | — |
  | 4,300–4,800 (the row at 4,600) | 23 | 7 | none | 0 | 0 | none |
  | 4,800–5,300 (5,000) | 57 | 12 | 0 / 0 / 0 / 2 (and one put back) | **0.35** | 0 in 38 s | 1, 2, 3 silent; 4 0.4–1.0 |
  | 5,300–5,900 (5,600) | 67 | 10 | 0 / 0 / 0 / 1 | 0.15 | 0.2 | 0.5 or under |
  | 5,900 and over (6,200, 6,520) | 34 | 8 | none | **0** | 0 | under 1 |

  The two on the row at 5,000 rpm are 4.5 °CA each at 4,960–5,000 rpm
  (`A6` 136–137, 003.4 18.8–22.5°), the one at 5,600 3.0 °CA at 5,360
  rpm; each decays in the four to eight samples the code gives it.
  **Over `wot3`'s two drives the row at 5,000 rpm holds 2 knocks in 95
  s, 0.21 a 10 s**; the top silent in 65 s over sixteen pulls. 003.4 at
  full throttle 22.2 / 24.0 / 27.8 / 30.0° by band from 4,500 rpm
  (`87` 21.2 / 24.3 / 27.6 / 30.3). **Under 4,800 rpm with the control
  awake two knocks** (forecast two or fewer): field 3 0.7 °CA at 2,360
  rpm cold, and **field 4 6.0 °CA at 2,320 rpm, `A6` 54** (940.8 s of
  the log, about 1,069 s of the capture, 01:33:36) — **not at full
  throttle**: the throttle at 19.5°, 15.6 g/s, 014.2 36 %, engine speed
  climbing from 800 to 2,320 rpm in 4.5 s after a near-stall in gear
  (014 rose 12 at 800–840 rpm just before), the throttle shut the next
  second; what was left of it shows as 3.0 °CA twelve seconds on. That
  is the 6.0 *the owner* saw live and took for a slow climb uphill at
  full throttle: by 003 it was a part-throttle tip-in off a lugging
  engine (*reasoned*: two 3.0 °CA steps under 2,520 rpm, or a stored
  value put back; the next sample's lift hides which). **By the rule
  as written** (`plan.md` Part 2 at 27bb6c3, *The spark at the top*: a row's
  stretch of 40 s or more over 0.3 a 10 s gives a step) **the row at
  5,000 rpm is over it by one knock on this drive alone (0.35 in 57
  s) and under it pooled over the image's two (0.21)**; the rule did
  not say which — **decided by the owner, 18/12 night: the row stays**;
  if the 20 °C drive shows more knock, a new image then (`plan.md`
  Part 2 at 27bb6c3, *`wot3b` read*) — **replaced 19/12, after `91`'s
  holds in 5th, by `wot4`**, written that evening and read on `94`:
  0.15 a 10 s held in 5th (*The row at 5,000 rpm by gear*, below).
  **`…-tel2` read** (`91`, 19/12 night, the same maps; 30 min of 020
  beside 003, twelve pulls by `knockbus.py`, all high; **the knocks by
  the ECU's own frame**, 020's four retards every 40 ms, against 020 in
  every one of 1,927 samples): **at 4,800–5,300 rpm and full throttle
  ten knocks and one stored value put back in about 105 s, 1.0 a 10
  s** (`knockscan.py --cells`: 113 s, 3 three, 2 seven) — **nine of
  them in long holds at about 5,000 rpm in 5th**: the first pull, 82 s into the wind (*the owner*:
  not comparable), and the holds at 722, 982, 1,129 and 1,193 s (gears
  by `tipinscan.py`); **in the pulls in 3rd and 4th two** (cylinder 2
  at 5,213 rpm, 3 at 6,038). 5,300–5,900 rpm one in about 75 s (3),
  from 5,900 rpm one in about 19 s (3). Over the drive cylinder 2
  seven, 3 five, 1 and 4 none — twelve knocks — and one stored value
  of cylinder 2's put back (the frame's thirteen rises; 020 the same),
  the largest 4.5 °CA. **Against `wot3b`'s 0.35 a 10 s on the same row** — the
  holds in 5th are load the protocol's pulls in 3rd and 4th never gave
  that row for so long (*reasoned*). **By the rule** (a row's stretch
  of 40 s or more over 0.3 a 10 s) the row is over it; **the owner
  decided on 18/12 that a new image waits for the 20 °C drive** — this
  drive, at night in December, is his to weigh against that.
- **The row at 5,000 rpm by gear — where the knock stands, and what a
  step of spark does to it** (19/12, *the owner's question*: cylinder
  2's retard at 5,000–6,000 rpm comes mostly in 4th and 5th, where the
  engine stays longer, now and then in 3rd, never in 2nd — at which
  engine speed? *Measured*: `tools/ecuframe.py --knocks`, every rise
  of the frame's four retards with engine speed, `A6`, the gear and
  the seconds the plate had been open; `tools/knockbus.py --gears`,
  the same from b4 − b1 on the captures without the frame.)
  **`91`, by the frame**: twelve knocks and one stored value put back
  — cylinder 2's 4.5 °CA at 4,999 rpm (1,000.5 s), given back a step
  every half second where a knock's step comes back after 1.7–2.4 s:
  the knock map's region from 5,000 rpm entered again (`ecu/README.md`,
  *Knock control*). **Eleven of the twelve stand at 4,851–5,380 rpm
  and `A6` 138–143**, with 003.4 at 22.5–25.5° (24.0–24.8 in eight):
  cylinder 2 seven — 4.5 °CA three times at 4,851–5,045 rpm, 3.0 four
  times at 5,087–5,250 — and cylinder 3 four, 3.0 °CA at 5,074–5,380;
  the twelfth is 3's at 6,019 rpm. At full throttle, the seconds
  `knockbus.scan()` reads:

  | `91` | 2nd | 3rd | 4th | 5th |
  |---|---|---|---|---|
  | 3,000–4,300 rpm | 2 s | 4 s | — | 19 s, none |
  | 4,300–4,800 (the row at 4,600) | 1 s | 3 s | 1 s | 14 s, none |
  | 4,800–5,300 (5,000) | 1 s | 4 s, none | 13 s, one (2) | **87 s, nine (2 six, 3 three): 1.03 a 10 s** |
  | 5,300–5,900 (5,600) | 1 s | 6 s, none | 26 s, none | 41 s, one (3, at 5,380 rpm): 0.24 |
  | 5,900 and over | 1 s | 5 s, none | 13 s, one (3) | — |

  **When in a hold**: seven of the eleven with the plate open 14 s or
  more, to 58 s; the first pull, in 5th from 3,222 rpm into the wind,
  ran 38 s with none and knocked first at 5,045 rpm.
  **The drives on the fitted model, by the bus** (a floor: no cylinder,
  a retard grown in two steps counts twice, a value put back counts),
  the row's stretch, 4,800–5,300 rpm at full throttle:

  | the row at 5,000 rpm on load 130 / 140 | 5th | 4th | 3rd |
  |---|---|---|---|
  | the original's 60 / 58 (`85`) | 94 s, 3: **0.32 a 10 s** | 22 s, 1 | 10 s, 1 |
  | `wot3`'s 62 / 60 (`87`, `88`, `91`) | 113 s, 13: **1.15** | 50 s, 2: 0.40 | 24 s, none |
  | `gate`'s 64 / 62 (`86`) | 8.5 s, 3 | 22 s, 1 | 8 s, none |
  | the original's again, `wot4` (`94`) | 66 s, 1: **0.15** | 26 s, 1 | 2 s, none |

  In 2nd no knock on any of the six: `88`'s onset and step at
  5,150–5,200 rpm (1,555.7 s) is the value 020 has as put back.
  **Read** (*reasoned*): the knock is the row at 5,000 rpm's own —
  none at 4,300–4,800 rpm in 56 s over `wot3`'s three drives, three
  in 198 s on the row at 5,600's stretch (0.15 a 10 s by 020 and the
  frame, two of them under 5,400 rpm) — and it comes with the time
  held there: a pull in 3rd crosses the stretch in two seconds, a hold
  in 5th stays twenty. **So the rule's stretch read on pulls in 3rd
  and 4th alone (`87`, `88`: 0.21 a 10 s) under-read the row about
  five times.** In 5th the rate about doubles with each step of spark
  (0.32 to 1.15 over two steps, 1.9 a step; `gate`'s three in 8.5 s
  the same way), as the rule assumed (*general*). `85` is one drive,
  on its own night and on `fuel134`'s mask (cylinder 1 fed as well;
  2 as now).
  **The owner's own reading agrees** (19/12): mostly in 4th and 5th,
  seldom in 3rd, never in 2nd; the display on the drive of 19/12
  03:53 (the converter's 3.0, no capture) read DrvRetard 3.00 on
  cylinder 2 and four knocks; the drive of 20/12 02:08 (the 4.0, on
  `wot4`'s row) DrvRetard 3.00 on cylinder 2 again and one knock.
  **No term of the spark goes by gear steadily** (the code, *read in
  part* 19/12: the per-gear term `D09B` is set at `0x21209`–`0x213CB`
  from the engine speed's swing and ramped back to its neutral at
  `0x0F204`–`0x0F25F` — the driveline's shuffle damped, *reasoned*),
  so the row cannot be made right for 5th alone: what comes out of it
  comes out in every gear.
  **Taken into the plan 19/12** (*the owner*): `wot4`, the row at
  5,000 rpm back at the original's cells, written 19/12 evening with
  the second frame (`…-wot4-tel3`); its prediction [`plan.md` at
  2518fc7](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md),
  *`wot4` — why*: 0.3–0.6 a 10 s in 5th at 4,800–5,300 rpm over 40 s
  or more, a miss at 0.9.
  **`wot4` read** (`94`, 19/12 evening, December's night air; fifteen
  pulls by `knockbus.py`, all high; the frame's knocks, a stored value
  put back not counted):

  | `94` | 3rd | 4th | 5th |
  |---|---|---|---|
  | 3,000–4,300 rpm | 4 s, none | 23 s, none | 1 s |
  | 4,300–4,800 (the row at 4,600) | 2 s | 18 s, none | 34 s, one (2, at 4,417 rpm, 1.4 s into the hold) |
  | 4,800–5,300 (5,000) | 2 s | 26 s, none | **66 s, one (2, at 5,065 rpm): 0.15 a 10 s** |
  | 5,300–5,900 (5,600) | 3 s | 20 s, one (2, at 5,372 rpm) | 25 s, none |
  | 5,900 and over | — | — | — |

  **As predicted, and under it**: 0.15 against the 0.3–0.6 the doubling
  gave (`91` 1.03 on `wot3`'s row; the original's row on `85` 0.32 by
  the bus, which reads `94`'s stretch in 5th as one knock too). Three
  knocks over the drive, **every one on cylinder 2** (+3.0, +4.5, +3.0
  °CA), and two of cylinder 2's stored values put back (4,950 rpm in
  4th, 4,726 at part throttle); none on 1, 3 or 4. 003.4 at full
  throttle 21.8–22.5° at 4,950–5,050 rpm, 23.3–24.0 at 5,200, 27.0 at
  5,600 — the map's line. **By the rule** (a row's stretch of 40 s or
  more over 0.3 a 10 s gives a step) no row is over it on this drive;
  one drive on 66 s does not tell 0.15 from 0.3 (*reasoned*: a row at
  0.32 would show one knock or none in 66 s about two times in five).
  **The row stays** (Part 2's reading: 0.6 or under); the 20 °C drive
  was to be next — **before it, 21/12, the spark by the intake air**
  (*The knock by the intake air*, below).
  **`cyl2860`'s drive** (`97`, 20/12 early morning, the same night air;
  sixteen pulls, all high, b7 191): **no knock by the frame or the
  bus, no stored value put back**; full throttle 2nd 26 s, 3rd 40 s,
  4th 8 s (all below 4,800 rpm), **none in 5th**, so the row at 5,000
  rpm was read only in 2nd (5 s) and 3rd (9 s), where it never knocked.
  The fuel above 1,480 rpm is `fuel34b`'s cell for cell, a count
  apart between the cells on 3 and 4 (the audit's A012.5: 130 → 131 at
  5,000 rpm and `A6` 100, `ecu/README.md`, *A factor for each
  cylinder*): nothing predicted there. **The rates by row are the
  frame's classified knocks from `90` on, the bus's proxy before**
  (`85`–`88`, `knockbus.py`): the two are never pooled (A012.4).
  **The `…-tel6` night's four drives** (`98`–`101`, 20–21/12, 4.5 °C
  and rain, the same image at full throttle — the sets touch the idle's
  rows alone): by the frame **none on the base's ten pulls, 2 on A's
  nine (both on 2), 4 on F's nine (two on 2, two on 3), 18 on B's ten**
  (1 1, 2 10, 3 6, 4 1; three stored values put back; 17 and four by
  the rule of 22/12, *`103`'s spell read step by step*) — B's in 2nd to
  about 6,000 rpm and in long pulls in 4th (by the bus 4th 5,300–5,900
  rpm 16.8 s, 7 knocks; 4,800–5,300 rpm 10.5 s, 3; 5th 5.0 s, 1), none
  asked for by the plan. Each row under 40 s: counts, not rates. The
  row at 5,000 rpm in 4th and 5th: 15.6 s and 2 knocks on F, 15.5 s
  and 4 on B. *Reasoned*: the same maps knocking from none to 18 in
  one night says the pulls' own length and gear decide much of a
  drive's count; watched, nothing changed for it.
- **The knock by the intake air — what decided the night's counts**
  (21/12, *the owner's question*: is the knock about 5,000 rpm still
  too much, and should the new image take spark off there?
  *Measured*: `tools/ecuframe.py --knocks`, which from 21/12 prints
  0x6B1's intake air at every knock and the full-throttle seconds and
  knocks at 4,800–5,900 rpm by its band; the frame's classified
  knocks alone, the six frame captures on `wot4`'s maps pooled — `94`,
  `97`–`101`; the split by row a scratch script on the same rule.)

  | full throttle, intake air | under 12 °C | 12–20 °C | 20–30 °C | 30 °C and over |
  |---|---|---|---|---|
  | 4,300–4,800 rpm | 83.5 s, 1 | 33.9 s, none | 14.9 s, none | 4.7 s, 1 |
  | 4,800–5,100 | 82.7 s, 1 | 26.1 s, 1 | 9.9 s, 1 | 2.3 s, 1 |
  | 5,100–5,300 | 38.2 s, none | 16.6 s, 3 | 4.2 s, 1 | 1.7 s, 1 |
  | 5,300–5,900 | 66.6 s, 1 | 29.3 s, 3 | 6.5 s, 4 | 3.1 s, 5 |
  | **4,800–5,900, a 10 s** | **187.5 s, 2: 0.11** | **72.0 s, 7: 0.97** | **20.6 s, 6: 2.92** | **7.1 s, 7: 9.84** |

  **About threefold from one band to the next, on the same maps**: in
  the winter's intake air (8 °C through `94`'s fifteen pulls, 9–16 on
  `97` and `98`, no knock on either of those) both rows stand under
  the rule's 0.3 a 10 s; from 12 °C the stretch is over it, and
  heat-soaked far over. **`101`'s eighteen knocks are this**: its
  first pulls, six minutes into a capture begun after the stop before
  it, ran with the intake at 44–36 °C and hold **ten knocks in three
  pulls, about 16 s of full throttle** — 2nd to 5,832 rpm (2, 3, 2),
  3rd (2 at 4,405 rpm, 3 at 5,031, 1 at 5,193; 2 and 4 at 5,440 as
  the plate closed), 2nd again (3 at 5,456, **2 by 6.0 °CA at
  5,619**) — and the rest came at 22–14 °C in 4th and 5th;
  `100`'s four at 21–16 °C, `99`'s two on cylinder 2 at 22–21 °C. By
  the pulls, not by the gear: 2nd knocked on `101` alone, in that air.
  By cylinder over the six at 4,800–5,900 rpm: 2 thirteen, 3 eight, 1
  one, 4 none.
  **The owner's own reading agrees** (21/12, of the night's drives:
  it knocked in 3rd too, cylinder 2 again, the retard to about 9):
  **cylinder 2's retard stood at 9.0 °CA on `99`** (466.7 s, 4th: a
  knock's 4.5 at 4,919 rpm and a stored 4.5 put back at 5,014 rpm a
  second later), and in 3rd `99`
  put a stored 5.25 °CA back on 2 at 4,168 rpm, `101` knocked on 2 at
  4,405 rpm (4.5) and on 3 and 1 at 5,031 and 5,193.
  **Read** (*reasoned*; *general*: knock rises with the charge's
  temperature): the knock about 5,000 rpm is not too much in cold
  air and is too much in warm — the corner's added spark (+3° at
  5,600 rpm, the original's at 5,000) was tuned on winter drives, and
  **the original takes nothing off by the intake air from 5,000 rpm**
  (the spark's intake-air map `0x0BAAA`: its last row neutral;
  `ecu/README.md`, *The spark by the intake air* — the map is shown
  to act where it holds anything, 417 of 461 full-throttle samples at
  3,000–4,000 rpm in air of 20–40 °C on the sum with it, 30 without).
  The warm samples are small (20.6 s and 7.1 s), of one night, and
  heat-soaked — the engine bay after a 25-minute stop, not July's air
  at speed; the doubling a step was measured in 5th in cold air.
  **Taken into the plan 21/12** (*the owner*: the spark adjusted so
  that the knock stands within the rule at an intake air over 30 °C
  too — the summer, 50 °C in a queue): **`wot4-air`**, the
  intake-air map's row at 5,000 rpm at 30 / 30 / 26 / 23 / 22 / 21 /
  20 / 19 — 3 steps off at 16 °C, 5 at 25, 7 at 35, nothing under
  9.75 °C, half of it at 4,500 rpm — in the image with the front
  probe's frame (`…-wot4-air-tel7`); `plan.md`, *`…-wot4-air-tel7` —
  why*, with what it predicts.
- **Release 3 read — `…-wot4-air-tel7` on `102` and `103`** (21/12;
  *measured*: `ecuframe.py --knocks`, `knockbus.py --gears`; the spark
  by a scratch script on `sparkmap.angle()` and `air_steps()` over the
  release's image built from the original, not kept). **As predicted,
  and better**: full throttle at 4,800–5,900 rpm held **no knock in
  any band read** — 46.5 s under 12 °C, 41.5 s at 12–20 °C (the six
  before: 0.97 a 10 s), **25.5 s at 20–30 °C** (2.92) — the warm band
  from the four pulls in 2nd and 3rd straight from the short stop,
  the intake 26 → 21 °C; 30 °C and over not reached (the stop cut to
  8 minutes; `101`'s 44 °C came after a 27-minute one). Over the
  drive's 26 pulls one knock at full throttle, on cylinder 2 at 5,971
  rpm in 4th, 19 s into a pull, 10 °C (`knockbus.py` one more, 2 bits
  at 3,372 rpm in 3rd). **The spark is the map's**: 0x6B1's spark
  before the retard, 1.5 s and more into a pull at 4,800–6,200 rpm,
  stands on the main map's sum less the intake-air map's steps in 98 %
  of 1,401 samples (median 0.00°) — at 21–28.5 °C 4–6 steps off,
  3.75° under the main map alone; at 10.5–19.5 °C 1–4 steps, 0.75°.
  **What came instead — cylinder 2 at part throttle** (*the owner*
  saw it on the MFD, also at small load, and thinks
  it unrelated to this map): **29 knocks by the frame, every one on
  cylinder 2, 28 at part throttle** (*22/12: three or four of them
  knocks, the rest one stored value put back — `103`'s spell read step
  by step, below*) — in two stretches, 664–1,027 s
  after the cold-air pulls (intake 10–14 °C; 23 knocks, most in 5th at
  3,000–4,000 rpm and A6 20–55, the retard held at 9–10.5 °CA for
  minutes) and 1,582–1,675 s after the stop (22–26 °C; small, 0.75–
  5.25 °CA); 20 stored values put back besides. **Not release 3's row**
  (*reasoned*): it lowers the spark from 4,500 rpm alone (half at
  4,500, nothing under 4,000) and only lowers it; the main map is
  `wot4`'s cell for cell. **New on this drive**: part throttle knocked
  on none of `94`, `97`–`100` and `102` (release 3's first half, 15
  minutes of town and road), twice on `101`; cylinder 2
  is the knock's cylinder on every frame capture (S4, above).
  *Reasoned*: a cylinder 2 heat-soaked by thirteen pulls back to back,
  then lugged in 5th — or the knock sensor's window on 2 (H5) reading
  more in that state; one drive, not read further until a second showed
  it. **22/12: the display has knocks at part throttle again, 7 on each
  of two drives, none in a pull — the cylinder and the cells not
  shown** (*The display's two drives of 22/12*, below).
- **`103`'s spell read step by step** (22/12 evening; a scratch
  script, not kept: every rise of cylinder 2's retard on 0x6B0 with
  the five `A6` round it; `ecu/README.md`, *Knock control*: a knock is
  one step — 4 map steps under 2,520 rpm and from 5,000, 6 between —
  and the region's stored value comes back whole on entering it).
  **Three knocks, 795.9–799.4 s** — 3,925 rpm, `A6` 71–90, 5th at 128
  km/h, 6 steps each, the retard to 14 steps (10.5 °CA) — **and then
  that one stored value put back about twenty-five times in the three
  minutes after**, 0 → 14 at each return over the control's load
  (`A6` 50), falling to 11 by 981 s; one more single step at 862.6 s
  (`A6` 90), and rises of 6 at `A6` 17–24 that are a cell holding 6.
  `ecuframe.py --knocks` booked 29 knocks and 20 values put back: its
  rule knew a value put back only when a step of it is given back
  inside a second, and this one was held. **The rule changed the same
  evening** (*the owner's word*; `ecuframe.knocks()`, which `--knocks`
  and the minute table read): from nought a knock is one step, 3.0 or
  4.5 °CA — two over frames the adapter lost — with `A6` at 50 or over
  through the 0.4 s before; on a retard already held, a step or less;
  anything else is a value put back, as is a step given back inside a
  second. **By it `103` holds 7 knocks and 42 values put back** (the
  four of the spell, one at 5,971 rpm in a pull, one as the load left
  at 862.6 s, and 9.0° over 0.17 s of lost frames at 2,527 rpm in 2nd,
  664.3 s — two steps or a cell, not told apart), **`101` 17 and 4**
  (18 and 3: a single 0.75° at 5,082 rpm was a cell), **`109` 2 and 3**
  (4 and 1: two rises of 1.5°, one at `A6` 29), and `91`, `94`, `99`,
  `100` and `107` as before (12 and 1, 3 and 2, 2 and 3, 4 and 0, 0 and
  1). The counts in the dated readings above stand as they were read.
  **During the three knocks the window's reference level on cylinder 2
  read 84–100 for 32–36 on cylinder 1** (116 for 36 two seconds on, 76
  for 42 at 4,666 rpm with the pedal released), 30–50 on both for the
  rest of the stretch — S5's noise, standing for seconds, not a spike
  (*reasoned*: a knock that raised the slow mean threefold would have
  climbed to the limit). **On all eleven drives with the frame**: 2,680
  s at part throttle over the control's load, **cylinder 2 retarded
  for 48 s of them, 23 s by 6 °CA and more — 44 s on `103`**; single
  steps there 7 on cylinder 2 and 2 on cylinder 4 at most (5 on `103`,
  the cells holding 6 among them). At full throttle, 1,184 s: 26 single
  steps on 2, 14 on 3, 1 on 1, none on 4. **So part throttle is one
  spell on one drive, and what it cost was a stored 10.5° on one
  cylinder for three minutes** — no cell of the spark map stands out,
  and none is proposed (`../proposals.md` C26).
- **Warm intake air on release 6** (`107`, `109`, 21–22/12; *measured*,
  `ecuframe.py --knocks`; the spark maps release 3's). `107`: eight
  pulls in air under 12 °C, 28.7 s at 4,800–5,900 rpm, **no knock**.
  `109`: pulls begun with the intake at 66 °C after `108`'s 41 minutes
  standing, eleven of them, the meter high, 4,800–5,900 rpm by the
  intake air:

  | intake air | seconds, knocks | before release 3's row, a 10 s |
  |---|---|---|
  | under 12 °C | 3.9 s, 0 | 0.11 |
  | 12–20 °C | 25.5 s, 0 | 0.97 |
  | 20–30 °C | 25.8 s, 1 | 2.92 |
  | **30 °C and over** | **18.0 s, 0** | **9.84** |

  **The band the row was lowered most for is read for the first time and
  held**; the one knock on cylinder 3 at 5,673 rpm in 4th, 21.5 s into a
  pull. Three more at part throttle (2 twice at 1,400–1,900 rpm pulling
  away in 60 °C air, 4 once at 3,232 rpm) — **`103`'s spell on 2 in 5th
  at 3,000–4,000 rpm did not come back**. Fits *the owner's* own words at
  the car: a few knocks, far fewer than the other day. Eighteen seconds,
  one drive; he watches it on the MFD. **Not a rate held to his 0.3 a
  10 s** (the audit, 27/12): under the 40 s a row is judged by, over
  several engine speeds, and no knock in 18 s leaves up to 1.66 a 10 s
  (one-sided, 95 %).
- **The display's two drives of 22/12** (`display.csv`; the MFD in, no
  capture): **Knocks 7 on each**. The first held a full-throttle pull
  (*the owner*; Air 91.65 g/s, 164 Nm and 92 kW at most) with nothing
  retarded in it (PullRetard and DrvRetard 0.00), the second none
  (*the owner*; Air 35.31 g/s at most, DrvRetard not known) — so the
  fourteen came outside a pull, at part throttle, their engine speed,
  load and cylinder kept by nothing (`../proposals.md` C26, E12). **S4's, not a symptom of its
  own** (*the owner's decision*, 22/12). Fault 0 on both. Against the captures:
  `103` 28 at part throttle by the tool (three or four knocks and a
  stored value, *`103`'s spell read step by step*, above), `109` three, `101` two, none on `94`,
  `97`–`100`, `102` and `107`.
- **The display's drive of 23/12, on release 9** (`display.csv`; no
  capture): **DrvRetard 9.00 °CA on cylinder 2, Knocks 3** — a drive with
  a full-throttle pull in it (Air 92.90 g/s, 168 Nm and 92 kW at most),
  the last pull's retard nought. The largest the display has shown (3.00
  twice, 0.00 once), and what `99` had on the same cylinder, where half of
  the 9.0 was a stored value put back, which DrvRetard takes in and Knocks
  does not. The spark at full throttle is release 3's, untouched since;
  the engine speed, the gear and the air it came in are kept by nothing.
  One drive; watched on the next ones.
- **3rd against 4th** (23/12, *the owner's*: in 3rd it hardly knocks; *measured*
  on `91`–`101`, before release 3's row, full throttle at 4,800–5,900 rpm in
  intake air under 20 °C): **3rd 50 s and one knock, 4th 135 s and six, 5th
  225 s and twelve — 0.2, 0.45 and 0.53 a 10 s**. In 4th one knock came in the
  99 s of the pulls' first five seconds and twelve in the 196 s after; in 3rd
  a pull is over by then. So the spark is found in 4th (`plan.md`).
- **How far from the best the spark stands** (23/12, `ecu/sparkmap.py best`;
  *read in the code and the maps*, the ECU's model and not a torque measured
  here): at full throttle on release 9 and 10, in intake air of 5 °C, 4 steps
  after the ECU's best at 3,300 rpm, 7 at 4,000, 9 at 4,300, 8 at 4,600 and
  5,000, 7 at 5,400, 4 at 6,000; in air of 35 °C 12 at 4,600 and 15 at 5,000.
  Four steps earlier in cold air bring 0.4 / 1.0 / 1.4 / 1.2 / 1.2 / 1.0 /
  0.4 %. **The bus agrees**: a knock's four steps of retard cost 3 to 4 bits
  of about 187 (`97`–`101`; release 3's row not in them), which is what the
  curve gives from there; from the best itself it gives under one. So spark
  taken off for the knock does cost torque here, about 1 % for four steps in
  cold air and 2 to 3 % for as many more in warm. **At a load `A6` of 100 to
  110 nothing is left to gain** (at the best or two steps before it at
  4,000–5,400 rpm), at 120 one or two steps. **What a row can take back
  within the rule is `plan.md`'s to find.**
- **The row at 5,000 rpm before the fit** (17/12 night;
  `knockscan.py --cells` log by log, 003.4's median by a scratch
  script, not kept): at 4,800–5,300 rpm and full throttle the six
  logs with 020 and 003 before the throttle model's fit hold **95 s
  and ten knocks, every one on field 4 (cylinder 2) — 1.0 a 10 s**,
  at a spark of 22.5° on four of them (`step2c` 7 s 1, `step2-home`
  23 s 1, `step4` 3 s none, `step5a` 43 s 5) and 23.3–24.8° on two
  (`step6b` 9 s 1, `step5b` 10 s 2). `gate`, at 24.8°, **49 s and
  five: one on field 1, one on field 2, three on field 4**. So the
  knock on this row is **older than the corner and is cylinder 2's**
  — about one a 10 s of full throttle at the original map's spark;
  what the corner's +2.3° added there is the knock on cylinders 1
  and 3, one each (*reasoned*: two events). Cylinder 2's own rate is
  not shown to have moved (3 in 49 s against 10 in 95 s).
- **The pulls 020 never rode, read from the bus** (18/12, *the owner's*
  request; `tools/knockbus.py`: 0x280's b4 − b1 frame by frame, one
  cylinder's retard a frame that stands over both its neighbours, in
  **bits** of the ECU's torque byte — about °CA at 4,700–5,900 rpm on
  the images of 17/12, more bits a degree the further the spark stands
  from the ECU's optimum; a retard that grows by two bits counts as
  another knock; no cylinder named; `ecu/README.md`, *The torque bytes
  of 0x280*. Beside 020 on `86`–`88` it has a knock in 12 of the 13
  pulls 020 shows 1.4 °CA or more in and in none of the 33 clean ones;
  on the original's spark it is blind from about 5,900 rpm. **The
  converter shows the same from its version 3.0** — `PullRetard`,
  `DrvRetard`, `DrvKnocks`, flashed 19/12; canfuel's
  [`frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md), *The knock control's retard through a pull*.)
  Every pull of `42`–`88`, 442 of them, each read from a second of
  full throttle on; a pull's state — the load on its cap or not — by
  `changecheck.py`'s rule on b7 wherever it holds two seconds in 3rd
  or 4th at 3,500–5,300 rpm (a scratch scan over `knockbus.scan()`,
  not kept):
  - **The low state knocked: the cap's extra spark was taken back.**
    On the images of 12–16/12 (`67`–`84`: the original's spark at
    full throttle, five days' weather) **a retard in 28 of the 33
    pulls on the cap and in 6 of the 40 at the true load** — 1.55
    against 0.34 knocks a 10 s; at 4,800–5,300 rpm 2.2 against none
    in 79 s, at 5,300–5,900 1.9 against 0.8. On the original itself
    (`42`–`66`) 45 of 66 against 19 of 38. **`81`, every classed pull
    on the cap** and the spark 3.5–5° earlier than the map at the
    true load (H23, *The pulls after the fit*): **a retard in 14 of
    its 16 pulls, 40 knocks in 211 s**, 2 to 6 bits; `83` and `84`,
    the same image at the true load: none in 7 pulls, one pull in 7.
    So what was left open there — whether the knock control allowed
    the low state's spark — is answered: **it did not**; and what the
    two states' 020 showed on four drives against four (*Against the
    meter's two states*, above) stands on 73 pulls of one week.
  - **The fitted model, drive by drive** (every classed pull at the
    true load). **`85`** — the fit alone, the original's spark, 020
    not logged — **a retard in 10 of 26 pulls, 14 knocks in 335 s**:
    5 at 4,800–5,300 rpm (0.4 a 10 s), 2 at 5,300–5,900, **7 from
    5,900 rpm in 36 s**, the largest 8 bits at 5,350 rpm — the top
    knocked before the corner was put there. `86` (`gate`) 8 of 16
    pulls, 14 knocks in 164 s (at the top a floor: 4 from 5,900 rpm
    where 020 has twelve). **`wot3`'s two drives (`87`, `88`) 4 of 31
    pulls, 8 knocks in 401 s: none from 5,900 rpm in 72 s, none under
    4,800 in 122 s**, five on the row at 5,000 rpm in 84 s, all on
    `88` — three retards, two of them grown in two steps, where 020
    has two knocks and a value put back.
  - **The large retard as the plate opens has faded since 17/11.**
    Ten bits and more, to 26 — a stored retard put back as the
    full-load region is entered (*reasoned*: `ecu/README.md`, *Knock
    control*, *It remembers by region*; 14 of the 18 stand in the
    first half second read, one more as the engine crosses 5,000 rpm,
    a region's edge; all at 4,200–5,500 rpm): **16 of 88 pulls on
    eight of the nine drives of 3–17/11** (`42`–`54`; `54` alone
    seven), **2 of 62 on 26/11–2/12** (`55`–`62`), **one of 219 on
    8–16/12** (`80`, 10 bits at 4,760 rpm), **none of 73 on the fitted
    model**; at the true load alone 8 of 31 pulls to 2/12 and none of
    88 since, so not the load's state. 020 has the same (the table
    above: field 4 to 9.0–12.7 °CA at 3,000–4,700 rpm on the drives to
    2/12, to 2.2 on 10/12; under 4,800 rpm one knock in 13 minutes on
    `gate` against 5.4 a 10 minutes on the logs before). **What it
    went with is not known**: the frost (daily means of 2–7 °C on the
    drives to 17/11, under zero from 24/11 to 2/12 — but `86`, at
    5–10 °C again, holds none in 16 pulls); the repairs in between
    (the probes' sockets, the earth point C on 4/12, Step 1 on 8/12);
    the battery off, the ECU unplugged or written every day or two
    from 4/12, each emptying what the control keeps by region — which
    on 3/11 did not stop `42`, the first drive after the write,
    holding two within the hour; and from `85` the fit. **Whether it
    is back once an image has stayed for weeks, the display's
    `DrvRetard` would show with no VCDS.**
- **Not the rev limiter** (12/11): the retard starts at 5,300–5,500 rpm
  while the engine still climbs freely, comes cylinder by cylinder in
  0.75° steps, and the limiter sits at about 6,300 rpm.

**What cylinder 4 gives under load, from the bus** (12/11 night;
`tools/drivescan.py`): **4 gives 2–4 % of a stroke less than 1** — the
two cylinders the crank wheel reads alike — from 1,600 rpm up, at every
load from part to full, on every drive since 24/9; at part load too,
where 020 reads no retard. At idle 1 less 4 about +3 to +5 % since the
VW leads (+10 before; S1, *The long view of 1 and 4*).
**The ECU's own roughness says the same** (*owner*, 19/12: on the
converter's 3.0 "4 is the weakest in Rough at part throttle"; *measured*
on the frame 0x6B0, `ecuframe.evaluations()` by engine speed and `A6`):
202's mean by cylinder, higher rougher, on `91` — at a standing idle 1
+0.11, 2 −0.60, 3 +0.21, 4 +0.20; at 1,000–2,000 rpm under load 60 1
+0.38, 2 −0.72, 3 −0.29, **4 +0.52**; at 2,000–3,000 rpm 1 +0.37, 2
−0.87, 3 −0.42, **4 +0.89**, and at load 60–100 **4 +1.17**; at load 100
and over 1 −1.97, 2 −1.28, 3 +1.39, 4 +1.66. `90` the same at part load
(4 +0.90 to +1.50, 2 −1.1 to −1.5). The ECU reads its segments through
its own learnt wheel adaptation, so this is a second instrument, not
the same arithmetic as `drivescan.py`'s; it names 4 the roughest off
idle and 2 the calmest, as the bus has had it since 24/9. *Not a new
symptom* (the cloud's view, put to the owner 19/12).

**The whole range on the frame — eleven drives, and the overrun** (22/12;
*the owner*: on the MFD 4 reads the roughest under load on today's
drives — `display.csv`, 13:47, driving: 1 +0.17, 2 −1.38, 3 +0.42, 4
+0.86, 2 not once over nought on the drive to then — and the whole
engine is to be read, not the idle alone. *Measured*: one evaluation a
batch from 0x6B0 on `91`, `94`, `97`–`103`, `107` and `109`, warm, by
engine speed and `A6`, by a scratch script on `ecuframe.read_both()`,
not kept). **With the fuel cut — nothing burning — the ECU's roughness
reads the same four figures on every drive**, 1 and 4 over nought, 2
and 3 under, growing with engine speed (the median of 9 to 11 drives,
each within 0.3 of it to 4,000 rpm, 0.5 above):

| overrun, `A6` under 20 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 1,600–2,000 rpm | +0.47 | −0.58 | −0.54 | +0.53 |
| 2,000–2,500 | +0.63 | −0.75 | −0.67 | +0.74 |
| 2,500–3,000 | +0.84 | −0.99 | −0.88 | +1.01 |
| 3,000–3,500 | +1.14 | −1.27 | −1.10 | +1.25 |
| 3,500–4,000 | +1.27 | −1.48 | −1.25 | +1.42 |
| 4,000–4,500 | +1.24 | −1.56 | −1.31 | +1.58 |
| 4,500–5,000 | +1.07 | −1.41 | −1.14 | +1.47 |

**So part of what the display's Rough shows off the idle — 4 high, 2
never over nought — is the pair 1 and 4 against the pair 2 and 3, and
it is there with no combustion at all**: the two halves of the crank's
wheel, which band 1 learnt (`Learn 11`) does not take out of the words
0x6B0 carries (*reasoned*: where the learnt correction enters `CBF0`–
`CBF6`, and whether the bands above 2,520 rpm are learnt, is not read —
the frame carries band 1's bit alone; `../proposals.md` C25). **The
pair's term is no constant to take off**: half of (1 + 4) − (2 + 3) is
+1.4 on the overrun at 2,000–2,500 rpm and +0.6 to +0.8 at `A6` 40–90,
+2.7 at 3,500–4,000 rpm on the overrun and −0.8 to −1.2 at part load
there — so one cylinder against the other pair is not read off it at
all, on the display or here.

**The pair's term with the fuel counter standing, and at the idle**
(22/12, *the owner's* question whether nought is the trim's right
target when 202 reads 1 and 4 over nought with nothing burning; a
scratch script, not kept: the evaluations with 0x480's fuel counter
still for a second round them, warm, the car moving; the same eleven
drives). (1 + 4 − 2 − 3) / 4, the drives' median:

| engine speed, rpm | 1,400–1,600 | 1,600–1,800 | 1,800–2,000 | 2,000–2,250 | 2,250–2,500 | 2,500–2,750 | 2,750–3,000 | 3,000–3,500 | 3,500–4,000 | 4,000–4,500 |
|---|---|---|---|---|---|---|---|---|---|---|
| the pair's term | +0.49 | +0.63 | +0.61 | +0.71 | +0.88 | +1.06 | +1.15 | +1.32 | +1.47 | +1.52 |
| drives | 4 | 8 | 11 | 11 | 11 | 11 | 10 | 10 | 10 | 10 |

**One figure on every drive** — each within 0.03 to 0.05 of the median
to 3,000 rpm, 0.1 to 0.25 above — **and nothing inside the pairs** (1
less 4 −0.04 to −0.11, 3 less 2 0 to +0.07 to 3,000 rpm): the crank
wheel's two halves, the alternation the bus's engine speed carries at
0.217 % (`cylscan.py --wheel`; *What `IdleHealth` is made of*: about 8
of a grade). It stands through band 1 (1,520–2,520 rpm) with the band
learnt: the learning does not take it out of these words.
**At the idle it is not read**: there is no fuel cut under about 1,400
rpm. Three ways to it: the law through the bands to 3,500 rpm, the
engine speed to the power 1.28, gives **+0.22 at 790 rpm** (a straight
line through nought from the lowest band +0.26, the square +0.14); and
the ECU's roughness against the mark's level, which has the wheel taken
out — at equal roughness 1 and 4 stand 1.2 points of level over the
four's mean and 2 and 3 as much under on the 26 pieces of `97`–`103`
(S1, *The ECU's roughness is each cylinder's level*), 1.4 to 1.6 on
`108`'s trimmed stop: **+0.12 to +0.16** of the ECU's unit. **So at the idle 202 reads 1 and 4 about
0.15 too rough and 2 and 3 as much too smooth** (0.12–0.22) — a
quarter to a third of what the bus's speed carries there (5.0 points of
level). What that does to the trim: S1, *The target, were it the
wheel's*.

**By the code** (22/12 evening; `../../ecu/README.md`, *Misfire
detection*, *Where the wheel's correction enters*): **on the fuel cut
the ECU stores each segment's time as measured** (`0x0DDE3`), because
the cut is where it learns the wheel; with the fuel on it stores the
time corrected. So the table above is the wheel uncorrected, as the
code means it — which is why it stands through a learnt band — and it
is no measure of what the trim or a count works on. **With the fuel
on** (eight drives, a steady light load, the pedal held within three
counts for a second, `A6` 35–70; a scratch script, not kept) the same
term reads **+0.36 at 1,520–2,000 rpm, +0.33 at 2,000–2,520, +0.25 at
2,520–3,000, −0.13 at 3,000–3,520, −0.63 at 3,520–4,000** (the cut's
beside them +0.62, +0.81, +1.09, +1.35, +1.48): a half to three
quarters taken out at the speeds a count is made at, and past 3,000 rpm
the sign turned — the correction's or the engine's, not told apart.
Of the three ways to the idle above, the law through the bands rests
on the cut's figures and falls; **the 0.12 to 0.16 from the mark's
level, read with the fuel on, stands alone**. *Not on the bus*: which
of the bands above 2,520 rpm are learnt (the frame carries band 1's
bit; a band not learnt runs on band 1's correction).

**What the wheel cannot make** — 1 less 4 and 3 less 2, each pair on the
same teeth (within 0.2 of nought on the overrun to 4,000 rpm, 0.4
above); units of roughness, the median of the drives, each drive within
0.2–0.4 of it:

| engine speed | 1 less 4, `A6` 40–90 | 90–130 | 130 and over | 3 less 2, `A6` 40–90 | 90–130 | 130 and over |
|---|---|---|---|---|---|---|
| 1,600–2,000 rpm | −0.4 to −0.9 | | | +0.3 to +0.8 | | |
| 2,000–2,500 | −1.0 | −1.5 to −2.0 | | +0.6 to +0.8 | +1.3 to +1.9 | |
| 2,500–3,000 | −0.8 to −1.1 | −1.4 to −2.1 | −2.6 | +0.5 to +0.7 | +1.3 to +2.1 | +2.4 |
| 3,000–3,500 | −0.8 to −1.2 | −1.8 to −2.6 | −2.8 | +0.5 to +0.9 | +1.6 to +2.5 | +2.5 |
| 3,500–4,000 | | | −2.9 | | | +3.3 |
| 4,000–4,500 | | | −3.8 | | | +3.7 |
| 4,500–5,000 | | | −4.3 | | | +2.9 |
| 5,000–5,600 | | | −4.7 | | | +2.7 |

**4 is rougher than 1 and 3 rougher than 2 under load on every one of
the eleven drives, more with more load** — the two contrasts and the
signs `drivescan.py` had in November from the bus's engine speed.
**The fuel split has not moved them** (*measured*, `drivescan.py`
again, per cent of a stroke at b7 45–90 and at 140 and over, the median
of the cells — a stroke's work, so the signs are the other way round
from the roughness): on the factory's rows from 1,480 rpm, which fed 1 and 4
(`66`, `75`), 1 less 4 +2.9 and +1.8 %, 3 less 2 −3.4 and −3.3 %; on
`fuel34b`'s, which feed 3 and 4 (`91`, `107`, `109`), **+1.9 and +1.4
%, −2.6 and −3.9 %** — 2.3 % of fuel taken from 1 and given to 3 moved
each contrast under one point at part load, inside what the cells
differ by (0.5–1.5), and at full load not at all. *Reasoned*: under
load a cylinder's work is its charge of air; near lambda 1 fuel moves
it little, so **no fuel cell makes up 4's or 3's two to four per
cent** — the maps from 1,480 rpm are for each cylinder's mixture, not
its work (the fuel at part throttle, `plan.md`). **Read with care at the top**
(*general*): 3 and 4 are neighbours on the crank and fire one after
the other, and a figure that grows with load and engine speed on two
neighbours is also what the crankshaft's twist gives a wheel read at
one place, with the four cylinders' work the same; at part load and
1,600–3,000 rpm, where the twist is small, the contrasts are a half to
one unit. What the crank cannot say, the knock control says in part (2
the cylinder that knocks, 4's field almost never moving: the best
filled against the least), and the front probe by cylinder off the
idle says for the mixture (*The mixture by cylinder off the idle*,
below). **Not a new
symptom** (*the owner's decision*, 22/12): the same observation as
19/12's, S4's own third part.

**The mixture by cylinder off the idle** (23/12, for *the owner's*
question whether `../proposals.md`'s F8 could serve C23; `102`, `103`,
`107`, `109`, `115` and `116`, 38 minutes steady on the lambda loop at
1,500–3,600 rpm; `tools/probedrive.py`). The front probe at every
conversion (0x6B3) read against the engine's cycle as at the idle (S1,
*The mixture by cylinder, from the front probe*), the phase kept through
the drive by the ECU's own cylinder counter. The first try, 22/12, took
the size of two-second pieces and found the noise; added up with its
sign over minutes **the ripple is there on every drive** (*measured*):

| mV, error 0.4–2.4 | `A6` 30–40 | 40–50 | 50–60 | 60–75 | 75–95 | 95–130 |
|---|---|---|---|---|---|---|
| 1,500–1,900 rpm | 6.7 | 12.3 | 13.1 | 14.1 | 12.9 | |
| 1,900–2,200 | 5.7 | 9.6 | 10.5 | 11.8 | 10.1 | 8.7 |
| 2,200–2,600 | 3.4 | 5.8 | 8.5 | 9.7 | 7.8 | 5.6 |
| 2,600–3,000 | 1.6 | 3.6 | 5.6 | 6.0 | 6.2 | 4.4 |
| 3,000–3,600 | 0.3 | 2.4 | 4.9 | 4.5 | 5.4 | |

(46 to 80 at the warm idle; 0.1 to 3.8 at 0.8 of the frequency beside
it.) Its angle turns with the load and the speed as a volume of gas on
its way to the probe makes it, one law on every drive.
- **It is the maps' own** (*measured*, by that law): 3 and 4 are fed 0
  to 4 steps of 1/128 over 1 and 2 there, and the ripple follows those
  steps. ~~**What the engine adds is about a step**: 1 less 4 −0.4 to
  −0.8 (±0.3), 2 less 3 +0.6 to +0.7 (±0.2), whichever lag the probe is
  given; `116` alone −1.2 to −1.8 and +0.8 to +1.1 (±0.5 to 1.2).~~
  *Corrected by the search of 23–24/12, next: these captures moved both
  contrasts together, and one gain was taken for the two.*
- **The check**: a step's angle carried back to the idle by the law
  stands 7 to 23° from the one fitted on the idle's bytes, which this
  reading does not use. The cylinders are named right.
- **At the idle 4 reads 4 to 5 steps richer than 1 at equal bytes; off
  it** ~~about one~~ **three to four** (next).
- **3 is not lean of 2 by more than a step off the idle either.** What
  it gives short under load (3 less 2, below nought on every drive) is
  no want of fuel.
- **Not read**: the pair 1 and 4 against 2 and 3; full throttle, open
  loop; the two contrasts' gains apart, since the maps moved both
  together.

**Found by driving, and what it corrects** (the night of 23–24/12, `120`–`130`,
release 10; the `part` cells of each cylinder's factor moved over CAN, held in
5th at 65–85 km/h; 2,000–2,700 rpm at `A6` 40–75; `tools/tunestep.py`, the
sizes by scratch scripts). *Measured*, the front probe's ripple once a cycle
as it stands at 2,350 rpm and `A6` 57, on 1 / 2 / 3 / 4:

| steps added over the maps | capture | s | ripple, mV | level by it, 1 less 4 / 2 less 3 |
|---|---|---|---|---|
| nought | `120` before its pulls | 243 | 9.98 ± 0.60 | −6.7 / −3.0 |
| +1 / +2 / −1 / −2 | `121` | 253 | 5.83 ± 1.00 | −3.7 / +0.1 |
| nought, after pulls | `122` | 184 | 9.81 ± 0.82 | −6.5 / −2.8 |
| +1 / +2 / −1 / −2 | `123` | 300 | 5.67 ± 0.44 | −3.6 / +0.1 |
| +3 / +4 / −3 / −4 | `124` | 262 | 8.04 ± 0.96 | +0.4 / +4.1 |
| +3 / +1 / −1 / −4 | `125` | 290 | 2.12 ± 0.48 | +0.4 / −0.9 |
| **+3 / +2 / −1 / −4, kept** | `130` | 202 | **0.50 ± 0.44** | **+0.3 / +0.1** |

- **The four burn alike there now**: a twentieth of the ripple is left, and
  that needs no law of the probe to be said.
- **The two contrasts do not make the same ripple** (*measured*, by the sizes
  alone, which no age of the probe's sample changes): a step of 1 less 4 1.55
  mV (1.28–1.62), a step of 2 less 3 2.01 (1.78–2.18), 20° off the quarter turn
  between them. With one gain for both the seven sizes do not fit (χ² 8.6 for
  0.1). The tool's law had one, a quarter too large for 1 less 4: it said −3.8
  where the cylinders stood 6.7 steps apart, asked for too little and stopped
  as it was meant to. **Put right the same day**; by it the captures before
  read −5.5 to −6.0 (`103`, `107`, `109`, `116`), the same story from drives
  the new gains were not made of.
- **What the engine itself adds**: **1 less 4 −3.65 steps (−4.15 to −3.50), 2
  less 3 +0.06 (−0.26 to +0.22)** — 4 burns some 2.9 % richer than 1 at part
  throttle for the same fuel, 2 and 3 alike. At the idle it is 4 to 5 steps.
  So the difference is there **at every speed read**, and the argument of 23/12
  against injector 4 (H7) falls with the figure it stood on.
- *Reasoned*, **less air into 4 fits best**: the same fuel on less air burns
  richer **and** gives less work, and 4 gives 1.4 to 2.9 % less work than 1
  under load on every drive (above); an injector that flows 3 % more
  would make 4 richer and, near lambda 1, no weaker. Not told apart by
  anything read. For the engine's evenness it is all one: the fuel is level.
- **Not explained**: the ripple's angle turned by 21 to 38° on `121`–`123`
  against `120`, `124` and `125`. The probe's sample is some milliseconds old by
  the A/D scan's place — 3 ms after every key-on on `102`–`116`, slipping once
  the engine has passed about 5,000 rpm (`109`: 3 to 6 or 7) — and at the most
  that makes 21° of it; the frames of `-tel9` do not send the place. The purge
  valve is not it. Release 11 sends the place again (0x6B6's page 9; on `132` the sample 2 ms old in 52 %
  of the passes, 8 ms in 27 %).

**Release 11 read** (`132`, 24/12 night: the correction's fuel now in the maps,
nothing added over CAN). *Measured*:
- **The mixture is level**: 1 less 4 +0.1 ± 0.3, 2 less 3 −0.2 ± 0.3 of a step
  over 354 s in 5th; the engine's own part −3.4 ± 0.3 and −0.3 ± 0.3
  (`probedrive.py`), as the search gave it.
- **Cylinder 4 pays for it at a light load** (moving, `A6` 22–48, 2,000 rpm and
  over; the ECU's roughness and its counts, scratch scripts). 4's mean roughness
  by the fuel it was given there:

  | steps on 4 | captures | 4's mean roughness | evaluations of 4 at 4 units and over, a 1,000 | counts on 4 | on 1 | min |
  |---|---|---|---|---|---|---|
  | nought | `97`–`122`, seven read (not `103`) | 0.50 to 0.71 | 1 to 10 | 29 | 14 | 35 |
  | −2 | `121`, `123` | 0.92, 0.83 | 3, 6 | 1 | 0 | 5 |
  | −4 | `124`, `128`, `130` | 1.05, 0.75, 1.09 | 5, 12, 9 | 9 | 1 | 9 |
  | **−4, in the maps** | **`132`** | **1.15** | **20** | **14** | 1 | 4.4 |

  (`121` is not in the first line, `122` is; `103` read the four in another
  pattern, 4 at −0.10. The minutes and counts are of every drive on that fuel,
  `101`, `103`, `125` and `129` with them.) **The mean is
  the firm part: it follows the fuel step by step.** The counts are not — six of
  the 14 fell within 5.3 s at 45 km/h and 2,240 rpm — and `132` was driven
  mostly with the A/C on, though 4 read 1.32 before it came on too.
- *Reasoned*: 4 on the same mixture as the others gives less work, which is what
  *less air into 4* says and an injector that flows too much says less well: that
  one would be put right by less fuel. **It supports that reading (H2), and
  no rank moves on one drive.** Under load (`A6` over 48) one misfire was
  counted in 12.4 minutes. Whether 4 should get a step or two back at a light
  load was `../proposals.md` C41; a little went back in release 13 (`plan.md`,
  *Release 13*, 5; *Release 13's drive*, below).
- **Most of `132`'s counts on 4 are the closed throttle's flag's, not the
  cruise's** (24/12; *measured*): of its sixteen off the idle twelve came within
  0.4 s of a closing, five of them in five seconds of the flag's chatter at about
  2,235 rpm and `A6` 32–35; two at a steady pedal. And over ten drives 4's mean
  roughness follows the fuel it is given (r −0.83, about 0.1 of a unit a step)
  but its counts do not: 1.1 a minute before, 1.0 on four steps less.
- **The spark** at the pull in 2nd within a step of the map less the intake
  air's from 4,200 to 6,100 rpm, no knock (4.7 s, 14 °C). **Two knocks on 1**, 4.5
  °CA each, 0.3 and 0.5 s into a pull in 3rd (4,077 and 4,105 rpm, `A6` 148 and
  146, 14 °C), at 18.75 °BTDC: at most one step more than release 10 gave there.
  1 knocked once in the four captures of the search, 2 ten times. Half a second
  judges no row.

**Release 12's first pulls** (`134`, 25/12 night; release 11's maps, the intake at
10–12 °C; `ecuframe.py --knocks`, `knockbus.py`, `tipinscan.py`). *Measured*: five
pulls at full throttle, 2nd to 5th, to 6,160–6,375 rpm, 35 s in all; **one knock, on
2, +3.0 °CA at 5,040 rpm in 5th, 5.4 s into the pull** (`A6` 142), and two stored
values put back. Full throttle at 4,800–5,300 rpm in 5th 8.0 s; at 4,800–5,900 rpm
under 12 °C 25.6 s with the one knock. With the search's 63 s at that row's one step
(*The spark over CAN*, below) one knock in some 71 s, 0.14 a 10 s, inside his limit
of 0.3 — too few seconds to say more. b7 at full throttle 191 at 4,500 rpm: the air
mass meter's state high. Five reopenings, none slow (the longest 0.15 s). **The knock
in warm air, the plan's question, was again not driven**; it was on `136`, next.

**Release 12's drive** (`136`, 25/12 late night; release 11's maps; `ecuframe.py
--knocks`, `tunestep.py`, `tipinscan.py`, scratch scripts). Eighteen pulls. *Measured*:

| full throttle at 4,800–5,900 rpm, the intake air | s | knocks | a 10 s |
|---|---|---|---|
| under 12 °C | 174.5 | 17 | **0.97** |
| 12–20 °C | 57.9 | 1 | 0.17 |
| 20–30 °C | 18.1 | 0 | 0 |
| 30 °C and over | 7.1 | 0 | 0 |

- **All of them on 2 and 3**, twelve and seven with the one at part throttle (2, 2,576 rpm,
  `A6` 68); 1 and 4 none. 3 to 4.5 °CA at a time, one cylinder, put back within seconds.
  At 4,300–4,800 rpm none in 96 s.
- **Warm air is answered**: no knock over 20 °C, 25 s of it at the row and the pulls after
  the quarter of an hour's idle — the prediction of release 11 borne out as far as so few
  seconds say.
- **The row at 5,000 rpm is over his limit of 0.3 on this drive** (0.62 a 10 s at
  4,800–5,300, `tunestep.py`: go back a step), **on the spark that had not been**: 22.5°
  there as on `94`, `97`, `98`, `107` and `134`, and at 5,300–5,900 rpm 24.0° for the 25.5 to 27
  of those. Under 12 °C at 4,800–5,900 rpm: 2 knocks in 188 s on `94`–`101`, none in 82 s on
  `102`–`116`, 3 in 88 s on `120`–`130`, 1 in 27 s on `134`.
- **Not the mixture**: the front probe 0.88 V at full throttle, the injection for the air as
  on every drive before (388.6 for 387 to 390), and the maps feed all four alike there from
  4,000 rpm. Fuel is no answer.
- **What was different**: the largest charge on file, 529 mg a stroke for some 500 (`A6` 144
  for 140), and the hottest oil, 112 °C behind the last pulls (`81` had
  111, three more 110; 107.4 was the warm stop's highest, itself the highest of its kind); one pull of 93 s in 5th — but the rate is 0.7 to
  0.8 in a pull's first twenty seconds already, 1.3 after forty. `120` had such a charge
  and 2 in 73 s. The tank was
  filled between `132` and `134`, the same OMV MaxxMotion 100plus as always (*owner*), so the
  petrol is no suspect. *The owner*: the pulls were rather long that night. *Not known* which
  of the first it is; one drive.
- **The spark's step** (*by the ECU's own maps*): one back in the row at 5,000 rpm costs 0.3
  to 0.5 % of torque there. The knock control holds it meanwhile. **The step back is in
  release 13** (*the owner*, 26/12; *Release 13's drive*, below).
- **The mixture level in 5th**: 1 less 4 +0.1 ± 0.3, 2 less 3 0.0 ± 0.3 of a step, 422 s.
- **Cylinder 4 at a light load, the A/C off: the fuel's doing.** Its mean roughness 1.03
  units (`137` 1.01) where 1.0 to 1.3 was predicted for the fuel and under 0.8 for the A/C. At
  a steady open pedal, `A6` 22–48, 1,800 rpm and over, the closed throttle's flag clear a
  second and more (`closedflag.py`, which keeps the selection since 27/12): **five counts on 4
  in 1,282 s on the twelve drives before its four steps went (`97`–`120`), 24 in 898 s on the
  seven since (`128`–`137`)**; 16 of them `136`'s, in 469 s, mostly at 2,050–2,450 rpm and `A6`
  34–42; on the others one in all of it (cylinder 1, `101`). *(Until 27/12 this stood as 5 in
  838 s on six drives and 22 in 836 s on five, 15 of them `136`'s: a scratch script's that
  waited two seconds after the flag and whose drives cannot be named again — the audit's A020
  K03.2; the picture is the same.)* A little went back to 4 in release 13 (*the owner*, 26/12:
  +2 at a load of 36 and +1 at 43 from 2,000 rpm, taken from 1; `plan.md`, *Release 13*, 5; read next).
- **Twelve reopenings, none slow from 4,000 rpm; one slow lower down**: 2,031 s, 3rd, 0.93 s
  from 3,090 rpm, 8 % missing, the cap clear — the kind known from 2nd (`refuted.md` D20).
- b7 190 at full throttle: the air mass meter's state high. The air a stroke the highest of
  60 captures.

**Release 13's drive** (`140`, 26/12 evening; the row at 5,000 rpm a step back, cylinder
4 two steps and one richer at a light load; `ecuframe.py --knocks`, `knockbus.py`,
`tunestep.py`, `probedrive.py`, `tipinscan.py`, `closedflag.py`, scratch scripts). Six
pulls, four of them in 4th and 5th, two of 73 and 76 s in 5th, the intake air 24
falling to 10 °C. *Measured*, full throttle by the spark map's row:

| | s | knocks | a 10 s | of it under 12 °C |
|---|---|---|---|---|
| 4,300–4,800 rpm | 36.5 | 0 | 0 | |
| 4,800–5,300 rpm | 55.5 | 1 | 0.18 | **0 s** |
| 5,300–5,900 rpm | 94.0 | 3 | 0.32 | 26.4 s, 2 knocks |

- **Five knocks, two on 2 and three on 3**, 1 and 4 none: 3 at 5,403 rpm (15 °C), 3 at
  5,260 (12 °C), 3 at 5,818 and 2 at 5,862 (10 °C), all in 5th; and 2 once at part
  throttle (2,314 rpm, `A6` 71, 2nd). Three stored values put back.
- **The step back is in force and not judged**: the spark at 4,800–5,300 rpm 21.0° at
  the median for `136`'s 21.75, one knock in 55 s — but what was predicted is that row
  in air under 12 °C, and the drive has no second of it there: the first pulls came at
  24 to 13 °C. `136` had 11 knocks in 119 s there.
- **The row at 5,600 rpm, which release 13 left**: over `136` and `140` together 8
  knocks in 81.6 s at 5,300–5,900 rpm in air under 12 °C, about one a 10 s (0.42 to
  1.93 at 95 %), his limit 0.3. **They are three pulls' in all** (the audit's A020
  K04.1): `140`'s 26.4 s under 12 °C are the last seconds of one pull of 76 s in 5th,
  its two knocks 1.9 s apart at 73 and 75 s into it (3 at 5,818 rpm, 2 at 5,862);
  `136`'s six are two pulls', two at 26 and 34 s and four at 64 to 91 s of the pull of
  93 s, with two more pulls there clean. **`140` alone says nothing either way**: 2 in
  26.4 s is 0.09 to 2.74 a 10 s. The plan had said that row stays "unless a drive
  before then shows it needs one too"; two drives leaned that way, on a minute and a
  half. **No step is taken** (*the owner*, 27/12, after the night's pulls, next but
  one: the knock as it is is acceptable and watched); `../proposals.md` C59, closed.
- **The mixture level in 5th**: 1 less 4 −0.4 ± 0.3, 2 less 3 −0.4 ± 0.3 of a step, 376 s
  (`tunestep.py`: DONE).
- **Cylinder 4 at a light load** (a steady open pedal, `A6` 22–48, 1,800 rpm and over,
  239 s): **one count on 4, 0.25 a minute, for `136`'s sixteen in 469 s**, none on the
  others; **its mean roughness 1.00 units for 1.02** (the four −0.40 / −0.80 / +0.20 /
  +1.00), where 0.8 to 0.9 was predicted. At `A6` 48–110, 443 s: 1.25 for 1.14, no
  count. The counts as predicted on four minutes, the roughness not: two steps of fuel
  did not move it, where ten drives had it at 0.1 of a unit a step.
- **The pair by the front probe there** (`probedrive.py`; the ripple once a cycle, 1 and
  4): at 1,900–2,200 rpm 3.6 mV at `A6` 30–40 (0.7 on `136`), 2.2 at 40–50, 1.1 at 50–60
  (1.2); at 2,200–2,600 rpm 0.6, 2.8 and 1.3 mV. The mixture stands apart where the
  cells were moved and is level from `A6` 50, as built.
- **Six reopenings, none slow in 3rd and up** (the longest 0.13 s); **one slow in 2nd**:
  2,054 s, 1.05 s from 3,082 rpm, 9 % missing — the known kind (`refuted.md` D20).
- **The closed throttle's flag**: 14.8 flips a minute of driving, 0.88 episodes of
  chatter, the spark's step at a flip +0.75° over the cells moved; 32 fuel cuts, none
  at a held pedal; eight of the ECU's misfires with the car moving, six within 0.6 s
  of a flip.
- b7 189 at full throttle at 4,500 rpm: the air mass meter's state high, both pulls
  that read it.

**The night's pulls on the display** (27/12, about an hour to 01:45, 46 km, the MFD in,
no capture; release 13; *the owner*, and page 5 as photographed). *Owner*: many pulls,
long ones in 5th nearly to the limiter; the first two wholly without a knock, then
cylinder 3 knocked once in each. *Measured* (the display): **Knocks 4** over the drive
— every step of the ECU's on any cylinder's retard, a stored value put back none; by
the same rule `140` counts 6 and `136` 29 — **DrvRetard 3.00 °CA, on cylinder 3**, the
pull's 1.50 at the photograph (3.00 at most; on 2 then, 3 at most); 169 Nm and 94 kW
at most, the air 118 g/s, the oil 97 °C at the stop.
- **It is `140`'s picture, not `136`'s**: one step of 3 °CA late in a long pull in 5th,
  on 3 (and on 2), put back within seconds; nothing early in a pull, nothing on 1 or 4.
  *Not known* from a display: the seconds at full throttle, the intake air at each
  knock, the engine speed — so no rate against his 0.3 a 10 s can be made of it; one
  knock in a pull of 75 s would be 0.13.
- **The owner's word, 27/12: the knock as it is is acceptable to him, and he goes on
  watching it** on the display, drive by drive. No step back at 5,600 rpm, no drive
  made to read the row at 5,000 rpm in cold air; captured pulls are read as they come
  (`knockbus.py`, `ecuframe.py --knocks`), and one that reads like `136` is said to
  him at once. S4 stays open as it is, watched.

**The spark over CAN** (the same night, `120`, `128`–`130`; `tools/tunestep.py`;
full throttle in 4th and 5th where the step acts; a step 0.75 °CA earlier).
*Measured*:

| engine speed | steps added | s | knocks | a 10 s |
|---|---|---|---|---|
| 3,000–4,300 rpm | +2 | 90 | 1 | 0.11 |
| | +3 | 47 | 0 | |
| 4,300–4,800 | +2 | 71 | 1, in warm air | 0.14 |
| | +4 | 41 | 3 | **over** |
| 4,800–5,300 | +1 | 63 | 0 | 0 |
| | +2 | 40 | 3 | **over** |

- **+2 / +2 / +1 at 4,000 / 4,600 / 5,000 rpm is within his limit in cold
  air**, by some 65 to 90 s a stretch — provisional, as so few seconds are.
  *By the ECU's own maps* it brings 0.6 to 1 % of torque at the first two and
  0.3 to 0.5 % at the third.
- **In warm air it is not clean**: from 20 °C one knock in 18 s at 4,300–4,800
  rpm — `130` at 1,027.7 s, cylinder 1 by 4.5 °CA at 4,572 rpm, `A6` 141, 5th, the
  intake at 30 °C, the pull after sixteen minutes at the idle. **So nothing was
  kept.** The intake-air map takes nothing off at 4,000 rpm under 40 °C and
  about half of the row at 5,000's there (`../../ecu/README.md`, *The spark by
  the intake air*).
- **Who knocks**: over the four captures 14 knocks, **cylinder 2 ten, 3 three,
  1 one, 4 none**; seven of them on `129`'s +3 / +4 / +2, six on 2. At nought
  (`120`, nineteen pulls) two at full throttle, 2 at 5,216 rpm and 3 at 5,879,
  and two on 2 at part throttle.
- **What became of it**, on his word (24/12): into release 11's main map, the
  warm air answered by the intake-air map (written 24/12, 03:38; *Release 11
  read*).

**The whole range gone through** (24/12, *the owner*: anything else in the
engine's running that is worth going through or mending; the drives of
`94`–`132`, some sixty figures; *measured* unless marked, scratch scripts).
**Nothing is broken in it.**
- **Full throttle**: λ 0.91 to 0.93 from 2,500 rpm to the top, after 032's
  part-load cell (0.95 to 0.97 just after a write); the injectors open 67 to 76 %
  of the time at the top; the load's cap never bites; the air a stroke at its
  most 514 mg, at 4,375 rpm. The knock goes with the intake air (0.9 / 1.4 /
  2.8 % of the half seconds by its thirds) and with the spark (0.4 / 1.5 / 3.7),
  not with λ.
- **Part throttle**: a step of the throttle has its fuel within half a per cent
  (404 steps; two to three per cent rich for half a second after a large lift);
  a pedal taken up from shut has no hole, the ECU's torque at its wish in 0.4 to
  0.6 s; over 512 upshifts the engine falls more slowly than he shifts and does
  not hang. At a load under `A6` 40 the spark stands 5 to 12° under the ECU's
  own best (`../proposals.md` C49).
- **The rest**: the supply 13.16 / 13.53 / 13.77 V at the idle (1, 50 and 99 %
  of the time), the coolant 92 to 99 °C, the altitude factor 0.98 to 0.99, the
  front probe 0.00 to 0.73–0.79 V with no ageing, the knock sensors' levels 20 /
  28 / 10 / 8 and steady, no fault on any capture; the ECU's burst takes 10.6 ms
  as on the factory's code, so the code added costs it nothing; the warm idle
  burns 0.98 ± 0.03 l/h.
- **The secondary air's readiness never completes, and it is no fault**
  (`C51D`, VCDS 100: its bit alone still open on every capture since `94`). *Read
  in the code, the asking run at the desk*: its test is asked for at a start
  with the coolant some 10 °C and more under where it last stood, and a write
  sets that memory to nought; every cool start since 19/12 was the first after a
  write. *Reasoned*: it completes at the first warm idle after a cool start with
  no write between, and **the pump may then run for a moment at a warm idle**.
  `../proposals.md` F10.

**The stroke's scatter by load** (the same script; the four cylinders'
standard deviation of an evaluation, the median of the drives): 0.9 at
a standing idle; **1.0–1.2 at `A6` 20–30 from 1,200 to 3,500 rpm and
at 30–40 to 2,500**, 0.6–0.8 at `A6` 40–110 from 1,600 rpm, 0.8–1.1 from
110, 1.2–1.8 at full throttle over 4,000 rpm (0.6–0.8 on the overrun to
3,500). The light cruise is the least even running the engine has off
the idle, against the lowest threshold; the lambda controller's mean
there is its largest too, +1 to +2 % (`lambda-adaptation.md`, *The loop
by engine speed and load*).
**The spark there is two different ones** (0x6B1 on `101` and `109`, at
1,200–2,500 rpm and `A6` 24–40): 20–26° with the pedal on, **8–13.5°
with it released** — the cells the lift's counts fall in (S3, *Off the
idle on the frame*; `refuted.md` D19, *The closed throttle's flag at a held pedal*;
release 7 brought the released pedal's to the main map's from 1,800
rpm, 22/12 night).
**`tel8r7` read** (`115`, 22/12 night, release 7; `ecuframe.py
--knocks`): one full-throttle stretch, in 2nd to 6,458 rpm with the
intake at 12 °C — **one knock on cylinder 1, 3 °CA, at 5,969 rpm**; five
more at part throttle about 1,280–1,560 rpm at `A6` 57–68 in 1st and
2nd, sixteen stored values put back; 1 / 2 / 3 / 4 3 / 2 / 0 / 1, the
largest retard 6 / 3 / 0 / 3 °CA. The spark's table that release 7 moved
lies under the control's load.

**Why 4, and why the other way round from 3** (*reasoned*; the real
cylinder 4, from the bus; **24/12: 4 burns richer than 1 on the same fuel at
part throttle as at the idle, above — what "fills less" says**): **it is not the other way round** — 4 is a
share short at every load, 3 an amount short only at a small charge;
two things, not one cause with two signs. **Since 17/12 night the
retard is no part of it**: the field that retards is cylinder 2's, and
cylinder 4's own (field 3) almost never moves. What is left for 4: **it
fills or burns a few per cent less** (the crust round its inlet seat,
runner 4's gasket edge, less lift) — which also makes it the least
likely to knock, as 020 has it. **What would tell**: the stethoscope
above each cylinder hot and VW's tappet check, on 4 as well as 3 (*Kept
for later*, 9).

**In the hypotheses** (12/11; no fit-table symbol changed): H5 stays,
weakened at the top; H13 stays; H14 closed
2/12 (`refuted.md` C33; the middle band is not the remap's); H6 fits
that S4 changes between logs; the shared sender earth is against
(`refuted.md` C26). **The idle's ranking is untouched**: S4 is outside
it (*owner's decision*, 9/10).

**In the hypotheses, 17/12 night — the fields by the code** (*the
owner*: yes, bring the hypotheses to it; no fit-table symbol
changed): **H5 is now cylinder 2's window, on G61** — the sensor 1
and 2 share — not 4's on G66; it keeps S4, S5 and S17, and loses
what tied it to cylinder 4: the 2019 P0304, lead 4's loose end
(`refuted.md` C24), the 2–4 % 4 is short, the tick (S22). **H13
gains the top's knock on 3**, the cylinder with the most deposit,
and loses "knock on 4": 4, the second dirtiest, does not retard, and
2, which retards most, is third — so the deposit's order gives the
top's knock and not September's retard. **H1**: a valve of 3 that
does not seat runs hot and can set the charge off at full load
(*general*, weak) — a possible for, where it had nothing. **H20**:
water in a cylinder holds knock down (*general*) — weakly against
on 3. **H6** as before. **The idle's ranking is untouched in its
order** (S4 is outside it); **what is new is a link**: the idle's
weak cylinder is the one that knocks at the top (*How the symptoms
relate*).

### S5. 026's field 4 (cylinder 2 by the code) reads high (knock sensor voltage)

With no load at all, standing in neutral, cylinder 4 reads 20–70 % above
cylinder 1 from about 1,400–2,700 rpm; above about 3,350 rpm the excess
moves to cylinder 1. So **not knock** — knock needs cylinder pressure.
At idle all four sit on the floor. 1 and 4 reading twice 2 and 3 is
explained without a fault (`refuted.md` B2). ⚠ 026 includes the ECU's
amplifier factor. **Fields 1 and 4 are on the same sensor** (the code's
table, 17/12), and by the code — taken as it stands, *the owner*, 17/12
night — they are cylinders 1 and 2, field 4 being 2's (S4, *Which
cylinder a field is*): the excess is 2 over 1 on G61.
**26/11** (`55`, two warm sweeps): as before — 4 over 1 by 53 % at
2,000–2,700 rpm, so neither the probes' sockets nor the brushed earth is
in S5. **2/12** (`62`, one sweep): **not as before** — 1 over 4 by about a
fifth at 1,400–2,600 rpm and 4 over 1 by 43–46 % at 2,600–3,200; 020 at
zero throughout. *Reasoned*: a band that moves between two warm sweeps a
week apart with nothing done at the sensors points at a source that
depends on the day — a part resonating with temperature, or the engine's
own noise at the speeds held — more than at a sensor's contact. One
sweep: watched; the garage at Step 1 (8/12) found nothing else
(*the owner*: "jinak nic"; `idle-log.md`).
**22/12, on the frame, driving** (0x6B1's four levels, 026's own cells,
by engine speed and `A6`, a scratch script, not kept; `101`, `103`,
`107`, `109`): **cylinder 2's window reads over cylinder 1's by a fifth
to two thirds from 2,500 to 4,500 rpm on every drive, and the same with
the fuel cut as at full throttle** — at 3,500–4,000 rpm on the overrun
1 / 2 / 3 / 4 34 / **58** / 24 / 23 (`103`) and 37 / **56** / 29 / 24
(`107`), at full throttle there 39 / 50 / 28 / 37 and 45 / 56 / 30 /
36; level with 1 under 2,500 rpm. So what G61 hears in 2's window is
there with nothing burning: the engine's own noise, not knock, as in
neutral — and in `103`'s part-throttle spell on 2 (S4) the window read
88 against 38 at `A6` 55–90, its highest. *Reasoned*: the knock control
judges a window against its own running level, so a steady excess
costs nothing; one that comes and goes at a cruise is what it would
book as knock (H5; `../proposals.md` C26).

### S11. A hiss at the back of the engine at a warm idle

*Owner*, from 26/9; outlived the new breather and cover gasket. Heard
**on the right side, near the throttle or the hose from the MAF**, only
with his head by the hoses (14/10); moving and covering the hose by hand
changed nothing. On 16/11 heard clearer **a head's height lower**, to his
ear a fault; **17/11 still there on the new lower gasket** — **not the
lower joint** (`refuted.md` C28). Left: the throttle's own air past the
nearly shut plate (*general*) or a leak ahead of the probe (H2). No test
planned.

### S14. Bangs from the exhaust on a downshift without a blip

*Condensed 2/12/2026; the full text in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md).*
*Owner*, 4/10: on a downshift **without a throttle blip** a series of
small bangs, 1–2 s after the clutch comes up; with a blip almost never;
warm; more muffled since the joint behind the converter was sealed.
**27/11, made precise**: **on engine braking as well, loudest downhill in
2nd**, lasting well beyond the 1–2 s the ECU still injects for, **at a
steady rhythm of about 1.5 Hz** (his guess from memory), different from
S2's puff; perhaps S17's resonance at a lower frequency.
**What the bus says** (`coastscan.py`): on an overrun in gear the
injectors shut 0.8–1.6 s after the lift and stay shut to about
1,400–1,750 rpm, so **a downhill in 2nd is fuel-cut nearly throughout**.
*Reasoned*: after the first second what sounds is not commanded fuel
burning, and a 1.5 Hz rhythm at 2,000–3,000 rpm does not follow the
engine's cycle — a part with a period of its own, the engine rocking on
its mounts the other way on the overrun and pressing the exhaust or the
flex against a stop (S17's knock), fits better than a burn. The first
1–2 s, still fuelled, may be the thin charge burning unevenly (more
large steps there, on no one cylinder, 6/11). **What would tell**: the
phone in the cabin through a downhill in 2nd (does the rhythm follow
engine speed?), the clutch in briefly on the same hill where safe;
asked of the garage at Step 1, **which found nothing else** (8/12,
*the owner*). Otherwise the owner's to watch
(*owner's decision*, 4/10).

### S17. A new exhaust sound, from a new place

**A full symptom since 27/11** (*the owner's decision*). *Owner*: a
resonance on the exhaust **over a wide band of engine speeds** (first
heard 15/10 at about 2,200 rpm); under the car on 25–26/11 he moved the
exhaust by hand and heard **metal knock on metal, as on a stop**, and
**suspects the flex pipe right behind the manifold** (H2's second zone).
Not the heat shields (new clips 31/10, still heard) and not the joint
behind the converter ("held as if nailed"). **Asked of the garage at
Step 1: nothing else found** (8/12, *the owner*; how far they looked
not reported). He suspects one link between S17, S14 and S5 ("only
guesses"). *Reasoned*: a flex whose liner or braid has broken rattles in
this way through a band, and one cracked through leaks between the
probes (H2); a part vibrating near the engine reaches a knock sensor through the
block (H5; S5's field is on G61 by the code), and S5's field-4-over-1 peak sat at 2,000–2,700 rpm on 26/11, the
band S17 was heard in. 014 counts about 2.3 times as often at
2,000–2,400 rpm on the road (p about 0.005, 6/11) — a candidate link,
not shown.

### S19. P0172 stored, too rich — with one start that died at once

**032's idle cell — every reading, what the data say and its causes
ranked — is `lambda-adaptation.md` since 28/11**; this entry keeps P0172
(*condensed 2/12/2026; the full text and the reading table as they
stood in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md)*).

**16556 / P0172, bank 1 too rich, 35-00**, found on the night of 24/10,
**the first since 5/2019**, in the same window as **the one bad start**
of that afternoon (caught and died at once after 4 hours parked nose
uphill); **suspected to be one event** (*owner's decision*, 24/10): one
cause that puts in too much fuel, once at the start and once later in
closed loop (*reasoned*). It cannot be dated more closely: this ECU's
memory carries no freeze frame. **What sets it, read in the code on
22/12** (`ecu/README.md`, *The adaptations — learnt, applied, limited,
reset*): **the idle cell at −17.2 %** (P0171 at +17.2; the part-load
cell files P1128 / P1127 at ±22.7) — not the −10 % of VW's table, as
25/10's −12.5 % for 40 s with the memory empty had shown ("not known"
here until then). **Not back since**; the lowest reading since is
12/11's −14.8.

**What stands** (`lambda-adaptation.md`): **the idle cell −4 to −9 % on
every settled reading since 25/10, the part-load cell +2 to +9 %** — the
second one error of gain, alike from 4 to 50 g/s of air (24/12) —
a standing cause below the code's threshold; **on the frames since
19/12 the idle cell only takes back the part-load cell, which is
applied at the idle too** — the two together at the warm idle +1.0 %
(`lambda-adaptation.md`, *At the warm idle the two cells cancel*). **No repair moved the idle
cell towards zero past its noise**: both MAFs, both sets of injectors,
both pairs of probes, both maps, the fuel, the regulator's reference
(C20), the purge (C30), the meter's plug and the ECU's earth cleaned
(C27), the probes' sockets (C31), the new rear probe (C32) — **but the
first drive after the earth was brushed, 25/11, −1.6 %**, back at −6.3
by the next day (C27, not revived on one drive). The −6 % is the
engine's own, learnt with the purge valve shut. The misfires make it
richer, not leaner (an unburnt charge reads lean); a meaningful intake
leak would push the other way (`refuted.md` A7). **Left**: fuel from the
oil through the breather (M1, ranked first, *agreed with the owner*;
8ag), a leaking injector or high fuel pressure (8u), the ECU's supply
(H22) and its earth — **renewed 10/12** (`plan.md` Step 2), read on
this cell over the drives after it: from zero to −3.1 on the first
(`66`), then −6.3 and −5.5 (10/12) — back in the band, so not the
earth (`refuted.md` C27).

### S22. A tick once per engine cycle — reopened 11/11 night

*Closed 9/11 as the hydrogen clean's own sound (`refuted.md` D11) and
reopened 11/11 night at the owner's decision; condensed 2/12/2026, the
readings in canfuel's [`fc201d5:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/open.md).* **Heard warm
with no clean**, after a hard motorway run, "the same pattern, only
quieter" (*owner*). **Read** (12/11): in the 2–12 kHz envelope the
once-per-cycle rhythm stands about 7 times the median, **one of the four
firings 1.2–1.4 times the mean in every window**, loud in about a
quarter of cycles — **the same once-per-cycle part every engine-bay
recording has carried since 12/10, at its usual size**; it did not grow
after the hard drive, as a lifter bleeding down hot would have. One
microphone does not name the cylinder. **The cam cover above 3, 15/11**:
no once-per-cycle tick at 3's place or any other. **Off idle, in neutral,
2/12** (*the owner*: a clacking in waves at about 2,400 rpm, one valve of
3 his suspicion; **part of S22**, *his decision*): the once-per-cycle
line 11–18 times the median and above the firing line, waxing and waning
every 1.5–2.5 s — not comparable in size with the idle's (the cabin,
another speed). *Reasoned*: it fits a lifter or valve (H1), one injector
or one cylinder's burn alike. **Tests**: the stethoscope above each
cylinder, hot, at idle and held at about 2,400 rpm in neutral, and VW's
tappet check (*Kept for later*, 9).

### Other — not symptoms, but they touch this file

**Oil temperature.** 0x420's `OilTemp` is `raw − 60` °C
([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md) question 10). A bias moves both sides of
every comparison alike.

**The remap.** The ECU (VW `06A 906 018 EJ`, Bosch `0 261 206 327`) was
remapped in 6/2018, "mild"; **written back to the original on 3/11** at
the tuner; the files compared privately, never in this repository: only
full load changed (`refuted.md` C33). The tuner: the map should not affect the idle.

**Water under the tailpipe during the clean** (9/11): expected after half
an hour at 2,000 rpm with no load (*general*). Not a symptom (*the owner's
decision*); it would bear on H20 only if water kept dripping after a long
warm drive.

**The brake pedal is soft and long** (*owner*, 9/10): hydraulics, a
matter for a garage.

**Oil on the underside** (26/10): the gearbox leaks and the old cover
joint's oil was left on the sump (*owner*, 31/10); **since 29/11 S28**:
a hose at the sump leaks too, so a falling dipstick level is no longer
oil burnt alone.

### S26. A loud squeal from the engine bay now and then — reopened 11/12; the radiator fan first

*Added 28/11 at the owner's request; closed 10/12 at his decision
(`refuted.md` D17); **reopened 11/12 at his decision**: "the sound we
suspected the pulley of has come back, right now"* — at a warm idle of
about 15 minutes after a short gentle drive (*owner*, 11/12, about
09:00–09:12; no capture; the coolant 95 °C at 09:12). **Before** (*owner*,
28/11): from time to time a loud squeal, "as if something with dragging
bearings had started turning", often after the A/C was switched on but
not only then. **Recorded once from the cabin, 1/12** (3.8 s, warm idle,
787–806 rpm): **a pure tone at about 600 Hz** with its harmonics, **its
pitch not following the engine**, stopping within a quarter of a
second. **Step 1** (8/12) renewed the ribbed belt, the alternator, the
water pump and the timing belt's tensioner and idler; not heard on four
drives after it, so closed.

**What the owner rules out** (11/12): **the A/C** (off), **the steering
pump** (the wheel untouched at idle), **the ribbed belt** (looks all
right). **Where**: from the middle or the right of the bay. **How it
goes** (*owner*, 11/12): **a higher pitch first, then a little lower,
fading, and from a certain pitch it stops; about 10 s as a rule** — and
**every time at idle**.
*Reasoned*: a pitch that falls steadily while the engine holds its idle
is **something slowing down that the crank does not drive** — every part
on the ribbed belt (the A/C compressor's pulley bearing included, which
turns whenever the engine does, the clutch in or out, *general*), the
tensioner, the steering pump, the new belt, cannot fall in pitch at a
steady idle. **The radiator fan's motor fits**: switched off or down a
stage at the end of each cycle, it coasts down over seconds, and a dry
bearing squeals by stick-slip in a band of speeds; it runs **at a warm
standing idle** on the coolant's cycle (92–100.5 °C every 74–90 s, S1,
*The radiator fan's cycle*) and **with the A/C on** (*general*); it sits
at the front, across the middle. 1/12's 3.8 s are not against it (a
2.4 % span of engine speed settles nothing; it may hold only the end of
a run-down). **The secondary air pump** runs only after a cold start, so
not at a warm idle. Driving, the fan seldom runs in winter, which fits a
squeal at idle only. *Not known*: whether the fan was running or had
just stopped on 11/12.

**It bears on the idle not at all** (*reasoned*: the squeal of
28/11–8/12 went with no change in the grade), so it stands outside the fit
tables. *That is the squeal*: the ribbed belt's drive as such is suspected in
the scatter of all four since 24/12, and the fan's electrical load, not its
bearing, moves the grade (S1, *The electrical load*). **How often** (*owner*,
11/12): **very rarely and at random — this time after about four hours
of driving since the last**; his reading: a bearing that sticks now and
then. **Not pursued until it comes more often** (*the owner's
decision*, 11/12). **Tests** (kept for when it does): **engine off and
cold, the fan's blade turned by hand and let go** — rough, noisy, with
play, or stopping short is a worn bearing; the compressor's pulley, the
tensioner and each pulley the same way; a phone recording of the next
squeal from the engine bay against 1/12's 600 Hz. On a captured drive
its clock time is set against the fan's cycle (the coolant on 0x288
and the load step in 0x280 b7).

### S28. Oil leaking from a hose at the sump, under an old makeshift repair

*Added 29/11 at the owner's request, a full symptom "for safety".*
**What is seen** (*owner*, from below): oil leaking from **the oil
cooler's line** at the sump (from a part with an electrical connector,
forward to the cooler), under **a makeshift repair from before his
ownership — rubber pulled over it**; the level 2 mm under the top mark
that day, about 0.2 l added. Not the crankcase ventilation (renewed, on
top). **It changes what the dipstick says**: a falling level is now leak
and burning together, so it no longer weighs for H18 on its own. **It
bears on the idle and the mixture not at all** (*reasoned*): a pressure
line sheds oil and admits no air. **Tests**: asked of the garage on the
lift at Step 1 — nothing else found or changed (8/12, *the owner*); a
photograph when the car is next up. **The garage's view** (*the owner*,
14/12 night): it looks like a shaft seal; which one is not known here.
**Not to be done for now** (*the owner's decision*, 14/12 night, after
an independent review put it first for its safety). Watched by the
dipstick as before.

### S29. The rear probe swings with the front at a warm standing idle

*Added 1/12 at the owner's decision*, once the dips proved not to go
with cylinder 3. **What is seen** (*owner*, 1/12, VCDS 036 at `56`'s warm
stop): the new rear probe mostly at 0.5–0.6 V, dipping to 0.1–0.3 V.
**Measured** (`56`): from the third minute of the stop **the rear
switches 0.09–0.72 V in step with the front probe, about 0.3 s behind
it**; the first two minutes steady at 0.44–0.51; at short stops from
the first minute; driving at 2,000 rpm and more 0.5–0.7 V. **Not
cylinder 3's**: its low samples go the other way to 3's deficit and
with neither its weak strokes nor 014. **Seen before on other probes**
(10/11 the first new rear probe; `53` the old one), so it is the
exhaust's, not this probe's. **What can give it** (*reasoned*): the
converter's store too small at idle's flow (new since 10/9, with a
universal front pipe); air drawn in between the front probe and the
converter at idle (H2's second zone, S17's flex). **It bears on the idle
not at all**, except through the ECU's rear trim. **The idle or the
belt?** (*the owner's question*, 2/12; *reasoned*): the rear swings
with the front because the front loop's lean and rich halves pass the
converter's store, not because of how the gas was burnt — measured not
to go with 3's part (above), and a tooth of cam timing changes the
burnt gas kept on all four, not the oxygen the loop swings about its
set point, so H24 (settled 8/12, `refuted.md` C34) had no path to it. "A rear probe
that follows the front means a worn converter" is the road rule
(*general*), but this converter passed the ECU's own test, 046, on
24/9 and 10/11 (`refuted.md` C5, D13), and the swing begins only in
the third minute of a stop, steady while driving and for the first two
minutes — what a store that shrinks as the converter cools at idle's
small flow gives (*general*: the store is the washcoat's and falls
with its temperature); a universal converter may carry less of it
(*general*, not measured). **Tests** (proposed, not planned): the
owner's catalyst check, 046, with the new rear probe (his, never
Claude's); 036 beside 033 at a captured warm stop with a minute at
2,000 rpm in neutral. S17's flex was asked of the garage at Step 1,
which found nothing else (8/12).
**From the frame** (the audit's A014.4, read again from 0x6B0's
`rear`): the rear's first fall to 0.45 V after the first minute at
**7:59 on `94` and 7:50 on `97`** (`91` 7:20), its sd 0.019 and 0.024
V in minutes 1–7 against 0.252 and 0.256 V in 15–20 — the late swing
following the front by about 0.52–0.56 s; on both stops with no swell
of 3, the heaters on and the loop's states steady. It repeats, at
about the eighth minute; it names no cylinder.
**`wot3b`** (`88`, 18/12 night, 033 036 037 as measuring blocks for
three minutes, 37 minutes into the warm stop): the rear **0.085–0.745
V, median 0.535 V, over 0.63 V in 39 % of the samples** and jumping by
more than 0.3 V between half of them — the same swing as `56`, and the
highest-lying of the six warm-idle logs of 036 on file (medians
0.14–0.59 V, at most 13 % over 0.63 V). 037.3, the rear loop's
integrator, **0.0 throughout**. What it says of the rear trim:
`refuted.md` C39 (the richer bias, dropped 18/12 night).
**19/12: steady for the first minutes of a hot stop** (*owner*, on the
converter's 3.0: the rear holds 0.63–0.65 V "as it should" and then
swings, much slower than the front; a video at 03:41 in the display's
album, the rear 0.16–0.69 V changing every few seconds, the front every
second). **Measured** (`91`, the frame 0x6B0 every 40 ms, the
nine-minute warm stop straight after twelve pulls): **minutes 1–7 the
rear 0.52–0.70 V, median 0.61–0.67, not one crossing of 0.45 V**, the
front crossing it 98–238 times a minute; **from minute 8 it swings**,
16–38 crossings a minute — taken every 0.9 s as VCDS does, 8–9 jumps of
over 0.3 V a minute. Before: the logs of 036 at warm stops of
12–15/11 (the earlier rear probes) 7–26 such jumps a minute from their
first minute, `56` (1/12, this probe) from the third minute, `88`
(18/12, 37 minutes into the stop, already on the smaller swing) 28–37.
**Why** (*reasoned*, one stop): the lambda controller's smaller swing
(6 / 20, since `image`, `85`, 17/12) sends less oxygen past the
converter in each half cycle, so a hot store takes all of it and the
rear sits at a working converter's 0.6–0.7 V; as the converter cools at
idle's small flow its store shrinks (*general*) and the rear follows
only what several half cycles add up to — slower than the front. It
bears on S29's first cause (the store too small at idle) and not on air
drawn in ahead of the converter, which would not wait seven minutes.
**What would settle it**: a second long hot stop with the frame, and a
stop after a gentle drive, where the converter starts
cooler.
**The cylinders' ripple behind the converter** (21/12, `probecyl.py`;
S1, *The mixture by cylinder, from the front probe*): the front probe
carries a ripple once an engine cycle, 20 to 70 mV, and **the rear
shows 0.02–0.4 mV of it through the first ten minutes of the six long
stops of `94` and `97`–`101`, then 0.9–3.1 mV** (standard error
0.5–0.7), 2 to 6 % of the front's — on every one of the six from the
piece that starts at the tenth minute. The same clock as the slow swing's start
(the eighth minute, above): the hot store takes the whole of a ripple
150 ms long, and from about the tenth minute a few per cent of it comes
through. For the store that shrinks as the converter cools; no cylinder
named by it.
**The rear loop answers it, by the front loop's hold** (21/12, `103`'s
warm stop on 0x6B3, the front probe at every conversion; `ecuframe.py
--lambda`; `ecu/README.md`, *The rear loop and the bias*): the time the
lambda controller waits on the lean side before it jumps up, read half
a minute at a time against the rear probe — **none with the rear at
0.535 V** (the stop's first half minute, the jump up a pass after the
lean reading), **2 updates at 0.555 V, 7 at 0.575, 9 to 12 at
0.59–0.65 V**, 037.3 at −1 throughout. So the rear loop's proportional
part works at a warm idle — it was *not read* in the code — and leans
the front loop a little as the rear probe climbs to its 0.63 V. **In
mixture under 0.1 %**; it moves nothing of the idle and is not 032's
(`lambda-adaptation.md`). One stop of eight minutes, before the slow
swing's start.
**The ripple behind the converter, C14's evening** (22/12): 0.02 and 0.3
mV in the first ten minutes of `107`'s and `109`'s stops, **1.4 to 2.6
mV through `110`–`114`**, which stood on after `109`'s stop with no
drive between — the same clock again, the standing and not the set.
**At the cruise the rear stands higher since 22/12** (24/12, *measured*):
0.35 to 0.56 V on the captures to 21/12, 0.56 to 0.61 since; *not known* why.

### S30. The driveline's play — a jerk at a crawl and on moving off

*Added 2/12 at the owner's decision* (*the owner*: "the car still
jerks, but that really is the driveline's play"), out of S12, whose
first part it was. **No hypothesis**: the cause is named in the
symptom, so H12 (driveline play) became this symptom the same day; its
entry as it stood is in
canfuel's [`0150ac1:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/0150ac1/docs/engine-health/open.md), the heading *H12*.
**17/12** (*owner*, `85`; `refuted.md` D18): the tip-in cleaner and the
hesitation after an upshift gone on the fitted throttle model; **17/12
evening** (*the owner*): the jerk and the driveline still there — **not
pursued**; S12 closed beside it, and reopened 18/12 as the
hesitation after an upshift alone (S32 from 23/12, closed 24/12: D20).

**The jerk** (*owner*, reopened 10/11; its earlier forms, play and a
sticking pedal, closed in `refuted.md` D6): now and then, creeping
gently or moving off, **one hard jerk, as if the throttle were let go**;
not every time; not the pedal. **The car's speed on 0x1A0 cannot show a
jerk at a crawl** (it steps below 10 km/h; until 24/12 this said the bus);
**0x4A0 can**, each wheel to 0.01 km/h 105 times a second, from 2 km/h up,
in the unfiltered captures. On `47` 014 counted seven single misfires
on the road, **each in a window holding a moving-off**, and at a crawl
014's rises are two thirds 3's (*Off idle*, C). **The owner's reading,
2/12**: the jerk is **the driveline's play**. **Measured in part**:
after an overrun into a pull 3 is no weaker than in steady driving, and
the strokes half a stroke short are four times as many there **on all
four alike** — a load reversal through the driveline, not a cylinder.
**The traction control** (*a note to S12 once, now S30's*, *the owner's
decision*, 16/11): its torque request twice since September, both at a
full-throttle 1→2 change with real wheelspin; a misfire cannot fool it
(it takes torque away). **Counted 18/12** (*the owner*: the hesitation
after an upshift came in 4th and 5th too, where the car never spins a
wheel and it cannot be the traction control — right): its request
stands in **3 of the 413 full-throttle reopenings** on file (`40` at
3,575.6 s, `67` at 1,608.5 s, `82` at 2,446.4 s), **each in 2nd gear
after a 1→2 change — none of the 148 in 3rd, none of the 142 in 4th
and 5th**;
the hesitation itself is in `refuted.md` D18, *The hesitation after an
upshift, read on the bus*.

**The closed throttle's flag** (22/12): the ECU's flag for a released
pedal chatters at a light held pedal and steps the spark 11–13° with
each turn — read in `refuted.md` D19, *The closed throttle's flag at a held pedal*,
which the owner reopened on it; a jerk "as if the throttle were let
go" at a crawl is what one closing of the flag would be too, or the
play, as he reads it — not told apart, and not asked of this symptom.

**How much play there is** (24/12, *a model fitted to the recordings*): 36 / 33 /
28 / 27° of crank in 2nd / 3rd / 4th / 5th (S31, *What the recordings show of
it*).

**Not the idle's timed spark coming on** (24/12, *measured* on the wheels' own
speed, 32 captures, 10.4 h of rolling; scratch scripts). With the pedal up, the
ECU goes over from firing by the crank's angle to firing by time at the engine's
first dip under its idle speed, and back at the pedal (`../../ecu/README.md`, *The
idle's spark stabiliser and its air regulator, as they are*). With the clutch, the
brake and the road quiet that came five times; the spark did not step at it (−5 to
+6°) and the car did what it does without it (−0.01 ± 0.11 m/s²; an ordinary
release is −0.67). **Of the 101 hard jerks back** — 0.8 m/s² and more, in gear, the
pedal up and still, 2.5 to 25 km/h — **none had it in the half second before.** What
did stand at them: a bump of the road at 73 % (at random 27 %), and of the 57
without one 25 **where the clutch meets**, the engine's speed and the wheels' coming
together (44 % for 9 %). *Reasoned*: that is the one thing found that fits the
owner's words, but no "teď" for this symptom stands on any capture, so none of the
101 is shown to be what he feels. **No change of the ECU follows from it.**

**What H12 held** (kept here): **not the idle's dips** — the MAF swap
halved the dips; play repeats every 360°, the pairs 1+4 and 2+3, while
the dips sit on 3 and 4, 180° apart; play makes no unburnt charge. **The
clutch minutes** (12/10): pedal up no rougher than down — not the
gearbox side (`refuted.md` D15). The crank pulley's damper fine by eye.
**Tests**: none planned; "teď" at a jerk on a captured drive.

### S31. A jerk as the pedal is released

*Added 22/12/2026 at the owner's decision* (*the owner*, the same
evening: "the other direction is a problem too, though I never made it
a symptom: when I let go of the throttle the car always jerks a lot";
then: "yes, make it a symptom of its own"). **Every time, by his word**
— not now and then, as S30's. Since when is not said.

What is known beside it:
- **By the code and the frames** (`../../ecu/README.md`, *The closed
  throttle's flag, and the spark it switches*; `refuted.md` D19, *The closed
  throttle's flag at a held pedal*): at a release the ECU's flag for a
  closed throttle turns and the spark goes from the main map to the
  idle's table in one step — 23–28° to 12–15° at 1,500–3,500 rpm, 11
  to 13° — with the fuel still on; the overrun's fuel cut follows.
  *Reasoned*: the engine's work is taken away in two steps a moment
  apart, the first a step of spark at the instant the pedal comes up.
  The factory's table (its rows from 1,800 rpm), in every image so far.
- **The driveline's play** (S30) reverses at every release whatever
  the engine does (*general*).
- **Which of the two he feels is not known.** Release 7, which took the
  spark's step out of the idle's table for S12, lets the spark fall
  with the load after a release instead of at once: if the jerk at a release was
  smaller on it, it was the spark's step; if the same, the play
  or the fuel cut (*the owner*, 22/12: "it may help here too").

- **On release 7** (`115`, 22/12 night). *The owner*: on the drive "now
  and then it still jerks when lifting off", then "more of those jerks
  at the release, but about as before"; asked again on 23/12: **the same to him**. *Measured*: the spark no longer drops as the
  switch closes; it goes from 25° to 10–16° as the load falls through
  26 to 22, a third to half a second later and still within a tenth or
  two, and the fuel's cut follows at 1.2 s. **So the spark's step at
  the switch was not it**; what stands is the fall at the load of 22–26
  (the column `../proposals.md` C30 would have raised; dropped 24/12, below),
  the cut, and the play.
- **With the clutch in** (*owner*, 22/12 night, new: "on shifting, the
  clutch pressed and the pedal let go, the engine speed goes up a
  little; nothing serious, but a bit, yes"). *Measured*: **48 rpm at the
  median over 34 such releases on `115`, 60 and more in 38 %**, the peak
  about 0.35 s after the switch closes; 33 rpm over the 127 of the nine
  drives before, 60 and more in 25 %. *Reasoned*: release 7's: the spark
  stands 10 to 12° earlier for the first third of a second after the
  switch closes, while the actuator still holds the plate open and the
  engine has nothing to pull. **Not a symptom of its own** (*the
  owner's decision*, 23/12). What would lower it is less spark at 1,800–3,000
  rpm in the table's second column, which is the step at a held pedal
  back in part.
- **On release 9** (`116`, 23/12 night), the cut 0.4 s later at a
  release: *the owner*: "completely solved for me, not a single jerk" —
  **asked the same day whether that takes in the jerk at a release: no.**
  The symptom stands. *Reasoned*: the cut half a second later did not take
  it away, so of the three left above the fall of the spark at a load of
  22–26 and the play are the likelier (measured since: the play, next).
- **What the recordings show of it** (24/12; 338 releases in gear on twenty
  drives of `94`–`132`, the wheels' own speed on thirteen of them; *measured*
  unless marked; scratch scripts). **The kick comes as the engine's net torque
  goes through nought**, 0.2 to 0.4 s after the pedal, and alike every time: in
  3rd −22 ± 2 and +24 ± 3 rpm within a third of a second, in 2nd, 4th and 5th of
  the same size. Lined up on the fuel's cut a quarter of it is left, at the wheels
  nothing. **It is the drive's play taken up from the other side**
  (*reasoned*): two masses with play between them, fitted to the engine's speed
  alone, have 36 / 33 / 28 / 27° of crank of it in 2nd / 3rd / 4th / 5th, and
  give the wheels' speed, which the fit never saw, to R² 0.83 / 0.85 / 0.78 /
  0.68. The looseness is S30's; **S30 and S31 stay two symptoms** (*the owner*,
  24/12/2026).
- **Refuted: a softer spark with the pedal let go** (24/12). The same model
  wants 15 % less swing at the wheels at gentle lifts from release 7's table;
  the car gave **19 ± 3 % more** there and 4 ± 11 % more in the engine's speed (307
  releases, the pedal, gear, speed and torque before held alike), and he felt the
  same. No change of that table is worth building for this: **the column at load 22
  raised too, `../proposals.md` C30's last step, was dropped on it** (*the owner*,
  24/12/2026). The ECU's own damping
  of the driveline by the spark runs only at 960–2,200 rpm and does nothing that
  can be measured at a release. Untried: how fast the air is let go
  (`../proposals.md` C52), on the word of that same model.

**In the hypotheses**: left out of the fit tables — a driving symptom
whose two candidates are named in it (the ECU's own table, by the car
against it since 24/12, and the driveline); no hypothesis of the idle predicts
it.

## How the symptoms relate — what is measured

| pair | link | evidence |
|---|---|---|
| S1 ↔ S3 | **the same events, but 014 is switched** | half of 014's rises sit on a dip; whether it counts follows load and the learned idle air, not the grade (S3) |
| S1 ↔ oil temperature | **strong** | roughest cold, calmest hot, every session on the factory's maps; since the fuel images rough only in a cold start's first half minute (S1) |
| S1 ↔ load | **strong** | any electrical load calms it within two seconds, and it is back half a second after the load goes off, all four alike (S1, *The electrical load*); the A/C most |
| S1 ↔ the drive before a warm stop | **medium, 11/11** | four captures of five after high revs (`46` the exception; `49` 12/11), nine after gentle drives: after high revs the stop starts rough on 3 and settles in 5–8 minutes, after a gentle drive it is level or slowly worse (S1, *The rough start of a warm stop*) |
| S2 ↔ S3 | **likely** | the owner heard the puffs come with the dips (12/10); never aligned |
| S14 ↔ S2 | **likely one mechanism** (*owner*), **in doubt since 27/11** | a misfire's charge burning in the exhaust, loud when the fuel cut adds air; but S14 goes on through the fuel cut at a steady slow rhythm, and the owner hears it somewhat differently from S2 (S14) |
| S14 ↔ S17 | **possible** (*owner*, 27/11) | both from the exhaust; S14's rhythm, slower than the engine's cycle, could be S17's part at a lower frequency, loudest when the engine brakes downhill in 2nd (S14) |
| S14 ↔ S3 | **possible** | 014 is blind on the overrun, so it cannot be aligned |
| S4 ↔ S5 | **very likely one thing** | same window — field 4's, cylinder 2's by the code (17/12), on G61 — same speeds; S5 needs no combustion |
| S4/S5 ↔ S1/S3 | **possible through cylinder 3** (17/12, *reasoned*) | by the code the knock from about 5,900 rpm is cylinder 3's (020's field 2), the cylinder of the idle's deficit and of 014's misfires; both fit the most deposit of the four (H13) or a valve of 3 (H1), neither shown. Still no retard and no 026 signal at idle, and the field that has retarded since September is cylinder 2's, the strongest at idle. |
| S19 ↔ the bad start of 24/10 | **suspected one event** (*owner*) | same window, both what a cylinder flooded while standing gives (S19) |
| S31 ↔ S30 | **one looseness** (24/12, *reasoned*); **they stay two symptoms** (*the owner*, 24/12/2026) | the kick at a release comes as the net torque goes through nought; a model with 27 to 36° of crank of play gives the wheels (S31) |
| S30 ↔ S3 | **possible, weak** (*reasoned*) | 014 counted seven single misfires on `47`, each in a window holding a moving-off; the owner reads the jerk as the driveline's play (S30) |
| S3 on the road ↔ S17, S5 | **possible, one engine-speed band** (6/11) | 014's road episodes at 21–32 % load: 2000–2400 rpm about twice 1600–1800 and 2400–2600 (S17); the bus shows no stroke-to-stroke roughness peak there |
| S17 ↔ S5 | **possible** (27/11, *reasoned*; with S14, the owner's guess) | on 26/11 4's excess over 1 in 026 stood out most at 2,000–2,700 rpm, S17's band of 15/10; one log, and S17's band is wide (*owner*, 27/11) |
| S11 ↔ S1 | **untested** | if the hiss is a leak, H3 or H2; the owner reads it as the throttle's own air |
| S29 ↔ S1/S3 | **none** (1/12, measured) | the rear's dips go the other way to 3's deficit and its weak strokes, and nothing with 014 (S29) |
| S29 ↔ S17 | **possible** (*reasoned*) | a flex cracked through between the front probe and the converter would draw air at idle (H2's second zone) |

**Two clusters**: **the idle** (S1, S2, S3, S14) and **the knock
window of field 4 — cylinder 2 by the code** (S4, S5; S4's knock at the
top is cylinder 3's and touches the idle's cluster through it), with S17
perhaps beside it (S8, tied to it through the spark, closed 17/12
evening, `refuted.md` D3). S11 sits beside the idle, unplaced; S19
beside it, the trims. S29, the rear probe at idle, beside the exhaust
(S17). **S26**, the squeal from the engine bay, stands apart (closed
10/12, D17, reopened 11/12).

---

## The open hypotheses

Each lists what it explains, what speaks against it, and the test that
settles it. ✔ fits, ~ fits weakly, ✘ does not fit, — says nothing.

**The columns are the open symptoms that bear on the engine**: S1, S2,
S3, S4, S5, S11, S14, S19, and:
**S22** (reopened 11/11 night at the owner's decision; `refuted.md`
D11): ✔ for H1's lifter, ~ where a part or one cylinder's burn could
tick once per cycle — H0, H2's port, H7's injector, H13.
**S23** (the rear probe's signal, added 10/11 evening, closed 12/11,
`refuted.md` D13): — everywhere but H21.
**S1s** (added 11/11, *agreed with the owner*): not a symptom but S1's
rough start of a warm stop after a hot drive, cylinder 3's and settled
in 5–8 minutes (S1, *The rough start of a warm stop*) — ✔ where a fault
worst hot on 3 fits it (H1's exhaust seat, H13's flake), ✘ where the
hypothesis expects the drive to calm it at once (H18).
**S17** (since 27/11, *the owner's decision*) — ✔ for H5, whose loose
part it may be; ~ for H2, the flex between the probes (a broken inner
liner rattles, and one cracked through leaks; *reasoned*); — everywhere
else.
**S29** (since 1/12, *the owner's decision*) — ~ for H2, whose second
zone (air between the probes) gives it while its table is the first
zone's, which does not; — everywhere else. The converter's own store,
its likeliest reading, is no hypothesis of the idle.
**S12**, the drive's unevenness, left the tables 17/12
evening (its old marks in `refuted.md` D18's history), came back 22/12 as
the jerking at a light pedal, H8's ~ and no other's, and is closed 23/12
(D19): its ~ went with it, **the ranking, re-read, unchanged** — it ranked
nothing.
**Dropped columns**: S32, the hesitation after an upshift, 24/12 (D20; H23's
✔ and no other's, the ranking, re-read, unchanged: it ranked nothing); S21 15/11 (D14); S7 31/10 (D2); S25
8/12 (D16); S27 the evening it was added, 28/11 (*the owner's decision*:
the symptoms are what he sees or feels; its reading is H23's reason for
being). H24 (the belt) had its own table until settled 8/12 (C34).
**Left out**: **S30** (its cause, the driveline, is named in it);
**S31** (added 22/12: a driving symptom, its two candidates — the
ECU's own spark table at a release, the driveline's play — named in
it, the second by the recordings of 24/12);
**S28** (the oil cooler's line: no hypothesis here makes an outside
leak; it bears only on H18's evidence, the dipstick); S24 (G62's own
fault, closed 12/11, D12). The closed ones are in `refuted.md` §D.

### H0. The idle is normal for this engine — and there is no fault to find

**Re-read 12/11, the third research** (S1, *Every stroke named*; S3,
*What 014 counts, by cylinder*): **against.** The misfires are one
cylinder's — 80 % of 014's rises on 3 since 21/10, 1 and 2 next to
never — and 3 gives 10–20 % less than the mean at every warm idle; an
engine idling at its limit by design would spread them over four.
What is left for H0 is the small unevenness on all four (about 3.5 rpm
rms a stroke), which no repair has moved: **12/11 evening, for, in that
part** (S1, *The swell's shape, and what the common part follows*) —
the common part is 2.7–3.1 rpm rms at every warm idle since 24/9 and
moves only with a load (a fifth less), the provider's gas (two fifths
less) and temperature (a fifth more cold): an engine's own scatter. A
fixed fault on all four would read the same; no healthy AQY says which.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ✘ | — | ~ | — | ✘ | — | ✘ | ~ | — |

- **Against:** 014 reads 12–120 against VW's 0–5; the old converter burned
  through; the misfires and the steady deficit are 3's (S1, *Every
  stroke named*; S3), and P0303 has been stored four times (18/10, after
  `43`'s cut, 12/11 and 16/11 without one); the 2019 P0304 is 4's and
  the top's knock 3's (S4); the noisy knock window is cylinder 2's by
  the code (17/12); the inside of 3 and 4 is worse.
- **For, 12/11: about an eighth of `IdleHealth` is the crank wheel's own
  alternation** (S1, *A steady pattern over the cylinders*) — no
  combustion, nothing to find.
- **For:** no code is stored (2 % threshold: *under 2 %*, not *healthy*).
- **24/12, a third of that scatter's variance may not be the engine's own** (S1,
  *The electrical load*): any load takes it away within two seconds. Whether that is
  a noise from outside the burn, the ribbed belt's drive the suspect, or the burn
  running evener under a load is *not known* (*this said the first*). **25/12, a
  fresh reading speaks for the first, by elimination and not by proof**: what goes
  leaves no trace at the front probe, where burns made more even would. In the first
  case what is left, about 2.1 rpm a stroke, is this engine's at its spark and
  mixture; in the second all of it is. **No mark changed.**
- **17/11, the fourth research** (*What the forums say*): still no healthy
  M5.9.2 log of 014 or 032, and no statement that the family idles
  unevenly by design — nothing either way.
- **21/12, the front probe by cylinder** (S1, *The mixture by cylinder, from the front probe*): weakly **against**,
  for 3 — 2 and 3, fed alike by the factory, read alike in mixture and
  stand 12 points apart in work; an engine's own margin would not part
  two cylinders the design treats as one.

**Test:** ~~a USBtin capture of a healthy AQY~~ — **not obtainable**
(*owner*, 21/10: the bus is reached only at the cluster harness). What
remains: **VCDS on 014 at a warm idle of a healthy AQY** (Motronic
M5.9.2), 3–5 min, loads off — whether a sound engine of this family also
counts above VW's 0–5. It says nothing of the grade or of the one
cylinder.

### H1. A lifter or valve on one cylinder (valvetrain)

**Standing** (*agreed with the owner*): **the cylinder is 3 by
every measure** (S1, *Every stroke named*) — its steady deficit (−9 % at
its floor), 80 % of 014's rises, and a swell over minutes of unloaded
idle to −26 % that falls back in one step. **The form ranked (B1, worded
so since 14/12 night)**: a valve that loses charge in the compression —
late onto its seat, a stem dragging in its guide, pressed home as the
pressure rises: an amount rather than a share, no slower a burn (S1,
*The spark series, cylinder by cylinder*: 3's floor flat against 1 and
each image's own spread; 3 short of mixture at the spark, air and fuel
together). It is preferred **over the seat that dilutes**, whose burnt
gas would slow the flame and so answer the spark. Such a valve reads
tight at a tester's several bar: the leak-down at its lowest pressure
first.
- **10/12 evening, the level states** (S1, *Thirty-two minutes level*,
  *What the level states tell apart*): 3 runs level for about two
  minutes after every swell's fall and for 32 minutes on `58`, 014
  agreeing — a fixed fault cannot. **For the forms that move** (deposit
  at a seat's edge, a stem that drags and frees), **against a seat face
  burnt or worn** and a worn guide; the floor and the swell are one
  mechanism in two degrees. A tappet stays last.
- **14/12, the spark series** (S1, *The spark series read*): five spark
  settings, −4.4° to +9.8° at the warm stop, the charge 25 % apart, left
  3's floor where it was (−0.13 ± 0.09 points a degree); a fixed leak of
  burnt gas past a seat would move it −0.08 a degree — inside the error.
  For H1 by ruling out the slow burn beside it (`refuted.md` C37); the
  larger charges reached (+12 % at −8, +16 % at −10) are still under the
  A/C's, which does lift 3 (S1, *Load smooths it*).
- **The swell** (S1, *The swell's shape*, 12/11 evening): a sawtooth —
  1.5–3 % a minute up, 30–45 s down, nothing on the bus at the fall —
  every stroke of 3's weaker in it; a load masks it and does not end it;
  the mixture does not move. **For a seat on 3 that fouls at idle and
  burns itself clean**; **against a flake blown out or a valve
  turning**, which would mend in a stroke, not in 250. A lifter only if
  it holds a valve off its seat. The swell survives a warm engine-off of
  25 s to 5 minutes (17/11). An unmoved mean mixture rules out a swell of
  unmetered air or of fuel short on 3, not a seat that dilutes (burnt gas
  is neither air nor fuel the MAF misses; *reasoned*).
- **17/11, the fourth research** (S1, *The advance, the cold fast idle,
  a warm engine-off and a coast-down*; *What the forums say*): INA names
  a warm exhaust seat that "sucks in exhaust gas", and Mercedes
  (LI01.30-P-072328) one leaking seat with no code stored, the leakage
  test its gate. **Against the lifter form**: a pumped-up element comes
  on suddenly and sinks over minutes (INA), the swell's mirror.
  *Reasoned*: the cold fast idle keeps 3 level, and its end drops 3 by
  ten points within a minute at the same coolant and load — part of 3's
  floor answers to the mixture or the speed.

A hydraulic lifter that bleeds down, or a valve that seats late or not quite,
on one or two cylinders. *General.* **Widened 4/11/2026** (*agreed with the
owner*): **the exhaust seat on 3** — a small leak there draws exhaust
back into the cylinder at idle vacuum, which load eases and a higher idle
speed does not (`refuted.md` D9), and cold cranking compression misses
(A4); also where H13's flake would sit (SAE 2000-01-2858, 2003-01-3187:
deposit flakes trapped under exhaust seats leak and run a cylinder rough,
water the strongest trigger). **A stem sticking in its guide** (varnish
or carbon on the stem) fits S18's cold hang-up; **a lifter stuck pumped
up** holds its valve a hair open with no tick. A lifter that bleeds down
would tick: none at idle hot (26/10); 9/11's tick was the clean's own
sound (`refuted.md` D11); **8/11, the coldest start** (−2.5 °C): the
valvetrain clattered for the first second or two (*owner*; not a new
symptom, *the owner's decision*) — lifters refilling (*general*), nothing
for a lifter stuck warm. GM bulletin 19-NA-219 (another family): valve
leakage misfires most at idle, compression normal, a leak-down finds it.

**The inlet seats of 3 and 4** (*the owner's reading* of the port
photos, 7/11; `photos/borescope-2026-10-20-cyl*-inlet-port-*.jpg`, album
00:00–00:33): **1 and 2 a thin, even brown band where the throat meets
the seat ring; 4 a band of white beaded crust** (00:03:06–00:03:49),
**3 a thick, broken crust all round, a lump standing out of the edge**
(00:12:31, 00:12:44–00:15:44). The contact face cannot be seen, so
whether the crust reaches it is not known. An inlet seat that does not
quite seal leaks charge back into the port at idle vacuum — worst at the
smallest charge, eased by load, missed by a cold cranking test
(*general*, *reasoned*). **Against**: the crust is seen, its seal is not;
3 and 4's ports and chambers are worse alike (H13). **The leak-down names
it**: a hiss at the throttle. **The chamber photos** (7/11, album
00:43–02:44): open valves only on 2 (02:24:33–02:25:20, smooth conical
face), 4 (00:48:24, out of focus), 1 (02:41:31); **3 none** — the chamber
side neither confirms nor clears the inlet seats; 4's face cannot be
told from blur (2's blurred frames show the same beads); a sharp frame of
4's face would decide it.

**Test: a warm leak-down on all four** (*Kept for later*, 9; 3 twice
since 11/11; made on an engine switched off in a swell), listening at the
tailpipe (exhaust seat), the throttle (inlet) and the oil filler (rings);
**a stethoscope on the cam cover above 3, hot**, against 1, 2, 4. The
AQY's lifters are hydraulic bucket tappets (*hydrostely*), fed from the
head's gallery; *general*: **one that does not fill** leaves lash, ticks,
opens late and short, worst hot at idle; **one whose plunger or ball
sticks** holds its valve a hair open, costs compression at a small charge
and is covered by load — the case here. The valve is closed by its
spring; the lifter only removes the gap.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ✔ | ✔ | ✔ | ✔ | ~ | ~ | — | ~ | — | — | ✔ | — |

- **9/11, after the clean** (S1, *The clean of 9/11*; S22): 3's swell
  gone at stop 7, its floor kept (−8 to −9 %), the swell back a day later
  (`47`) — a seat that leaks as a part fits the floor, one a deposit holds
  open the swell; with the gas flowing **no dip at all** (*reasoned*,
  against in part).
- **3 is the weak one at every warm idle on record** (S1, *Every stroke
  named*; `43`, −13 % with 62 % of the weak strokes) — the cylinder with
  the deposit and 18/10's tick (`refuted.md` D10): **for**.
- **4/11, the two patterns** (S1, *Load smooths it* and *driving does*;
  *reasoned*, agreed with the owner): with H13's flake on 3's exhaust
  seat, a load cuts the exhaust drawn back; a working drive burns or
  blows the flake off for a while, queuing lets it soften again. **For.**
- **The owner's reading of the photos, 4/11**
  (`borescope-2026-10-20-cyl3-exhaust-valve*.jpg`): **coarse deposit right
  up to the edge of 3's exhaust seat**; the contact line hidden. **For**,
  with H13. **How the seat is reached** (*general*, 4/11): only with the
  head off — the cover gives only the cam and the lifters, the port only
  the valve's back; a soak through the plug hole (Kia/Hyundai TSB
  23-EM-007H; none from VW) lies on the crown, not the roof (*10/12, the
  review*: unless the chamber is filled to the plug's thread with the
  piston at the top on compression — `plan.md` Step 3, repair A). So the
  warm leak-down first (*Kept for later*, 9): the head off only if it
  hisses at the tailpipe on 3.
- **For:** a valve that seals worse at low cylinder pressure misfires at
  a small charge and is covered by load; 18/10's tick (`refuted.md` D10);
  forum AQY cases of a sticking bucket tappet (pkw-forum.de, 2003) and of
  valves not sealing (forum.vwgolf.pl t=522030). **The oil before
  6/2026** (*owner*; `vehicle-history.md`): three years in, one standing
  outdoors, condensed water under the cap, **came out really black, no
  flush** — the means for varnish; weak: the top end on 1/10 carried only
  a thin golden-brown film (`refuted.md`, the head gasket entry).
- **For, 11/11: the rough start of a warm stop after a hot drive is 3's**
  and settles in 5–8 minutes (S1, *The rough start of a warm stop*); the
  weak strokes come in spells on one cylinder (S1, *How the weak strokes
  follow each other*). *Reasoned*, three captures, `46` the exception.
- **Neither: the cold clatter of 8/11** — VW's procedure for the 2-valve
  2.0 calls irregular valve noise on starting normal (*What the forums
  say*).
- **For, 12/11: the steady pattern is 3's alone** (S1, *Every stroke
  named*): wheel out, 3 gives 10–20 % less, 4 level — one seat on 3. Its
  floor holds still; its swell moves (*reasoned*).
- **Off idle, 12/11 night** (*Naming the cylinder*, *Off idle*): 3's
  deficit against 2 a fifth of a stroke at idle, 1–3 % at full load —
  **for**, a seat's leak fades with speed; **against**: at idle speed it
  falls from −24 to −9 % when the engine pulls (b7 27 → 57). **What is
  left of the seat is its dilution form** (*agreed with the owner*, 12/11
  night) or one late onto its seat (above); not one that loses
  compression at the tester's pressure (12 bar on all four).
- **For, 25/11, load in finer steps** (*Off idle*, F): 3's deficit
  follows the load at every speed — b7 35 to 55, the idle's fifth to a
  few per cent — **not the lambda control** (the same loop closed and
  open). A dilution set by the manifold's vacuum is that shape
  (*reasoned*).
- **21/12, the front probe by cylinder** (S1, *The mixture by cylinder, from the front probe*): at the factory's
  split 3's gas reads level with 2's or 1 % richer while 3 gives 12
  points of a stroke less — **for** a valve in both forms (burnt gas
  held back dilutes without moving the mixture; charge lost in the
  compression leaves at its own mixture), and **it does not part
  them**. *Reasoned*: a dilution takes the place of a little fresh air
  and would read 3 a shade rich at equal fuel, as it reads — inside the
  reading's error.
- **Against:** compression **13 bar in 2018 and 12 bar even on all four
  in 2026**; the vacuum gauge steady, no flick (H3); no ticking before
  18/10 or since (`refuted.md` D10); the idle never worst hot; **phone
  recordings 24/10 part-warm and 26/10 hot** (oil 100 °C): no
  once-per-cycle sound at any lifter (`idle-log.md`); the valves looked
  whole on 19–20/10 (nothing of sealing); 18/10 is explained by 3's
  flaked deposit without it.

**Tests:** the phone recordings, **done 24/10 and 26/10, nothing**; **the
two EPR flushes**, done 26/10, with BG 44K, so an improvement would not
tell H1 from H13; a warm leak-down (declined 20/10, *owner's decision*;
*Kept for later*, 9 since 4/11, 3 twice since 11/11); VW's tappet check
with the cover off (*Kept for later*, 9). 18/10 coming back, cold, would
reopen it (`refuted.md` D10).

### H2. A leak ahead of the converter — ahead of the front probe (manifold, its joint to the head, the probe boss), or between the probes

At idle the exhaust pulses dip below atmospheric and a crack draws air in.
*General.* **Two zones** (the second added 10/11, *the owner* agreeing;
*reasoned*):
- **ahead of the front probe**: the **original manifold, its gasket to
  the head and the probe's boss** (`vehicle-history.md`). The front probe
  sees the air, the ECU enriches;
- **between the front probe and the converter**: the manifold-to-front-pipe
  joint (remade 10/9), the new flex, the universal front pipe and **its
  spare lambda boss, closed by an old probe with its leads cut off**. The
  fuelling, 032 and the cylinders are untouched; **the rear probe reads
  lean, most at idle's small flow** (H11, *What the rear probe can and
  cannot say*; H11 now `refuted.md` C32); S29 is this zone's reading.
  Air there reaches neither a cylinder nor the front probe, so the fit
  below is the first zone's.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ✔ | ~ | ✘ | ✘ | ✔ | ✔ | ~ | ✘ | ~ | ~ |

- **For:** the puff (S2), the hiss (S11), air for S14's bangs; a
  26-year-old manifold; a boss closed by a probe never meant as a plug.
  **27/11** (S17, *owner*): the exhaust knocks metal on metal when moved
  and resonates over a wide band, the flex suspected — weak, a rattle is
  not a leak.
- **The plugged boss, 10/11 night** (*owner*, album 22:45–22:47): the
  cut-off probe **tight**; the boss's weld rusty and lumpy, a darker
  patch a photograph cannot tell from soot.
- **Against:** air outside the cylinder cannot stop one firing or pick a
  cylinder; no ticking, no exhaust smell (*owner*); the probe read a
  little *rich* before a dip; the cold tailpipe test (12/10, both zones)
  and the cold smoke test (9/10) found nothing; **the manifold seen from
  below on 31/10: rusty, no soot marks, no holes; its joint to the head
  nothing visibly wrong** (*owner*); under the heat shield and the joint
  from above not seen. The second zone cannot give 032's idle cell or the
  dips.

**Against, read 15/11 (*the owner's* reading, agreed)**: **032's idle
cell at −6 to −9 %** — air ahead of the front probe would make it add
fuel; **the front loop holds through 3's swells** (S1, *8h's plain idle
and its loads*); **the rear probe's sinking was the old probe's** (the
new one flat for 18 minutes on 10/11, switching about 0.45 V on `53`).
What none of it reaches: a crack that opens only hot, and the manifold
under its heat shield.

**21/12, the front probe by cylinder** (S1, *The mixture by cylinder, from the front probe*): air drawn into one
branch of the manifold ahead of the probe would show that cylinder's
gas lean of the other of its pair. **3 does not read lean of 2** on
any of seven stops — nothing at 3's branch. **1 reads 2.7 to 6.3 steps
of the fuel factor (2–5 %) lean of 4 at equal bytes on every stop**,
which air at 1's branch would give — and so would injector 4 against 1,
or less air into 4: a weak possible for the first zone at 1, not told
apart; it would add fuel at the idle, a per cent at most on the four's
mean, where 032 takes fuel away. **24/12: off the idle three to four steps
of it are left, not one as read on 23/12** (S4, *Found by driving, and what it
corrects*) — against air at 1's branch, whose share would fall as the exhaust's
flow grows (*reasoned*). No change to its mark.

**1/12 (`56`, S29)**: the new rear probe swings with the front, 0.3 s
behind, from the third minute of a warm stop and at once at short stops,
steady 0.5–0.7 V driving — the second zone at idle's low pressure, or a
converter with a small store; not shown which.

**Test:** none planned. **The warm tailpipe test was dropped 15/11**
(*the owner*). A leak in the first zone would mean a new manifold; in the
second, that joint or the boss resealed.

**After the probes, 10/11** (H11, *The reading after the swap*, now
`refuted.md` C32; *reasoned*): the new rear probe flat for 18 minutes,
then the front's swing, rich peaks included — air between the probes
would show a lean excess from the start, so **it fits the second zone
less well than 9/11 did**; not ruled out. The new probes were tightened
by hand (`vehicle-history.md`), a leak of their own making if loose,
hence their check (*Kept for later*, 8e).

### H4. Weak spark from what feeds the parts (earth, wiring, coil feed)

**Last of list B since 10/12**, below H20 (S1, *Thirty-two minutes
level*): what was left for 3 — fuel short by a fixed amount through its
injector's wire or driver — fits the floor at most, and the floor comes
and goes (`58`: −14…−19 % to level within a minute; `65`) with the
lambda controller's mean not stepping (−0.49 → −0.37 %, about 3 %
expected), which a resistance at rest does not do. 6n is not worth the
ECU's plug off for the idle's sake (`../proposals.md`, A7). Against the swell
(S1, *The swell's shape*, 12/11): mixture and injection time do not
move with it, and a load masks it, where a load makes a weak spark worse.

**The coil's two ends — proposed 17/12, set aside the same night at
the owner's decision** (S1, *2 against 3, minute by minute*; *the
owner's* question why one of 2 and 3 goes down as the other comes up): a
leak to earth on one end of the twin-spark coil's secondary would take
that end's spark and leave its mate's. **Against** (*the owner*): the coil
is new (25/6/2026) and the trouble was there on the coil before it; the
A/C's charge helps 3 at once; the idle is better with the electrical
loads on. The test — leads 2 and 3 exchanged for one drive — is
**declined** and has left the plan (`refuted.md` A3). What moves between
2 and 3 alone stays *not known*.

**Much weakened, kept last of the electrical side.** Measured clean: the
coil's ground and supply, the engine's earth under load, the charging;
the battery new (8/2026). **The idle is better with the loads on, when
the coil's supply sits 1.25 V lower.** The weak cylinder is 3 through
three sets of leads and plugs, and its coil output also fires 2, the
strongest. **What is left**: the injector loom where it reaches 3 (and
4), taped and oily — its wires at 4 whole outwardly (*owner*, 19/10;
tape renewed). The plug-end side moved to H15, refuted 4/11 (`refuted.md`
C24). **The alternator renewed at Step 1 — a new one, 8/12** (*the
owner*): 12.72 V at idle under load on 26/9, 13.56 V after (`63`); **the
idle, 3's part and the common part did not move** (S1; `refuted.md` D16).

**The supply as the ECU sees it, against the battery** (15/11 evening,
*the owner's* measurement; S25 closed 8/12, `refuted.md` D16). **A
multimeter on the battery beside the MFD**, warm, running: **13.57 V with
the MFD at 14.0; 13.50 V with main beam, the MFD at 13.7** — the battery
dropped only 0.07 V for main beam, where 004 dropped 0.54–0.63 V at
`53`'s stop. *Reasoned*: most of that step is lost between the battery
and the ECU in a path main beam shares — as in September, **about half
of the headlights' drop before the fuse box (~0.09 Ω)**, with the chafed
main positive cable (`vehicle-history.md`, *Electrical work, 2026*).
**The MFD, calibrated the same evening** (`mfd15`, DisplayVolt's column
17 = 27.3), **read 11.7 V with main beam, engine stopped, against 12.12 V
at the battery** — 0.4 V lost to the dashboard's feed (*measured*).
**It does not pick a cylinder**. The positive and earth sides measured
since in H22 (27/11, 5/12).

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | ~ | ~ | — | ~ | — | ✘ | — | — |

- **9/11** (S1, *The clean of 9/11*): 3's floor kept after the clean,
  its swell gone for a day — for 3's own circuit in the floor (its supply
  side and coil since measured sound, 6m; the control wire is 6n's); no
  dip with the gas flowing, hydrogen lighting on less energy: for in kind.
- **One cylinder, 3** (S1, *Every stroke named*): weakly for; a wire has
  no reason to cost a steady 9 % in every state.
- **4/11** (S1, *Load smooths it*): 45–50 with the A/C and the rear
  window at about 12.4 V against 90–110 without — anything on the spark
  side, plug 3's gap included, predicts the opposite. **Against.**
- **12/11 night, off idle** (*Off idle*): **at full load 3 within 1–3 % of
  2, no stroke of 100,000 misfires**. **Against** the spark side on 3;
  not the injector-branch form (short only at the smallest quantities).
- **Why load would help** (5/11, *reasoned*): a raised resistance opens
  the injector later by a fixed delay, the largest share at idle's
  shortest pulse — **H4 predicts "worse only at idle, load helps"**; the
  trims before a dip (S1, *The dips ride a swing of the idle loop*) fit a
  cylinder lean already, as much for H3.
- **Against, 5/11** (*reasoned*): **032's idle cell is negative** (−6 to
  −8 %), where a lean cylinder would make the trim add fuel (also against
  H3; medium, the trim carries other inputs). **3 is the borescope's
  worst** (3 > 4 > 2 > 1): H13 explains it without a wire.
- **5/11 evening** (*owner*, plenum on): **injector 1's and 4's contact 1
  to a pin of T3, 0.001–0.002 Ω** with the probes re-zeroed (the 1.8–3.4 Ω
  read first was the probes); flexing at 4 moved nothing. **That 3-pin
  connector's latch is worn**: it holds, but comes off by pulling
  (*owner*); it carries the injectors' supply.
- **The wiring, from VW's diagram** (Golf/Bora 2.0 AQY, sheet 55/6, a
  garbled preview, 5/11): **one supply for all four** — fuse S232 (No.
  32, 10 A), A101 (relay terminal 87), T10a/5, splice **D95**, **contact 1
  of each injector**; **contact 2 to the ECU**: cylinder 1 pin 73, 2 pin
  80, 3 pin 58, 4 pin 65; **T3, a 3-pin connector near the intake
  manifold**. **So the supply is not split by pairs** (*reasoned*):
  **against H4 through the supply**; what is left for 3 is its branch
  after D95 and its control wire (pin 58).
- **What the loom can and cannot do unseen** (5/11, *reasoned*): an open
  circuit is stored at once (P1240 on 3/11's plug-off); **no P1237–P1240
  ever without a cut**. **A raised resistance is not stored** — that is
  what is left of H4, and only a measurement shows it.
- **6m measured, 17/11** (*owner*, `plan.md` 8z's night, cold, the
  leads' 0.1 Ω taken off): **each injector 16.1, 16.1, 16.0, 16.0 Ω**
  (1-2-3-4; VW 14–18 Ω); **contact 1 to contact 1, all six pairs, 0.2 Ω**
  — 0.1 Ω of wire, against VW's 1.5 Ω. **The shared supply side and the
  four coils are sound and 3 is no different**, cold; flexed, no change.
  From T3 to contact 1 of each: **3.05 kΩ and 0.8 kΩ to two pins, its
  third 0.2 Ω**; to contact 2, open — a path through other parts on J17's
  supply, as it should read (*reasoned*). **It says nothing of 3**;
  contact 2 to the ECU is 6n's.
- **17/11** (S1, *The advance, the cold fast idle…*): weakly against —
  the cold idle after the fast idle, on longer pulses, is worse at
  matched load than the warm. **For the floor, 17/11 evening** (S1, *The
  floor and the common part read apart*): at idle speed 3's loss is a
  fixed amount that load does not shrink — fuel short by a fixed amount;
  the swell is H1's, the floor may be this. The injector's voltage and
  current, 3 against 2, warm — **dropped 26/11 night** (*the owner's
  decision*: contact 2 of 2 and 3 not reachable with the upper intake
  on); back-probing at the ECU not taken up (*Kept for later*, 6r). 6n is
  what is left.

- **21/12, the front probe by cylinder** (S1, *The mixture by cylinder, from the front probe*): **against, for the
  floor** — what was left for 3 was fuel short through its injector's
  wire or driver, and with 2 and 3 fed byte for byte (F, `100`) 3's gas
  reads 1 % richer than 2's (inside the reading's step and a half: not
  leaner), on seven stops never leaner than 0.6 of a step of the
  factor, where the fuel maps add 8 to 10 steps to bring 3 level.
  **3's fuel is not short against its air** — a mixture, not a
  quantity: fuel and air short together would read the same, which is
  no injector's fault but an air-side one, read on those hypotheses
  (A015.2). Left: drop-outs in a swell (none since
  `75` to read), and how the fuel arrives at the nozzle, which is H13's
  ground. **Below H0 and H20, fifth, *agreed with the owner*, 21/12** (*The idle's
  candidates, ranked*, *Re-read 21/12, the probe by cylinder*).

**Tests:** **the circuits measured** (among themselves on 17/11, above;
*Kept for later*, 6n to the ECU; VW's repair manual, Golf Mk4, *Motronic
injection and ignition system (2.0 ltr. engine)*, *Checking injectors*):
the injector 14–18 Ω at about 20 °C; each wire at most 1.5 Ω; contact 1
the supply from J17, contact 2 the ECU's output, **pin 73 for cylinder
1, 80 for 2, 58 for 3, 65 for 4** (V.A.G 1598/22; the manual's, not yet
checked on this car). Three alike and one tenths of an ohm higher is the
reading. The loom flexed at 3 and 4 by ear, 24/10: no change heard. What
is left: VCDS 004 (the ECM's supply) beside 014. VW's
TSB 01-08-27 (the coil's ground wire) is the joint to look at first if
the spark side ever comes back.

### H5. Something in cylinder 2's knock window — 020's and 026's field 4 — that is not combustion (S4, S5)

By the ECU's code field 4 is cylinder 2's, heard by G61, the sensor it
shares with cylinder 1 (S4, *Which cylinder a field is*; the code taken
as it stands, the owner, 17/12; "cylinder 4's" before). The ECU books
anything in that window to cylinder 2: **G61**, its torque or connector;
a loose part buzzing in a speed band. **For S5 only** — 026 high with no
load. **Against it for S4** (17/12): the retard comes at tip-ins and on
pulls, on the cylinder that burns best, and the knocks under 4,800 rpm
fell from 5.4 to under one a 10 minutes with the throttle model's fit,
which touched nothing mechanical (S4, *The whole map by cell*) — real
knock. **18/12, from the bus** (S4, *The pulls 020 never rode*): the
large retard as the plate opens had faded weeks before the fit — 16 of
88 pulls to 17/11, 2 of 62 on 26/11–2/12, one of 219 on 8–16/12 — so
that fall is not shown to be the fit's, and this argument loses that
leg; the tip-ins and the best-burning cylinder stand. **21/12, by the
intake air** (S4, *The knock by the intake air*): on one image the
knocks at 4,800–5,900 rpm rise about threefold with each 8–10 °C of
intake air, on cylinder 2 and on 3 alike (13 and 8) — what combustion
does and a loose part or a sensor's connector does not (*general*).
**22/12, on the frame** (S5): 2's window reads a fifth to two thirds over
1's from 2,500 to 4,500 rpm with the fuel cut as at full throttle — for
S5, the engine's noise and not combustion; and in `103`'s part-throttle
spell on 2 the window stood at its highest (88 against 38) — the one
stretch where the knocks booked to 2 could be the window's
(`../proposals.md` C26).
Lead 4's plug
end (`refuted.md` C24) and injector 4's click (B7)
were cylinder 4's and say nothing of this window.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | ✔ | ✔ | — | — | ✔ | — | — | — |

**Tests** — *Kept for later*, 8w since 15/11 (*the owner*): **G61's**
torque and connector (G66 hears 3 and 4); S17's resonance placed by a
slow sweep in neutral to about 3,500 rpm, the flex first (the garage at
Step 1, 8/12, found nothing else; *the owner*, 27/11); the neutral 026
holds and a 020 drive against `vcds/vcds-step2c-020-026-003.csv`.

### H6. Knock control relearning after the battery disconnects

Explains how S4 changed between logs, not S5. **Test:** 020 + 026 after a few
hundred km without a disconnect. **18/12, from the bus** (S4, *The pulls
020 never rode*): the large retard as the plate opens — a stored value
put back — faded from 17/11 on and has stood once in 292 pulls since
8/12, through which the battery was off or the ECU written every day or
two; but a reset alone does not make it go: `42`, the first drive after
the write of 3/11, held two within the hour. **What would show it**: the
converter's `DrvRetard` over the weeks an image stays — its version
3.0 is in the car since 19/12.

### H7. Fuel delivery at idle: rail pressure, one injector

**17/11: the one-injector form refuted** (`refuted.md` C29; S1, *The
first stop on the new gasket*): injectors 2 and 3 swapped, and on the
first stop after it 3 was −12 % and 2 +6 % as before; 3 was weak on the
old injectors too (`09`, `12`, `17`; *the owner's argument*, 12/11).
**What is left of H7 is the rail's pressure** (list A, A4; S19), read
only by a gauge (*Kept for later*, 8u). Against it (12/11 evening, S1,
*The swell's shape, and what the common part follows*): the common part
is the same after high revs as after none and on every day, within 5 %.
What stays with the cylinder through a change of injectors is its wiring
and the ECU's driver (H4). **21/12, the front probe by cylinder**
(S1, *The mixture by cylinder, from the front probe*): 3 is not lean of 2 at equal bytes — the one-injector form met
again from another side, its wiring and driver with it; **4 reads 2–5 %
richer than 1 at equal bytes**, which injector 4 flowing that much over
1 would give (a pair of injectors a few per cent apart is ordinary,
*general*), or less air into 4, or air at 1's exhaust branch (H2).
**24/12: off the idle 4 reads three to four steps richer than 1 too, 2.9 %**
(S4, *Found by driving, and what it corrects*; 23/12 had said one, and that
against the injector) — so **injector 4 flowing some 3 % over 1 is possible
again**, less air into 4 the likelier (4's work is short as well, *reasoned*).
What it would take to tell them: injectors 1 and 4 changed over and the same
three minutes read again. The fuel is level now by the factor either way. The rail's pressure is common to the four and not in a
contrast inside a pair.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | — | — | — | ~ | — | ✔ | ~ | — |

- **Against:** four new injectors and a new filter changed nothing in
  S1; the trims near zero; full-load pulls reach ~85 kW, where a weak
  pump shows first; the regulator (6/2026, 3 bar) dry at its hose, **no
  fuel and no smell at the hose's end on 25/10** (*owner*) — against a
  leaking diaphragm; injector tips clean (19–20/10).
- **A plug washed clean by fuel** (a forum extract on the AEG/AQY, 20/10:
  *"#3 was much cleaner … replaced #3 injector as it was washing that
  plug"*): plug 3 is the cleanest here too. Weak; a reason not to read
  plug soot as combustion quality.
- **For, since 24/10: S19.** A dripping injector or a regulator that does
  not hold gives a rich code and a start that floods after standing. Every
  lean-side hypothesis (H2, H3, H4, H15) predicts P0171 or nothing, not
  P0172; a purge valve that does not seal predicts both too (H16).
- **The regulator's vacuum reference** (*the owner's question*, 25/10):
  a blocked or open reference leaves the rail at VW's 3.0 bar at idle
  instead of 2.5 (`vcds.md`) — roughly 8 % more fuel at idle, less as
  the throttle opens (*reasoned*): the shape of this car's 032. **Tested
  25/10 night** (6e), cold, the hose off twice: **the regulation went to
  −8.6 and −10.2 % within seconds** and came back, **no fuel at the
  hose** — the regulator answers its reference and its diaphragm holds
  (`refuted.md` C20). **Not tested**: its base pressure, the pump's
  non-return valve, which only a gauge reads.
- **Found 25/10** (*owner*; `photos/fpr-vacuum-hose-2026-10-25-end.jpg`,
  `-side.jpg`): that hose's **intake end breaking up** — layers with
  voids, a crack from the bore; **no clip since 6/2026**, at least once
  stretched with the intake off, **from about September**. A split there
  pushes rich (*reasoned*). **032 −8.6 / +3.9 %** on it (after a few
  seconds with the hose off), **replaced the same evening** with clips;
  **a drive later (6j) −7.8 / +6.3 %** — the rich idle trim **not**
  answered by the hose; **the hose was at most a small share of the extra
  fuel** (under a point against ~8 %). The first idle on the new hose
  (6i: +6.5 % for a minute and a half, then about 3 points of fuel
  arriving on their own, fitting the purge, H16) did not last a drive
  (`idle-log.md`). Since 6e not H16 nor the reference; H17 refuted
  (`refuted.md` C21); a high base pressure would scale fuel alike at every
  load, not take it away at idle alone (*reasoned*).
- **15/11 night, the old logs** (S19, *The old logs re-read for the
  split's form*): on 8n's relearn drive the idle's correction stood at
  −2.4 % for the first 80 s of a warm stop and −5.9 % a minute and a half
  later. **Against a high rail pressure as the whole of the idle cell**;
  not against it as the −2 to −3 % under the step, nor a pressure that
  rises only at idle through the return (8u reads both).
- **3's place on the rail** (9/12, *reasoned*): fuel short at 3's
  position from heat or vapour at a long hot idle — **against it** the
  same measurement: a swell moves neither the loop's regulation nor the
  injection time (12/11). Not taken further.

**Tests:** a rail pressure gauge (*Kept for later*, 8u, *the owner*,
15/11; VW: 2.5 bar at idle, 3.0 with the regulator's hose off, **2.0 bar
or more ten minutes after switching off**, the last S19's question —
`vcds.md`). The swap of injectors 2 and 3 (17/11) cleared the injector
form (`refuted.md` C29).

### H8. Idle air control and the throttle body

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | — | ~ | — | — | — | — | — | — | — | — |

Kept because it is in the idle air path, not because anything points
here.

**The throttle body's plug** (8/12, *owner*; album 22:25–22:45,
`idle-log.md`): its rear wire seal crumbled, dirt between the wires, the
terminals clean; cleaned, sealed with tape. **Read on `65`**
(`changecheck.py check 65 --record "throttle plug"`): **the plate 2.49°
(003) against 2.48, met; the slow swing 3.44 rpm rms against 4.07, a
shift of −0.8 in its own noise — H8's `hunt_rpm-` not shown**; H0's
`common=` and `grade=` met (2.76 rpm rms, 46). No effect, as the owner
expected.

**The new throttle body against the ECU's throttle model** (16/12; H23,
*The low state is the load's cap*; *measured*, `tools/altfactor.py`):
since the body was renewed on 2/10 the engine takes about 0.6–0.7 of the
air the model expects at 20–35° of throttle, against 0.97–0.99 on 24/9
and 0.93–0.94 on 25/9 on the original body. The altitude factor learnt
from it stands at 0.60–0.78 where about 0.96 belongs, and with it the
cap on the load (H23). **For the idle: not shown** — the plate stands at
1.7–2.6° there, under the model's first point. **16/12, the factor's
readers traced** (H23, *What the factor reaches*; *read in the code*):
**one path does reach the idle** — the idle air demand is scaled by 128
/ factor, so the governor's air works at 1.45 times its calibrated gain
with the factor at 0.70 or below, and the pre-control over-serves every
step by 1.29; **whether that gain is in the swings is not shown** (the
regulator holds through 3's swells; the slow swing does not follow the
factor). The model's load replaces the meter's only on a fault or at a
wide throttle, so S12's older form (the hopping, closed 17/12 evening)
had no path from it at a light pedal; **the
torque slow to come back after a full-throttle reopening** (S32, closed
24/12, `refuted.md` D20) was that
model's, H23's (36 of 130 reopenings slow before its fit, 2 of 33
since, none on release 10), not this throttle body's: the plate is at its stop from the
first frame.

**Against, the swell** (15/11, S1, *8h's plain idle and its loads*): the
idle regulator (055 field 2) holds through 3's swells and falls on 18
warm stops, r 0.02 within a stop.

**For: S12's wandering speed** (that form closed 17/12 evening,
`refuted.md` D18; the
jerking at a light pedal, S12 again from 22/12 to 23/12, was **~** (*the
owner's decision*: the trigger this body's idle switch, the step of the
spark the ECU's own; D19): the closed throttle's flag chatters
on the old body too, 0.4–0.8 runs a minute of driving on `17`, `19`
and `24` for 0.7–3.3 on `30`–`66`, the old body's idle switch worn and
silent on the bench where the new one's clicks, *owner* — `refuted.md` D19), by its timing (*owner*, 26/10): hard to hold since the job of
1–2/10, which fitted this throttle.

**Against, the target** (10/11, 0x288 b5; S1, *The idle speed target*):
780 rpm at every warm idle, the engine 15–18 rpm above it; raising it to
830 left `IdleHealth` at 66.

**Against:** a dip is one firing that fails and recovers in a quarter of
a second (S1, *How many strokes make a dip*); the dips ride a 0.8 Hz
swing of the idle loop as the moment a marginal cylinder fails, not as a
hunting loop of its own; the plate angle steady in every VCDS log; no
dead spot on the potentiometer; the throttle **new since 2/10** (Pierburg
`7.03703.13.0`) and the idle fault outlived it; it acts on all four.

**The owner's hypothesis, 26/10: the idle regulation itself** — 055's
negative learnt value idles the engine on less air, a smaller charge
nearer the edge (*Load smooths it*; S1, *A second reading*). **For**:
26/10's display readings as it relearnt; the A/C stop of 27/10 (6k)
calmed at once with the learnt value set aside. **Against**: 014 counted
about as often at −1.0 as at −2.8; the A/C's sixth minute climbed back to
56–75; **the sum of 055's two fields does not move** (27/10, every log):
field 2 plus field 3 at **−0.9 to −1.35 g/s at every warm idle on
record**, the learnt value ending at about −1.1 to −1.3 after two to three
minutes of warm idle; the A/C the same (−1.07, −0.98, −1.10). So
**zeroing 055 does not give the warm idle more air** beyond its first
minutes (*measured*, 003 on 4/10), and 6k's calm is the A/C's load. The
one state that moved the sum: every load but the A/C, −0.69. The −1.1 is
what this engine needs at a warm idle (`refuted.md` C19).

**The regulator read whole** (24/12; `../../ecu/README.md`, *The idle's spark
stabiliser and its air regulator*, *The learnt idle air*; S1, *The jumps to 60
and 70*): **its part is the arrival's.** After a write the learnt air is at
nought, the engine hangs over the target and from 40 rpm over it the
proportional part rings: a tenth of the time at 60 and over. At a settled warm
idle it has next to nothing to do with the unrest: no proportional part within
30 rpm over and 20 under the target, the differential one switched off in the
data, the integral slow to take a surplus away (*read in the code*); beside it
the stops' scatter moves by a few per cent of its variance at the most
(*measured*). **The spark stabiliser, whose
work the settled idle is, is held back by the age of the speed it goes by, one
stroke, not by its gain** (`../../ecu/README.md`, *The last tooth — why*; in the car as
release 12 since 25/12, S1, *The last tooth read on the car*).

**Do 055 and 032 belong together?** (*the owner's question*, 26/10;
*reasoned*): **not through one cause** — unseen air pushes 055 negative
but 032 positive; extra fuel pushes 032 negative and leaves 055. Both are
answers, not causes. The exception was 26/10's −2.78, learnt wrong.

**Tests**: **6g, done 29/10** — 032's idle cell back at −8.6 with 055 at
−1.11: independent (H7, H16; H17 refuted, `refuted.md` C21). **5a, done
3/11** (`42`, `vcds-step5a-warm-014-055-003.csv`): the learnt value
walked from −0.28 to −1.24 only after throttle blips, the sum at −1.2 to
−1.4; `IdleHealth` fell as it walked (93 → 41–67), 014 zero — but
straight after the motorway (`tools/afterpull.py`), so time and value
cannot be told apart. Not a test any more. **12/11 evening, 003 at three
rows a second** (`50`; S1, *The queue drive, and what the ECU sees
through a swell*): the advance's scatter goes with engine speed's (r
+0.75), not with the common part (+0.08); nothing for the regulation
narrowing the margin.

### H13. Deposits after years of gentle driving — inlet valves, chambers, ring lands

**Standing**: **for 3, as what holds a seat off — the form read
with H1** (12/11; S1, *Every stroke named*): cold the weak strokes fall
3 > 4 > 1 > 2, the borescope's order (3 > 4 > 2 > 1) but for the last
two; warm it is 3 alone, the cylinder with the most. **10/12 evening,
the level states** (S1, *What the level states tell apart*; *agreed with
the owner*): 3 level for 32 minutes on `58` with its crust as it was —
**against the chamber's hard deposit and a ring stuck in its groove as
3's floor**, both fixed; **for the deposit that moves at a seat's edge**.
**14/12, the spark series** (S1, *The spark series read*): **the
slow-burn form for 3 settled against** (`refuted.md` C37) — 3's floor
flat, −0.13 ± 0.09 points a degree over 14°, against the +0.4 a burn
4.5° late would give. **2/12** (S1, *From the beginning*): **against the
slow clean** — the time in 3's swells follows the day's temperature, not
the date nor the 44K Platinum's tank (t 0.1 as a step); swells an hour,
depth, 3's floor and 014 flat. **14/11 night** (S1, *Before and after
each repair*): **against** — no cleaner moved 3's swells (21–30 per 1000
at −16 to −23 %) or the grade (61–67 since 12/10); the hydrogen gave one
afternoon of shallower swells. For: 014's share halved in the week of
the 44K tanks — with the regulator's hose and the oil in the same week.

**The ring form, for the floor** (17/11 evening, *the owner's question*;
*reasoned*): carbon in 3's ring grooves keeping a ring sluggish — leaks
most at idle's low pressure. Against: 12 bar even cold, little oil burnt,
the plugs dry; no swell. **Its test**: the leak-down hissing at the oil
filler on 3 (item 9), a dry and a wet compression on 3; **an EPR flush
rides with `plan.md` Step 3** (*the owner*, 10/12), read with the
chambers' clean and not told apart from it.

*Added 15/10 at the owner's request.* The engine seldom saw more than
3000 rpm for at least nine years (*owner*). Gentle use builds deposits where
hard use burns them off (*general*).

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ✔ | ✔ | ~ | ✔ | ~ | — | — | ~ | — | ~ | ~ | — |

- **The look inside, 19–20/10** (H13 test 3, `idle-log.md`): **no inlet
  valve back is coked** — thin lacquer on all four, no walnut clean;
  **the chambers carry it**, **on 3 a layer breaking up, crown and exhaust
  valve alike**. Ports and chambers rank **3 > 4 > 2 > 1**. **4/11**: the
  owner reads coarse deposit up to the edge of 3's exhaust seat (H1);
  **7/11**: crust at the inlet seat ring's edge of 3 and 4 (H1).
- **9/11, the clean** (S1, *The clean of 9/11*): 3's swell gone at stop
  7 (weak strokes 25 → 5 per 1000), **its floor (−8 to −9 %) kept**, the
  swell back a day later (`47`) — for, on 3; against H13 as the whole.
  With its gas flowing no dips at all. ⚠ One stop each side. Hydrogen
  cleans in the chamber, not above a closed inlet valve (*general*), so
  the inlet seat left standing is 3's (H1).
- **11/11**: **no source gives seat deposit forming again in a day** (SAE
  922263: about 200 hours) — a flake moved, or lodged and burnt away,
  fits better (SAE 2000-01-2858); the swell's fall takes 30–45 s, against
  "a flake moved" (12/11 evening). *Reasoned*.
- **17/11, the fourth research** (*What the forums say*): CARB's 2006
  staff report — one cylinder's intake valve deposit made a car rich by
  an EGR effect, the loop leaning all four, the rear probe lean — the
  first source tying one cylinder's deposit to the sign of 032's idle
  cell; here a point or two of it (*reasoned*). 4's cold weakness fades
  with the oil; 3's deficit does not follow temperature.
- **A hydrogen decarbonisation was done before**, 10/8/2021
  (`vehicle-history.md`). **The owner's reading of 3/11** — a cause on all
  four with 3 worst — **keeps its first half and loses its second**: 3
  was not even on `40`–`41` (−14 %), nothing grew worse after the leads.
  Plug 3 against the others, and **its gap with a wire gauge**
  (`refuted.md` A2, reopened for plug 3 alone): the plenum off; **not
  for now** (*the owner*, 3/11).
- **The common part's form, list A2** (8/12, *the owner's question*;
  *reasoned*): the deposit on all four in its measure may make the common
  part too. Against: no cleaner moved it; the inlet valves carry only
  lacquer; **14/12 night** (S1, *The spark series, cylinder by
  cylinder*): at a late spark 4's scatter rose most, 3's least — **not the
  deposit's order**, so the "for A2, weakly" of 14/12 (the common part
  −0.046 rpm rms a degree) does not hold by cylinder. Read by `plan.md`
  Step 3 (repair A, the soak through the plug holes, 3 and 4 first) only
  if 1 and 2 are soaked too.
- **Consequence more than cause** (*the owner's reasoning*, 20/10): 3
  and 4's extra deposit reads as **years of poorer combustion on 3 and
  4** (`refuted.md` C24); once there it adds a flake under a seat (18/10,
  `refuted.md` D10) and heat for knock — **on 3 from about 5,900 rpm**
  (S4; the fields by the code, 17/12). **Against the deposit as S4's
  whole**: 4, the second dirtiest, almost never retards, and 2 is the one
  that has retarded since September.
- **With a cleaner in, the idle after high revs starts calm and worsens
  over minutes; without one, the reverse** (S1, *After high revs*): one
  capture and display evenings, mixed (18/11 for; 19/11 neither; 20/11
  against).
- **6t's two cans** (`plan.md` 6t): the first's end (22/11) held 3's
  floor ~24 minutes before swelling, the next stop swelled after ~12 —
  not repeated; the second's end (30/11), stops too short: neither. **The
  first capture after the treated tank reads it** (8e's, *the owner's
  decision*, 30/11); `--expect floor_share+@H13 swells_h-@H13
  swell_depth+@H13` (`plan.md`, *After a change*).
- **18/10 has not come back** (`refuted.md` D10) — what a flake that
  burnt off does. Weak.
- **25/11, load in finer steps** (*Off idle*, F): 3's deficit follows the
  load; a crust that dilutes the small charge fits it as H1's dilution —
  **no change to its marks**.
- **21/12, the front probe by cylinder** (S1, *The mixture by cylinder, from the front probe*): **for** — at equal
  bytes 3 reads level with 2 or a per cent richer and 4 2–5 % richer
  than 1, and 3 and 4 are the two fed the most to stand level (3 some
  9 % richer than 2 on B, 4 some 7 % richer than 1): **the two
  cylinders with the most deposit burn short at an unchanged mixture
  and answer more fuel** — what a deposit that soaks or deflects the
  spray, or holds a valve off, gives, and not a cylinder short of fuel.
  H1's valve reads the same; the cause is not named by it.
- **24/12, when the fuel is injected** (*read at the desk*,
  `../../ecu/README.md`, *When the fuel is injected*): at the idle it ends 36–42°
  before the dead centre between the exhaust and the intake stroke, about as the
  inlet valve begins to open (*reasoned*), later than anywhere else on the map — and
  the same on all four cylinders and on every image the car has had. No capture
  says, then, whether a deposit that soaks the fuel up answers to it: **neither for
  nor against**. An earlier end asks it, in the plan since 25/12 (`plan.md`, *The
  injection's end*).
- **Against:** a detergent premium fuel since 2017; compression even;
  **the strong first 44K tank changed nothing** (23–24/10, ~450 km,
  `IdleHealth` 70–80).

**Tests:** the cleaner and hard driving (a tank from 15/10; two tanks of
BG 44K, **the second run out 29/10, the idle no calmer at its end**; the
EPR flushes and fresh oil, 26/10) — done.

### H18. Oil past the valve-stem seals, drawn in at idle

**Standing**: **one valve, 3's inlet, as the swell's second
reading** (12/11 evening, S1, *The swell's shape, and what the common
part follows*): oil gathering at idle's vacuum and drawn in at once fills
and empties as the sawtooth does; against, no blue smoke, the plugs dry,
and a load lifts the swell at once. **10/12** (S1, *What the level states
tell apart*; *agreed with the owner*): **its one-valve form on 3
weaker** — the vacuum and the oil's supply are as steady through `58`'s
32 level minutes as through any floor. **Against it as the common
part's cause**: the common part does not grow with the time into a stop
(r −0.09).

*Added 26/10 at the owner's request* (S1, *Temperature*: the warm idle
at 90–110 after a gentle warm-up, calm after a working drive for 15–20
minutes). **The mechanism** (*general*; owners' forums): a worn stem seal
lets oil down the guide, idle's vacuum draws it in; under load the flow
stops and what collected burns away.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ✘ | — | ~ | — | — | — | — | — | — | — | — |

- **For: the shape of 26/10** (*reasoned*).
- **For: the small unevenness on all four** (S1, *The small steps are on
  all four*): the seals age together. **Against: the misfires and the
  steady deficit are 3's** (S1, *Every stroke named*).
- **For, weakly: the screen of 19–20/10**: lacquer on every inlet valve,
  wet patches on every crown — as the breather's mist, fuel or water
  would leave.
- **For, 12/11 night** (*Off idle*): load helps, measured; H3 and H20
  predict the same.
- **For, 17/11, the first direct sight** (`plan.md` 8z; H3, *Oil soaked
  into the joint*, *The lower manifold off*): **a dark brown liquid round
  the backs of inlet valves 2, 3 and 4** (*owner*; album
  01:44:27–01:45:06), none at 1's. It does not pick 3. **17/11 (`54`):
  the swell as it was** on the new gasket (S1, *The first stop on the new
  gasket*), so not the joint's oil (`refuted.md` C28); the stems, or 3's
  seat, are left.
- **Against: no blue smoke**, ever (*owner*); the plugs of 20/10 dry
  black. **26/10 itself**: the calm came after engine braking, the
  highest vacuum. **4/11** (S1, *driving does*): the calm after revving,
  where the overrun draws the most oil. **17/11** (S1, *The advance…*):
  3's deficit in the first 15 s after a coast-down is what it is a minute
  later.
- **The dipstick** (*Routine*, the oil level): **5/11, 0.5–1 mm under the
  top mark at 155,546 km**; **11/11 evening, about another 0.5–1 mm
  lower**, some 850–950 km since the mark — **a small consumption**
  (*owner*: "it eats a little oil, nothing terrible"); litres not known
  (the span not recorded); no top-up yet. **The owner's reading** (5/11):
  oil past the rings, held by deposit (H13) — against so far, the plugs
  dry, no blue smoke, compression even.
- **S3 ~** for the same reason as S1: misfires at idle, on all four.

**Tests:** **the oil consumption on the fresh oil** (*Routine*, the oil
level) — oil burnt lowers the level, fuel in the oil raises it
(`refuted.md` C21); **the plugs** (*Kept for later*, 8v) at the next
change, for oily deposit. A compression or leak-down test does not reach
the seals.

---

### H20. Coolant into cylinder 3 — a weep at the head gasket or the head

**Standing: weak, kept.** 3 is the cylinder by every measure,
which this entry needs (12/11, S1, *Every stroke named*), and steam fits
the mixture not moving and every stroke weaker (S1, *The swell's shape*).
Against: the swells start minutes into a stop and end in a step (`40`,
`47`), nothing in a weep fills and empties by the minute, and `32` grew
three times over in one long idle; **10/12** (S1, *What the level states
tell apart*; *agreed with the owner*): **weaker still** — a weep under
steady warm pressure does not stop for 32 minutes (`58`) and start again
the next day.

*Added 4/11/2026 at the owner's request*, after `43` named cylinder 3.
**The claim** (*general*): a millilitre a day past the gasket or a
hairline next to 3 enters at idle vacuum and steams the charge — a
misfire at idle on that cylinder, eased by load, a plug kept clean.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | — | — | — | ~ | — | — | — | — |

- **For:** one cylinder at idle; load helps — 3's deficit −21 to −26 % of
  a stroke at idle, −1 to −3 % at full load (12/11 night, *Off idle*; H3
  and H18 the same); **plug 3 the cleanest** of the 10/10 set; S2's puffs
  could be steam.
- **Against:** **the level does not visibly fall** (*owner*, 4/11) — weak
  against a weep this small; **no emulsion** (1/10, `refuted.md` C13);
  compression even (A4); **no steam-cleaned crown** on 3 — the most
  deposit (*What the forums say*, 4/11); the warm-up to 99–100.5 °C
  holds; no white smoke; **the calm after revving**, when the coolant's
  pressure is highest (*reasoned*); with the fan cycle's warmer coolant 3
  is a little better (+0.18 % of a stroke per °C; 17/11, *reasoned*). One
  AQY forum lead, 3 missing under about 800 rpm after a stop-leak (none
  ever put in, *owner*, 17/11).
- **21/12, the front probe by cylinder** (S1, *The mixture by cylinder, from the front probe*): fits as before —
  steam dilutes and leaves the mixture's strength where the probe reads
  it, 3 level with 2; no more for it than for any dilution.
- **Test:** **a combustion-gas (CO₂, "block") test of the coolant**,
  warm (item 9) — a few hundred Kč; `refuted.md` C13 never had one; it can
  miss a small weep. A leak-down (H1's test) watched at the expansion tank
  for bubbles on 3 says the same.

---

### H22. The ECU sees a lower supply than the injectors get — their opening delay over-allowed, rich at idle (S19, S25)

*Added 27/11, agreed with the owner.* **The mechanism** (*general*; HP
Academy's dead-time course, SAE 2025-36-0174): an injector opens late by
a time that grows as its voltage falls, and an ECU adds that time from
the voltage on its own supply pins. **Here the two are fed apart**
(*reasoned*, the fuse card and VW's manual): the ECU from fuses 10 and 29
(VW's *Checking control unit voltage supply*, Golf Mk4 2.0: 004 field 2
at least 11.5 V; terminal 30 on the test box's sockets 2+3, terminal 15
on 1+2), the injectors from J17 through fuse 32. **If the ECU sees less
than the injectors get, it over-fuels**, most at idle's shortest pulses —
an additive error, what 032's idle cell learns (−6 to −9 %, S19); a load
widens the gap (*reasoned*).

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — | ✔ | — | — |

- **For — the premise measured, 27/11 evening** (8ab's 2c, `idle-log.md`;
  S25): ignition on, no current, 004 0.09–0.11 V under fuses 10 and 29
  (004's own offset); **running with a seat heater only, about 0.1 V
  under fuse 32 once the offset is off; with every consumer on, 004 12.1
  against fuse 32's 12.7 — about 0.5 V**; fuses 10 and 29 0.3–0.4 V under
  fuse 32, the lights making most of it. **The premise holds and grows
  with the load** (*measured*); the loss is mostly ahead of fuses 10 and
  29, on a feed they share with the lights and fuse 32 does not. 032's
  idle cell is additive and negative, as the mechanism makes it.
- **Its size** (*reasoned*, *general* figures): roughly a tenth of a
  millisecond per volt (a Bosch injector quoted at about 0.12 ms/V, HP
  Academy forum), so a 0.5 V gap is **about 1–3 % of an idle pulse**,
  against an idle cell of −6 to −9 %. On 15/11's logs (27/11, an ad-hoc
  script; `vcds-step8h-loads1*-004-033-036.csv`): +0.4 to +0.7 % per
  volt, r 0.17–0.20, H22's sign but weak — the logs were not made for it
  (against 004's level, not the gap; each load changes the air too):
  **not shown either way** (*the owner's objection*, held).
- **Against:** it acts on all four alike, so **it does not pick 3** (S1,
  S3); whether M5.9.2 corrects the delay from its supply pins is *not
  known* — **searched 27/11**: the original image (SW 1037352075,
  *Beetle AQY ECU flashes*) scanned for a 6–16 V axis beside a falling
  table, as bytes and words, several scalings — **nothing found**; without
  a damos it cannot be named; the gap at the injectors themselves never
  measured; H7's pressure and H11's probes (`refuted.md` C32) explain S19
  as well.
- **5/12, after the earth point C** (renewed 4/12; "plan C",
  `idle-log.md`; `vcds-stepplanC-battery-004.csv`, *measured*):
  **every consumer on but the A/C: the battery 12.9 V, 004 12.2–12.5 V —
  about 0.5 V under; one seat heater: 13.95 V against 13.71–13.75 —
  0.2–0.25 V** — **unchanged**: the prediction (004 nearer the battery,
  `plan.md` Part 2) not met. **The gap is not this earth's**; H22's
  premise stands. Good to about 0.1 V. **7/12, at the garage**: 004 12.18
  V beside the MFD's 12.5 with every load on, 13.65 beside 13.9 with
  everything off (S25); 032 over the three drives after −3.1, −2.3,
  **−4.7**: back in its band (`lambda-adaptation.md` M3).
- **10/12, Step 2's captured drive** (`66`; the earth point by the ECU
  renewed, its drop not measured; *measured*): **004 at the warm idle
  13.3–13.7 V** (the battery not read), **at the pulls 13.37–13.86 V
  against 13.79 at part load** — supply and earth hold at a pull's
  current, alike in the meter's two states (median 13.72 V); **032 from
  zero to −3.1 / +7.0 %**, so **`a032_idle_after+` not shown**, `grade=`
  met (`changecheck.py check 66`); **the drives after, −6.3 and −5.5,
  back in the band** — the renewed earth did not move the idle cell
  (`refuted.md` C27; `lambda-adaptation.md` M3).
- **Water in the ECU's bay** (9–10/12 night, *owner*, album 10/12 00:30;
  `idle-log.md`): standing water round the ECU, looms wet; **the ECU's two
  connectors clean and dry inside** (*owner*, 10/12) — the water reached
  the earth point, a cause for its verdigris of 16/11 (*reasoned*). **Not
  a symptom** (*the owner's decision*, 10/12). **The loom by the ECU has
  stood in water for a long time** (*owner*, 10/12: the small connector's
  earth wire black, a dried tide mark) — for the meter's wires, H23, *A
  wet loom*. A damp contact on the ECU's supply or earth is H22's kind of
  loss, coming and going with the weather (*reasoned*).
- **The bus cannot show it** (9/12, *measured*, `19`–`65`): the fuel
  counter (0x480) follows the injection time (0x288 b6) in proportion, no
  dead-time offset (intercept 0 to −0.6 ms) — H22 is read on 004 and the
  voltages alone.
- **The common part** (27/11, *the owner's question*): a flicker faster
  than a multimeter or VCDS shows would vary every pulse on all four (not
  excluded). **Against** (*reasoned*): **the idle is calmest with the
  loads on** (S1, *Load smooths it*), where the gap is largest, and the volts as
  such do nothing (24/12: 0.15 V of slow drift is worth a third of what the
  fan's 0.15 V is, S1, *The electrical load*); an ECU
  usually filters its supply reading; the injectors' own feed (fuse 32)
  read steady. Measurable only with the analyser across the drop (8-bit,
  about 0.08 V a step).
- **More fuel, a calmer idle?** (30/11, *the owner's question*):
  **against** (*reasoned*): (1) **the loop takes it back** within seconds
  and 032 learns it within a minute or two (`lambda-adaptation.md`); (2)
  **what calms is a load, not the fuel it brings** (S1, *The electrical load*;
  *this said the charge a stroke*): the fan's 3 % of charge comes with 13.7
  points, the charge alone with nothing; the A/C
  alone calmed it more than every other load on 27/10 (35–50 against
  about 57), and off idle 3's step lies at the same b7 loop closed and
  open (S1, *Off idle*, F); (3) **the provider's gas calmed it most**
  (14–29, 9/11) with no fuel added. Not a new hypothesis (*not added*;
  the owner decides).
- **Tests:** another day, *Kept for later*, 8af — the branch the ECU's
  fuses share with the lights found, and 2c's readings again after the
  fuse holder and the cables are renewed (the owner's intention) or the
  branch mended.
### H23. The ECU's throttle model against the throttle body fitted 2/10 — its altitude factor learnt low: through the cap to the load at a wide throttle, through the idle air's density term to the governor (S19)

*Reworded 16/12/2026 at the owner's decision.* Until then: "A poor
connector at the air mass meter, or its signal otherwise off — through
the fuel to 032, through the governor's model to the idle". The
signal's forms are settled against (`refuted.md` C35, C36, C38), the
renewed plug neither made nor cured the two states (8ae), and the
states are the ECU's cap on the load (*The low state is the load's
cap*, below). **What it is now** (*read in the code*, *measured* on
the logs): since the body of 2/10 the engine takes 0.6–0.7 of the air
the ECU's throttle model expects at 20–35° of throttle; the altitude
factor is learnt from that ratio and stood at 0.60–0.78 where about
0.96 belongs; it reaches the load at a wide throttle through the cap,
the idle through the idle air's density term, the start and four
diagnoses (*What the factor reaches*). **That the body and not the
meter causes the ratio is reasoned, not measured**: two logs before
the body — 24/9's through the old meter, 25/9's on the new one with 53
samples at 20–35° — and the meter reading the model's air within 3 %
at full throttle whenever the cap is clear (4/10, 9/10). **The model
was fitted to the body 16/12 night and is in the ECU since 17/12**
(`image`, `gate`; *The model fitted*). What below dates from before 16/12
is the record as written under the old name.

*Added 28/11 at the owner's request*, general on purpose: whatever is
wrong between the meter's film and the ECU's reading — a contact, a
crimp in the old plug, the meter's earth (contact 3, which carries its
heater current and its signal's reference), the broken lock of the
car's half (`refuted.md` C27) — not a flicker or a drift, which the
data do not show. **Why it is here: the idle calmed when the meter was
renewed (24/9)**, more than a meter's corrected error explains. (S27
for a few hours of 28/11, removed at the owner's decision.)

**What was seen at 24/9** (*measured*; S1, *Before and after each
repair*; `refuted.md` C2): the old meter in the morning (`19`, `20`),
the new one the same afternoon (`24`), both on fresh adaptations —
**`IdleHealth` 113 → 91, the dips a minute 26 → 12, cylinder 4 −9 →
−4 % and the other cylinders' weak strokes halved, while 3 did not
move (25 → 30 weak per 1000) nor the common part (3.3 → 3.2 rpm
rms)**. A meter's error is corrected by the lambda loop and learnt
into 032 (−16.4 / −13.3 % on the old meter), so the idle should not
have moved with it. **Not the rough start after high revs** (S1s): no
stretch above 4,000 rpm before any of `19`'s or `20`'s idles
(`afterpull.py --all`, 28/11).

**Read again 28/11** (*measured*; every warm standing idle, oil 93 °C
or more, A/C off, pedal at rest, minute windows; 0x280 and 0x288 of
`19`, `20`, `24`, `26`, `28`–`32`, `40`, `44`, `47`, `49`, `53`–`55`;
an ad-hoc script, not kept):

| | the old meter (`19`, `20`) | every capture since (14) |
|---|---|---|
| b7 at a warm idle | **41–49** (29 at `19`'s first, cooler idle) | **19–27** |
| engine speed's slow swing, 0.5–1.2 Hz, rms | **5.7–6.4 rpm** | **3.3–4.2 rpm** |
| engine speed, 1.2–4 Hz, rms | 4.9–5.2 rpm | 4.0–6.0 rpm |
| injection time (b6) | 52–57 | 33–41 |
| b6's slow swing, 0.5–1.2 Hz, of its value | 1.0–1.2 % | 0.7–1.5 % |

**The old meter's idle swung about 60 % more at the idle loop's own
frequency** (about 0.8 Hz, the swing the dips ride, S1, *What comes
before a dip*) and nowhere else, **with the commanded fuel's relative
swing the same**: not the lambda loop's swing, not a flicker (C2,
28/11). **The torque byte at idle stood about twice as high** with the
same plate and fuel a stroke (C2): the ECU believed in a load it did
not have.

**The claim** (*reasoned*): **the meter's reading goes into the ECU's
load and torque model, not only into the fuel**. The idle governor
works through that model, so a model wrong by a third of the air
changes the governor's loop gain, and a loop with the wrong gain hunts
at its own frequency. The lambda loop and 032 correct the fuel;
**nothing corrects the governor's model** (055 learns air, not gain).
The dips ride that hunt, so they halved with it, most on the weaker
cylinders, with 3's own deficit and the common part untouched. **So
the engine is sensitive to the meter at idle through the governor, not
the mixture**, and a few per cent now would reach 032 (S19;
`lambda-adaptation.md` M2) and, in its measure, the hunt.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | — | — | — | — | — | — | — | — | ✔ | — | — |

- **For:** 24/9's calmer idle and its reading above; the meter's
  reading **4–6 % lower on all three logs since 8y** cleaned the plug
  and the ECU's earth (`lambda-adaptation.md` O9); the plug's lock
  broken (C27); **the old plug taken apart at 8ae** (2/12, *the
  owner*): housing brittle, lock in pieces, **terminals loose in the
  housing**, not corroded, wires undamaged (felt, not measured); the
  swap of 24/9 renewed the meter's half of every contact too
  (*reasoned*).
- **Against:** **no flicker and no drift** on the bus (C2, 28/11);
  injection the same for every cylinder to 0.2 % (C2); **since 8y
  nothing in b7 (21–25) or the slow swing** (3.4–4.2 rpm before,
  `44`–`53`; 3.3–3.6 after, `54`, `55`); 032 back at −5.5 one drive
  after 8y (C27). The common part and 3 did not move at 24/9, so S1 at
  most through the dips' rate. **Caveats**: one morning on the old
  meter, seven windows; fresh adaptations on both sides; the intake
  hose off and on with the swap; b7's meaning at idle is the dbc's
  (*Fahrerwunschmoment*), not read for this ECU.
**8ah, the meter unplugged, 1/12** (*measured*; `56`, the end of 8e's
27-minute warm stop, oil 98 °C, the everyday state; VCDS 003 alone,
set by the stall at the pull, +3,463.3 s). The plug off at 3,480.7 s
(01:41:10 on VCDS's clock), back at 3,620.9 s — **140 s**; the engine
fell to 571 rpm half a second after the pull (the owner's "nearly
stalled") and caught within a second:

| | the meter in, 2 min before | **the meter off** (from 4 s after) | in again, before the restart | 2–4 min after the restart |
|---|---|---|---|---|
| `IdleHealth` | 42 | **199** | 57 | 45 |
| speed's slow swing, 0.5–1.2 Hz, rms | 3.4 rpm | **6.5** | 4.5 | 3.5 |
| speed, 1.2–4 Hz, rms | 4.3 rpm | **11.1** | 4.8 | 4.4 |
| 3, 1, 4, 2 against the four's mean | −10, +7, +3, 0 % | **−30**, +11, +10, +10 % | −13, +5, +1, +8 % | −8, +5, +1, +3 % |
| weak strokes per 1000: 1 / 3 / 4 / 2 | 0 / 9 / 3 / 0 | **52 / 134 / 65 / 34** | 0 / 12 / 3 / 0 | 6 / 4 / 0 / 1 |
| b7 | 22.0 | **17.1** | 24.8 | 22.7 |
| injection, 0x288 b6 | 36.1 | **31.3** (−13 %) | 38.8 | 36.7 |
| the ECU's fuel counter, 0x480, a second | 309 | **334** (+8 %) | 319 | 302 |
| 003: air, g/s | 3.05 | **2.74–2.80** (its substitute) | 3.75–3.89 at once, 3.06 after 90 s | 3.27–3.40 |
| 003: throttle plate | 2.6° | **4.3–4.8°** | 3.5–3.9°, 2.6° after 80 s | 3.0° |
| 003: advance, mean | 1.7° | 2.5° | 2.2° | 2.4° |

- **The ECU's substitute under-reads the air by about a third**: the
  plate opened 2.6° → 4.3° and held; with the plug back the meter read
  **3.75–3.89 g/s** at 3.5–3.9°, so the engine took **about 3.8 g/s or
  more** without it while the ECU reckoned 2.77 (*reasoned* for 4.3°).
- **b6 is the meter's own child; the fuel counter is not**: b6 fell 35
  → 23 within 0.1 s of the pull and rose 33 → 53 in one 10-ms frame at
  the plug's return, b6 ÷ g/s 11.8, 11.3, 11.6 — **fuel reckoned from
  the air figure before anything slow acts on it** (*measured*). The
  counter rose 8 % while b6 fell 13 %: something on top added about a
  fifth, the lambda loop most likely (*reasoned*; 033 not logged).
- **Why the lambda loop did not mend it** (*the owner's question*,
  1/12; 2–10 s windows): the fuel on top of b6 rose **×1.00 → about
  ×1.20 within 5–10 s and stayed flat for two minutes**, the grade
  171–212 throughout — **either the controller at its limit, or the
  substitute run open-loop with a fixed enrichment**; which, not known
  (*general*: Bosch limits the controller's reach, this ECU's not
  read). **The governor could not help**: its air (2.6° → 4.3°) brought
  no fuel, the substitute hardly moving with the plate. **The plug back
  joined the paths at once**: b6 up in one frame, the extra correction
  gone within 5 s, the plate closed over about 50 s.
- **So the idle ran lean** (*reasoned*): about 8 % more fuel for a
  quarter or more more air, λ roughly 1.15–1.2; at the plug's return
  the fuel rose and **the engine ran up to 890 rpm on the same plate**,
  which only a lean mixture does.
- **Every cylinder misfired, 3 first and most** (to 134 per 1000, its
  deficit −30 %); roughness grew most stroke to stroke (×2.6) and less
  at the governor's frequency (×1.9). **A lean misfire, not a
  governor's hunt: 8ah reads H23's governor form neither way.** It
  does show **b7 follows the meter** (22 → 17; to 30 at the return):
  the torque figure is built on the meter.
- **On the bus**: 0x280 b0 bit 7 set for exactly the 138 s without the
  meter (never otherwise); **the ASR lamp** (0x1A0 b1 bit 1) lit 2.4 s
  after the pull **until the restart** (the owner's photo, 01:42:34);
  **no engine lamp**. Fault memory: **P0102 (G70) and P0112 (G42),
  "too low", sporadic** — **G42 is in the meter and on its plug**, and
  contact 1's 4.6 V with the plug off (15/11, C2) most likely G42's
  line held up by the ECU (*reasoned*).
- **After the restart** 3 −20 % for two minutes, −8 % after; b7 25 and
  003 3.3–3.4 g/s at 3.0° for the first minutes.

**What it means for 8ae** (*reasoned*): **little margin to lean at
idle, 3 the least** — fits every form in list B, tells none apart. A
contact's error is a few per cent (8y's 4–6 %), not a third, and **at
a steady idle the lambda loop and 032 take it out** — today's is 032's
idle cell (−4.7 %). **A poor earth (contact 3) lifts the signal**: the
ECU fuels richer and the loop removes it — the negative idle cell. So
8ae was predicted to move 032's idle cell and 003's air, not the
roughness (`plan.md`, *After a change*). **b6 at 10 ms shows the
signal unfiltered** (C2: no flicker on 20 captures) and **a terminal
not home shows at once** (near-stall, ASR lamp, P0102/P0112).

- **Tests:** **`alt1` done** (16/12; *`alt1` read*): 006.4 read through
  a drive, the code's reading held. **`alt2` and `alt3` done** (16/12
  night; *`alt2` and `alt3` read*): both fit the recipe's curve, held
  out. **Step 4**, the plug measured from behind with the engine
  running (*the owner*, 3/12), **dropped 16/12** (*the owner*): the two
  states are the cap (`refuted.md` C38). **The throttle model fitted
  to the body of 2/10** (*the owner*, 16/12: the new body stays — it
  works well, its stop is better, its idle switch can be heard):
  **built 16/12 night** (*The model fitted*; `plan.md` Part 2 at 27bb6c3, *The
  throttle model's fit*), **written and driven 17/12** (*`image`
  read*, *`gate` read*); what it leaves open is whether the factor
  stands still through a drive and whether the idle's air at its
  calibrated gain moves anything.
  **The model fitted** (16/12 night, *measured*; `altfactor.py --fit`,
  92 logs with 003 and a load field since 3/10, 103,016 steady samples
  off the cap): by the map's cells the air over the model reads
  0.98–1.00 at 10°, 0.82–0.96 at 15°, 0.69–0.81 at 20°, 0.56–0.76 at
  30°, 0.73–0.84 at 35°, 0.94–1.01 at 40°, deeper the higher the speed
  — **and along each speed's row it is one angle everywhere: 15.2°
  reads as 14.3°, 20.0° as 16.9°, 29.9° as 20.8°, 35.2° as 27.3°,
  39.9° as 38.2°**. Those five columns read at the body's angles put
  every covered cell from 1,840 to 4,000 rpm at 10–45° at 0.93–1.06
  (all but two 0.97–1.04), two drives held out at 0.95–1.05, and the
  factor the adaptation would settle at 0.95–1.02 where the original
  model gives 0.60–0.80. *Reasoned*: **the body of 2/10 opens, or
  reads, differently through the middle of its travel** — up to 9° at
  30° — the whole of "the factor is low": no pressure, no leak, no
  meter; potentiometer or bore, the logs cannot say. **The transient
  fuel follows the same map** (`plan.md` at 27bb6c3, *The transient fuel, before
  and after*): on the original model a tip-in to 30° is dosed for 83
  counts of load where the air rises by 52, 30° to 40° for 8 where it
  rises by 38. The two bodies on the bench and the original refitted for one captured
  drive were **closed by *the owner*, 22/12** (`../proposals.md`, was C5
  and C6).
  **8ae** — **the plug renewed the night of 1–2/12** (*the owner*; the
  test start without a fault; the new terminals closed tubes, not
  gold-plated, gripping tighter than the old split springs); **its
  captured drive 2/12** (`60`, *8ae read*). **8ah done 1/12**. **The
  2018 meter cannot be refitted** (C2's test): thrown away (*owner*,
  28/11).
**8ae read** (2/12, `60`; *measured*; `changecheck.py check 60
--record 8ae`): **as predicted on the grade (66), 3's floor (−6.5 %)
and the common part (2.70 rpm rms)**; **the idle air and 032's idle
cell not shown** — 003 at the warm stop 3.07 g/s, as on `54` and `55`,
032 −6.3 cold, −4.7 at the end, as on `56`–`58`. Fault memory empty,
no near-stall, no lamp: every terminal home. **Not predicted — 003 at
full throttle 15–25 % lower than to 17/11 at every speed** (388–432 mg
a stroke against 460–535), the fuel and
the acceleration not weaker; `61` back at 508–525 mg. **Not the
cold**: `58`'s night at −3 °C had the highest b7 and fuel at full
throttle of all.

**The low state is the load's cap — read 16/12** (*the owner's
session on the altitude factor*; *measured* with `tools/altfactor.py`
on every VCDS log with a load field and 003, the code *read* in
`ecu/README.md`, *The altitude factor, the throttle model and the cap*).
- **The code**: the meter's load is filtered and **cut off at `CA92`**
  — a map on engine speed and throttle (`0x8D26`) × the altitude
  factor × the intake air's factor — before it becomes `A6`, the load
  every map reads; VCDS's load field is 256 × `A6` over that cap, so
  **a field at its top, 99.5 %, is the load on the cap**. The factor
  `C00C` is learnt inside a throttle window (25° to 50–80° at about
  1,900–4,500 rpm; full throttle outside it) by the meter's load less a
  throttle model's (`0x8E08` × the same two factors), so it settles at
  **the measured air over the model's in that window**. Reset value
  0.898; the cap's map about 1.3 × the model's at full throttle.
- **The load field at full throttle** (2,500–5,300 rpm, 80° or more):
  on the cap in **142 of 145** samples on `60`, **48 of 48** on `65`,
  **52 of 56** on `66`, **129 of 129** on `81` — the low drives,
  415–442 mg a stroke — and in **none of 207** on 24/9 (75.7–87.0 %,
  517 mg; `19`, the old meter's morning, A008.4); `61`, high, 7 of 20
  at 520 mg, the cap just above the air. The low state's marks all
  follow (*reasoned*): only with the throttle open (the cap's map
  starts at 40°), the same shape over speed, **three times the
  smoother** (a product of two tables, not a flow), the lambda loop
  closed adding 6–22 % (fuel reckoned on the cut load), more advance,
  the car pulling the same.
- **The factor rebuilt, minute by minute** (load field, 003's air and
  the cap's map give the factor × the air's factor): **0.99 on 24/9**;
  **0.85–0.90 at the start of every drive after a reset** (`66` 0.897,
  `81` 0.868, `63` 0.852); falling to **0.60–0.65 within 6–12
  minutes** once the drive reaches the window (`66` 0.88 → 0.595 over
  minutes 3–12, 385 of 435 window samples under the model), its pulls
  then on the cap; **rising when the throttle is held wide inside the
  window** (`66` 0.60 → 0.73 over minutes 21–27, the pulls turning
  high; `81` 0.65 → 0.77). `loop1`'s 006.4, 0.648, is the same figure
  read directly. The cap clears the engine's air at about 0.75 and cuts
  it below.
- **`alt1` read** (`82`, 16/12; **006.4 logged beside 003 and 014
  through a whole drive**):
  - **−34.4 % before the start with 032 at 0.0 / 0.0** after the
    owner's fault clear, −23.4 % after his clear at the end (−22.7
    before it): **a fault-memory clear does not reset the factor** —
    the kept memory's whole clearing does (an ECU write, a battery
    disconnection; `ecu/README.md`).
  - **It moves as the code reads**: 45 steps, 30 up and 15 down —
    **14 of the 15 down at 20–35°** (the other at 18°), **22 of the 30
    up at 35° and wider** (the rest at the rows beside a wide throttle,
    or the second writer's one count on a 338 s overrun); **not a count
    in 57 minutes of standing idle** (−24.2 %). −34.4 → −35.2 at 30°,
    to −28 % by minute 15, −22 to −26 % through the pulls of minutes
    29–45, down 1.5–3 points in each stretch at 25–32°.
  - **The pulls stood at the cap's edge**: 006.4 −21.9 to −27.3 %, the
    field at its top code in 22 of 27 full-throttle samples, 477 mg, b7
    182 — **high by the bus (`HH`), cut by about 3 %** (`79`, `80`
    clear: 495–514 mg, b7 188–190). The plan's "under 99.5 % through a
    pull begun above about −28 %" **missed**: the intake air's term
    left out — the product 0.716, under the 0.75 at which the cap
    clears. **Not against the code's reading** (its mark: a pull on the
    cap with 006.4 above −20 %; none); the owner's "2,000 rpm in fifth,
    foot to the floor, 99.5 % at once" is the same edge at −25.8 %.
  - **The rebuild holds** (`altfactor.py --direct`, tolerance set
    before, A008.5): **all 100 stable minutes within 0.02** (medians
    −0.019 to +0.020); of 6,879 single samples off the cap 2,790
    outside it, median +0.002. A drive without 006 reads **the factor
    times the intake air's term** to 0.02 — **not the factor alone**
    (A009.3: the factor by itself misses in 59 minutes, up to −0.057).
  - **The idle beside it**: −24.2 % through the stop (`loop1` −35.2 %;
    the product at idle 0.72, `81` 0.76, `79` 0.79), and 2, not 3, the
    weak one (S1) — again the idle's picture and the factor apart.
- **`alt2` and `alt3` read** (`83`, `84`, 16/12 night; 006 before and
  after each, 014 033 003 between): **006.4 −23.4 → −26.6 % through
  `alt2`, −26.6 → −18.8 % through `alt3`** — kept across the 1½ hours
  between, as the code reads; the pulls high in both (b7 186, `HHHHH`
  and `bHHHH`), torque over b7 1.09 and 0.98 — **and the load field at
  its top code in all fourteen** (A010.1, 17/12: 11 of 12 and 15 of 16
  paired samples; 68 and 59 of 014's own samples at 99.5 %; the
  auditor's 31 of 32 and 42 of 45): **high b7 and the top code
  together — the cap's edge, as `alt1`**. **Held out of the fit and
  read against the recipe's curve before the write** (`altfactor.py
  --check`; reproduced in the cloud to the digit): **`alt2` fits** — 10
  cells 0.96–1.02 at 2,000–3,040 rpm, 10–35°, the window 0.966 (93
  samples); **`alt3` fits** — 11 cells 1.00–1.05, the window 0.987
  (56); **the 40° column covered by neither**: at 40° and wider the
  curve rests on the fit's own logs.
- **`image` read** (`85`, 17/12; the fitted model's first drive,
  `fuel134-adv8-swing6-throttle.bin`; 032 055 006 before and at the
  stop's end, 014 033 003 between). **006.4 −10.2 % before the start**
  (the reset's value, as predicted) **→ −1.6 % at the end of the warm
  stop** (predicted −6 to +3; the gauge's −10 to +5 met). **Rebuilt**
  (`altfactor.py --image`): the load over the model inside the window
  **0.94** (0.65 against the original model), 0.92–0.98 by band, 1.04
  at 80–95°; the factor × the air's term at idle 0.971–0.975. **Every
  pull high** (24; b7 192, 525 mg, the highest of 38 drives), the field
  79–84 %; **six full-throttle samples at 99.5 %**, each the first after
  the throttle reopened on an upshift — the load passing the model for
  a sample as the manifold fills, not the cap holding a pull. **The
  factor standing still** — the gauge needing 006.4 through a drive —
  has no drive of its own (dropped 17/12 evening for the next image);
  006 at the start and end of later sessions reads it. 055 −1.14 g/s at
  the stop's end (predicted up 0.5–0.9 from `alt3`'s −1.49: up 0.35),
  −0.88 at the end. The idle's field 20.3 % where it read about 30: the
  scale (D follows the factor), not the charge — 2.90 g/s as `81`'s.
- **`gate` read** (`86`, 17/12; the fitted model's second image, its
  write resetting the factor; 032 055 204 before, 032 055 006 at the
  end, idling): **006.4 −1.6 % at the end**, as on `85` — the fit's
  gauge (1) met on a second write; gauge (2), the factor between a
  session's start and end, has no 006 at this start and is read at the
  next. **Every pull high** (b7 191–194, sixteen), 515 mg at
  3,000–4,500 rpm. 055 −0.02 / −1.31 g/s at the end; intake 54 °C.
- **The pulls after the fit** (17/12, *the owner's* report that `85`'s
  pulls felt less willing above about 5,000 rpm, and whether the fit
  took fuel; `60`, `65`, `66`, `79`–`85`; `ecu/README.md`, *Full
  throttle on the fitted model*). **Not less fuel: the most of any
  drive** (54.0 µl a stroke at 4,500–5,000 rpm in 3rd; `81`, on the
  cap, 49.6; injection byte 195–201 against 161–162), the richest front
  probe (0.865 V; `81` 0.68–0.74, loop closed). **The spark differs:
  21.8 / 22.5 / 24.4° at 4,500 / 5,000 / 5,500 rpm against `81`'s 24.0
  / 25.9 / 29.6°** — the map read at the real load, 3.5–5° later;
  `alt2` and `alt3` (cap's edge, old model; A010.1) read as `85`.
  **The torque the acceleration needs** puts `85` with `alt2`, `alt3`
  and the middle of the original's drives, 0–5 % under `81` above
  5,000 rpm — within the method's resolution (36 l more fuel aboard).
  So the low state's pulls ran on about 4° more advance than
  calibrated, near λ 1, at most a few per cent stronger at the top;
  whether knock control allowed it was not known then (020 never
  logged) — **read from the bus 18/12: it did not** (a retard in 14 of
  `81`'s 16 pulls, 40 knocks in 211 s; on `67`–`84` 28 of 33 pulls on
  the cap against 6 of 40 at the true load; S4, *The pulls 020 never
  rode*).
  *Reasoned*: the fit took nothing away. **17/12 evening** (*the
  owner*): **S8 reopened**; the spark there goes back 2.2–3° in the
  next image (the corner moved onto the pulls' load, 17/12 night),
  read on 020 (`plan.md` Part 2 at 27bb6c3, *The spark at the top*) — **done on
  `gate` and read** (S4, *By events*; S8: it pulls to the top again,
  *the owner*). **Where the pulls stand on the map** (17/12 night,
  A011.2): `A6` 140 / 137 / 132 / 121 at 4,500 / 5,000 / 5,500 /
  6,000 rpm and over, by 003's air and by 014.2 × the cap × the factor
  alike; 003.4 there is the main spark map less 22.0°, to 0.63° rms
  over 362 samples — the second map carries no weight at full throttle.
- **Read off the frames** (20/12, *measured*; `altfactor.py` and
  `loadaxis.py` on `94` and `97`, the ECU's own `A6`, `CA92`, `C00D`
  and `9A`, 8 samples a second; `plan.md`, *The tools off VCDS's
  logs*). **D is the code's**: rebuilt from `C00D` and `9A` it equals
  `CA92` / 100 in 13,510 of 13,537 samples at the corner on `94` and
  16,181 of 16,234 on `97`. **The rebuild holds** (`--direct`): every
  stable minute within 0.02 (52 and 55, medians −0.005 to +0.013),
  where `A6` from 003's air reads every minute about 0.025 low — the
  log's line for `A6` (0.2707 × mg + 0.24) under the ECU's own by
  about 3 %. The factor × the air's term at idle 0.958 and 0.948; the
  load over the original model inside the window 0.61 and 0.69.
  **Against the recipe's curve** (`--check`): `97` **fits** (the window
  0.938 and 0.980); `94` **does not fit** — every cell at 1,840–2,640
  rpm 0.96–1.03, the misses at 3,040–4,000 rpm and 10–15° alone (0.73
  to 0.90, 9 to 49 samples) — *reasoned*: the plate closing on a lift,
  which the frames catch at 8 a second where VCDS's 003 came once; not
  weighed against the fit until a second drive shows it.
- **Why the factor is low: the air against the plate's angle** (steady
  samples, 1,800–4,500 rpm, `A6` from 003's air over the model at 003's
  angle): **24/9 1.02 at 12–20°, 0.99 at 20–25°, 0.97 at 25–35°, 1.01
  at full throttle** (273, 128, 103, 164 samples); **every log since
  3/10 0.82–0.88, 0.67–0.72 and 0.56–0.67** (0.73 once), 0.79–0.94 at
  35–50°, 0.97 at full throttle with the cap clear (4/10, 9/10). **24/9
  is `19`, still the old meter** (it over-read, `refuted.md` C2; A008.4
  accepted), so not a clean reference. **The one log on the new meter
  and the original body is 25/9's** (`vcds-knock-020-026-003.csv`, no
  load field, no capture): **0.90 at 12–20° (59 samples), 0.94 at
  20–25° (36), 0.93 at 25–35° (17, all in the window), 0.99 at full
  throttle (11)**; quartiles at 20–35° 0.92–0.94; too few steady
  samples to stand alone (4–9); the cap there not known; without the
  air's term. **So the step stands between 25/9 and 3/10 — 0.93–0.94
  to 0.70–0.72 at 20–35° — on one thin log before it**; 24/9 about 4
  points above 25/9, the old meter or the day. **Between them the body
  was renewed** (2/10, Pierburg `7.03703.13.0` for the VDO original,
  kept; `vehicle-history.md`), with the valve cover, breather and
  plenum gasket, none of which sets air against angle (*reasoned*).
  **Not a leak and not the meter**: either would put a third into 032's
  part-load cell, which reads +2 to +9.4 %. *Not known*: bore or
  potentiometer; both ends agree after 098, only the middle does not.
  The body is the only part of the October work that sets air against
  angle — not isolated by a measurement.
- **003's air is the load after the cap** (*read in the code*, A008.4,
  16/12 evening): 003.2 is reckoned from `CA90`, the load already cut
  at the cap, times engine speed. **On the cap 003 shows the cap's air,
  not the engine's** — the low drives' 415–442 mg is the cap, the real
  air at those pulls in no log (b7 follows the cut load too); `A6`
  "from 003's air" is the ECU's own load, not a second measurement. For
  the fit: no sample at or near the top code is a target (`plan.md`
  Part 2, *What is fitted*).
- **The idle against the factor** (`captures.csv`: the factor from each
  stop's `air`, `rpm` and `load014`, 0.60–0.86 on 38 captures;
  Spearman, 17–20 captures from 12/10 to `66`): grade +0.04 to +0.22,
  time in swells −0.27 to +0.04, 3's deficit and weak strokes within
  ±0.21, 014's rate −0.20 to +0.06 — **nothing shown**; 032's idle cell
  −0.39 to −0.42 (n 16–17, under what counts). The low drives' 4.5
  misfires a minute against 1.4 (S3) does not hold on the factor.
- **What measures the factor — nothing does** (*the owner's question*,
  16/12; *read in the code*, `ecu/README.md`, *The adaptation*): a
  pressure sensor's path (`C010` into `C00C`) sits behind a switch
  (`0x6D80`) left at 0 — **no barometric sensor; the factor is
  reckoned**: the meter's load against the throttle model (engine speed
  and **the angle from the body's potentiometer**) × the intake air's
  term. **The meter** (G70): a third low at 20–35° would stand in 032's
  part-load cell (+2 to +9.4 %), and it reads the model's air to 3 % at
  full throttle. **G42**: reads the outside air (C35), its term 0.95–1.08.
  **The potentiometer — new with the body of 2/10**: an angle read 3–5°
  larger than the plate's mid-travel would give the 0.6–0.7 (*reasoned*,
  a plain plate's open area); so would a bore or plate of another shape;
  either is the body (`../proposals.md`, C5, tells them apart). As a
  pressure, 0.60–0.65 would be about 3,500–4,200 m (*general*), where
  about 300 m is true.
- **What the factor reaches — every reader traced 16/12**
  (`ecu/README.md`, *Who else reads it*; *read in the code* unless
  marked):
  - **The warm idle, one path: the idle air.** The pre-control × a
    curve on the factor (0.89 at 0.70 or below), then pre-control,
    adaptation (055.3) and regulator (055.2) × the air's density term,
    128 / factor — 1.45 at 0.70 or below, 1.12 at the reset value. At
    0.60–0.70 **the pre-control stands at 1.29 times and the governor's
    air works at 1.45 times what a factor of 1 gives** (1.2 and 1.3
    times the first minutes after a reset). The regulator takes the
    level back within seconds; what stays is the gain and a pre-control
    that over-serves every step (*reasoned*; H8).
  - **Measured beside it** (every log with 055): learnt air −1.0 to
    −1.5 g/s on an idle of 3.1–3.3 g/s since October (`loop1`: −1.51,
    regulator −0.11, factor 0.65), −0.73 on 11/9, before the body; in
    22 settled windows with 003, 014 and 055 the two sum to −1.03 to
    −1.34 g/s over a factor × air term of 0.74–0.88 — the predicted
    way, about a third of the predicted size: **neither shown nor
    excluded**.
  - **Not reached**: the idle's spark; the warm idle's fuel (the
    meter's load, far under the cap); the lambda controller's maps; and
    **014** — no reader of the factor writes its counter or state.
  - **The start and the cold phase**: cranking fuel × 0.89 at 0.70 or
    below (0.96 at reset); the phase after a start with coolant at
    about 10–40 °C (idle 100 rpm up, its own spark and mixture) **is
    ended when the factor is under 0.70** — the same cold start runs
    with it or without it by where the last drive left the factor.
  - **Four diagnoses stand still under 0.72–0.74**, each only at a
    standing closed-throttle idle: the tank ventilation's check, the
    idle speed's check, one that takes hold of the lambda controller,
    one not read; most warm stops since October ran without them.
    **Whether a stop differs with them**: 014 at 8.4 a minute under
    0.72 (13 captures) against 1.9 over (23) — **gone without the
    image-change days of 12–15/12** (5.8 against 4.2, 8 and 15
    captures, z 0.6); grade, 3's weak strokes, dips the same — *not
    shown*.
  - **The model's load in the meter's place** (`D0CC` bit 1): only on a
    meter fault or a collapsing reading at a wide throttle.
  **So a factor of 0.65 where about 0.96 belongs reaches the idle
  through the governor's air alone**; 032's idle cell has no path from
  it but that air (the −0.4 above is not explained by the code).

*The meter's two states, below (3–10/12), were read before the cap was
found; the cap explains them (above; `refuted.md` C35, C36, C38). Kept
for their measurements.* (the full text before 18/12: [open.md at
b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/open.md))

**Not one night: the meter's two states** (3/12 and 9/12, *the owner's
questions*; *measured*, every capture with pulls, kept in
`captures.csv`'s `wot_mg`, `pull_ratio` and, since 9/12, `wot_b7`; not
made a symptom, *the owner's decision*, 3/12). **b7 at full throttle
falls in two groups**: on the remap (to 3/11) all nine drives high, b7
185–194 at 4,500 rpm; on the original map six high (183–194: `42`,
`46`, `51`, `58`, `61`, `62`), **eight low (153–172: `43`, `49`, `55`,
`56`, `60`, `63`, `64`, `65`)**, two between (`53`, `54`), and **`66`
both**. On the low drives b6 and the fuel a stroke fall about a tenth,
003 reads 13–17 % less air at full throttle and about 4 % less at idle
(3.05–3.10 g/s against 3.14–3.38) — **an error at full throttle, part
throttle reading alike** (*Only with the throttle open*) — while **the
acceleration does not weaken** (*the owner*: "the car pulls exactly the
same"). **The garage's three** (`63`–`65`, 8/12) all low; `63` turned
low within the drive, `65` the lowest of 28 (b7 157, 418 mg). **`66`
(10/12, adaptations just reset)**: **the first nine pulls low** (b7
149–160, 397–425 mg), **every pull from the tenth high** (03:15:35 on,
b7 181–186, 442–488 mg). **Pull by pull** (`wot_pulls`, 10/12; two
seconds in 3rd or 4th at 3,500–5,300 rpm): the remap's nine high but
one pull between (`28`); on the original map six of seventeen read both
— `43` LLbH, `49` LLLLLLLLHL, `53` LHHH, `54` HHbbLLbbHH, `63`
HHbbbLLLLLLLL, `66` LLLLLLLLHHHHH — the rest one state (`60` LLLLLLL,
`65` LLLLLLLLLLLL, `55` LLLLLbL, `61` HHH, `62` HHHH). `66` changed
within four minutes of ordinary driving, no stop, G42 and 004 the same;
`changecheck.py check` prints the state pull by pull. **The idle did
not follow** (*measured*, one drive): `66`'s stops after the change
read 3.07 g/s, the low state's idle figure, fuel 1.10 l/h as always.
**The drive home the same afternoon** (VCDS 014 003 020 only): **all
thirteen pulls high** (463–502 mg, 83–90 g/s), twelve hours and four
drives later; its warm stop again the low state's idle figures (3.06
g/s, 3.6° advance) and 014 as on the low drives (S3, *Against the air
mass meter's state*).

**Not the warm-up, and not a step met once in the drive** (10/12, *the
owner's question*; *measured*, every pull of nineteen drives on the
original map against minutes since start and oil): **the first pull
high on nine drives, low on ten** (high at 11–17 minutes, oil 85–103
°C; low at 9–18 minutes, 83–92 °C) and **low late as well** (`44` at
35 minutes, `63` 31–40, `56` thirteen after its restart); b7 against
minutes ρ +0.11, against oil +0.20 (116 pulls) — not a rule. **It
turns both ways with no key-off**: low to high on `43`, `49`, `53`,
`66`; high to low on `63`, `54`, `49`. Pulls seconds apart read alike;
a change shows across one to four and a half minutes without a pull.

**Nothing on the bus or in VCDS switches with it** (10/12, *the
owner's question*; *measured*, the six switching drives, every byte
and bit of the fourteen identifiers and every VCDS field logged, 001,
003, 004, 014, 020, 033, Spearman against the pull's b7): **only what
the ECU reckons from the air follows in all six** — 0x280 b1, b4, b7
(ρ +0.79 to +1.00) and 0x288 b6 (+0.81 to +1.00); no flag, status,
temperature or other unit's byte; 0x488, 0x5D0, 0x5D8 do not move. In
VCDS likewise only 003's air and advance and the lambda loop at full
throttle (*What the maxima follow*, the ECU's own lambda loop); 020, 014's recognition and 001's status bits do not. `66`'s
004 drifted, not stepped; on 2/12 at −5 °C `60` read low and `61`–`62`
high. **Nothing measured switches with it but the reading's own
consequences.**

**What the maxima follow, and which reading is right** (9/12, *the
owner's question*; *measured*, every full-throttle second of the 27
captures with pulls, 3rd and 4th at 3,500–5,300 rpm, b7 brought to
4,500 rpm, torque by `drivescan.py --pulls`, fuel off 0x480, the
hour's weather at Ruzyně from Open-Meteo):

- **Two states, not a drift**. The map's five tables cannot move the
  meter's reading (`refuted.md` C33).
- **Nothing measured goes with it**: not the outside temperature (−5.0
  to +9.2 °C), pressure (956–989 hPa), density (1.18–1.29 kg/m³),
  humidity (68–97 %), hour, oil (86–107 °C), minutes since start, tank
  or 032; **nor the factor on the bus** (0x488 b3 0x8D throughout `60`,
  `61`, `65`; not the factor the ECU works with, 16/12); **nor a reset
  of the adaptations** (9/12, *the owner's question*; against
  `idle-log.md`): after resets the next drives read high, between or
  low, and it switches with no reset between. **It switches within a
  day** in the same weather (3/11 `42`/`43`; 12/11 `49`/`50`; 1/12
  `56`/`58`; **2/12 `60` low at 03:30, `61`–`62` high at
  09:00–10:00**) **and drifts within a drive over minutes, either way**
  (`63` 188 → 153 in six minutes, `60` 150 → 172, `43` 165 → 184).
- **The engine's torque does not follow it**: within drives 0.33 Nm per
  bit of b7 where b7 claims 1.06 (r 0.14, 716 s); between drives −0.3
  (r −0.32, 25 drives); **`60` against `61`–`62`**: 161 Nm against 174
  and 158 at b7 153 against 194 and 193.
- **The fuel follows it about half-way**: low drives 49.3 µl a stroke
  against 53.8 (−8 %) at b7 −13 %. The counter agrees with the pump to
  0.6 % over a tank ([`docs/firmware/fuel-check.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/fuel-check.md)) and shows **the remap's leaner top**
  (the original's high drives 7 % more fuel at the same b7; C33 has the
  remap taking 3–7 %) — the method reads a few per cent.
- **By the ECU's own figures the low reading is impossible at the
  outside air's density**: λ 0.83–0.97 and a filling of 81–88 % on the
  high drives, **λ 0.73–0.87 and 64–73 %** on the low — a fifth of the
  breath gone that the acceleration does not show.
- **The ECU's own lambda loop says the same** (10/12, *the owner's
  question*; 001 on `53`, `63`, 033 on `49`): **in the low state the
  loop stays closed at full throttle**, adding +6 to +22 % (`63` +10.9,
  `53` +6.3) with the probe switching, **where every high pull reads
  0.0 with the probe at 0.79–0.82 V** (the map's enrichment; the loop
  opens at about b7 160–170, S1's *The lambda control does not set
  it*). That is the ECU's own probe finding more air than read, and why
  the fuel follows only half-way (*reasoned*).
- **Not the pedal: the loop opens on load** (10/12, *the owner's
  question*; 0x280 b5 at every pull of seventeen drives, 003's plate on
  `53`, `63`, `66`). **The throttle is on its stop in both states**: b5
  a median of 218 (canfuel's pedal calibration, [`frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md)), 003's plate 88.3–89.8° low,
  87.7–89.8° high. **The loop's opening follows b7**: open in 8–19 %
  of samples below b7 160, 50 % at 160–170, 65 % at 170–175, 90 % at
  175–180, all but one of 150 above 180 (lower at 5,500–6,500 rpm); at
  b7 180+ with b5 150–180 closed in 28 of 36, with b5 180+ open in 231
  of 238. **The enrichment is withheld because the computed load stays
  under its line** (*reasoned*).
- **Only with the throttle open** (10/12 evening, *the owner's
  question*; 003's air by speed and angle, `60` against `61`, `62`,
  with `65`, and between pulls within `43`, `53`, `54`, `63`, `66`).
  **Up to about 35° the two states read the same air** (0.98–1.08 in
  every cell of 3–35° at 2,000–4,000 rpm; within the switching drives
  a median of 1.04). **The deficit appears only where the throttle
  stops throttling**: 0.84 at 35–50° and 3,000–4,000 rpm, 0.84–0.88 at
  70–95° and 4,000–5,000, at full throttle 0.83–0.91 in every 500 rpm
  from 2,500 to 6,500 (356–429 mg against 409–509), the g/s still
  rising with speed in both. **At one reading it is there or not by the
  throttle**: about 35 g/s reads alike at 35–50°, 9 % low at full
  throttle. **The low state is the smoother**: b7's frame-to-frame
  scatter 0.12 % against 0.41 % (0.53 % on the remap), within the
  switching drives 0.11 against 0.40; tip-in no slower (0.53 s against
  0.38 s, p 0.19).
- **The ECU's advance follows its reading** (003): at full throttle
  **20.3–21.8° at 3,000–3,800 rpm on the five low drives, 18.8–19.5 on
  the fourteen high** (20.3–24.0 against 18.8–20.3 at 3,800–4,500);
  `53` and `54` 18.0, with the most retard in 020 (S4).

**So the lower figure is the wrong one** (*measured*; the rated 170 Nm
and 85 kW set b7's scale at 185–191 on `19`, the road confirmed it at
0.95, [`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md), *The scale*): the same air in both
states, read 13–17 % low at full throttle in the low one. **What it
cost**: full throttle about 8 % leaner — λ about 0.95 instead of 0.87,
as lean as the remap ran its top for eight years (*reasoned*); no loss
of pull; above 5,300 rpm the low drives' 020 retarded more, the weather
mixed in (S4, *Against the meter's two states*). **What switches it:
the altitude factor, moving the cap** (16/12, *The low state is the
load's cap*). Not the meter's earth (it would read *high*), and **not
the meter's supply, reference or signal path**: a fault on the voltage
reads alike at one voltage whatever the throttle (*reasoned*;
`refuted.md` C36). **Unmetered air between the meter and the throttle**
(9/12, *reasoned*) would have to open under load; at idle the throttle
on the low drives 2.34–2.54° against 2.44–2.63° (the direction, not
apart); the idle's air from the fuel about 3.29 g/s, the low ones 6–7 %
under; against it, the 35–50° cells at 2,000–3,000 rpm read alike
(`refuted.md` C36, *What would revive it*). **A look at the meter's
hose and clamps costs nothing.** **Not the plus's level, and not 8ae**
(*the owner's questions*, 9/12): the low state came with the old
alternator and stays with the new; H22's gap at the ECU read alike on
27/11, 5/12, 7/12, 8/12 while the state switched; Bosch's HFM 5 takes
8–17 V at under 0.1 A (*What the literature says*); the renewed plug
neither made nor cured it. **Step 4 as written** (dropped 16/12;
canfuel's [`d177ba4:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/d177ba4/docs/engine-health/plan.md)) read at rest and at 3,000 rpm
in neutral, about a tenth of a pull's flow (*reasoned*); kept as it
was (*the owner*, 9/12). **A meter on a lead into the cabin during a
drive is not done** (*the owner*, 9/12).

**The intake's temperature — read on `step2`, 10/12: the outside air's**
(the sixth research, 9/12). G42 sits in the meter (contact 1, 8ah) and
is 004's fourth field. Air 40–50 K warmer is 13–17 % thinner, which
would make the meter right and the acceleration wrong (*reasoned*).
**No warm-air intake on this car** (*the owner*, 9/12, off the car):
**the air box draws outside air from the front, by the driver's
headlight**; VW's `06A 253 041 AD` is the 1.6's preheating (VW Classic
Parts' engine-code line names only 1.6 engines). **Read on `step2`'s
pulls** (`66`, VCDS 014 003 004; *measured*): **G42 7.5–10.5 °C
through every full-throttle pull of the first half** — **7.5–9 °C at
the low pulls, 9–10.5 °C at the high** — 16.5–25.5 °C at the pulls
after the standing idles, 11 → 45 °C over a 26-minute idle (51 °C on
`63`). **So the low state is not warm air drawn in** (`refuted.md`
C35).

**Not the ECU's earth either** (9/12, *the owner's question*;
*reasoned*): contact 3 runs to the ECU's pin 12 (0.2 Ω at 8y, 15/11),
so a poor ECU earth lifts the meter and the ECU's reference together
and cancels; it would show in 004 (H22). **`step2` logged it** (10/12,
`66`, a low drive): 13.37–13.86 V at the pulls against 13.79 at part
load — neither the supply nor the ECU's earth sags at a pull (H22).
**A fixed loss in the signal's volts does not read low by more per
cent at more flow** (Bosch's curves, *What the literature says*): the
curve is flatter at the top, so it is a larger error in g/s, a smaller
one in per cent.

**A wet loom, and the old meter's high reading — one cause?** (10/12,
*the owner's question*: the loom by the ECU long in water (not its
connector, *owner*, 10/12; *Water in the ECU's bay*, H22), the small
connector's earth wire black inside at Step 2; *reasoned*):
- **Which way a corroded wire moves the reading depends on where it
  is** (Ohm's law): **the meter's earth** (contact 3) reads **high**;
  **the ECU's own earth** cancels (*Not the ECU's earth either*), shows
  in 004; **the signal wire** (contact 5) reads low by a fixed share
  only if the ECU's input draws current (not known). **A leak between
  two wires** pulls the signal towards the other wire — towards G42's
  (contact 1, 4.6 V with the plug off) high below it and low above,
  most at a pull's 4–5 V; against it, the low state reads about 4 % low
  at idle too.
- **What was measured**: contacts 3, 4 and 5 end to end at 8y (16/11),
  0.2–0.5 Ω with the leads alone 0.2–0.5 Ω, inside VW's 1.5 Ω.
  Contacts 1 and 2, and wire against wire or body, not measured: **a
  leak is not measured**.
- **Against one cause for both**: the old meter's high reading (032
  −16.4 / −13.3 %) went with the meter and its plug half on 24/9 while
  the loom stayed; the old plug's loose terminals fit it (*reasoned*).
  **The low state came only on the original map** (none of nine remap
  drives through a wet October); it outlived the new plug (8ae) and
  Step 2's rings.
- **What the data can say** (`66`'s 004): **G42 dipped 0–1.5 K at the
  pulls in both states alike**, too coarse to see a small leak.
- **Against every form on the wire, since 10/12 evening** — settled,
  `refuted.md` **C36**, with the owner's agreement: a fault on the
  signal's voltage reads alike at one voltage whatever the throttle,
  and would pass the flow's scatter through where the low state is the
  smoother. **The wet loom stays H22's** (*Water in the ECU's bay*).
- **What would show it**: both plugs off, each of the meter's five
  wires against the others and the body on the highest Ω range — open
  is sound, kΩ to MΩ a leak. *Proposed 10/12; a note here, not for the
  plan (the owner, 10/12)*; since the evening it would test H22's
  water, not the two states.

**What the literature says — the meter's research** (9/12, *the
owner's request*; Ross-Tech, VW, Bosch; English, German, Czech):

- **No hot-film meter reading in two states was found.** The trade
  knows a meter that **slowly loses its reading, often with no fault
  code** (Ross-Tech's tech tip, 2013; Ross-Tech's wiki, P0102; Hella,
  10/9/2001, VW TDI); Bosch's HFM 5 and 6 change after about
  80,000–100,000 km (F. Wolff, Rostock with IAV, 2012) — this meter
  was eleven weeks old.
- **The one temporary error documented is water** (Hella, 9/10/2007,
  **Golf IV TDI**: a saturated filter, humidity at the element, power
  lost, functional again once dry; Bosch, US 7,487,034 and WO
  2006/108734, no direction). **Not the rain, at least not alone**
  (*measured*, Open-Meteo at Ruzyně): `55`, `56`, `60` low with no rain
  in 48 hours, and **the three days with both states (3/11, 1/12, 2/12)
  were dry**.
- **Bosch's sheet for the HFM 5** (sensor catalogue, about 2003, pp.
  56–57, `w124performance.com/docs/Bosch/Bosch_HFM_MAF_sensors.pdf`;
  *manufacturer*): supply 8–17 V at under 0.1 A, output 0–5 V; pins 1
  the temperature sensor, 2 the supply, 3 the signal earth, 4 the 5 V
  reference, 5 the signal; accuracy ≤ 3 %; **"only part of the
  air-mass flow is registered by the sensor element"**. This meter
  (housing `0 280 218 002`, `vehicle-history.md`) is not among its five
  part numbers; their curves share one shape.
- **What the curves leave** (*reasoned*): about 1.3–1.7 V at idle,
  3.8–4.8 V at a pull; **no plain loss on the signal's wire, the earth
  or the reference makes the pattern alone**, and the supply is out of
  it above 8 V. **Pulsation reads low on a slow film** (US 5,668,313;
  US 6,556,929; *general*). Since 10/12 evening the error is shown not
  to be a function of the signal at all (*Only with the throttle open*).
- **Ross-Tech's rule**: a healthy meter peaks at about 0.8 × rated hp
  in g/s — **about 91 g/s for 85 kW**; the high drives 89–94, `60`, low,
  87.4: **the peak would not tell the states apart**. The part-load cell
  +3 to +9 in both, inside VW's ±10 % (`vcds.md`; `lambda-adaptation.md`,
  *Off idle*).
- **Weighed**: no ranking change. A look at **the meter's inlet screen
  and sensor opening, the air box's clean side (the putty of 12/10) and
  the filter's fit** costs nothing — **not planned** (*the owner*, 9/12:
  no real effect). On 12/10 the screen was clean
  (`photos/airbox-2026-10-12-outlet-maf.jpg`).

**The ECU's own software?** (9/12, *the owner's question*; *reasoned*;
answered 16/12 by the cap, *The low state is the load's cap*):
- **For**: the low state only on the original map; inside the ECU it
  reaches the advance and b7 in full, the fuel half at full throttle
  and not at all at idle (*The idle in the two states*); only with the
  throttle open, and smooth, as a modelled value would be. **Bosch's
  patent EP 0 485 418 B1** (priority 1989; *general*) takes the air
  from a map of throttle angle and speed × a learnt height factor where
  return flow spoils the film.
- **Against**: both flashes carry the same code, the remap's five
  tables no meter curve (`refuted.md` C33); it drifts within a drive
  and both ways (*Not the warm-up*); the patent's range ends at about
  3,000 rpm; 0x488 holds through the switch (*Nothing on the bus or in
  VCDS switches with it*; 16/12: the byte on the bus is not the factor
  the ECU works with, `C00D`, which does move — *The low state is the
  load's cap*); the low pulls' level wanders more (b7 149–173 against
  181–197).
- **The owner's three forms** (10/12 evening):
  - **Damp in the ECU** (H22's *Water in the ECU's bay*): acts on the
    signal's voltage, against it as *Against every form on the wire*
    (*A wet loom*).
  - **The original written back wrong on 3/11**: a wrong byte is fixed
    and cannot switch within a drive; **a read-back by the tuner
    compared with the original's SHA-256** (the owner's private artifact
    *Beetle AQY ECU flashes*) would close it. Not planned.
  - **A learning still settling, a thousand km or so**: **the low state
    came on the reflash's own day** (`42` high, `43` low) and both
    states turn up all through with no trend; 032 and 055 cleared
    (24/11, 10/12) without the state following; no M5.9.2 adaptation
    learning over a thousand km found (*general*). So not this.
  - **The flash images cannot answer it** without a map definition.
- **What would decide it** *(decided another way 16/12: the states are
  the ECU's cap, *The low state is the load's cap*; Step 4 left the plan
  the same day, canfuel's [`d177ba4:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/d177ba4/docs/engine-health/plan.md))*: the meter's voltage beside 003, through a
  drive's pulls — **only full throttle shows the state**. *Proposed
  10/12; declined by the owner the same day: the plug too cramped to
  drive with the probes on it.*

**The idle in the two states** (9/12, *the owner's question*;
*measured*, `changecheck.py`'s figures of the sixteen drives on the
original map with five seconds or more of full throttle, against b7 at
full throttle; Spearman with the seconds above 4,000 rpm before the
stop and the date held out; Mann–Whitney, eight low against six high):

- **Nothing on 3 or the common part.** Common part 2.89 against 2.94
  rpm rms; 3's level −12.0 against −11.3 %; its floor, swells, depth,
  longest floor, weak strokes none apart (p 0.2–1.0); time in swells 22
  against 12 % (p 0.2); grade 54 against 64 (p 0.6).
- **014 apart**: misfires a minute at the warm stop **4.5 against 1.4**
  (p 0.013), **3's share 91 against 71 %** (p 0.011), holding with the
  revs and date held out (ρ −0.59, −0.56) and before the garage (4.0
  against 1.4, p 0.05). Over all 24 drives, remap included, not (ρ
  −0.13): the remap's high drives counted 4–12 a minute.
- **4's level** +2.0 against −0.6 % (p 0.013); **the injection's slow
  swing** 1.05 against 0.86 % (p 0.03); dips 6.3 against 3.6 a minute
  (p 0.06).
- **What the ECU reckons at idle follows; the fuel does not.** 003's
  air 3.05–3.10 g/s low against 3.16–3.38 high, advance 3.4–4.1°
  against 2.6–3.2 (p 0.004 each); **the fuel off the counter the same,
  11.4 µl a stroke** (1.09 l/h at 797 rpm), the loop's mean and 032's
  idle cell alike. The low reading does not reach the idle's mixture
  (*measured*); the reckoned load and advance do (*reasoned*).

**Weighed** (*reasoned*): 28 figures on sixteen drives give one or two
such differences by chance; two pass — 014 with 3's share, and 4's
level — so **014 is a lead, not a finding**: the low state through the
reckoned load and advance, or the low drives being those with the most
full throttle (ρ −0.60) and high revs before the stop (−0.64). **Checked
9/12** (S3): it holds without `42`'s zero, and on the long stops every
low drive counted more than every high one. **Per weak stroke of 3's,
014 counts twice as many on the low drives** (S3, *Against the air mass
meter's state*): half of it the detector's ruler. The ranking and the
fit tables are not changed (*a lead; the owner's to weigh*); the
lead does not hold on the factor itself (*The idle against the
factor*).
## Naming the cylinder

**From `90` on (19/12/2026) the ECU names its cylinders itself**: the
image `…-wot3-tel2` sends its own frame 0x6B0 with the engine running,
which carries the ECU's cylinder counter and, by cylinder, the
roughness (202), the misfire counts and the knock retard
(`tools/ecuframe.py`; `ecu/README.md`, *The ECU's own figures on the
bus*). **And it holds the mark**: in all four standing runs of `90`
and `91` the counter names the mark's cylinder in 99 % of the frames
in the first 0.7 of each stroke (`ecuframe.py --bus`; it turns to the
next at about 0.8). So every name the mark gave stands, and **on a
capture with the frame the mark is a check, not the name**
(`tools/aftercapture.py`); for every capture through `89`, what follows
is how they are named.

**The camshaft's mark names every cylinder, and nothing else does**
(*the owner*, 18/12/2026: "the only method"; `tools/cylscan.py`,
`mark()`; `plan.md` Part 2, *The camshaft's mark names the cylinders*).
No byte on the bus identifies the cylinder and VCDS shows no per-cylinder
counter (the ECU keeps one, S3, *What the number is*), but the frames' timing does (`tools/cammark.py`; canfuel's
[`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
*The camshaft's mark*; found 17/12 at *the owner's* question). The ECU
sends 0x280 about every 10 ms, and once in 720° it sends late: from the
frame that brings cylinder 4's speed to the second frame after it is
20.1 ms, in the other three strokes 19.2. **358 standing runs of 30 s and
more, `09` to `87`: the late stroke stands 0.60–1.14 ms clear in every
one, and is cylinder 4's in all 297 that had a name of their own** — the
five cuts (`79`–`82`, `85`), 202's three stops (`86` twice, `87`) and the
289 the strongest stroke named through `75`; nothing in it looks at which
cylinder is strong, so it holds on every image. A stop is named in about
20 s (windows of 512 strokes: 99.1 % clear, all 4,389 right). A run whose
mark stands under 0.30 ms clear has no names; none of the 358 did. **Why the
ECU does it** (*reasoned*, 18/12 night; `ecu/README.md`, *The misfire
code's cells*; not timed): its misfire code works the roughness out for
all four cylinders in one piece, once in 720°, and the pass of the main
loop that piece falls in sends its frames late. It is the program's
doing, so an image that changed the code could move it; `cammark.py` sets it against every cut a capture
holds (`KNOWN_CUTS`, a record and a check, no longer a name).

**Retired as ways to name** (18/12; each in git): the strongest slot
being cylinder 2 (12/11 to 17/12, true through `75`), the injector cuts
(eight from 10/10 to 9/11, then `79`–`82` and `85` on the fuel factor's
images), and VCDS block 202 bound by `name202.py` (17/12, `86` and `87`).
The mark agreed with every one of them where they named. **Off idle** the
names are carried through a whole drive by one stroke count from the
mark of its idling strokes (*Off idle*, below; `tools/drivescan.py`).
Through `86`'s driving the mark stays on cylinder 4's stroke up to about
2,300 rpm and spills into the next above (canfuel's `can-decoding.md`).

**The stored tables were read again by the mark on 18/12**
(`captures.csv`, `cylinders-share.csv`, both figures; every capture's
row but `56`'s and `66`'s, whose stored rows were kept as read): the
runs nothing named have figures by name again — **`76` 1 +2.2, 3 +12.5,
4 −14.6, 2 −0.2 %; `77` 1 +14.4, 3 −1.2, 4 −14.8, 2 +1.6; `78` 1 −9.7,
3 +0.1, 4 +8.9, 2 +0.7; `84` 1 +3.2, 3 +1.9, 4 −1.7, 2 −3.5** — and
`79`–`87` pool every stop their drives named: `80` 1 +9.1, 3 −6.3, 4
+4.1, 2 −7.0; `85` 1 +9.5, 3 +1.0, 4 +1.7, 2 −12.2. A figure quoted from
the old rows in a dated reading above stays as it was read; the rows are
what the next drive is set beside.

**The converter names them the same way since 18/12** (canfuel's
`frames.md`, *0x605*): Cyl1–Cyl4 at every idling stroke, standing or
crawling, `CylNamed` set while the mark holds a name. Its oracle,
`idledips.CylTrack`, through every capture of the corpus: no slip
between stops, 92 % of the idling time named, the first figure a median
1.3 s into a stop, within 3.1 % of `cylscan.deviation()` at every long
stop (`tools/test_idledips_cylscan.py`).

**The leads' order on the coil** (*owner-read off the car, 1/10/2026*):
**1, 4, 2, 3, clockwise from the top tower** — 1 and 4 side by side, 2
and 3 side by side, the two pairs the coil fires together in the firing
order 1-3-4-2. Which tower the coil itself calls which cylinder is not
read.

### The count that does not slip, the wheel, and the spread

*12/11, the third research; `tools/cylscan.py`, kept, and
`tools/test_cylscan.py`.* Three corrections to how a stroke is put to a
cylinder; **the dip shares read before them are withdrawn** (*What the
dip shares said, and what stands*, below; S1, *Every stroke named*; S3,
*What 014 counts, by cylinder*).

- **The count.** The old count (`cutscan.bridged_runs()`, removed 12/11)
  lost a stroke at two equal neighbours or a missing frame — the slips
  of 9/11. Engine speed integrated over time is crank angle, one stroke
  per 180°; `cylscan.track()` rounds that to a stroke index and lets
  every change of 0x280's value correct the phase a twentieth of its
  error (99.9 % of changes within ±0.42 of a stroke on `09`, `31`,
  `43`); **on `31` one run of 883 s holds the four cuts (1, 4, 4, 1) on
  their own two slots**, and no run slips.
- **The crank wheel alternates, and it is not combustion.** Successive
  strokes read alternately high and low: **2 and 3 high, 1 and 4 low** —
  the two pairs that share a half of the wheel. **Measured where nothing
  burns** (the overrun, fuel counter standing; `--wheel`, 850 windows of
  40 strokes): **0.216–0.226 % of engine speed in each of thirteen
  captures** from 24/9 to 10/11, the same in every band from 1450 to
  2500 rpm (3.2 rpm at 1500, 5.4 at 2400) — proportional to speed, as an
  angle error of about 0.2° of crank is and a combustion difference is
  not; August's neutral holds (`10`, `15`: 0.22–0.23 %) and the clean's
  55 minutes at 1,850 rpm (4.1 rpm, ±0.05) the same. **Named**
  (`--wheel`, its last lines; thirteen overruns run into a standing
  idle in one count): **−0.219, +0.217, −0.218 and +0.219 % of engine
  speed for 1, 3, 4, 2** (±0.004), and **nothing left on any cylinder
  with the alternation out** (0.02 rpm at most at idle). At idle it is
  **1.7 rpm** — as large as the pattern over the cylinders it sits
  under: **"4 weak, 3 hardly" was 3 weak, 4 level.** VW says the ECU
  learns the same error on the overrun for its own misfire detection
  (SSP 175, `vcds.md`); the speed it sends on the bus is not corrected.
- **The spread.** About a quarter of a stroke's loss shows in the value
  before its own slot: the first dead stroke of each cut reads −7 to
  −18 rpm, then −24 to −33 (`31`, `41`, `43`, `44`, `46`); 6,000
  isolated weak strokes read 0.22–0.33 of their step already in the
  value before. A steady cut hides it. `cylscan.deviation()` undoes it
  with the wheel.
- **The names.** From 9/11 to 17/12, with no cut in a run, the
  strongest slot was taken for 2 (*the owner's idea*) — true through
  capture `75`; **since 18/12 the camshaft's mark names every run**
  (*Naming the cylinder*, above): the strongest slot was 2's at all eight cuts,
  and it puts 014's rises on the cylinder the ECU's own P0303 names.
  **When 3 is nearly level the names can fail** (*the owner's question*,
  23/11): 3's slot is raised by the wheel as 2's is; warm blocks were
  named 99–100 % with 3 at −7 % or deeper, 88 % at −7 to −5, 56 % at −5
  to −3 (ad-hoc script, not kept). A wrong name swaps 2 with 3 and 1
  with 4, so 3's own value is one of the two middle readings and the
  strong slot is 1 or 4
  ([`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md),
  0x605). **`65`'s stop** (*the owner's question*, 8/12 night; *ad-hoc
  script, not kept*): **one stroke count through all 28.7 minutes**, the
  raw steps never rotating, and **the overrun just before it puts the
  weak slot and the one named 2 in the wheel's high pair** (+0.209 and
  +0.217 % against −0.210 and −0.217 for 1 and 4) — so the weak cylinder
  is 3 or 2, never 4, and the rule names it 3. `livewatch` names each
  minute's block alone: from about the ninth minute its blocks went
  unnamed, and **the blocks it did name, 23:55–23:57, it named
  wrongly** (23:56:07 "3 −5, 4 −1.5" where the stop's count has 3 −0.4
  and 4 +7.3 — the swap above; `idledips.cylinder_blocks()` replayed).
- **The names before the injectors** (*the owner's question*, 15/11;
  ad-hoc script, not kept). The wheel owes nothing to combustion:
  **`17` (August, the old injectors) is the one capture before 23/9
  where a drive and a standing idle share a stroke count**; the same two
  slots high in all 75 windows above 1,300 rpm (0.20 %). Its standing
  idle (217 strokes) reads, in firing order, **−22, +3, +1, +18 % of a
  stroke, the weak slot one of the high pair** — so **the weak cylinder
  of August was 2 or 3 and not 1 or 4**. As **3** the pattern is 1 +18,
  3 −22, 4 +3, 2 +1 — that of `24`–`31` on the new injectors; as **2**
  the change of injectors would have had to mend 2, break 3 by the same
  depth and exchange 1 and 4 on one day (*reasoned*: unlikely, not
  excluded). ⚠ One capture, some ten seconds of idle (its later short
  stops pooled read the same way round: −17, 0, +4, +14, 730 strokes).
- **What it changes**: `41`, cold, is not "all four alike" — 3 has 56 %
  of its weak strokes and 36 of 014's 49 rises; `40` to `47` put 58–73 %
  of the weak strokes on 3 where the dips' shares read 41–48 %; the old
  pattern carried the wheel (4 too low, 3 too high by about 5 % of a
  stroke each, 2 too high and 1 too low likewise). The rest is in the
  table below.


### Off idle — the count through a whole drive, and what the cylinders give under load

*12/11 night, at the owner's questions after the third research;
`tools/drivescan.py`, kept, and `tools/test_drivescan.py`. Sixteen
drives, `19`–`50`; warm (oil 80 °C and over).*

***Read again 22/12** on the ECU's own roughness over the eleven drives
with 0x6B0, with the overrun beside it, and with `drivescan.py` on both
fuel splits: S4, *The whole range on the frame* — the two contrasts and
their signs as below.*

- **The ceiling of about 2,800 rpm was the method's, not the bus's.**
  0x280 comes every 10.65 ms, shorter than a stroke above about 2,820
  rpm (the timed count slipped in **16 of 28** drives above 3,000).
  **What a frame *reads* still names its stroke**: the wheel's
  alternation grows with speed, so every frame says even or odd;
  `drivescan.track_drive()` corrects the count by the timing below 2,600
  rpm and by that parity above. **Cylinder
  2 is on the same slot at every named standing idle of every engine
  run: 124 idles in sixteen captures, to 6,440 rpm, none slipped**
  (`--count`; `35` restarted past 2,850 rpm); the sign learned under
  load agreed with the idle's name in 16 of 16.
- **What can be read off idle: two differences.** On the overrun the
  alternation left after `cylscan.WHEEL_ALT` is nothing to about 2,400
  rpm and then grows (0.27 % at 5,000), so 2 and 3 against 1 and 4 is
  not read above 2,400. **3 less 2 and 1 less 4 carry none of it**: on
  the overrun −0.04 to −0.5 and +0.03 to +0.25 rpm in every band to
  5,200 (5,700 windows of 40 strokes) — the floor of what follows.
- **The scale.** A whole stroke is 34 rpm of step at idle
  (`cylscan.STROKE_RPM`); off idle it is taken as `34 × (b7 / 25) ×
  (800 / rpm)` — 60 rpm at 2,950 rpm and b7 160, 42 at 4,700 and 180.
  **A decision, good to about a quarter** (b7 is the ECU's model). Every
  per cent of a stroke below carries it; the rpm of step do not.
- **A. The idle's pattern off idle: 3's deficit fades with load, 4's
  does not.** Per cent of a stroke, `19`–`37` | `39`–`50`:

  | | b7 | **3 less 2** | **1 less 4** |
  |---|---|---|---|
  | standing idle | 26 | −25.8 \| −20.6 | +10.2 \| +5.0 |
  | moving, to 1,150 rpm, the pedal light | 27 | −20.5 \| −23.9 | +8.5 \| +6.7 |
  | the same, pulling (moving off, a crawl uphill) | 57 | −8.6 \| −8.9 | +6.1 \| +2.9 |
  | 1,150–1,600, light | 20 | −22.1 \| −25.4 | +12.5 \| +6.8 |
  | 1,150–1,600, part load | 62 | −3.3 \| −4.8 | +1.9 \| +0.9 |
  | 1,600–2,600, part load | 62 | −1.8 to −4.0 \| −2.2 to −3.6 | +2.6 to +3.5 \| +2.6 to +2.7 |
  | 1,600–2,600, b7 90–140 | 105 | −1.5 to −2.0 \| −0.9 to −2.3 | +2.2 to +2.5 \| +1.5 to +2.2 |
  | 2,100–3,300, b7 140 and over | 160 | −1.8 to −1.9 \| −1.1 to −1.3 | +1.8 to +2.1 \| +1.2 to +2.5 |
  | 3,300–4,200, the same | 175 | −2.1 \| −1.6 | +3.2 \| +2.6 |
  | 4,200–5,200, the same | 185 | −0.3 \| −3.0 | +4.4 \| +3.8 |

  (errors ±0.2 to ±0.7 under load; the light-pedal bands above 1,600
  rpm too noisy to lean on.) **Cylinder 3 is
  the idle's and the light pedal's**: a fifth to a quarter of a stroke
  under 2; **under 9 % as soon as the engine pulls at idle speed, 2–5 %
  at part load, 1–3 % at full**, at every speed to 5,200 and in both
  periods. **So it is not a share of the charge that 3 loses** — a
  cylinder short of compression or of fuel in proportion would stay a
  fifth short — **and load at the same speed lifts it** (idle speed, b7
  27 → 57: −24 → −9 %), which a leak past a seat, set by time and
  pressure, would not do. *Load helps*, measured. **Cylinder 4 is the
  other way round**: 2–4 % under 1 from 1,600 rpm up at every load,
  growing a little to the top (+0.8 to +2.1 rpm of step at full load
  against the overrun's +0.03 to +0.25) — **a share, not an amount**
  (S4).
- **B. What weak strokes cost at full throttle: nothing that shows,
  and the standing difference about 1–2 %.** `--weak`, 100,000 strokes
  at b7 140 and over: **strokes a half under 0.1–6 per 1,000, a half
  over 0.7–6 per 1,000** in every band; **the excess under −0.1 to −0.8 %
  of the work — none**; at part load ±0.2 %; at a standing idle +0.4 to
  +0.5 %. **So at full throttle no stroke misfires or
  half-fires, on any cylinder**, to within about 0.3 % of the power;
  what is there is the standing difference, **about 1–2 %** if 3 gave
  what 2 gives and 4 what 1 gives. *What all four might lack alike
  cannot be seen this way* — D.
- **C. Against 014** (`--vcds`, 24 driving logs; the pick's control as
  in S3, *Against chance*): **moving at up to 1,200 rpm 014 counts what
  it counts standing**: since the VW leads 24 of 36 rises on 3 (67 %,
  the control 36 %), 4 22 %, 1 and 2 6 % each; up to 18/10 3 and 4
  alike (17 and 16 of 38). **Above 1,200 rpm it hardly counts**: 59
  rises in all the logs, 20 with the engine pulling (b7 45 and over),
  **one above 2,820 rpm**; the 20 are real (the stroke before them
  40–57 % down, the control's 16–18 %) and nobody's: 8 on 1, 7 on 3, 2
  on 4, 3 on 2. Next to no misfire under load. **On the fuel factor's
  images** (`79`–`82`, 16/12 night, each run named by its cut of 4; S3,
  *The four fuel drives whole, by cylinder*): to 1,200 rpm 3 has 3 of
  15 rises (4 six, 2 five); above 1,200 rpm 19 rises, 13 of them on 1
  and 3.
- **D. Whether b7's maxima are a healthy engine's** (`--pulls`). b7's
  scale was *set* so the full-throttle plateau reads the rated torque
  ([`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md),
  *The scale*); **the car's own acceleration** tests it: 76 full-throttle
  pulls in 3rd and 4th, crank torque against b7 less the drag line ×
  1.06. **The car's mass is the registration certificate's, 1,303 kg in
  running order** (*the owner's photograph*, 12/11 night; EU definition,
  75 kg driver, tank nine tenths full); assumed: CdA 0.84 m², rolling
  0.012, driveline 0.92. **The median pull needs 0.95 of what b7
  claims, half of them 0.89–1.04** (the road's slope; by capture
  0.82–1.15); 147–156 Nm at 2,000–5,000 rpm, 130–137 at 5,000–6,000.
  Every 50 kg over the certificate is 3.5 %, the assumed resistances
  some 5 % either way. **So the engine gives its rated torque to within
  a tenth, nearer a twentieth under than over; a fifth missing would
  show.** With B: nothing a healthy AQY would do better at full throttle
  beyond the 1–2 % of 3 and 4 — a few per cent common to all four
  neither shown nor excluded. *What would tighten it*: the car on a
  weighbridge as driven, and a pull each way on the same stretch.
- **E. Over time, capture by capture** (*the owner's question*, 18/11:
  the car feels better at high revs than in the summer; `19`–`54`, 003
  at full throttle in every VCDS log): **nothing moves from 24/9 to
  17/11.** 3 less 2 at b7 140 and over −4 to +1.5 % in every capture and
  band but one (`37` above 4,200 rpm, +5 ± 1.6); 1 less 4 +1 to +3; the
  excess of weak strokes at full load −0.8 to +0.03 % — none. **`--pulls`
  by era** (*the owner*, 26/11 evening: uphill the car used to stick at
  about 5,000 rpm and now goes willingly to the limiter): 24/9–3/11
  (`24`–`42`) 0.82–0.96, median 0.89; 3/11–17/11 (`43`–`54`) 0.90–1.15,
  median 1.00; **`55` 1.18** (seven pulls, the slope not known) — **up
  by about a tenth since November**. **The fuel per revolution at full
  throttle did not move** (96–110 µl at 4,000–5,000 rpm from `19`, `55`
  100.7); **the air at full throttle 495–528 mg a stroke** at
  4,000–5,000 rpm, 85–93 g/s at the top, from 24/9 (the new MAF) to
  17/11 (two short logs, `step5b-pull` and `step8-home-2`, 441–444);
  **020's retard at the limiter fell** — above 5,300 rpm 2.2 °CA on
  17/11, 1.3 on 12/11, 0.9 on 26/11 (0.4 on 3/11's original map).
  *Reasoned*: not more air but less of it wasted to retard at the top,
  which cold air helps (*general*); a few per cent, inside what slope
  and wind move; S8's closed symptom read from the other side
  (`refuted.md` D3), not a symptom. **What cannot be read is the
  summer**: the first pull on the bus is `19` (24/9), after the blocked
  converter (10/9), the plugs (17/9) and the injectors (23/9); August's
  logs (`vcds-01`, `vcds-ride`, the old MAF) hold no full throttle.
  Whatever came back at high revs came back before 24/9 — the converter
  the likeliest by size (*reasoned*).
- **What it bears on** (*reasoned*; **no fit-table symbol changes**;
  **the ranking: H4 above H20, agreed with the owner the same night**,
  *The idle's candidates, ranked*): **H3** (a leak at runner 3) and
  **H18** (oil at idle vacuum) predict this fading with manifold
  pressure; **H7**'s one-injector form fits only if the injector is
  short at its smallest quantities; **H1** (a seat on 3) fits the fading
  with speed but not the lift by load at idle speed — unless it acts by
  dilution, an exhaust seat letting burnt gas back at the idle's vacuum
  (12 bar on all four spoke against lost compression); **H4**'s weak
  spark on 3 is against (the spark is hardest at full charge, where 3 is
  within 1–3 % of 2) **and its injector branch gains the most**: an
  injector that opens late loses the same fuel at every injection, a
  large share at idle and next to none at full load; **H13** as it was.
  Cylinder 4's 2–4 % is S4's. **List A is not read by any of this**
  (*the owner's question*, 12/11 night): the common part acts on all
  four alike; D alone touches the belt, weakly against (H24,
  `refuted.md` C34).

- **F. Load in finer steps, each cylinder by itself, and the lambda
  control** (*the owner's questions*, 25/11; `drivescan.py --cylinders`
  on `19`–`54`, warm, some 110,000 windows; the lambda part on the 001
  logs beside `35`, `39` and `40`, *an ad-hoc script, not kept*).
  - **3's deficit is set by load, hardly by speed.** 3 less 2, per cent
    of a stroke (default scale, warm, moving):

    | b7 | to 1,150 rpm | 1,150–1,600 | 1,600–2,100 | 2,100–2,600 | 2,600–3,300 |
    |---|---|---|---|---|---|
    | 10–27 | −24 to −31 | −26 to −30 | −11 to −12 | −14 to −20 | −19 |
    | 27–35 | −20 | −15 | −9 | −17 | −15 |
    | 35–45 | −17 | −9 | −6 | −9 | −7 |
    | 45–55 | −12 | −6 | −3 | −6 | −4 |
    | 55–70 | −7 | −3 | −2 | −4 | −1.5 |
    | 70–140 | −5 | −2 to −3 | −2 | −1.3 to −2.3 | −1 |
    | 140 and over | | | −2.6 | −1.7 | −1.6 |

    (standing −22; errors ±0.1–0.5 from b7 45, ±1–3 below.) **The step
    from the idle's pattern to the loaded one lies between b7 35 and 55
    at every speed.** Where the car is driven (b7's quartiles): 26/47/66
    at 3–30 km/h, 36/54/76 at 30–60, 50/68/96 at 60–90, 55/72/89 above.
    **A light pedal in town is on the idle's
    side, a steady cruise out of town on full load's.**
  - **The lambda control does not set it.** 001's correction moves in
    70–90 % of the samples at b7 20–180 and stands still in 71 % at b7
    180 and over (*reasoned*: where M5.9.2 opens the loop is in no
    source here); 3 less 2 reads −1.6 to −3.4 % at b7 140–180 and −1.5
    to −2.2 % at 180 and over — **the same with the control on and
    off**. Nor does 3 follow the correction's swing (part load −1 to −4
    ± 1–2 % in every bin, standing −22 to −24). **So 3 follows the load,
    the manifold's vacuum**, not the lambda control (*reasoned*).
  - **Each cylinder's level** (below 2,400 rpm, against the four's
    mean): **only 3 moves with load** — −13 standing, −17 to −20 at b7
    10–27 up to 1,600 rpm, −2 to −3 at b7 90 and over. **1 and 2 stay
    within about 3 % of each other at every load, with no step at b7
    35–55**; 4 −1 to −3 at light loads, level from b7 55.
  - **The stroke-to-stroke scatter is the four's alike.** Per cent of a
    stroke, the overrun's scatter taken out, the four within a point or
    two: at 1,600–2,100 rpm **60–63 at b7 10–27, 29–30 at 27–35, 27–28
    at 35–45, 18 at 45–55, 10–11 at 55–70, 7 at 90–140**, the same fall
    at every speed. **Standing it is 1 9, 2 7, 4 9, 3 12** — the only
    place 3 scatters more (weak strokes: 3 +17 per 1,000, 4 +12, 1 +8,
    2 +5).
  - **What it bears on** (*reasoned*; **no fit-table mark changes, the
    ranking as it was**): **3's part** is out of the lambda control's
    reach and fades with vacuum — for the forms set by the charge (H1's
    dilution, H13's crust, H18, H4's injector branch). **The common part
    off idle belongs to all four** (1 and 2 carry as much of it as 3 and
    4; list A), largest at the light pedal where the owner feels the
    hopping (S12): a mixture thrown about by the probes or their wiring
    (H11, `refuted.md` C32; H21, `refuted.md` C31; the hopping closed with
S12's older form 17/12, D18), an ordinarily slower
    burn at a light charge, or the driveline's play (H0, S30). **This
    table read again after 8e's sockets** on 8ad's captured drive (`55`,
    26/11): the four alike, 47–51 % at 1,600–2,100 rpm and b7 10–27,
    22–23 at 27–35, 24–27 at 35–45, 13–16 at 45–55, 7–8 at 55–70;
    standing 1 8, 2 6, 4 9, 3 11; 3 less 2 as in the table. **The
    sockets moved neither side** (`refuted.md` C31). *VCDS on 001 or 033
    alone was proposed and dropped* (*the owner*, 25/11): at about a
    sample a second it sees only a slowly switching probe (`refuted.md`
    C31).

### What the dip shares said, and what stands

From 9/10 to 11/11 the cylinders were named by **the share of the dips
on each firing slot** (`cutscan.py --shares`, `--name`, `--pairs`,
`dipshape.py --name`). **Removed 12/11 at the owner's decision**: the
count slipped and the wheel's alternation was left in. Their tables are
in git (canfuel's [`296a5d7:docs/engine-health/open.md`](https://github.com/PoJD/canfuel/blob/296a5d7/docs/engine-health/open.md),
*One cylinder or two* and *The dips keep to one slot*); nothing here
rests on them. What they concluded, against `cylscan.py` (S1, *Every
stroke named*; warm unless said):

| read with the dip shares | by `cylscan.py`, 12/11 |
|---|---|
| two thirds of the dips on two neighbours, **4 first, then 3** (`31` named by its cuts; `09`–`38` pooled) | **3 alone**: `31` 3 −15 %, 54 % of the weak strokes; 4 −3 % |
| **all four alike after the VW leads** (`40` 58 %, p 0.77; `41` cold, named, 31 % on 3) | 3 −14 % with 64 % on `40`; 56 % on `41` cold |
| one slot again on the original map (`42` 45 %); `43` named, **43 % on 3** | 3 −10 to −18 % with 58 % on `42`, −13 % with 62 % on `43` |
| `44` 48 % on 3 before the clean, **`46` all four alike after it** (p 0.01) | 58 % → 38 %, 4's weak strokes as many as 3's at stop 7; **3's deficit −11 % → −10 %**, its floor kept |
| `47` 3 leads again, 41 % | 73 %, the swell back |
| a steady pattern, **3 and 4 weak, 2 strong** | **3 weak, 4 level warm since October**, 2 and 1 strong; 1.7 rpm of the old pattern is the wheel |
| before 24/9: 4 and 3 weak, cold 4 most (`18`) | `09` 3 −19 %, `12` −11 %, `17` −23 %; `18` cold 4 −14 %, 3 −5 % |

**So the one conclusion that changed is the pair**: there was never a
second weak cylinder warm since early October, and never "all four
alike" — every reading that used one (H3 runner 4, H4 the loom at 3 and
4, H15's ends on 3 and 4, the 24/10 demotions) is re-read in its own
entry.

**What stands unchanged: P0303 at `43`'s cut** (3/11 evening; the dips
named at the cut's own phase, where nothing slips): 3 dipped on its own
in the cut, 5 of the 7 dips and none on 2 — 1.3 % of its strokes, under
the 2 % VW sets for a code (`vcds.md`). **It came with the cut, not with
hard driving**: the memory read empty at 17:19 (VCDS clock), then 16
minutes with full-throttle runs to 6,258 rpm with **014 at 0 through
them and to 17:28**, then town-stop counts like those that never stored
a code before. **Not the ECU charging 4's misses to its neighbour by
habit**: the same cut on 4 on 10/10 (twice, warm) and 24/10 (cold)
stored no P0303 (`idle-log.md`). *Reasoned*: with 4 dead the window ran
far over 2 %, and the ECU named the cylinders it had counted, 3 among
them — real misfires on 3 that alone would not have set it. The lamp at
the cut is 4's. **This ECU stores no freeze frame** (*owner*, 3/11).
*On 12/11 and on 16/11 P0303 was stored without any cut* (S3).

**After every captured session** each cylinder's deficit, weak strokes
and 014's rises are reported to the owner from `tools/cylscan.py`
(`CLAUDE.md`).

---

## What the forums say about this idle

Searched 27/9, 9/10 and 20/10, in German, Polish, Czech and English (leads,
not sources). **The finding is the pattern: almost nobody reports a fix.**
Every AQY thread with this picture that could be read to its end stops
unresolved after the same parts list this car has been through. Reported
fixes: a new battery, a new Bosch coil, a new lambda probe, **original VW
leads instead of aftermarket ones**, rings and a head going-over, a
sticking bucket tappet, the timing belt a tooth out — most done here; the
belt renewed 8/12, the timing found right (`refuted.md` C34).

**A remap that made the idle worse** (searched 28/10 at the owner's
request): **no AQY, 2.0 8v or Motronic M5.9.2 case found**, and no thread
where going back to the stock map was the fix. General only: Czech tuners'
pages say a poorly made map can give an uneven idle (raziteam.cz,
radyprovsechny.cz); a flash clears the adaptations, so the idle can read
worse until they relearn (nefariousmotorsports, "Rough idle after
remap"); **HP Tuners: a MAF scaling error shows most at idle, where the
flow is lowest** — H19's mechanism. **The owner's recollection** (28/10,
uncertain): the tuner may have warned that the idle could get worse.

**P0172 and a negative idle trim on this engine** (searched 25/10): **no
AQY thread with a reported fix.** The general lists agree with VW's
(`vcds.md`, block 032): a leaking injector, high fuel pressure, a purge
valve stuck open, the MAF, the probe, **and fuel in the oil** (Mazda
SA-026/18, GM PIP5647A, direct-injection engines with the oil level
rising; `refuted.md` C21). New Beetle forum leads, unread to their end:
the short vacuum hose to the fuel pressure regulator, N80. Overfilling
the tank past the first click can flood the canister (*general*; H16).

**The idle air regulation, 055 and P1582** (searched 26/10, for H8): **no
source gives typical values of 055's learnt value on this engine, and
none relates it to 014** — the one specification is VW's, −1.50 to +1.50
g/s, negative on a run-in engine (`vcds.md`); the g/s scale is this ECU's
label file. **P1582 on an AQY** (one motor-talk thread, search extracts):
a cracked brake-servo vacuum hose, the additive learnt value high (the
opposite sign of this car's 032), cured with the hose and a reset. The
general lists: air leaks, the injectors, the regulator, the throttle, oil
dilution; one AQY extract says the stutter got *worse* after a relearn.
**One more AQY thread with this picture** (golf4.de, 2012, read in full):
a warm idle stuttering 800 → 760 rpm, probe, plugs, leads, coil, coolant
sender and MAF replaced, the throttle cleaned and adapted — **unresolved**.

**Pictures of the inside of this engine family** (searched 21/10): **none
found** to compare. ExxonMobil's borescope guide (*A Basic Guide to
Borescopic Inspection*, §3): crown deposit *"should be evenly
distributed. Uneven deposit distribution is a sign for non-homogeneous
thermal dissipation"* — here the amount is not judged, its **unevenness,
3 > 4 > 2 > 1**, is the finding (H13).

**Searched again 4/11** (DE, PL, CZ, EN; VW's manual as transcribed,
Ross-Tech): **still no AQY/AEG thread with a confirmed fix for an
idle-only misfire on one cylinder**; such fixes on other engines were all
at the valve (lash, a burnt valve, a broken spring; *forum leads*). **VW,
read**: compression new 10–13 bar, wear limit 7.5, **largest difference 3
bar** — 12 even excludes only a gross loss (`refuted.md` A4); 014 the
total only, specified 0–5 at 740–820 rpm and 15–35 % load; **misfires
from an ignition output are stored in pairs** (1+4, 2+3), which no code
here has done, so neither the coil nor its output stage; **P1300 / 17708
is a misfire put down to an empty tank**, so captures run above reserve;
P1237–P1240 are injectors N30–N33. **Not found**: an AQY TSB on the idle,
a crank-wheel adaptation procedure. **A generic OBD-II read** after a
stored P030x may show mode 02's freeze frame or mode 06's misfire results;
whether M5.9.2 supports either is not known. **The photos read again**
(the same 37): 3 the only crown whose layer has broken into sharp-edged
islands (flaking), a raised rim on its exhaust valve face; no burnt
margin, no steam-clean crown, no oil-wet deposit; 4's crown-line mark
undecided (a deposit edge or a crack) — one frame of it again whenever
the borescope goes in.

**Hydrogen decarbonisation, searched 4/11 evening** (*the owner's
request*; H13, `plan.md` 8). The machines feed electrolysis hydrogen and
oxygen, 2 : 1, to the intake (about 280 l/h to 30 l/min). **The vendors'
chemistry does not hold** (*general*, *reasoned*): carbon to methane
needs a catalyst, tens of bar and minutes, the water-gas reaction carbon
at about 600 °C and more; **what can act**: hydrogen's flame burns closer
to the walls, its water may flake deposit (SAE 2000-01-2858); the oil
additives' ash can leave only as flakes. **Independent evidence**: one
study (Sci. Rep. 2026, s41598-026-54105-y; a 2001 Škoda Fabia 1.4, about
1 kg of HHO in an hour) — **no change** in power, fuel per kWh (287.2 →
287.0 g/kWh), cranking current or idle HC; deposits not measured. No
magazine test; Polish owners split. **Done 9/11** (an 800 l/h machine at
about 60 %): 3's excess gone at the stop after it, 4's and the settled
level kept (S1, *The clean of 9/11*); **at idle the gas itself made the
idle the calmest on record**.

**Searched again 11/11** (*the owner's request*, the second deep research;
DE, PL, EN). **Still no AQY/AEG/AZJ/APK/AVH/AZG case of an idle-only
misfire on one cylinder with a confirmed fix**; the one family case with a
confirmed cause, an AEG belt a tooth out, stored a code. New:
- **Deposit flakes on the exhaust seat** (Shell, SAE 2000-01-2858,
  2002-01-2833, 2003-01-3187): a leak that switches on sharply once
  enough deposit is lost (about 55 µm), **water the strongest trigger of
  flaking**; the one time base found, about 200 hours for inlet-valve
  deposit (SAE 922263) — so **a day's relief fits a flake moved, not
  deposit regrown** (H13, H1).
- **The tappets** (VW's procedure for the 2-valve 2.0): **"irregular
  valve noise on starting is normal"** — the clatter of 8/11 at −2.5 °C
  is VW's normal. The check: the fan in once, 2,500 rpm for 2 minutes,
  the cover off with the cam up, more than 0.2 mm of play renewed, else
  the tappet pressed with a plastic wedge and a 0.2 mm feeler tried. It
  finds a soft tappet, not one stuck pumped up, which only a leak-down
  or a warm compression shows (H1).
- **The timing belt**: VW's fault table has **16725 / P0341, G40
  implausible signal**; an empty memory is weak evidence against, not
  proof. **Read again 13/11** (*the owner's questions*): **Motor magazine
  on the 2.0 ABA** (8/2003, 9/2003): a belt one or two teeth off "may
  still run smoothly" but "will lack power" and is "very likely to
  trigger a P0341"; forum reports: a tooth advanced, "lots of low end, no
  top end", retarded, a bog at low speed. **No measured case of two teeth
  or more.** **Which way a belt slips** (*reasoned*): the crank drives, so
  a slip leaves the cam retarded; **8i read the cam advanced, which a
  slip does not give — only a belt fitted so in 10/2017**, or a misread;
  a tooth acts on all four alike and cannot part 3 from 4 (the marks:
  17/11, below; the belt renewed 8/12, C34). **SAE 972936** (idle, the
  overlap 10° later): less residual but a longer burn and *more* cyclic
  variation.
- **A leak at one runner** (trade sources): the lower gasket the usual
  cause of a one-cylinder idle misfire, its trim positive at idle and
  falling with speed; this car's negative idle cell rules out a leak
  large enough to move the whole trim, not a small one (*reasoned*).
- **The idle's physics** (Heywood; SAE 972936; Ji and Wang, *Int. J.
  Hydrogen Energy*): residual gas, burn duration and the early flame
  kernel set the idle's cyclic variation; a higher manifold pressure
  lowers the residual; **hydrogen at idle halved COV of IMEP at 6.5 %**.
  A faster flame rescues borderline strokes but cannot supply a missing
  quantity of air, fuel or compression — why the gas took the dips and
  left the steady pattern (S1, *The gas idle taken apart*). Bosch's
  crank-speed misfire detection (SAE 930399) is built for full misfires,
  so 014 is a lower bound (S3).
- **The probes** (Bosch, Denso, SSP 175): contact spray forbidden on
  their connectors (S23); the signal earth a wire of its own; **the rear
  probe's failure leaves the front loop running** and could push only
  rich. **VW's list for a low learnt value** puts *"low at idle, part
  load normal: possible oil dilution"* first (settled against 26/10,
  `refuted.md` C21), then a leaking injector, high fuel pressure, N80
  stuck open and the probe. The old front probe's grey-beige crust
  matches no chart entry cleanly; the cleaners explain it as well as
  coolant does.

**Searched again 17/11** (*the owner's request*, the fourth deep research;
forums as search extracts and leads). **Still no healthy M5.9.2 log** of
014, 032, 055 or 001 at a warm idle, no VW statement that this family
idles unevenly by design, and no count of P030x by cylinder that singles
out 3 (H0). New:
- **VW's own belt procedure for this engine** (Škoda's Octavia Mk1
  manual, *2.0 ltr./85 kW engine*, AEG, APK, AQY, AZH, AZJ; drawings
  A15-0024, S13-0164): at TDC of 1, **the cam sprocket's mark against the
  cylinder-head cover's**, **the vibration damper's mark against the mark
  on the bottom part of the belt guard**, and **the flywheel's TDC mark
  in the gearbox's window**. **No mark on the block anywhere.** The
  damper, crank sprocket and flywheel fit one way only, the cam sprocket
  on a Woodruff key — **a pulley bolted on turned is excluded by
  design**; only a slipped outer ring or a non-original damper moves the
  notch alone. **The window on the 02J** (forum leads): on top of the
  bell housing under a rubber plug of about 25 mm (02A 301 115 A).
- **A tooth is 13.85° of crank** (cam sprocket 52 teeth, Topran 118 512 /
  06A 109 105 D; belt 06A 109 119 C, 138 teeth, 1,104 mm). 8i's 30–60° by
  eye is 2.2–4.3 teeth, its 2–5 cm along the rim 1.0–3.0; **the two
  readings meet only at two** (27.7°), which the full-throttle air, the
  acceleration and the empty fault memory argue against (*reasoned*;
  H24, `refuted.md` C34).
- **The ECU compares the cam's phase with the crank's**: VW's joint
  M5.9.2/ME7.5 table lists **16724 / P0340 and 17748 / P1340, "Camshaft
  position/crankshaft position sensor – Incorrect assignment"**, beside
  16725 / P0341, with no tolerance. **Read again 29/11** (*the owner's
  question*: when is it set?): **nowhere found.** The Golf IV 2.0
  Motronic manual lists for G40 only 16725 / P0341, 16726 / P0342 and
  16727 / P0343, its check electrical only; **neither 16724 nor 17748 is
  there**, so they may be ME7.5's (*not known*). **The window the G40
  edge must fall in is in the calibration** (*reasoned*): **the empty
  memory rules out a large error only — not one tooth, perhaps not
  two.** Against two teeth stand the full-throttle air and the
  acceleration, not the memory.
- **What a tooth does at idle**, the direction only (Jankovic and
  Magner, IFAC 2002): retarded, more residual and a worse idle; advanced,
  exhaust back into the inlet. **No measured idle figure for a whole cam
  moved 14° or 28° on a fixed-cam 2-valve engine.** A changed trapped
  volume would show as air — the throttle, the vacuum, 055 — not in 032
  (*reasoned*).
- **The head's modes** (INA, *Valve Train Components*): "the exhaust
  valve sucks in exhaust gas" through a seat that closes improperly
  "when the engine is warm" — H1's dilution form, fading with load; a
  hydraulic element pumped up sinks over minutes after a sudden onset,
  **the mirror of 3's swell** (H1's lifter form, against). Valve rotation
  small and falling with hotter oil (Jelenschi, 2012), none on one rig at
  about 600 rpm (Al-Jeboori, 2018): a spot on a seat may stay put at a
  hot idle (*reasoned*).
- **A maker's case of one leaking seat**: Mercedes LI01.30-P-072328
  (2/2026, M260/M264): rough running, "cylinder 3 is irregular" among
  the codes, "it is possible that no fault codes are stored"; the gate a
  cylinder leakage test. **GM PIP5029F**: diagnosis may miss sticking
  valves "depending on whether the intake/exhaust valves are sticking at
  the time of the diagnosis" — item 9's switch-off in a swell; GM's
  cleaner procedure (drawn in warm at about 2,000 rpm, a hot soak of
  2.5–3 h) the one documented aim at valve carbon short of the head.
- **One cylinder's deposit setting the whole engine's trim**: CARB's
  2006 OBD II staff report (pp. 17–19) — intake valve deposit on one
  cylinder made it rich, the front sensor "oversensitive to the
  malfunctioning cylinder", the loop leaned all four (patents: US
  8,600,647, WO 96/35048, US 5,492,612). **Its size here is small**
  (*reasoned*): about −2 to −3.5 % of the loop for one cylinder 15–20 %
  short of air — a point or two of 032's idle cell, not −6 to −9 % (S19);
  the loop does not move with the swell (S1).
- **S19's return, re-reckoned** (*reasoned*): a return system's pump
  delivers an order more than the engine burns, so a return restriction
  or a high base pressure would pull **both cells negative**, not −7 /
  +7; how M5.9.2 combines the additive idle cell with the part-load
  factor at idle is not documented (S19).
- **Tests that read the cylinder with the head on** (Pico; Bernie
  Thompson on diag.net; Motor 7/1999, 1/2005, 2/2007): **an in-cylinder
  pressure transducer** (WPS500X) in plug 3 running on three — 3's
  sealing and the cam's timing ("a 1-tooth exhaust cam error is hard to
  see during cranking… check the idle exhaust plateau ramps"); **an
  injector's voltage and current, 3 against 2, warm and running** — a
  resistance fault delays the opening (one case 1.9 ms, "one-third the
  fuel"), an output stage of the TLE6220 kind does not diagnose a raised
  resistance (that M5.9.2 carries it is not confirmed); **secondary
  ignition per lead**; **G28 and G40 on two channels**. The CO₂ test may
  miss a small weep. In the Czech Republic Bosch Car Service's FSA
  carries the ignition scope and a leak-down tester (EFAW 210 A); no
  workshop offers the running in-cylinder test.
- **One AQY lead with 3's shape** (vwaudiforum.co.uk, a search extract):
  P0303 and P0300 at idle in traffic, 3 missing under about 800 rpm,
  from about six months after a coolant stop-leak; unresolved (H20).
  None was ever put in here (*owner*, 17/11).

**Searched again 9/12** (*the owner's request*, the sixth research): **still
no AQY/AEG case of an idle-only misfire on one cylinder with a fix**. For
H23: **a VW/Audi four-cylinder's meter usually drifts towards lean rather
than failing outright, and reads about 90–110 g/s at full throttle when
healthy** (MOTOR, *Foreign Service*, 11/2007; log 003 through a pull, as
Ross-Tech's G70 page says); **VW lists a warm air trap on the exhaust
manifold** (`06A 253 041 AD`) — but for the 1.6's codes, and this car's
air box draws from the front by the driver's headlight (*the owner*,
9/12; H23, *The intake's temperature*).

---

## The idle's candidates, ranked

**A judgement, not a measurement**, for S1, S2, S3 and S14. (The owner's
private page in Czech that mirrored it was closed at his word, 18/12.)
Re-read after
every test and whenever the symptom list changes. **Each cell says why the
hypothesis stands where it does now and what is left to settle it**; how
it got there is in git (canfuel's [`296a5d7`](https://github.com/PoJD/canfuel/blob/296a5d7/docs/engine-health/open.md)
before 12/11, [`1780e07`](https://github.com/PoJD/canfuel/blob/1780e07/docs/engine-health/open.md)
to 15/11, [`d8cbf35`](https://github.com/PoJD/canfuel/blob/d8cbf35/docs/engine-health/open.md)
to 8/12; the full text before 18/12:
[open.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/open.md)).

**One list since 15/12** (*agreed with the owner*, below, *One list*);
**two lists 12/11–15/12** (*the owner's decision*), kept below as the
evidence by hypothesis: the idle is two things on top of each other,
measured apart (*Where it stands*). **Cylinder 3's part** — its steady
deficit, its swells and 014's misfires — is about a third of
`IdleHealth`; **the crank wheel's own alternation** about an eighth
more, not combustion; **the rest, a little over half, is the common
part**, with no pattern over the cylinders (S1, *What `IdleHealth` is made
of*). List B was 3's part, list A the common part; B before A (*agreed
with the owner*, 12/11).

**The re-reads, 17/11–15/12** (each *agreed with the owner* or *the
owner's decision*): 17/11 H3 and H7's injector 3 out (`refuted.md` C28,
C29), H16 out (C30); 1/12 H11 out (C32); 8/12 H24 out (C34) and H13 into
list A as A2; **10/12, the review** (`../proposals.md`): H4 last of B, every
closure in `refuted.md` agreed with, and list A not worth a step for S1
and S3 (*the review's view; the owner decides*: its share about 7 % of a
stroke, inside an unloaded idle's ordinary variation, *general*, Heywood
§9.4.1; with 3 level on `58` 014 counted about 0.3 a minute against the
usual 3–5, so 3 mended brings 014 to a few tenths a minute, not by itself
to the zero of *When S3 closes*); **14/12** the spark series settled
H13's slow-burn form for 3 against (C37) and B1's wording became the
valve late onto its seat; **14/12 night** an independent review moved H4
to B2 as the injector's drive at 3 (H1's "about 72 %" in `../proposals.md`
read as an order, not odds); **15/12, the fuel factor series** (`76`–`78`;
S1, *The fuel factor series, read by pair*) **merged lists B and A into
one** (*the owner's request*, 15/12 night): **3 answers fuel at the
factory's idle** (three warm stops with 3 fed +3.8 to +11 %, no swell, 3
the weak one on none of them whichever naming; `floor_d3=@H1` missed,
`predictions.csv`) and **the cylinder of 1/4 left without the factory's
share goes weak**. **A response to fuel says a cylinder burns close to
its lean limit at this idle, not why**: a deposit that holds fuel or
residual gas at a valve (H13), a drive that gives 3 less than it asks
(H4), a runner that gets less mixture read the same; more fuel also makes
up for a weak ignition or residual gas (an independent review, 15/12).

**One list, read cylinder by cylinder** (since 15/12, *agreed with the
owner*; it replaces lists B and A, whose rows stay below as each
hypothesis's evidence). The symptom: **each cylinder's margin of stable
combustion at the factory's idle**, spent first where the mixture is
leanest — 3 most (its floor and swells, 85 % of 014 on the original), the
unfed one of 1/4 next (on the fuel images), 2 least (never the weak one
through `76`–`78`) — **but `79`** (`fuel134`, 15/12 midday, named by the
cut of 4) **gave 2 5.5 % less fuel than the mean and 2 was the weak one
for half the stop**: 2's margin is a few per cent as well, not large
(S1, *`fuel134` read*). Read with the owner before the order moves;
nothing reordered. *(21/12: by the front probe 3 is not the leaner of
2 and 3 on the factory's fuel — it lacks margin at 2's mixture;
"leanest" stands as agreed until the owner rewords it, *Re-read 21/12,
the probe by cylinder*, below.)*

**Re-read 17/12 night, 020's fields by the code — the order
unchanged** (*the owner*: bring the hypotheses to it). The knock from
about 5,900 rpm is cylinder 3's and September's retard cylinder 2's
(S4, *In the hypotheses, 17/12 night*). **H13, already first, gains
it**: the cylinder with the most deposit is the idle's weak one and
the one that knocks at the top — and it does not get September's
retard, which is on 2, third in the deposit's order. **H1** gains a
weak possible (a valve that does not seat runs hot); **H20** a weak
against (water holds knock down); H4, H0 and the rest say nothing of
knock. S4 stays outside the list (*the owner's decision*, 9/10) and
no reading of the idle moved. `changecheck.py score` unchanged (H0
5 / 0 / 2, H1 3 / 3 / 8, H13 0 / 1 / 8, H4 2 / 0 / 0).

**Re-read 21/12, set F — the order kept** (*the owner*: the ranking
read again with F, 21/12; a move to H4 below H0 was proposed and he
kept the order: 3 without a swell was seen on the original map
already, so F's calm stop is no reading against H4). F (`100`, the factory's split at the idle on today's
calibration) said two things (S1, *No swell of 3 since the fuel
images*; S2): **3's floor answers its fuel** — −8.5 % for the fit's
−8.2, the floor of `65`–`75`, 81 of the ECU's misfires, S2's puffs
back after they had all but gone with the fuel maps — and **the swell
does not**: none at the factory's dose, so the fuel images did not
take it by their fuel; something else since `75` did (the spark 8
steps earlier at the idle, `81`; the swing and the throttle model's
fit, `85`; the gate, `86`), or the engine itself. One stop: a calm 25
minutes is weaker evidence than a swell in it would have been. By
hypothesis (*reasoned*):
**H13** unchanged first — a deposit at a lean margin answers the dose
as any lean margin does, and a deposit that changes state over weeks
fits a swell gone whatever the dose. **H1** weaker in its one-fault
form: *floor and swell as one moving fault* expected both back at the
factory's dose, and F gave the floor alone; the seat's dilution form
still fits the floor's answer to fuel. **H4** loses its particular
*for*: "its swells gone with +3.8 %" was the fuel's doing on no
evidence now — at the factory's dose the swell stayed away, with the
same loom, output and nozzle — and drop-outs of a drive were its form
for the swell; the floor's answer to the dose is every lean margin's.
**H0** unchanged: 3 at the factory's split misfires 3.2 a minute,
still far above VW's 0–5. **H20** a little weaker: steam's dilution
would not leave the floor where the dose puts it to the per cent.
**H23 and H8** gain a weak possible for the swell alone, if the
throttle model's fit (`85`) is what took it — the swell then the idle
air's hunt through the governor on the one cylinder at its margin;
nothing measured, and S1 and S3's floor stay outside them. **Proposed
to the owner: H4 from third to fourth, below H0** — and **declined**
(*the owner*, 21/12): **3 on its floor without a swell was seen on the
original map**, the factory's dose and calibration — `67` (12/12, the
floor −7.6 %, no swell in the hour, 1.8 % of the stop's half minutes
in one) and `72` (14/12, −8.5 %, none, 1.8 %) — so a stop without a
swell at the factory's dose says nothing about what took the swells,
and H4's *for* stands where it stood. The swell comes and goes on the
original map; what one stop of F shows is the floor's answer to the
dose alone. The order below stands. What would part
the swell's candidates was closed by *the owner*, 22/12
(`../proposals.md`, was C12).

**Re-read 21/12, the probe by cylinder — H4 to fifth, *agreed with the
owner*** (*the owner*: the night's stops read again on the
frame's own rate; S1, *The mixture by cylinder, from the front probe*). Measured,
inside each pair and to about a step and a half of the factor: **at the
factory's split 3's gas is level with 2's or 1 % richer, where 3 gives
12 points of a stroke less**; the fuel maps bring 3 level by a mixture
some 9 % richer than 2's; 4 reads 2–5 % richer than 1 at equal bytes;
2's fall through a stop is not fuel; a weak stroke reads lean. **The
one list's wording meets it first**: its margin was "spent first where
the mixture is leanest — 3 most", and by the probe 3 is not the leaner
of 2 and 3 on the factory's fuel — **3 lacks margin at 2's mixture, it
is not short of mixture strength**. A cylinder that needs 9 % more
fuel than its neighbour to burn alike is diluted, badly mixed or badly
lit, not underfed (*general*: residual gas and a poor mixture both
raise the fuel a stable burn asks for). By hypothesis (*reasoned*):
**H4** against, in the form that ranks it — "a drive that gives 3 less
than it asks" would have 3 lean of 2 on F by what the fuel maps add to
it, several steps, and the probe has it not lean by more than half a
step on any of seven stops: **the loom, the ECU's output and the
injector give 3 its fuel at the floor**. What is left of H4 is the
mixture at the nozzle — how the fuel arrives, not how much — which is
H13's ground; and drop-outs in a swell, its *for* that the owner kept
above, with no swell since `75` to read it on. **H13** for: a deposit that soaks or deflects the spray, or
holds a valve off its seat, leaves the mixture's strength where it is
and the burn short, and the two cylinders with the most deposit (3,
then 4) are the two that read the richer of their pair and are fed the
most to stand level. **H1** for, in either form: gas held back past a
seat dilutes the charge and charge lost in the compression leaves the
cylinder unburnt at its own mixture — neither moves what the probe
reads, both leave the work short; the probe does not part them.
**H20** fits as it did: steam dilutes and leaves the mixture where it
is. **H0** a little against for 3: the factory feeds 2 and 3 alike and
at one mixture they stand 12 points apart — a difference between two
cylinders the design treats as one. **H2** gains a weak possible (air
into 1's branch ahead of the probe would read 1 lean of 4, as it
reads) and a weak against at 3's branch (air there would read 3 lean);
**H7**'s injector form, out since 17/11 (`refuted.md` C29), is met
again from another side. **H8, H18, H22, H23** say nothing inside a
pair. **The move, agreed with the owner (21/12) on this ground** — not the one
declined above, which read the swell's absence on one stop; this reads
the floor's fuel on seven: **H4 from third to fifth, below H0 and H20,
last of the forms that name a cylinder**, kept for the swell alone;
and A3 (the injectors' current at the fuse, `../proposals.md`) no
longer the floor's next reading. The order below is the new one. One evening's stops and a calibration that
rests on F against the fed sets: a second evening (`../proposals.md`,
was C11) and the stops that move one contrast each would hold or break it —
**done 22/12 (S1, *One contrast at a time*): on F again 3 reads level with
2 (−0.6 steps) and gives 10 points less, so the ground holds**; what the
engine adds to 2 less 3 off F's split is no longer signed (+0.2, −2.5 to
+0.9 with a stop left out).

| rank | hypothesis | what it explains, cylinder by cylinder | against | the next reading |
|---|---|---|---|---|
| 1 | **H13** deposits, each cylinder in its own measure | 3 and 4 the dirtiest (the borescope's 3 > 4 > 2 > 1) and the two most fuel-sensitive; a fuel response on 3 and on 1/4; 032's negative idle cell (CARB's case: one valve's deposit, the probe over-reading, the loop leaning all four); the common part as the kernel's scatter at a lean margin; **21/12: by the front probe 3 and 4 read the richer of their pairs at equal bytes and need the most fuel to stand level — a burn short at an unchanged mixture** (S1, *The mixture by cylinder, from the front probe*) | `58`'s 32 level minutes; the hydrogen clean and the cleaners moved nothing; the valve backs only lacquered; causality perhaps the other way | `fuel134` read (`79`: 1 and 4 need their share together, 2 at −5.5 % and 3 at +1.8 % at their margins — the margin, not the cause); Step 3's soak of 3 and 4, a leak-down before it, both read on the original |
| 2 | **H1** a valve of 3 that does not seat cleanly — the seat's dilution form first since 15/12 | 3's floor and swells as one moving fault | **its charge-loss form predicted 3 unmoved by fuel; 3 weak on none of `76`–`78`**, whichever naming; a seat's dilution form fits a fuel response (more fuel makes up for a diluted charge); **21/12: 3's gas level with 2's at the factory's split — for, in either form, and no help between them** | the warm leak-down with 3 twice (item 9) |
| 3 | **H0** the margin is this engine's at the factory's idle | the factory's own end-cylinder factor; 2 the strongest on `76`–`78`, **the weakest on `79` at −5.5 %** — every cylinder's margin a few per cent of fuel; the common part flat since 24/9 | 014 far above VW's 0–5 on the original | 014 on a healthy AQY |
| 4 | **H20** coolant into 3 | one cylinder, at idle | nothing in it answers fuel | as before |
| 5 | **H4** the injector's drive at 3 | 3 answers fuel, its swells gone with +3.8 % | explains 3 alone, not 1/4's need; the supply steady through swells; fuel answers a dilution as well (down to third 15/12, *the owner*); **21/12: by the front probe 3 is not lean of 2 on the factory's split — its fuel not short against its air at the floor** (S1, *The mixture by cylinder, from the front probe*; to fifth, *agreed with the owner*, 21/12; kept for the swell alone) | the scope on injector 3 against 2 through a swell, on the original — for the floor answered by the probe |
| 6–11 | **H8**, **H7**, **H2**, **H18**, **H22**, **H23** | all four alike, the governor, the rail, a leak, oil at the stems, the supply, the throttle model | none of them parts the cylinders as the fuel did | as in their rows below |

**The evidence, hypothesis by hypothesis — list B until 15/12** (one
cylinder, what makes 3 worse than the rest; its B ranks are history,
the rank is the one list's above):

| rank | hypothesis | why here | what settles it |
|---|---|---|---|
| B1 | **H1** a valve of 3 that does not close cleanly — a stem, a seat, last a tappet | **A valve of 3 late onto its seat — a stem dragging in its guide, or deposit at the seat's edge, pressed home as the pressure rises — losing charge in the compression rather than diluting at the idle's vacuum** (*agreed with the owner*, 14/12 night; until then "a seat on 3 that fouls at idle and burns itself clean, diluting at the idle's vacuum rather than losing compression"): 3's floor is an amount, not a share, that neither the mixture's mean nor the spark moves, and the swell is the same valve seating worse (with H13; S1, *The swell's shape*); 3 within 1–3 % of 2 at full load (*Off idle*), where the pressure seats it at once; crust broken round 3's inlet seat (*the owner's reading*, 7/11). **For** (17/11, the fourth research): 3 gains more from the governor's spark, the swell survives a warm engine-off, INA's warm exhaust seat, Mercedes' one leaking seat with no code. **10/12**: 3's deficit comes and goes with the mixture's mean unmoved (S1, *Thirty-two minutes level*), and 3 level for minutes after every fall, 32 minutes on `58` (S1, *What the level states tell apart*) — the moving forms (deposit at a seat's edge, a stem dragging; S18 of 18/10 a valve of 3 hung outright, `refuted.md` D10) up, a burnt or worn seat face down; floor and swell one mechanism. **14/12**: 3's floor flat over 14° of spark and 25 % of charge, against 1 alone and each image's own spread (S1, *The spark series read*, *The spark series, cylinder by cylinder*): with the fuel and the burn's speed out, 3 is short of mixture at the spark — for the form that loses charge in the compression over the one that dilutes (*reasoned*, not measured). **Against** the lifter: no once-per-cycle tick at 3's place on the cam cover (15/11), S22's tick at its usual size (12/11), and its pump-up runs the swell's course backwards (INA); against in part, the cold fast idle levels 3 within a minute | item 9: the warm leak-down with 3 twice, the engine switched off in a swell, at the tester's lowest pressure first (14/12 night); the stethoscope above 3, hot; VW's tappet check (*Kept for later*, 9); the session and what comes before it by return, `../proposals.md` (A and B) |
| B2 | **H4** the injector's drive at 3 — the loom, the ECU's output, the mixture at the nozzle | 3's deficit is an amount at a small charge, not a share — what an injector opening late through a raised resistance gives; the wiring stays with the cylinder through a change of injectors. **Against**: the supply steady through a whole stop, no step at a swell (004, 15/11); the spark side against, 3 level at full load; weakly, the enriched cold idle worse at matched load than the warm (17/11); **10/12, the review: last of B** — the lambda controller's mean does not step when 3 goes from −14…−19 % to level (`58`: −0.49 → −0.37 %, about 3 % expected of fuel short on 3) nor through `65`'s swell. **14/12 night, an independent review: up to B2** — the swell and level states argue against a fixed fault in the wire, not against a drive that fails now and then; the injector swap cleared the injector, not its wire, its ECU output or the air round its nozzle; a single mean is little evidence against brief drop-outs of one injection | **6m, 17/11**: each injector 16.0–16.1 Ω, the supply side 0.2 Ω on every pair, flexing moved nothing — the coil and the supply cleared, cold and at rest. Left: the control wire to the ECU's pin 58 (*Kept for later*, 6n), **not worth the ECU's plug off for the idle** (the review, 10/12; the owner decides); `fuel3` (14/12 night, `plan.md`): 3 alone given +15.6 % — a 3 that mends is fuel-limited (this, or H7's local mixture). **14/12 night, B2** (*the owner's decision*): **injector 3's current against 2's on the scope, warm, running, through a swell and out of it** (`tools/injscope.py`, the LHT00SU1, a current clamp or the control wire through a divider; how it reaches 3's contact with the upper intake on is the step to plan) — a pulse that shortens, sags or drops when 3 worsens names this; the same pulse as 2's takes it off the list |
| B3 | **H13** deposits | Fits 3 by every measure: the borescope's most deposit on 3 (3 > 4 > 2 > 1), cold 4 weak beside it in that order; the clean of 9/11 took 3's swell for a day and left its floor, which a flake moved fits better than deposit regrown (SAE 2000-01-2858). **Where it came from, perhaps** (16/11): the original cover gasket leaked onto the lower joint at 3 and 4 for at least ten years (*owner*; `refuted.md` C28, *Oil soaked into the joint*); the joint renewed 17/11 and the swell as before, as a deposit laid by that oil would stay (*reasoned*). **17/11**: CARB's 2006 case — the sign of 032's idle cell, a point or two in size here. **Against**: no cleaner and not the hydrogen moved 3's swell or the grade's mean (S1, *Before and after each repair*); the deposit reads as a consequence as much as a cause; **10/12 evening** the level states weigh against the chamber's hard deposit and a stuck ring as 3's floor (both fixed) and for the deposit that moves at a seat, H1's form (S1, *What the level states tell apart*); **14/12: its slow-burn form for 3 settled against** — 3's floor flat over 14° of spark where a burn 4.5° late would have moved it 0.4 points a degree (S1, *The spark series read*; `refuted.md` C37); at a late spark the cylinders part as 2 over and 4 under, not in the deposit's order (S1, *The spark series, cylinder by cylinder*); the deposit holding a valve off, H1's dilution, stands | with H1, item 9's warm leak-down with 3 twice (*Kept for later*, 9); `plan.md` Step 3, repair A — the soak of 3's and 4's chambers and inlet ports (in the spring): 3's floor nearer zero, the swells fewer |
| B4 | **H20** coolant into 3 | Fits one cylinder at idle, where the cylinder's pressure is lowest, and the fading with load; plug 3 the cleanest of the 10/10 set (*the owner*, 4/11, weak); **10/12, the review: above H4** — steam is a diluent that leaves the mixture's mean where it is, as 3's deficit does. Against: the level holds (*owner*), no emulsion, no steam-cleaned crown in the photos; nothing in it comes and goes within a minute; 3 a little better with the warmer coolant of the fan's cycle (17/11, weak); **10/12 evening**: a weep under the coolant's steady warm pressure does not stop for 32 minutes (`58`) | the CO₂ test of the coolant (it can miss a small weep, 17/11); bubbles at the tank in the leak-down (*Kept for later*, 9); the system held at the cap's pressure and the borescope in 3 (a lead, 17/11) |

**The evidence, hypothesis by hypothesis — list A until 15/12** (the
common part, what makes every cylinder alike rougher — the small
unevenness on all four, most of `IdleHealth`'s floor and nothing 014
counts; its A ranks are history, the rank is the one list's above):

**Every cylinder has a floor of its own** (18/11, *the owner's
reading*; S1, *Every cylinder at 3's floor and in its swell*). On 3's
floor, against the mean of 1, 2 and 4: **3 −9.7, 4 −4.4, 1 +1.6,
2 +2.8 %** of a stroke, and the stroke-to-stroke scatter 3 > 4 ≈ 1 > 2
— nearly the borescope's order of deposit (3 > 4 > 2 > 1). Only 3
swells. So the floors may be **one cause on all four in different
measure** — deposit everywhere, most on 3 and 4 — or a different thing
on each; part of 1's and 4's place is the crank wheel's. *A list C for
3's floor apart from its swell was proposed and dropped* (18/11).

| rank | hypothesis | why here | what settles it |
|---|---|---|---|
| A1 | **H0** normal for this engine | A common part that no repair, day or drive has moved, and that answers only to a load, is what an engine's own scatter looks like; a fixed fault reads the same, and no healthy AQY says which. **24/12**: the load takes a third of its variance away within two seconds; whether that third is the burn's is *not known* (S1, *The electrical load*; *this said that it answers to the charge, then that it is no burn's*); **25/12**: what goes leaves no trace at the front probe, which speaks for no burn's, by elimination and not by proof. Against: 014 far above VW's 0–5 — but that is 3's, list B. Still no healthy M5.9.2 log found (17/11) | 014 on a healthy AQY, VCDS only (a capture is not obtainable) |
| A2 | **H13** deposits on all four, each in its own measure (the common part's form; *added 8/12 at the owner's question*) | **The borescope** (19–20/10): a thin layer on every crown, a crust on 4's bowl edge, 3's breaking up — ports and chambers **3 > 4 > 2 > 1**; **each cylinder's stroke-to-stroke scatter 3 > 4 ≈ 1 > 2** at every capture (S1, *Every stroke named*; `cylinders-share.csv`) and each its own floor (3 −9.7, 4 −4.4, 1 +1.6, 2 +2.8 %; 18/11) — nearly the deposit's order; nine years seldom above 3,000 rpm (*owner*), where deposit builds (*general*); the common part is the flame kernel's scatter at the lowest load, which the bottled gas's faster burn took nearly all of (9/11). **Against**: no cleaner moved it — the DFI can, Liqui Moly, two 44K Platinum tanks, the hydrogen — flat at 2.6–3.2 rpm rms since 24/9 (S1, *From the beginning*); the inlet valves' backs carry only lacquer; H0 reads the same. **13/12, weakly against the slow-burn form**: Stage Z 4's 15–22 % stronger lever left the common part where it was (S1, *What Stage Z 4 changed, measured*). **14/12, the spark series**: **the common part followed the spark** — −0.046 rpm rms a degree of advance, about +25 % from +9.8° to −4.4°: part of it the burn's timing or the edge of stability at a late spark, most of it not (S1, *The spark series read*); but the late spark roughened 4 by over a quarter, 1 by a fifth, 2 by a seventh and 3 by a twentieth — not the deposit's order, so no "for" by cylinder (S1, *The spark series, cylinder by cylinder*). Its form for 3 is B3 | `plan.md` Step 3, repair A, in the spring — reaches list A only if 1 and 2 are soaked as well as 3 and 4: then `--expect common-@H13`, the scatter's order 3 > 4 ≈ 1 > 2 kept |
| A3 | **H8** throttle and idle control | The air and the idle regulation act on all four alike, and S12's wandering speed (S20 until 25/11) dated from this throttle (*owner*; that form of S12 closed 17/12 evening, no longer felt since the throttle model's fit, D18; the hesitation after an upshift, S32, is H23's, not this throttle's). Against: 055's two fields sum to the same correction at every warm idle (27/10), so a reset or the A/C gives no more air; the advance's scatter does not go with the common part (003, 12/11); 014 does not follow 055's learnt value (`refuted.md` C19); the regulator holds through 3's swells on 18 stops (15/11) | no test left for the idle; S12's wandering speed keeps it |
| A4 | **H7** the rail's pressure | A hot rail after a hot drive fits the time of the rough start, not its one cylinder; S19 fits it. Against: the regulator answers its reference (`refuted.md` C20); a high base pressure does not fit 032's positive part load, nor a return restriction, which would pull both cells negative (S19, *re-reckoned*); the common part is the same after high revs as after none; never gauged | a rail gauge (*Kept for later*, 8u): 2.5 bar at idle, 3.0 with the regulator's hose off, 2.0 or more ten minutes after switching off (`vcds.md`) |
| A5 | **H2** a leak ahead of the converter | Widened 10/11 to the zone between the probes (the joint, the flex, the plugged boss), which gives a lean rear probe at idle but not 032 or the dips; S2, S11 and S14's air; **27/11** S17's knock on the exhaust, the flex behind the manifold suspected (*owner*; weak, a rattle is not a leak). Against: the cold tailpipe and smoke tests found nothing; the visible manifold has no soot and no holes (31/10); 032's idle cell takes fuel away, where air ahead of the front probe would add it; the front loop holds through 3's swell; the rear probe's sinking was the old probe's; cannot pick a cylinder. Untested: a crack open only hot, the part under the heat shield | none planned (the warm tailpipe test dropped 15/11, *the owner*) |
| A6 | **H18** oil past the stem seals | All four alike: worse after idling, calm after a working drive; for one valve it is the swell's second reading (S1, *The swell's shape*). **For, 17/11**: a brown liquid stood round the backs of inlet valves 2, 3 and 4 with the manifold off (*owner*) — the first direct sight of oil at the valves, though it does not pick 3; the joint new and the swell as before (`54`; `refuted.md` C28). Against: it does not grow with the time into a stop; **no blue smoke ever**, the plugs dry; 3 no worse in the first seconds after a coast-down, the deepest vacuum (17/11); **10/12 evening**: the one-valve form weaker — the vacuum and the oil's supply are steady through `58`'s 32 level minutes | the oil level on the fresh oil (*Routine*, the oil level); the plugs at `plan.md` Step 3 (8v) |
| A7 | **H22** the ECU's supply below the injectors' | **Measured 27/11**: 004 about 0.5 V under fuse 32 with every consumer on, 0.1 V with a seat heater only; **5/12, after the earth point C and the battery's clamps: the same, about 0.5 V under the battery** — not that earth's, and 032 back at −4.7 on its third drive (7/12); 004 0.4–0.5 V under the battery with no load, 0.54–0.63 V more with main beam. Not the common part: S19's idle cell and S25 — a fixed over-allowed opening delay where the ECU sees less voltage than the injectors get (*reasoned*; HP Academy, SAE 2025-36-0174), about 1–3 % of an idle pulse. Against: all four alike, not 3; whether M5.9.2 corrects from its supply pins not known; the idle calmest with the loads on; **Step 2's earth by the ECU (10/12): 004 holds at the pulls, 032 −3.1 from zero on the first drive** (as after 4/12's reset). Added last, *agreed with the owner*, 27/11 | 032's idle cell over the three drives after Step 2 (`plan.md`); the shared branch found and mended (*Kept for later*, 8af) another day |
| A8 | **H23** the ECU's throttle model against the throttle body of 2/10 (until 16/12: the air mass meter's connector or signal) | **The new meter of 24/9**: the engine is sensitive to the meter at idle through the governor's model (the old meter: b7 twice, the 0.8 Hz hunt 60 % larger, the dips doubled, the common part and 3 unmoved). Against: no flicker or drift on the bus, the same injection for all four; it cannot make 3 or the common part's scatter; 8ah (1/12) drowned its governor form in a lean misfire on all four; 8ae's renewed plug (2/12) moved neither the idle, its air nor 032. **Two states since 3/11** (*Not one night*, *What the maxima follow*): eight of sixteen drives on the original map read 13–17 % low at full throttle while the car pulls the same, **only with the throttle open** — not the wire, a damp ECU board (`refuted.md` C36), the weather, the warm-up, the plus, 8ae or the ECU's earth; G42 the outside air's in both states (`refuted.md` C35); the low state's lambda loop at full throttle adds 6–22 % — the ECU's own probe finding more air than read (10/12); on the low drives 014 counted 4.5 a minute at the warm stop against 1.4 (S3). **A wet loom** (10/12): the meter's wires sound end to end at 8y, and the remap's nine high drives on the same loom stand against it; the wet loom stays H22's. **16/12 — the two states are the ECU's cap on the load, not the meter** (*The low state is the load's cap*; `refuted.md` C38): the load field at 99.5 % through the low pulls, the altitude factor that moves the cap learnt from the meter against a throttle model and standing at 0.60–0.78 since the throttle body of 2/10 (0.99 on 24/9); the meter sound at full throttle with the cap clear; **the idle's figures not following the factor** (17–20 captures), the 4.5 against 1.4 not holding on it. Added last, *at the owner's request*, 28/11 | the meter's inlet screen, the air box's putty and the filter's fit — a look, costs nothing, **not planned** (*the owner*, 9/12: no real effect, only 014 reads differently); **`alt1`**, 16/12: VCDS 014 006 003 on an ordinary captured drive (`plan.md` Part 1); the factor's readers **traced 16/12** — the idle air the one path into the warm idle; Step 4, the plug measured from behind, **dropped 16/12** (*the owner*); 032 at the end of drives; the two throttle bodies on the bench, the original back for one drive and a recipe that holds the factor up **closed by *the owner*, 22/12** (`../proposals.md`, were C4 to C6) |

**More than one at once** (*the owner's point*, 12/10): each repair may help
only in part; a partial improvement is read as a share, not a miss.

### How the vacuum gauge is read

*General*, the classic readings; read the needle against itself. Read on
14–15/10 (H3): **steady at idle, a little higher at 2500** — no valve fault or
large leak the gauge can see.

| the needle | reading |
|---|---|
| steady at idle, rises a little at 2500 | no valve fault, no large leak |
| an occasional sharp flick at idle, gone at 2500 | the misfires themselves; names nothing |
| a regular flick every cycle | one valve that never seals |
| low and steady at idle, normal at 2500 | air in behind the throttle (H3) |
| low at idle and at 2500 alike | a late cam, or an exhaust restriction |
| a fast flutter, worse at 2500 | weak valve springs or worn guides |
| slow wandering at idle | mixture or idle control hunting (H8, H7) |

---

## The plan, the routine, and what is kept for later

**The steps by return, as a review reads them** (10/12, *the owner's
request*) **and every proposal since, in one list** (18/12):
`../proposals.md` — beside this section, not part of the plan.

**The order of work is `plan.md`**, and since 2/12 it holds only
confirmed steps (*the owner*); **the ECU's own figures on the bus are
in the ECU since 19/12** (`…-wot3-tel2`, `90`, `91`), **with the
second frame and the clearing over CAN since that evening**
(`…-wot4-tel3`, `92`–`94`, the row at 5,000 rpm back at the
original's cells), **the front probe at every conversion since
21/12** (`…-wot4-air-tel7`, `102`, `103`), **the idle's four bytes trimmed
by the ECU itself since that night** (`…-air-tel8`, `104`–`114`), **the
fuel and the spark moved over CAN since 23/12** (`…-tel9`, `120`–`130`), what
that found in the maps since 24/12 (release 11, `131`, `132`);
**the trim left running, his word of 22/12** (*Next*); **one stand after every write
for the learnt idle air** (*the owner*, 24/12); **Step 3, repair A — the cleaner soaked in 3's and 4's chambers
and inlet ports, the upper intake off — with a BG EPR oil flush, in the
spring** (*the owner*, 10/12 evening), read by a captured drive by the
protocol (Step 1 done 8/12 and read on `63`; Step 2 on `66`; Step 4
dropped 16/12). Everything below is routine or kept for later; none of
it is a step until the owner puts it into the plan. The full steps of
each item, as they stood on 2/12, are in canfuel's
[`fc201d5:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/plan.md),
under its number.

**A higher idle was tried, 12/10, and does not help**: raised to 830 rpm
(VW's procedure, login 01283), 014 kept counting and `IdleHealth` rose
slightly; put back the same day (`refuted.md` D9).

### Routine — every drive and every session

- **The display after every drive with the MFD in**: its pages
  photographed into their own album (*the owner*, 25/11 and 29/11),
  from the converter's version 3.0 the drive's page above all, with
  the knock's and the lambda's (*the owner*, 18/12 and 19/12); read in
  every cloud session (`tools/displaylog.py`). **032 comes with it
  since 19/12** — Adapt1 and Adapt2, the ECU's own cells — after every
  drive, with no VCDS.
- **`IdleHealth` and `Misfires` only in the everyday state** (blower 1,
  one seat heater on 2, the lights on; *the owner*, 8/11), at warm stops
  that come anyway (oil 95–100 °C, neutral, no throttle), with the oil
  temperature; any other state is named, and no stop is made or
  lengthened to read it; MisfAvg too whenever StartCrank shows a value.
  `Misfires` is an estimate of 014 off the bus
  ([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
  question 11); **on the ECU's images since 12/12 it reads several times
  014** (medians 7.0 against 1.5 a minute over fifteen captures, 6.7
  against 4.0 before; `captures.csv`, 18/12), so its level is not 014's
  (the converter's 3.0 shows the ECU's own count in its place, since
  19/12).
- **The engine lamp**: **flashing** — ease off at once, stop where safe,
  engine off, into the chat (the one real converter risk); **steady** —
  drive on, the memory read when VCDS is next connected or on the next
  capture's fault page (0x6B6). At any lamp the
  odometer, the tank's needle and the outside temperature into the chat,
  and 032 read before the code is cleared — off the display's page 6,
  the ignition on (8a: no freeze frame).
- **Idle as the day brings it**: minutes are fine, hours are not — tens
  of kelvin on the converter at most (S3, *What it costs the
  converter*); hours cost wear and fuel.
- **What the ECU's frame or the display carries is not asked of VCDS**
  (*the owner*, 19/12; `vcds.md`, *What VCDS is still needed for*): 032,
  020, 014's state and the misfires by cylinder, 033, 036, 202 and
  006.4 come from the capture (0x6B4 to 0x6B6 since release 10, 0x6B0
  before) and stand on the MFD between
  captures; **003, 004, 055/056 and the fault memory from the second
  frame 0x6B1, now 0x6B4 and 0x6B6** (*the owner*, 20/12: a captured drive needs no VCDS
  log; `plan.md`, *The tools off VCDS's logs*). **The engine's fault
  memory goes either way** (*the owner*, 20/12): with the USBtin in,
  read off its fault page and cleared over CAN on his word; without it — a
  write alone, the MFD in — by VCDS. **VCDS alone is for the other
  units' memories; after a write their "no communication" codes
  are left, with no question about them, and 098 is no part of a
  write** (*the owner*, 26/12; `plan.md`, *After every write*).
- **With VCDS connected**: the fault memory read and saved after every
  session, cleared by the owner by hand, never after a plain drive; **a
  code in the memory before a logged drive pauses it** until cleared or
  repaired (*the owner*, 11/11). **032 is read before any code is
  cleared** (8f; the clear resets it) — off the display's page 6 with
  the MFD in, from the frame on a capture, **by VCDS (032 and 055 for
  20 s) only with neither**. A near-stall, a rough run or the amber
  ASR lamp means a terminal not home — engine off, the plug checked, the
  memory read.
- **A captured drive**, whenever the laptop rides along: **the capture
  alone, no VCDS log** on the image in the ECU (`plan.md`, *The
  protocol after every change*); two
  or three full-throttle pulls once the oil is at 90 °C; no injector cut
  (`tools/cylscan.py` names the cylinders; *Naming the cylinder*); **"konec"** into
  the chat ends it; a stop of about five minutes when Claude asks for
  one; **"teď"** at once at a hard jerk at a crawl (S30) or a hesitation
  after an upshift, should it come back (`refuted.md` D20): only the time lets
  a capture be read at that moment.
- **Every captured drive read from the bus for the pulls and the
  reopenings**, unasked (*the owner*, 18/12): `tools/knockbus.py` (the
  knock control's retard, S4) and `tools/tipinscan.py` (the torque after
  the pedal is floored again; `refuted.md` D20).
- **The oil level about every 500 km** (6i; H18, S28): level ground, at
  least 5 minutes standing, the dipstick photographed with the odometer;
  any top-up in litres. A falling level reads oil burnt (H18) only once
  S28's leak is mended; a rising one is fuel in the oil (`refuted.md`
  C21). The readings: the top mark at 155,024 km (27/10), about 1 mm
  under on 26/11, about 2 mm under on 29/11 and 0.2 l added.

### Kept for later — by opportunity, or when a step asks for it

- **The catalyst's temperature** (*the owner*, 13/12): VCDS's reckoned
  catalyst temperature on one image of the spark series against another.
  **On this ECU only groups 034 and 046 carry it** (the label file,
  13/12), both basic settings (2,200–2,800 and 2,800–3,200 rpm), the
  ECU's modelled figure, no idle reading; so read by the owner in
  neutral at the test's speed, the same way on two images (Claude starts
  no basic setting); whether the model counts the spark is not known.
  *Reasoned*: 8 steps later the catalyst some 30–70 K warmer at idle.
- **9, by what the belt leaves** (H1, H13, H20): a CO₂ test of the
  coolant; a stethoscope on the cam cover above 3 and 4, hot, at idle
  and at about 2,400 rpm in neutral; **one garage session with the upper
  intake off, straight after a drive** — a leak-down on all four (3
  twice, two turns apart, at the tester's lowest pressure first, 14/12
  night; the engine switched off in a swell, *agreed with the owner*,
  12/11), a warm compression test, and VW's tappet check under the cam
  cover; a generic OBD-II read (modes 02 and 06) after a stored P030x.
  Further off: a running in-cylinder pressure trace on 3, and the
  secondary ignition lead by lead. **No head off** (*the owner*, 4/11,
  leaning): a seat named by the leak-down most likely closes S1 as
  acceptable, cause known.
- **8af, the ECU's supply branch** (S25, H22; *the owner*, 27/11): every
  consumer on, the black lead on the battery's plus, fuses 12, 9, 25,
  26, 20, 21, 28, 10, 29 and 32 mapped; on the minus, bare metal on the
  body and the block; the flicker fuse against fuse with the LHT00SU1
  (GND on 32's pad, 1ACH on 10's then 29's, 10 kΩ in each lead, nothing
  else joining the laptop to the car). Why: 2c (27/11) put 10 and 29
  0.3–0.4 V under 32, the fuse holder at 20–40 mV, so the loss lies in a
  feed the ECU's fuses share with the lights (S25). **The owner's
  intention**, no date, **narrowed 8/12 evening**: perhaps only **two
  cables made by himself — alternator to battery, and battery to the
  cabin's fuse box**, 25 mm² copper, crimped rings, the existing fuse
  holder (`1C0 937 549 A`) kept (any loss lies after it); read before
  and after with every consumer on, main beam included: alternator B+
  to battery plus, battery plus to the cabin box's feed and to fuses 10
  and 29; then 2c again and a captured drive; its prediction, written
  27/11: `--expect a032_idle_after+@H22 grade=@H22 b7=@H22`.
- **8u, the fuel pressure** (H7; *the owner*, 15/11): a gauge with a
  shut-off tap at the rail's supply joint; from the cold start to the
  fan, three warm minutes untouched, the regulator's hose off and on, a
  blip, and engine off at once, after one minute and after ten. VW: 2.5
  bar at idle, 3.0 with the hose off, 2.0 or more ten minutes after
  switching off (`vcds.md`).
- **8v, the plugs at their next change** (H18): the four old ones
  photographed close on their firing ends in firing order, plug 3 beside
  the others — **rides with `plan.md` Step 3** (10/12 evening).
- **8w, field 4's knock window — cylinder 2's by the code** (S4, S5, H5;
  *the owner*, 15/11): **G61's** connector looked into and its bolt
  torqued to VW's figure (by the code field 4 is on G61 with cylinder 1).
  *Its second part, 020 with 014 through a warm stop, left 17/12: 020
  reads nothing under the load gate, and the field is not cylinder 4's.*
  Its exhaust part (S17) was asked of the garage at Step 1, which found
  nothing else (8/12).
- **8ag, the breather test** (`lambda-adaptation.md` M1; *the owner*,
  28/11): after a short cold drive, warm, VCDS 001 and 032 logging, the
  breather hose's cuff off the intake hose behind the meter (the port
  closed, the hose's end open in the bay), a minute each way, twice;
  whether the hose's end smells of fuel. Never on the day of another
  change.
- **6n, the injector circuits to the ECU** (H4): the ECU's 80-pin plug
  off (032 and 055 read first), contact 2 of each injector's connector
  to pins 73 (1), 80 (2), 58 (3) and 65 (4) through one extension lead
  whose own resistance is taken off — three alike and one higher names
  the joint; the probes' wires to the ECU the same time. **10/12, the
  review**: the mixture does not move with 3's deficit, so for the idle
  this reads nothing that could explain 3 (`../proposals.md`, A7).
- **6r, the scope on G28 and G40** (H4; *the owner*, 17/11): the cam's
  phase against the crank's wheel, 30 s of warm idle — a reading of the
  belt renewed 8/12 only (`refuted.md` C34); the LHT00SU1 under sigrok
  through the breadboard divider (ratio 10.94), run by
  `tools/injscope.py`. Injector 3 against 4 on the scope dropped 26/11
  night (3's contact 2 not reached with the upper intake on). **Widened
  as a proposal, 18/12** (`../proposals.md`, A1): every tooth of G28
  timed through a warm stop on a sound card — 3's compression against
  its burn.
- **6s, the valves' carbon, GM's way** — moved into `plan.md` as Step 3
  (*the owner*, 8/12 evening), then **replaced there by repair A**, the
  soak through the plug holes and the runners with the upper intake off
  (*the owner*, 10/12 evening; `../proposals.md`); GM's drawing-in through a
  vacuum hose is no longer planned.
- **7, the high-voltage side in the dark** (H4; `refuted.md` C24), only
  if Claude asks: a damp evening, a warm idle, the lights off, the leads
  and the coil watched for a glow, then a fine mist one lead at a time.
- **8e's checks when the car is next up** (H2; `refuted.md` C26): both
  probes' harness followed towards the ECU and every earth point met on
  the way (tight, clean, photographed); whether either new probe turns
  further at its fitting effort; if P0137 returns, the signal wire for
  continuity and a leak to earth with the plug off. **Nothing sprayed or
  greased into either probe's connector, and the probe's own lead never
  sealed airtight**: the probe takes its reference air along it
  (`refuted.md` D13).
