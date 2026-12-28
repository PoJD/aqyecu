# Engine health — the planned fixes, in order

**Part 1 is what to do, in order, with no explanation.** It is what goes
to the car. **Part 2 is why, and how the results are read.** Keep it that
way (*owner's decision, 8/10/2026*). An instruction goes in Part 1 and its
reason in Part 2, never mixed. Why each step exists at all lives in
`open.md`, what it rests on in `evidence.md`; what was done lives in `vehicle-history.md` and `idle-log.md`.
**A step that is done is removed from both parts in the commit that
records it**, and the file is deleted when it is empty.

**Only confirmed steps** (*the owner*, 2/12/2026): the routine of every
drive and every VCDS session, and every test kept "by opportunity" or
"one day", live in `open.md`, *The plan, the routine, and what is kept for later*.
The plan as it stood before that, every item with its full steps:
canfuel's [`fc201d5:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/plan.md); before the condensing of
20/10, canfuel's [`d327332:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/d327332/docs/engine-health/plan.md).

**Done and gone from this file** (19/12/2026): every image from Stage Z
to `…-wot4-tel3` — the spark series, `ecu7`–`ecu9`, the fuel factor
series (`fuel3` to `fuel34b`), the lambda loop's swing, the throttle
model's fit, misfire detection's load gate, the spark at the top —
and the captured drives with nothing changed (`first1`–`first3`). Their
reasons, predictions and readings stand in this file as it was at
[`27bb6c3`](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/plan.md);
what they did is in `idle-log.md` and `ecu/README.md`, what they said
of the cylinders in `evidence.md`. `…-wot4-tel3` (`wot4`'s row at 5,000 rpm,
the second frame, the clearing over CAN; `92`–`94`), its fault made on
purpose and its reading: this file at [`plan.md` at 2518fc7](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md).
`…-wot4-tel4` (one byte of the second frame, the spark VCDS shows at a
standing idle; `96`, 003.4 agreeing as predicted), its reasons and
predictions: this file at [`ae227e4`](https://github.com/PoJD/aqyecu/blob/ae227e4/docs/engine-health/plan.md),
*`tel4` — why*. **`cyl2860`** (the fuel factor a map for each cylinder,
written and driven 20/12; `97`, every level the way predicted, none
past a drive's noise — `idle-log.md`, `evidence.md` S1, *`cyl2860` read*),
its reasons and prediction: this file at
[`b5fae0d`](https://github.com/PoJD/aqyecu/blob/b5fae0d/docs/engine-health/plan.md),
*`cyl2860` — why*. **C18, the idle's four bytes trimmed by the ECU
(`…-air-tel8`, release 6), and C14's evening, the bytes in four sets**
(both done in one evening, 21–22/12; `104`–`114`), their steps, reasons
and predictions: this file at [`20ea56a`](https://github.com/PoJD/aqyecu/blob/20ea56a/docs/engine-health/plan.md); what
they gave is `evidence.md` S1, *The trim on the car*, *One contrast at a
time*, and `idle-log.md`. "020 with the pulls at about 20 °C" and `calm1`
left the plan the same evening, on the owner's word. **Release 7**
(`…-air-target-closed-tel8`: the released pedal's spark at the main
map's, the trim's target for 1 and 3; written and driven 22/12 night,
`115`), its steps, reasons and predictions: this file at
[`0b529d9`](https://github.com/PoJD/aqyecu/blob/0b529d9/docs/engine-health/plan.md);
what it gave is `refuted.md` D19, *Release 7 read*, `evidence.md` S1, *The trim with its
target*, and *After a change*, below. **Release 9**
(`…-air-target-closed-cut-tel8`: the overrun's fuel cut held to a pedal
let go; written and driven 23/12 night, `116`), its steps, reasons and
predictions: this file at [`b07af0d`](https://github.com/PoJD/aqyecu/blob/b07af0d/docs/engine-health/plan.md);
what it gave is `refuted.md` D19, *Release 9 read*. **Release 10**
(`…-cut-cap-tel9`: the load's cap at the top row, the frames made anew, the
spark and the fuel moved over CAN; written 23/12 evening, `117`–`120`) **and
the search over CAN** (the fuel at part throttle found and kept, the spark at
full throttle found and not kept; the night of 23–24/12, `121`–`130`), their
steps, reasons and predictions: this file at
[`15309f1`](https://github.com/PoJD/aqyecu/blob/15309f1/docs/engine-health/plan.md);
what they gave is `refuted.md` D20, D21, *The mixture by cylinder
off the idle*, *The spark over CAN*, and *After a change*, below. **Release 11**
(written 24/12, 03:38; `131`, `132`), the steps of its write and its check: this
file at [`89066d9`](https://github.com/PoJD/aqyecu/blob/89066d9/docs/engine-health/plan.md).
**Release 12's write** (25/12, about 03:14; `133`–`135`): the write, the check before
the first start, the way back proved, the stand after the write, the wheel's check and
the two laws against each other in one stop, step by step: this file at
[`c28ec5a`](https://github.com/PoJD/aqyecu/blob/c28ec5a/docs/engine-health/plan.md),
*Next*; what they gave is `evidence.md` S1, *The last tooth read on the car*, and *Release
12*, below. **Its drive by the protocol and the injection's end ten and thirty teeth
earlier** (25/12 late night; `136`–`138`): this file at
[`ffaa0cd`](https://github.com/PoJD/aqyecu/blob/ffaa0cd/docs/engine-health/plan.md),
*Next*; what they gave is `evidence.md` S1, *The protocol's stop on release 12*, `refuted.md` D21,
*Release 12's drive*. **Release 13's write, its requests tried before the first start, its
drive by the protocol and the two orders of its idle** — the image's own against `tooth48`,
which was *the injection's end thirty teeth earlier once more*, and the front probe's
threshold at 550 mV (26/12 evening; `139`–`142`): the steps, and why the injection's end
was tried and how it was to be read, in this file at
[`3db2030`](https://github.com/PoJD/aqyecu/blob/3db2030/docs/engine-health/plan.md),
*Next*, *Then — release 13 written*, *The injection's end*; what they gave is `evidence.md` S1,
*Release 13's stop*, *The injection's end closed*, *The probe's threshold tried*, `refuted.md` D21,
*Release 13's drive*, and *Release 13*, below. **Release 14's write, the freeze frame
filed on purpose, its first drive and the earlier injection tried in cool air** (27/12
night; `143`–`145`): the steps, and why the order in cool air was made and how it was to
be read, in this file at
[`6ff702b`](https://github.com/PoJD/aqyecu/blob/6ff702b/docs/engine-health/plan.md),
*Next*, *Then*, *The earlier injection in cool air*; what they gave is `evidence.md` S1,
*Release 14's stops*, `refuted.md` D21, *Release 14's drive*, and *Release 14*, below.
**Release 15's write and its first drive** (28/12 night; `146`): the seven steps in
this file at
[`b2fe3e9`](https://github.com/PoJD/aqyecu/blob/b2fe3e9/docs/engine-health/plan.md),
*Next*; what they gave is `evidence.md` S1, *Release 15's stops*, and *Release 15*,
below, *Read*.

**The converter's 7.5, 8.0 and 9.0**, flashed and checked on the display by the owner
(25/12/2026), their reasons and what was to be seen: this file at
[`plan.md` at 5e59867](https://github.com/PoJD/aqyecu/blob/5e59867/docs/engine-health/plan.md).
**The converter's 9.1** (flashed 26/12/2026), **checked in the car by the owner
27/12/2026** — its pages, the parking brake's gesture and the brake pedal's, all in
order; Learn 2222 and CylConfig 8158 photographed after the night's drive: its six
steps in this file at
[`c58c436`](https://github.com/PoJD/aqyecu/blob/c58c436/docs/engine-health/plan.md),
*Next*. Its last, the two listening lines that hold the ECU to "nothing kept", is in
*Next*'s step 7 now.

---

# Part 1 — what to do

## Next — release 15's third warm stop

With the next captured drive, no session of its own: **a warm stop of 25 minutes**,
nothing touched, the A/C off, the loads as every day; every line at the car with
`--release 15`. `firstlook.py` is not run again: no write came between.

## 1. The tools — a cloud session, no car

*The owner*, 28/12/2026: beside the network's step, which is done (`lab/README.md`,
*Step 7*; its answer under *Release 16*, Part 2). All but F2 (step 2's); the converter
waits. In this order, one commit each,
the text of each in Part 2:
**F23** with **F10**, **F9**, **F20**, **F16**, **F21**, **F11**, **F14**.
**This session leaves `lab/` alone** and pulls `main` before it pushes.

## 2. Release 16 — built in the cloud, then written, F2 and the pulls

*The owner*, 28/12/2026. Not built yet; **the network has answered (28/12; Part 2,
*Release 16*, C69) and the image waits for his word on that answer**.
1. **In the cloud**: the image on release 15 with **C71 B** (the lambda controller put
   back to nought as the plate opens wide after a lift), **C68** (the trim waiting out
   an arrival) and **of C69 what he decides**. **Put to him, with the answer** (Part 2):
   - **the fuel at full throttle**: none in the image — the recordings do not hold
     that it levels the cylinders' knock — or measured first over CAN on cylinder 2
     alone;
   - **the spark through the pull**: left as it is, or the full-load cells at 4,000 to
     4,600 rpm two steps earlier, the one stretch the counts show room in; the rows at
     6,200 and 6,520 rpm left, or one step given back;
   - **a spark of each cylinder's own** (`../proposals.md`, C72): not in this image
     unless he names it.

   No recipe is stored before his word on each. Then the desk's tests, `preflash.py`,
   the changelog and `--expect`.
2. **The write**: as every write (*After every write*; release 15's SHA-256 above is
   the way back). `firstlook.py --release 16` on its own capture, to GO.
3. **F2 straight after it**, the ignition on, **the engine not started**, nothing
   touched, one after another:
   ```
   python tools/usbtin_capture.py --seconds 60 --out f2-none_z1.txt
   python tools/usbtin_capture.py --seconds 60 --out f2-kept_z1.txt --filter kept
   python tools/usbtin_capture.py --seconds 60 --out f2-split_z1.txt --filter split
   ```
   The three files go up with the drive's. "The filter did not take": go on without.
4. **The drive's capture started, unfiltered, then the engine.** `firstlook.py --idle`
   on the first idle. The drive to *The first stand of a drive*'s GO, the stand of
   *After every write*.
5. **The pulls**: three to five at full throttle in 3rd or 4th to about 6,000 rpm and
   past it where the road allows, long ones in 5th, **and at least three quick shifts
   from 4th to 5th at high revs, the pedal off for under a second**.
6. **The warm stop of 25 minutes** only if release 15's third is still owed: the idle
   is release 15's but for the trim's first window. C68 is read on every stop of the
   drive: the four in the first two minutes after the car stands.

## After the clearing of 28/12 — the converter's test

The fault memory was cleared the night of 28/12 (P0422; the pedal's gesture), so every
test of the ECU's runs anew.
1. **Fault on the display's page 7 after each of the next drives**, said to the
   session with what the drive was: about how long, and whether a long idle came
   before the driving.
2. On a captured drive: `python tools/catscan.py CAPTURE` — when the converter's test
   reported, the seconds in its window and the rear probe there.

## The first stand of a drive — the oil at 90 °C, band 1, the converter's test

*The owner*, 28/12/2026. **No stand of a captured drive begins before all three hold**
— the stand of *After every write* and the protocol's warm stop alike:
1. **The oil at 90 °C and over** — the oil, not the coolant: from a cold start some
   fifteen to twenty minutes of driving.
2. **The crank wheel's band 1 learnt** — a write leaves it not learnt, and the ECU
   counts no misfire until it is; lifts of the pedal in gear, the engine falling
   through 2,500 to 1,500 rpm, teach it.
3. **The converter's test reported** (*The converter's test before a long idle*,
   below).

**The live page says when**: in its header "1. stání ČEKAT" with what is still
missing — the oil, band 1, the converter's test with the seconds it has had —, then
"MŮŽEŠ" and a green bar; beside Learn and no digit of it. The session puts the GO
into its panel line. **With no page running**: `python tools/standready.py CAPTURE
--lang cs` on the capture as it is written, every few minutes from the start of the
driving, and one line to him at the GO.
**Without a capture**: twenty minutes of ordinary driving first, after a write, a
clearing of the fault memory or a reset alike (*the owner*, 28/12: nothing of it
goes into the converter or its display).

## The converter's test before a long idle

*The owner*, 28/12/2026. **After a write of the ECU or a clearing of its fault memory,
no long standing idle before the converter's test has reported** — neither the stand
of *After every write* nor the protocol's warm stop.
1. **What brings it**: ordinary driving at a steady middle pedal in 3rd to 5th, 1,700
   to 3,200 rpm — two to four minutes of it in sum. On the drives on file it came 4 to
   22 minutes after the start.
2. **On a captured drive the live page says when**, in one line with the oil and
   band 1 (`standready.py`'s rule; *The first stand of a drive*, above). `python
   tools/catscan.py CAPTURE --now` is the test's part of that line alone, with the
   seconds it has had in its window.
3. **Without a capture**: twenty minutes of ordinary driving first.

## The ribbed belt's tensioner, filmed — at any warm standing idle, the phone alone

The MFD stays in, no laptop.
1. The engine warm (coolant 90 °C and over), neutral, the parking brake on, the
   bonnet open. **Every load off**: the A/C, the lights, the blower, the rear
   window heater, the seat heaters, the radio.
2. The phone in slow motion (120 or 240 frames a second), leaned on something
   firm, a torch on the place; **in the picture the tensioner's arm and a piece of
   the belt beside it** — if the arm is not to be seen from above, the belt's
   longest free run. Hands, sleeves and the phone's strap clear of the belts and
   of the radiator fan.
3. The radiator fan let run and stop once, then the film started: **fifteen
   seconds with every load off**; if the fan comes in meanwhile, again after it.
4. **The film running on and the phone not moved: the lights and the rear
   window's heating switched on together by hand and off again, five times**,
   at a steady count, about five seconds on and five off, **each switching
   said aloud as it is made** ("on", "off"): the film has no other mark of
   when.
5. Fifteen seconds more with every load off, then the film stopped.
6. The engine off: **one photograph of the alternator's pulley, its front**, as far
   as the phone reaches.
7. The film and the photograph into the album, and said to the session.

## The trim — left running

**The owner's word, 22/12: the trim stays on**, since release 7 with a
target of their own for cylinders 1 and 3 (release 15: for 1, 2 and 3, by the ECU's
counts). The way to B held, should he want it later: the ignition
on, the engine stopped, two seconds' wait, **the brake pressed three times
within seven seconds**, released between; **Learn goes from 222 to 212** (from the
converter's 9.0 on from 2222 to 2212) and
CylConfig reads 5555. The same again is the way back to the trim (both
tried in the car, 22/12). By the laptop, on his word: `python
tools/ecufuel.py --release 15 --fix --confirm --persistent --out
<downloads>/ecufuel-fix.txt`; the way back `--restore`.

## Between the sessions — the image in the ECU

`cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-tel9`,
**release 15** (written 28/12, 00:55–01:11, SHA-256 `14a6bda0…1395`; read on `146`):
release 14 with the trim's target by the ECU's counts — cylinder 1 at −0.4 of a unit,
2 at −0.2, 3 at −0.1, 4 at nought. Release 14's the rest: the trim's centre — the
image's own four — at 1=129 2=127 3=138 4=130; the released pedal's spark given back in
warm intake air; the spark 6° earlier at a light load; the trim's window held to a
check and dropped where the idle's setting changes; the ECU's freeze frames on the
fault page. **The idle at `tooth48+early30`** by itself, as release 13's.
**The correction over CAN at nought**; nothing is kept in it. **No setting of the idle
kept**: the image's own is in force. The front probe's threshold (`rich500`,
`rich550`) is off and not kept.
**The trim running**: every warm standing idle moves the four, at most six steps from
the image's own and no byte past 124 to 140; 0x6B2 says which.
**Every line at the car carries `--release 15`.**
**The way back**:
- **Release 12's idle at once, without a write** (each request on the owner's word):
  `python tools/ecutry.py --stand tooth48 --confirm --persistent --release 15`, with the
  engine running `--running` besides; **release 11's idle**: `--stand 0` the same way;
  kept for every later start until another STAND, a RESTORE, a write or the battery off.
  **The image's own again**: `python tools/ecutry.py --restore --confirm --persistent
  --release 15`. **Without a laptop, on the converter's 9.1** (flashed 26/12; its
  gestures tried in the car 27/12, *the owner*: in order) **the parking brake's gesture is "off" and
  "the image's own"**.
  **If a kept setting is lost by itself, the image's own is back by itself**, and the bus
  says so (`ecutry.py --expect tooth48+early30 --release 15`). **Before any work on the
  crank's sensor or its sender wheel the idle goes to 0** by a STAND, and `python
  tools/abtest.py CAPTURE --wheel` says RIGHT on a warm idle after it before the RESTORE.
- **An earlier release by a write**, the converter as it is (9.1 is right on each): its
  own recipe, `preflash.py --verdict` *may be written*, every line then with its own
  `--release` — **release 14** (the trim's target back at 1 and 3 at −0.3), SHA-256
  `3c219aa27503281a3564a8085e6b4c0798d42be705212c21774a5a7f6db47c3e`;
  **release 13** (`cylh-…-wot6-…-tooth-early-vent-tel9`),
  `19f75bf9dfdf72603f5d745ed1429bb5dbb40d5d10ccacd63a50d120b1743ce9`; **release 12**
  (`cylg-…-wot5-…-tooth-vent-tel9`),
  `1adba47d3248e893cbc3d7d43b5484fa47598bbbca4eecc579705bdf45f7be3f`.
- **The law off and no request taken** (`firstlook.py`, `ecutry.py`: the idle at 0, the
  request refused, though nobody asked for 0): the battery off for a minute.
Refused, not taken in or no answer to a request: nothing more sent that
day.
1. **The MFD back in, the converter on 9.1** (flashed
   26/12, canfuel's `changelog.md`; the
   MFD's file is 9.0's and stays; checked in the car 27/12): CylConfig and Learn kept through
   a step of the trim, Knocks counting the ECU's steps; **DrvMisf (page
   4) is now every misfire of the whole drive, and the misfires a minute
   of warm idle, DrvMisf until then, are DrvMisfIdle (page 7)** — the
   one written as `--drv-misf-idle`; **1 and 3 resting
   about 0.3 under 2 and 4 on page 3 is the trim's target met, not a
   fault** — on release 15 the four rest at about −0.2 / 0 / +0.1 / +0.2; **under `tooth48` Rough1–4 scatter a fifth more and DrvMisfIdle is
   no lower for a calmer idle** (*Release 12*, Part 2): the idle is read on
   IdleHealth and DrvHealth; after each
   drive its pages photographed into the display's album, as before —
   **CylConfig on page 3 and Learn on page 4** (what the trim has done:
   5555 is the image's own four, each digit a cylinder's step from it; this line had both on
   page 4 until the photographs of 22/12), **Knocks (page 5) and DrvRetard
   (page 7) read with each drive** (`displaylog.py add`): cylinder 2's
   knock at part throttle, new on `103` and not back on `109`, watched
   there — **Knocks 7 on each of 22/12's two daylight drives, none in
   the first's one pull, the second without a pull (*the owner*), the
   cylinder not shown** (`refuted.md` D21) — and the knock in warm
   air (*the owner*, 21/12: the knock watched on the MFD).
2. The fault memory read at each session — on a capture its fault
   page (0x6B6), else by VCDS; **any P0301–P0304 said to him at once,
   the lamp lit or not**; on a capture the
   cylinders are the ECU's own (0x6B4), on the display the converter's.
3. **Every captured drive keeps the four frames** (`grep -E
   '^(#|t(1A0|280|288|320|420|480|520|6B2|6B4|6B5|6B6))'`), and is read by
   `tools/aftercapture.py`.

## Step 3 — repair A: the cleaner soaked in 3's and 4's chambers and inlet ports, the upper intake off

**In the spring** (*the owner*, 10/12), **the oil flushed
with BG EPR the same day**; half a day for each cylinder soaked. The
cleaner's label wins on the product's own limits.
1. **Before**: 032 and 055 for 20 s, cold.
2. A drive of 20 minutes or more; then, the engine still warm, **the
   upper intake off** at once, the runners' mouths covered.
3. **The injectors' connectors and the coil's plug unplugged**.
4. **The plugs out in firing order and photographed** close on their
   firing ends, plug 3 beside the others; the holes covered.
5. **Cylinder 3**: the crank turned by hand, the engine's way, at the
   crank bolt — **never backwards** — until 3's piston is at the top
   **on compression**: a finger on 3's plug hole feels the air pushed
   out, then a wooden skewer in the hole rises to its highest.
   - **The chamber**: the cleaner poured through 3's plug hole **until
     it stands at the plug's thread** (about 50 ml); the amount noted.
   - After the first interval, the amount needed to top it back up to
     the thread noted, and **whether any has come out into 3's inlet
     port**.
   - **The inlet port**: then the cleaner poured down runner 3 onto the
     closed inlet valve, **only until it covers the valve's back**.
   - **Left for the label's time**, the chamber topped up to the thread
     and each top-up noted.
   - **Out**: the port and the chamber drawn empty with a syringe and a
     hose, **each round into a clear jar of its own**, labelled, and
     photographed against white paper.
   - **Again** while what comes out is visibly darker than the fresh
     cleaner, at most four rounds a cylinder.
6. **Cylinder 4 the same way**, its piston at the top on compression
   (half a turn of the crank on from 3's, the engine's way), **only once
   3 is drawn empty**.
7. **Cylinders 1 and 2 the same way only if the day allows**, each a
   round of its own; never two cylinders filled at once.
8. **At the very end, before anything is started**: every plug still
   out, **2–3 ml of engine oil into each soaked cylinder**, rags over
   the holes, the crank turned two turns by hand — if it stops hard,
   liquid is left: drawn out again, never forced — then the starter
   for a few seconds, the injectors and the coil still unplugged,
   goggles on. **No liquid may be left in a cylinder.**
9. The plugs in, the connectors on, **the upper intake on with a new
   gasket**.
10. Started (smoke is expected), idled two minutes, then **a brisk
    drive of 20 minutes or more**, the revs used.
11. **The oil flushed with BG EPR and changed, as on 26/10**: two cans,
    each run 30 minutes at about 1,250 rpm, drained hot, a Bosch filter
    between; then the VW filter, a new VW drain plug at about 30 Nm and
    the oil, about 4 l.
12. **055 and the fault memory** (`--groups 032 055 --seconds 20`): 055
    outside ±1.50 g/s → a warm standing idle, nothing touched, until it
    is back inside (26/10: about 13 minutes); the codes cleared only
    after that reading.
13. **A captured drive by the protocol** (below), another day.
14. The top-ups, the plugs' photographs and the jars' photographs into
    the chat.

## After every write — the first ignition left alone, then one stand, the accelerator touched five times

*The owner*, 26/12/2026. **At the first ignition-on after a write** — the
ignition off, the cable out at once, the ignition left off for at least a minute
(*the owner*, 27/12/2026: the cable does not wait for the minute), the ignition on:
- **the accelerator is not touched and the engine is not started until the
  throttle's positioner has stopped buzzing**: some 20 s, a click at its end.
  `firstlook.py`'s press of the accelerator comes after it;
- **no 098**: VCDS is not needed for the throttle after a write;
- **the instruments' and the gateway's "no communication" entries are left**.

*The owner*, 24/12/2026. After every write of the ECU, **once the drive's first stand
may begin** (*The first stand of a drive*, above: the oil at 90 °C, band 1 learnt, the
converter's test reported — *the owner*, 28/12/2026; from 24/12 to then it was made
on the first warm coolant).
1. The car standing, neutral, the parking brake on; **the everyday state, the A/C
   off**.
2. **About five minutes at the idle, and in them the accelerator touched to
   about 1,700 rpm five times, 45 s apart**, let go at once each time.
3. **A touch too light to open the throttle for the ECU does nothing**: the
   engine speed has to rise to about 1,700 rpm.
4. The protocol's warm stop of 25 minutes is not this stand: where the
   change's step holds one, it begins after the last touch at the earliest,
   nothing touched in it.

## The protocol after every change

One captured drive, the laptop session (*the owner*, 29/11). **What it
holds goes by what the change can move** (*the owner*, 19/12); the
change's own step says which.
1. **Before, cold, before the start** — before a write, before the
   black cable goes in:
   - **032**: with the MFD in the car he reads Adapt1 and Adapt2 off
     its page 6, the ignition on, and says them; then the converter
     out. **Without the MFD**: VCDS 032 and 055 for 20 s, as before —
     left out when the image sends the ECU's frame and nothing is
     written that day (the capture's first frames carry 032).
   - **The fault memory**: before a write by VCDS, or with the USBtin
     in by `ecuclear.py` listening (the image in the ECU sends its fault page;
     *the owner*, 20/12: whichever is plugged in); on a captured drive
     alone the capture's first fault page (0x6B6; 0x6B1 to release 9) is it.
2. The USBtin capture from before the ignition, **no VCDS log** on an
   image with both frames (`…-tel3` to `…-tel8`) or the new ones
   (`…-tel9`, the image in the ECU)
   unless the step names groups. On an image with 0x6B0 alone: 003,
   014 003 on a drive read on the idle; without the frame: 014 001
   003.
3. A drive of at least 20 minutes to oil 90 °C, **before the drive's first
   stand of any kind** (*The first stand of a drive*, above: the oil at
   90 °C, band 1 learnt, the converter's test reported — the live page
   says when, `standready.py`'s GO). **After a write the stand of *After every
   write*, above, comes then**, before any stop that is read.
4. **A change that can move the pulls**: a motorway stretch and
   **three to five full-throttle pulls in 3rd or 4th** to about
   5,500 rpm, where it is safe.
5. **A change that can move the idle**: **a warm stop of at least 25
   minutes** in the everyday state, the A/C off, the parking brake on,
   nothing touched; on an image to `…-tel2` **055 for 20 s** at its
   end.
6. **A change that can move both, or whose reach is not known — a
   repair, a part**: both.
7. The fault memory at the end: the capture's last fault page on an
   image from `…-tel3` on; else by VCDS, and on an image without the frame
   032 and 055 for 20 s before it.

---

# Part 2 — why, and how it is read

## The rule — the owner's decision, 27/9/2026, amended 18/10/2026

**The idle comes first**: the unsettled idle (S1) and the misfires 014
counts at idle (S3). **Fix, then look**: each step is a repair, and the
only readings taken are the ones that decide the next step. **Idle
solved → stop and record** (`open.md`, *When S3 closes*; S1 closes with
it since 26/11 night; each drive with the air mass meter's state beside
it, from a few pulls, *the owner*, 9/12). `evidence.md`'s tests are reference, **not a to-do
list**; what goes into this plan is the owner's choice. Run the engine
as the day needs it: the idle's misfires heat the converter by tens of
kelvin at most (`evidence.md` S3, *What it costs the converter*).

## The ribbed belt's tensioner, filmed — why, and how it is read

In the plan on the owner's word (24/12). **Any electrical load takes a third of the
variance of a stroke away within two seconds, and it is back half a second after
the load goes off**, on all four cylinders alike, and nothing of the ECU's was
found to do it (`evidence.md` S1, *The electrical load*; *this said within a second*).
**Read again 25/12**: it is real motion, not the charge and not the spark, and
what goes leaves no trace at the front probe — by elimination, not by proof, a
torque that is no burn's and goes with the alternator's load. The
first suspect is the ribbed belt's drive, handing the rotor's swinging on to the
crank while the alternator is lightly loaded (*reasoned*, and *modelled* on a crank
with an elastic belt; *this said that it is what fits*: a cylinder that does not
fire gains a quarter of what a firing one does, which speaks against it). The belt
and the alternator are of 8/12 and the step was there before them as it is since:
if it is the drive, neither of the old ones was it, and **the belt's tensioner,
which was not renewed** (`vehicle-history.md`), is what is left to look at. A film
costs nothing and can speak for that or against it; nothing on the car is changed by
it, so no drive follows.
**On release 13 the load's part is most of what is left** (27/12 night, `140`–`142`):
`IdleHealth` 23.6 with the fan off and 15.4 with it on, the ECU's misfires 1.04 and
0.22 a minute (`evidence.md` S3, *What is left at the idle on release 13*) — the film
bears on S3's count now, and not on the idle's grade alone.

- **Slow motion**, because the engine fires 26 times a second at this idle: at 30
  frames a second a shiver of that rate shows as a slow sway or as nothing.
- **The lights and the rear window's heating switched by hand five times while the
  film runs, the phone not moved** (25/12; *this had the lights, the blower on 4 and
  the rear window heater on once, fifteen seconds, between two stretches with them
  off*): the film is held to itself five times over — how much this tensioner's arm
  may move is not on record —, and the moment of each switching is in it. The calm
  comes 1.5 to 2 s after a load comes on and is gone half a second after it goes
  off, so five seconds each way are enough; the lights alone take 10 to 14 points
  (`evidence.md` S1, *The electrical load*). **At a steady count**, since nothing in the picture shows the
  switch: the switchings are found in the film by their rhythm — **and each is said
  aloud** (27/12, after the audit's A022.1: a mark of the switching that is not the
  engine's own answer), so that the film's sound dates it and the rhythm only checks it. **The radiator
  fan's run waited out**, being a load itself, 18 to 20 s in every 75 to 110.
- **The alternator's pulley**: whether it has a freewheel is not on record, and a
  plastic cap on its front shows one (*general*). With a freewheel that works the
  model has no such step, so it would speak against the drive.
- **How it is read**, written down before the film: the arm's movement picture by
  picture at the firings' rate and at the crank's, 26 and 13 a second, on against
  off, at each of the five switchings.
  - *The arm rocks, by millimetres, with the loads off and stands within a second
    or two of their coming on, each time*: **the tensioner or the belt's slack** —
    that form of the drive is what the load calms. What follows is a proposal
    (`../proposals.md` A8), on his word.
  - *No change* — still throughout, or alive throughout alike: **only the
    tensioner is cleared**. The alternator's pulley and its own output are not,
    and what the load does stays *not known* (*this said a still arm speaks
    against the drive, and an arm alive throughout for a loose tensioner
    perhaps*).

## The trim, kept or switched off — why

*Written on release 6's one stop; with the target of release 7 the
stop of `115` has 3 at 136 or 137, never at its reach, and 1's and 3's
weak strokes under `108`'s (`evidence.md` S1, *The trim with its target*):
nothing asks for FIX now. The night of 23–24/12 had 1 at its reach for
thirteen minutes of `130`'s sixteen: replayed, the reach is narrow on that
side because the centre stands beside what the engine asks for (S1, *The trim
on release 10*): release 11 moves the centre.*

**What the evening gave** (`108` against `107`, `109`, `114`; `evidence.md`
S1, *The trim on the car*, *Weak strokes by the cylinder's own byte*):
the ECU's roughness of the four levelled as predicted; the spread by the
camshaft's mark no smaller than on B; 3 at its reach, 134, for a quarter
of an hour — **the miss written down before it** ("a byte at its reach
for ten minutes together — then the fit's line does not carry to a trim
that runs, and a SAVE of B takes it out"); 3's weak strokes 4.2 a
thousand for B's 1.6.
- **For FIX** (*Claude's proposal*): the written rule says so; the weak
  strokes and the misfires follow each cylinder's own fuel, and the trim
  takes it off 3. It costs nothing and goes back by a RESTORE.
- **For leaving it**: the four's weak strokes together are about as on B
  (3.5 against 2.8), the grade was among the evening's calmer (37.6), and it is
  one stop: by `changecheck.py` every figure lies inside what two drives
  differ by.
- **Not decided by it**: a trim on another signal than the mean
  roughness — the count of weak evaluations by cylinder, or a reach held
  closer on 3 — would be a new image and is no step
  (`../proposals.md`, C22).

## The ECU's own frame, 0x6B0 — why it is read

*Since release 10 (23/12) its cells come on 0x6B4, 0x6B5 and 0x6B6
(`../../ecu/frames.md`); why a capture keeps them is the same.*

*The owner's choice*, 18/12/2026 evening, from the review of that day
(`../proposals.md`, where it was C1). **Done**: designed, built and
written — `…-wot3-tel` 18/12 night (`89`, the frame with the ignition
on alone), its fix `…-wot3-tel2` 19/12 (`90`, `91`: sent with the
engine running, every field agreeing with VCDS, the ECU's cylinder
counter holding the camshaft's mark in 99 % of the frames). The design
and the code are `ecu/README.md`'s, *The ECU's own figures on the bus*;
the write and its reading `idle-log.md`, 18–19/12; how sure it was and
what was predicted, this file as it stood at
[`27bb6c3`](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/plan.md).

**Why every capture keeps it** (Part 1, *Between the sessions*): what
names a cylinder, counts its misfires and shows its knock is the ECU's,
and reached us only through VCDS — three groups a sample every 0.9 s.
The frame carries 202, 015/016's counts, 020's four retards, 033, 036,
032, 006.4 and 204.1 every 20 or 40 ms (`tools/ecuframe.py`), and the
ECU names its cylinders itself. **What it does not stand in for**: the
fault memory and every cell not in the frame (026's levels among them)
stay VCDS's but what the second frame 0x6B1 carries since
`…-wot4-tel3` (`94`; `ecu/README.md`, *The second frame, read on the
car*: every field VCDS's but 003.4 at a standing idle, and the fault
memory read — VCDS still reads it at every session); it carries each probe as the ECU reads it, so it cannot
tell a harness from a probe (8e's checks, 6n's wires stay kept for
later in `open.md`); and the ECU's segment time is not every tooth of
the crank wheel (`../proposals.md` A1). **The adapter's share of it
falls with engine speed** (94–100 % of 0x280's at a standing idle,
40–67 % at 4,000–5,300 rpm on `91`); the frame's own counter dates
every gap.

## The camshaft's mark names the cylinders — why

*The owner*, 18/12: the mark is from now on the only way a cylinder is
named; the strongest-slot rule, the cut and block 202 are retired as
ways to name (`evidence.md`, *Naming the cylinder*). The ECU sends the two
0x280 frames after cylinder 4's change of engine speed late; on every
standing idle of every timestamped capture, `09` to `87`, that slot was
cylinder 4 wherever a run had a name of its own (5 cuts, 3 logs of
202, 289 runs by the old rule), on every image. `cylscan.py` names
every run by it (`cylscan.mark()`), `drivescan.py` every engine run;
`cammark.py` sets it against a cut or 202 where a capture has one,
as a check, not a name. **No 202, no cut is asked for to name
cylinders**, and no control drive (*the owner*: the whole corpus is
the check). *Not known*: why the ECU does it — an image that changed
its code, not its maps, could move it; a run the mark does not name
has no names.

## After the clearing of 28/12 — why, and how it is read

**P0422 stood in the memory after release 15's first drive** (the display, 02:50; the
capture's fault page empty to its end, the converter's readiness still open there) and
the owner cleared it the same night. **Read as the test run on a converter not yet lit
again behind 25 minutes of idling** (`evidence.md`, *Other*: the rear probe follows the
front from six to thirteen minutes into every long idle on file, for minutes of
driving after, and never hot) — *reasoned*, since the test itself is on no frame.
Nothing is asked of him beyond the routine: the display's Fault after a drive, and what
the drive was.

**How it is read**: the test runs by itself once the probes' have closed, at a part
load with the converter's modelled temperature over 352 °C (`../../ecu/README.md`,
*The converter's diagnosis*). **Fault 0 after a drive of fifteen minutes and more with
no long idle before it**: the test passed hot, and the reading stands. **P0422 again
after such a drive: the converter**, and it is told him as that — then 046 read by him
in neutral at 2,800 to 3,200 rpm gives the ECU's own figure (a basic setting: his, not
a session's). **P0422 again only behind a long idle**: the same as 28/12, the part
not shown at fault, and the rule below is what keeps the test off it. On a capture
`catscan.py` gives the second the test reported, and the fault page the fault.

## The first stand of a drive — why

**The rule is the owner's of 28/12** ("the oil's 90 °C kept; before a first stand I
always drove fifteen minutes at least; band 1 learnt, and now the converter's test
as well — measured on the capture after a write"). **How the oil came to be left
out**: the stand of *After every write* entered the plan on 24/12 "on the first warm
engine, the coolant at 85 °C and over" — the ECU learns the idle's air from 85 °C of
coolant and nothing in that learning asks for the oil —, and its fourth point lets
the warm stop begin after the last touch. On `140` and `144` the stand was made so,
12 and 7 minutes after the start with the oil at 78 and 61 °C, and the stop that was
read came after a further drive, the oil at 95 °C. **On `146` the stop followed the
stand in one standing** (*measured*, 0x420): the car stood from 785 s, 11.6 minutes
after the start of which 5.1 were driven, the oil at 87 °C (the coolant 92 °C); the
oil reached 90 °C 163 s into the standing, at the idle; the stop as read, from
1,045 s, began at 90 to 91 °C and stood at 96 °C a quarter of an hour on. Every
other standing idle of twenty minutes and more since `94`, nineteen of them, began
at 95 to 108 °C.

- **What it did to the idle's reading: nothing that shows.** The grade by five
  minutes of that standing 21.8 / 22.8 / 23.8 / 23.8 / 22.8 / 24.1 with the oil at
  87 → 91, 91 → 94, 94 → 95, 95 → 96, 96 and 96 °C; the ECU's counts 6 / 10 / 6 / 8 /
  6 / 8; of cylinder 4's 26 counts one in the first five minutes. The stop stays one
  of release 15's three (`evidence.md` S1, *Release 15's stops*).
- **What it did to the converter's test**: on the eight earlier drives with a stop
  of twenty minutes and more (`94`, `97`, `98`, `99`, `115`, `136`, `140`, `144`) the
  test had reported before the stop began, on `100` and `101` it had had 115 and
  120 s of its window by then; on `146`, 52 s (*The converter's test before a long
  idle — why*, below). The short drive and the open test are one miss.
- **Band 1**: a write leaves it not learnt and the ECU counts no misfire until it
  is (`../../ecu/README.md`, *Misfire detection*): learnt 25 s before the stand on
  `146`, at 424 and 531 s on `144` and `140`. A stand begun before it has no counts.
- **How it is read**: `standready.py`'s one line — the oil, band 1 with the second
  it was learnt, the converter's test with the second it reported or the seconds it
  has had, the minutes driven; WAIT names what is missing. `--until S` reads a
  capture as it stood: `146` at 785 s WAIT on the oil and the test, `144` at 1,984 s
  GO. **The live page's header carries the same** (`livepage.py`, one rule frame by
  frame for both: `standready.Track`), with a green bar at the turn to GO and a line
  on its console for the session. **What is certain and what is reckoned**: that the
  test has reported is the ECU's own word — bit 7 of `C126`, on 0x6B6's page 3, set
  where its code files the result and clear at every start. The seconds are the
  tools' reckoning of how far it has come: the engine at 1,720 to 3,200 rpm, the load
  between the test's two curves, on the loop. The ECU counts its 2,475 evaluations
  itself, on no frame, and wants the converter's modelled temperature and a steady
  load besides, so the seconds run ahead of its count — 132 to 224 s of them at the
  fifteen reports on file; no number of them turns the line to GO, the bit alone.
  **The oil once at 90 °C holds down to 88 °C**: the cluster's byte steps in whole
  degrees and wavers at a boundary (`144`: 90, 89, 90 within seconds). **What it
  costs**: after a write the stand that lets the idle's air settle
  comes fifteen to twenty minutes into the drive and not on the first warm coolant;
  the engine hangs over its target at the stops in traffic until then, as it did
  before 24/12.

## The converter's test before a long idle — why

**The rule is the owner's of 28/12** (asked of him with `146`'s reading; it stood in
*The tools*, F23). **Why**: the ECU's test of the converter takes
its evaluations at 1,720 to 3,200 rpm with the load between two curves, on the loop,
2,475 of them, and reports once a trip (`../../ecu/README.md`, *The converter's
diagnosis*); what it knows of the converter's heat is a model, which does not see a
converter gone out in an idle. **On the captures** (`catscan.py`; `evidence.md`,
*Other*, *When the test runs*): in fifteen trips it reported with 132 to 224 s spent
in that window, 4.4 to 21.5 minutes into the trip, and passed; in the twelve trips it
did not report in, the window had had 126 s at most. `146`, the first drive after
release 15's write, drove 400 s, stood 32 minutes, drove the pulls, stood 26 minutes
— **74 of the test's 126 s by the capture's end lay behind the first stand, the rear
probe swinging with the front there, and the last of them behind the second** — and
P0422 stood in the memory at home. A converter in a long idle goes out six to
thirteen minutes in on every stop on file and stays out for minutes of driving.

**How it is read**: `catscan.py --now` says "reported at … s" once bit 7 of the test
states' byte (`C126`, on the frames) has set in the running trip, with the seconds in
the window by then; until it has, "NOT reported" and the seconds so far — some 130 to
220 s are wanted; `standready.py` gives the same in its line with the oil and band 1
(*The first stand of a drive — why*, above). **What it costs**: after a write the
stand that lets the idle's air
settle comes some ten to twenty minutes later than on the first warm engine; the
ECU's steps of the learnt air wait as long. **Outside a write or a clearing** the
test runs once a trip all the same, and the protocol's drive of twenty minutes
before a warm stop has always brought it first (`94` to `144`).

## Release 16 — why, and what is read first

*The owner*, 28/12/2026: C68, C69 and C71 B into the next image, over the readings against
C69 below; **what of C69 goes in is open and his**, with the network's answer of the same
day under it. Their texts as they stood in `../proposals.md`:

### C69. Fuel for cylinders 2 and 3 at full throttle, the spark given back for it

*The owner's idea, 27/12 night*, off the live page in a pull: 2, and maybe 3, read
some +3 units of roughness there — the pulls have been answered by the spark alone;
would their own fuel let the spark come back, above 5,500 rpm to the original's at
least. **Read the same night, and the reading is against it**
(`refuted.md` D21, *The roughness by cylinder in a pull is the crank
wheel's*): the +3 is the wheel's correction, not the burn; no misfire is counted at
full throttle on any capture; the four stand on 132 from 4,000 rpm since release 9 and
who knocks did not change with it; the spark is at or over the original's to about
5,900 rpm, and the fuel cell's whole reach over CAN is worth about a step of it.

- **What would test it all the same, with no image**: `ecutune.py --cell "fuel 2
  high=N"` and `"fuel 3 high=N"` on his word, the knocks a 10 s at 5,300 to 5,900 rpm
  with and without — 370 to 740 s of full throttle an arm for a difference of a half
  to show, in like air. **By the knock sensor's level a minute an arm** (28/12, below).
- **Cost**: an evening of long pulls in 5th; fuel. Not proposed for its return; kept
  because it is his and he has not declined it.

**Read again 28/12, at his question** whether a pull's roughness is counted at all, and
whether it is more than the cylinders' unevenness (*measured*, scratch scripts;
cylinders 1 / 2 / 3 / 4):
- **It is counted.** Detection was counting in 92 to 100 % of `146`'s 711 evaluations
  with the plate open, by band of engine speed; the threshold there is some 33 to 34
  units where the idle's is 4 to 5, and the nearest any cylinder came, to 5,200 rpm, was 33 % of it.
- **The short stretches that stand out are the pedal's opening.** Over `136`, `140`,
  `144` and `146`, 17 of 17,944 cylinder readings from 3,600 rpm stood 6 units and more
  over the cylinder's own mean: 5 / 4 / 1 / 7, **15 of them within a second of the
  plate opening**. Those listed there were read with detection held back, as its gates
  on a change of load and speed do.
- **Beside the wheel's pattern a steady difference stays**: at 4,000 to 5,200 rpm 1
  less 4 at −3.9 to −4.9 and 3 less 2 at +3.1 to +4.1 on twelve captures from `94` to
  `146`, across the images' changes. So **by this 4 and 3 are the rough ones of their
  pairs, not 2 and 3**. *Not known* whether that is the burn or the crank's twist under
  load, which would look the same.

**Widened by the owner, 28/12**, while the network's step ran: the roughness was what
he had named, **but what is watched in a pull is the knock control's retard by
cylinder** — seen mostly on 2 and 3, and the spark of all four set by it. So the
question is **the fuel, a cylinder's own if need be, that brings the four to their
limit together, so that the spark can then come forward — and the spark over the whole
of a pull**, which until now was set by the knock's limit as the pulls showed it and
nothing finer. Part throttle is no part of it: that is tuned.

**The network's answer** (28/12, the plan's step 1, done; `lab/README.md`, *Step 7*;
`refuted.md` D21, *The knock as a rate, by cylinder*; `python lab/knock.py limit | fuel |
rough | weigh NN`). Every capture from `90` as rows of half a second, 2,635 s of pulls;
the knock by cylinder as a rate, taught on `91` to `134` and held to `136` to `146` by
rules written first. Each line says whether the recordings hold it:
- **Who knocks, and how far apart** — *held* (the fits; the held drives counted 0 / 15 /
  10 / 0 for 1.3 / 7.9 / 4.1 / 0.3 foretold): cylinder 2 first, **3 one to two degrees
  of spark behind it, 1 three to six, 4 never** in 2,335 s. The mean retard the control
  holds is 0.05 to 0.38° on 2 by the stretch of engine speed and to 0.28° on 3:
  **levelling the four gives 2 and 3 a third of a degree. What it would free is 1 and
  4.**
- **A degree of spark, the intake air, the charge** — *held as slopes, not as a limit
  to a step*: a degree is half as many knocks again (× 1.5, 1.15 to 1.65); 10 °C of
  intake air are what 2° of spark are; a charge 3.5 % larger (5 of `A6`) what 1.8° are
  (read after the held score). **Two drives on one spark in the same air part by a
  factor of three, some three degrees** (`136` against `140`): no map can stand nearer
  the limit than that, and the knock control is what covers it.
- **The fuel** — *not held*. It moved once at full throttle on file, +3.1 % on 1 and 2
  with release 9: cylinder 2's knocks × 0.85 after it (0.44 to 1.67), and 3's, which got
  none, × 0.53. The knock sensor's level, which can be read every half second, fell on
  1 by 3.9 ± 1.9 % and on 2 by 1.8 ± 2.6 % against 3 and 4's — what 1.2 and 0.5° of
  spark later would do. **At its kindest reading the cell's whole reach, 5.5 %, moves
  its cylinder's limit by one to two steps of spark**: as much as 2 stands before 3, a
  quarter of what 1 has in hand. *A guess beside one hint.*
- **The spark through the pull** — *the counts held, the limit's place not*. On the maps
  in the car (`140`, `144`, `146`, 394 s): no knock in 90 s at 3,800 to 4,800 rpm
  (0.12 a 10 s on the 498 s taught on), 0.07 a 10 s at 4,800 to 5,300, 0.34 at 5,300
  to 5,900, none in 12 s above. **Room shows at 3,800 to 4,800 rpm alone**, two to
  three steps by the line and by the count; from 4,800 rpm the spark stands on his 0.3.
- **The top** — *not held*: 62 s over 5,900 rpm in all the captures, none knocking, at
  27 to 30°. The logs of before 17/12 are what there is: 16 knocks in 90 s at the
  original's 31.5°, none in 31 s on the cap. Nothing on file says the cap can come
  back; one step at a time, and `136` to `146` spent 1 to 4 s a drive there, so **a
  knock there would be seen late**.
- **The torque's side** — *not measurable on the road*: the pulls weigh the engine to 4
  to 9 Nm a drive (the road's slope), and a step of spark is 0.3 % there by the ECU's
  own curve. By the crank a degree of the knock control's retard has its cylinder read
  0.1 of a unit weaker, some 0.1 % of its torque: **the torque is flat in the spark
  where the pulls stand.** All of the above together is under one per cent.
- **4 and 3 rough by the burn or the crank's twist** — *not answered*: the contrasts are
  nought on the fuel cut and grow with the load and the engine speed; a burn and a twist
  look the same to one wheel.

**What that leaves to decide** (his; no recipe before his word):
1. **The fuel**: nothing in the image; or the measurement first, with no image — one
   evening, `ecutune.py --cell "fuel 2 high=7"` on his word, pulls in 4th and 5th
   through 4,800 to 5,900 rpm in blocks with and without (the car stood for each
   change), read on **cylinder 2's knock sensor level against 3 and 4's** (a minute of
   full throttle a block tells 2 %), the knocks beside it.
2. **The spark**: as it is; or the full-load cells at 4,000 to 4,600 rpm two steps
   earlier (0.4 to 0.6 % there by the ECU's curve, the knocks there from 0.1 towards
   0.25 a 10 s by the line; on a night like `136`'s over his limit). The rows at 6,200
   and 6,520 rpm (68 for the original's 71 to 79, capped 17/12 for cylinder 3's knock)
   as they are, or one step.
3. **A spark of each cylinder's own** (`../proposals.md`, C72): what the gaps between
   the cylinders are worth, if anything is.

### C71. The lambda controller not carried lean into a pull

*New 28/12*, **written at the owner's asking** (S32 reopened that day: whether
anything can be done about it in the ECU itself; `evidence.md` S32):
in a lift of some 0.8 s from a pull the loop closes on a probe still rich, the
controller runs to −25 %, and the pull begins on it for up to 1.1 s. Five of 68
reopenings in 3rd and up on the `-tel9` captures carry some of it; one was felt.
**Yes, something can, and the smaller way is two figures of the calibration.**

- **What carries it, measured** (`146`, 2,758 s): **in the lift the controller runs at
  25.2 to 25.8 % a second whatever the engine speed** — the fixed ramp of 84 counts an
  update (`0x71B4`) that a state of the controller puts in the map's place —, nought
  to −19 % by the time the plate opens; **in the pull at 22.4 % a second**, the ramp
  map's cell at full load there (`0xA57F`, the last column, `A6` 115: 71 to 98 counts
  from 4,000 to 6,000 rpm), to the limit of −25 % in another 0.3 s, held until the
  full-load enrichment opens the loop 1.1 s after the plate.
- **A, the calibration, no code**: both ramps turned down to some 20 counts (6 % a
  second; the idle runs on 6 counts) — the fixed one, and the map's last column in
  its rows from 4,000 rpm, where only the second before the enrichment stands. **By
  the arithmetic of `146`'s reopening**: −4 % at the plate's opening for −19 %, −11 %
  at the loop's opening for −25 %, the first second of the pull some 7 % short of
  fuel for 24 %. A recipe's cells, as `swing` is for the idle's two.
- **B, in code**: the controller put back to nought as the plate opens wide after a
  lift — the whole carry gone, a few instructions in the 10 ms update; or the loop's
  closing held off for a second after the enrichment ends.
- **Before either**: **which state takes the fixed ramp, and where else it holds**
  (`C911`'s states, *not read*: a fixed, fast ramp is what brings the controller back
  after the overrun's cut, and slowing it there would leave the mixture off for longer
  after every cut); the delay before the enrichment at a reopening (*not read*: if it
  is a figure of its own, shortening it at high revs is a third way); then the desk's
  upshift (`m59ecu.py`, F21) with a rich probe through a lift of 0.8 s, to see the
  controller do it and the change undo it.
- **What it does not touch**: the converter's test (its window ends at 3,200 rpm) and
  the loop anywhere a pedal is held steady — the map's columns from `A6` 35 to 92 stay
  as they are.
- **Against**: felt once in a week of pulls, and only at a shift made in under a
  second at high revs; a change in the lambda loop wants the gate's whole round and a
  drive with pulls and with overrun cuts read for the mixture after them.
- **Cost**: the reading (an evening), a recipe key and a desk test, an image —
  release 16, with whatever else it carries — and its drive.

**Variant B is his choice.** The two readings named above come first; of B's two
forms the controller put back to nought is the plan, the loop held off the other way.

**What is predicted** (*reasoned*; the `--expect` is written with the built image):
`tipinscan.py` finds no reopening LEAN; the idle's figures as release 15's, no step of more than one
in the first window of a stop; the knock
from 5,300 rpm no more than `140`'s.

### C68. The trim waiting out an arrival

*New 27/12 night, described at length 28/12 at the owner's asking.*

- **What happens today**: the trim adds up the ECU's roughness of each cylinder over
  64 evaluations, some 13 s at the idle, then moves fuel from the smoothest cylinder
  to the roughest: one step (0.78 %), two from 0.9 units apart, three from 1.3. The
  first such window starts as soon as the car stands, while the idle is still settling
  from the drive (on `144` at 905 to 914 rpm). What it reads there is partly the
  arrival's, not the cylinders', and it answers with its largest step.
- **Seen three times** (`evidence.md` S1, *Release 14's stops*,
  *Release 15's stops*): on `144` in the stand after the write (cylinder 4 at +2.2, 2
  at −1.5 to −2.2; the right way for the stop that followed); on `144` at the drive's
  end (2 at +0.9 to +1.0, 4 at −0.5 to −0.8: three steps the wrong way, and an order
  then held the four there for 24 minutes, ten points rougher than the stop before);
  on `146` at 3,184 s (seven steps off cylinder 2 in half a minute, 2 on 124 for 50 s,
  back on 126 a minute later).
- **What it would be**: the first window after the car comes to a stand thrown away,
  or its step held to one. A few instructions in the trim's own code and one byte of
  the recipe.
- **What he would notice**: on a long stop nothing, the trim puts itself right within
  a minute or two. On a short one, at lights, the four would stay as the last long
  stop left them and not be moved by the arrival.
- **Against**: a stop of half a minute would get one window less, and one of the three
  first steps was the right way. The intake air cools on the road and the four's rest
  goes with it, so some of the step is real.
- **Before it**: `cylfuel.py trim` replayed over `134`–`146` with the first window left
  out (an option it has not yet), the stops' first two minutes set against today's.
- **In release 16** (*the owner*, 28/12). Thrown away or held to one step: by the replay.

### F2 beside the write

**Why with the engine stopped**: the ECU sends its burst then as well (`146`: 94.9
frames of 0x280 a second before the start, 95.2 at the idle; 0x480 23.7 and 19.2), so
the three compare without a warm idle, and a minute holds some 6,000 passes. The text
below asked for three minutes at a warm idle.

### F2. The adapter with a filter set — does it lose less of the ECU's burst?

*New 18/12; the documents and the tools done 23/12, this one recording
left. **Optional** (the owner, 23/12): beside the next recording, never a
drive for itself.*

**What is known.** The ECU sends 0x280, 0x288, 0x480 and 0x488 back to
back every 10 ms, and an unfiltered capture holds 94, 79, 22 and 69 % of
them, and 92 % of 0x1A0 (canfuel's
[`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
question 1). The ECU leaves none out: by any one of the four its passes
stand 10.00 ms apart at an idle with none missing (`ecu/README.md`, *What
the bus shows of it*). *Reasoned, not measured*: the USBtin loses them, its
MCP2515 having two receive buffers. By its datasheet (DS20001801J §4.1.1)
a frame the filter refuses takes no buffer.

**The recording**, warm, standing, one idle, the A/C and the loads left
alone; three minutes each, straight after one another:

```
python tools/usbtin_capture.py --seconds 180 --out f2-none_z1.txt
python tools/usbtin_capture.py --seconds 180 --out f2-kept_z1.txt --filter kept
python tools/usbtin_capture.py --seconds 180 --out f2-split_z1.txt --filter split
python ../canfuel/tools/busload.py --catch f2-none_z1.txt f2-kept_z1.txt f2-split_z1.txt
```

`kept` gives both buffers to most of the traffic, `split` parts the burst
between them; both refuse the car's other seven identifiers, about 450
frames a second (`FILTERS` in canfuel's `usbtin_capture.py`).

- **0x480 well over its 22 %, with 0x280 and 0x1A0 no lower**: the loss is
  the adapter's, settled, and the better filter is worth using.
- **No change**: the buffers are not what it runs out of; the filter goes.
- **`The filter did not take`, or no frames**: nothing is lost but the
  minute; run without it. The tool clears it at the next run, and
  unplugging the adapter does too.

The tool prints the adapter's firmware as it opens: by the maker's change
log the second buffer is used only from 1.7 and the queue behind it is
doubled in 1.8, so an older one is a cause of its own, and an update the
first cure. **A filtered capture never stands in for the unfiltered one**
that goes to `raw-captures` until the owner says so.

## The tools — why, and what each is

Taken from `../proposals.md` 28/12/2026 at the owner's word, as they stood. **F16's
script is on the laptop alone**: written anew from its text. **F23's line for the first stand is done**; its desk part and F10's three
places are left.

### F23. The converter's test on the live page and in every capture's reading

*New 28/12*, from P0422 after release 15's first drive (`evidence.md`,
*Other*). **Its protocol part is taken** (*the owner*, 28/12: after a write or a
clearing a long idle waits for the converter's test — and a drive's first stand for
the oil's 90 °C and band 1 with it; `plan.md`, *The first stand of a
drive*, *The converter's test before a long idle*), with `tools/standready.py` and
the live page's header for the session at the car: one line of the three. What is
left:

- **At the desk**: `aftercapture.py` running `catscan.py` with every capture — when
  the test reported, the seconds in its window, the rear probe's swing at the idle and
  at a part load, how long the converter stayed out behind each long idle; its figures
  a series in `changecheck.py`, so that a converter going is seen as a trend before
  the ECU says so.
- **At the car**: on the live page, after a write or a clearing, which of the other
  readiness tests are still open (F10 in words). **The line that the first stand
  should wait is on the page** (*the owner*, 28/12: in its header beside Learn — the
  oil, band 1, the converter's test —, and **not in the converter**: without a
  capture he drives twenty minutes).
- **Against**: one fault in ten first drives; the page's line already holds the
  stand back.
- **Cost**: an afternoon for the tools; the protocol a word.

### F10. Readiness in words

*New 22/12 night, from what every reader sold shows (ScanGauge lists the
tests not yet run by name).* The ECU's frames carry VCDS 100's cells since
`-tel3` (0x6B1; 0x6B6's pages 3 and 5 since release 10; `C51D`, `CD2A`, `C128`; `ecu/README.md`, *A second frame*) and
`ecuframe.py --vcds` holds them to a log bit by bit, but no tool says
which of the ECU's own tests have run since the last clearing. A
clearing — by VCDS, over CAN or by the pedal — puts them back with 032
(`ecu/README.md`, *How the fault memory is cleared*: `C51D` to `6D`),
and an emissions test reads them (*general*; *not checked*: what the
Czech test does with an incomplete set on a car of this year). **A line
in `ecuframe.py --faults`, in `ecuclear.py`'s listening and on the live
page**: the tests complete and the tests left. **Read since** (24/12,
`94`–`146`): a write opens them all (`6D`) and its first drive completes every one
but, on most, bit 3, **the secondary air's** — closed on `136`, `143` and `146` by a
test at a first idle (`evidence.md`, *Other*) — and, on `146`, the
converter's, which then filed P0422. **`catscan.py`'s first line names what closed
when and what is open, for a capture** (28/12); the three places above still have no
such line. *Not read*: the other bits against the label's digits.

### F9. The whole range in one tool — `enginemap.py`

*New 22/12.* The reading of 22/12 (`refuted.md` D21, *The whole
range on the frame*; S3; S5; `lambda-adaptation.md`) was made with scratch
scripts on `ecuframe.read_both()`, `misfthreshold.rises()` and
`tipinscan.read()`. Kept as one tool and run by `aftercapture.py`, every
captured drive would be read over the whole range and not at its warm
stop alone: by engine speed and `A6`, warm — **the roughness of the four
with the fuel cut (the wheel's pair) and under load, 1 less 4 and 3 less
2, a stroke's scatter; every count with the car moving and what the
pedal, the fuel and the gear were doing; the lambda controller's mean
and the loop's state, the front probe at full throttle against where
032 began; the knock sensor's four levels; the spark by the pedal; the
seconds spent in each cell** — and `changecheck.py` a figure or two from
it (the two contrasts at `A6` 40–90, the lift's counts a drive). About
200 lines on what the tools already read, and its test on `109`. It is
what C30 would have been read on (closed 24/12; the fuel by cylinder has
`tools/probedrive.py`).

### F20. The trim's four from drive to drive, as a trend

*New 27/12*, the audit's (A022, its rank 8). The trim levels the four cylinders'
roughness, so **a cylinder that gets worse shows first in what the trim has to give
it**, and the idle's own figures stay level for a while. The four at the end of every
warm stop are in the captures (0x6B2) and on the display's page (`CylConfig`, with its
limits — `m59tel.display_four`).

- **What it would be**: a table and a figure beside `cylinders-share.svg`, one row a
  drive — the four at the stop's end, how long each stood on a limit (`livepage.py`'s
  `trim_room`), the weak strokes left — apart by image and by the idle's setting, since
  each moves the centre (`early30` alone moves 1 and 2 by two to four steps, C60).
- **What it cannot do yet**: release 13 has one captured drive and two orders.
- **Cost**: a small tool on `ecuframe.fuel_status()` and `displaylog.py`'s rows; no
  image.

### F16. The live page kept as it was on the night of the orders

*New 25/12 (**the owner**: he liked it and wants it kept).* Two things a scratch script put
on `tools/livepage.py`'s page that night, into the tool itself:
- **a message that counts by itself**: minutes down to the end of a stretch, the pulls up
  as they are made, off the capture, with nothing typed by the session;
- **during an order, a table of its pairs in the spark tile's place**: `IdleHealth`, the
  steps and the falls of A and B, and `abtest.py`'s last line.

The script is on the laptop alone, so the next session there would bring it (`git add` of
a copy) or it is written anew from this. No reading depends on it.

### F21. The desk's upshift at every moment, and its throttle model against its meter

*New 27/12*, from release 14's gate (`ecu/README.md`, *The gate before a write*, format
9). The gate's upshift stands at four moments of a second. Run at fifty, with the bare
board's throttle body faults held off, releases 13 and 14 alike end one of them (0.38 s)
on the throttle model's load, 122 for the meter's 148: the ECU's guard for a collapsing
meter (`D0CC` bit 1) took the model's load at the lift and kept it, the desk's model and
meter standing a fifth apart at full throttle. The original did not at those fifty.

- **What it would be**: the desk's meter and throttle model brought together at full
  throttle as the car's altitude factor brings them (`altfactor.py --fit` has the
  car's), then the check over every 10 ms of a second, the original beside.
- **What it would say**: whether an image changes when the guard takes the model's load
  at a lift and how long it keeps it — which no capture has shown the car to do (the
  load on 0x6B5 follows through every lift read so far), and S32 was the cap to 24/12
  and is the lambda controller since.
- **Cost**: the desk's alone; some hours. No image.

### F11. The ECU at the desk driven by a recording

*New 23/12 (the owner: an emulator of the ECU); its first two steps, the
processor and the board, and the gate every image passes before a write are
done the same day: `ecu/README.md`, *The whole ECU at the desk*, *The gate
before a write*.* What is left is the third.

**What there is**: an image runs from its reset, the crank at any steady
speed, the sensors at what they are given; two images are held beside each
other at the coils and the injectors.

**What it would be**: a capture as the input — the engine speed, the air,
the plate, the coolant and the front probe from the ECU's own frames
(`116` has them every 10 ms), and the ECU's answer held to what the car's
sent at that moment: the load, the spark, the lambda controller, the frames.
- **It would say how true the desk is**, which nothing does yet but the
  steady points and the known differences between releases.
- **A new image would be run through an old drive** before it is written: an
  upshift with the cap raised, a pedal held at the switch, with the ECU's own
  timing between its slow loop and the crank.
- **It would not say what the engine does with it**: the recording's air and
  speed are the old image's. For the idle and the knock the car stays.

**Three parts of it are there since 24/12**, in `ecu/m59loop.py` (`ecu/README.md`,
*An engine on its crank*): the air mass meter's voltage from its grams a second, by
the image's own table; the crank's speed inside a turn and the wheel's own error;
the start from the right kept RAM — and the desk goes at the car's pace. *Left*: the
recording as the input, its speed, air and plate put on the board and the answer
read beside the car's. An upshift drawn by hand is one of the gate's checks already.
A few hours of a session for the first drive, no work on the car. **Of use when an
image changes something that depends on time** — the cap, the cut, the trim —, less
for a cell of a map.

### F14. The idle's twin taken past the warm idle

*The twin itself is built* (24/12, the owner: something to ask how his car would
answer a change of the ECU): `tools/idletwin.py` and `ecu/m59loop.py` — what it is,
how far it was off on every image already driven, what it may be asked and what it
has answered: `ecu/README.md`, *An engine on its crank*. It speaks for a warm idle,
standing, the A/C off, and for nothing else.

- **What is left**: its engine off that idle. The program already goes through an
  arrival, a start and a dab at the pedal on it, but there the engine is reasoned.
  The recordings have what to fit it to (86 warm arrivals, 44 starts by 18/12): the
  friction and the burn by the coolant, the air by the plate's angle.
- **What it would give**: an answer to what the warm idle cannot be asked — the stand
  after a write (`plan.md`; was C45), C53, the regulator's bytes
  over the target — before the car is.
- **What no fit gives**: what a valve does, knock, the drive's play.

*Reasoned*: a day of a session. **Of use when one of those is taken up**, not before.
F11 is its other half: the ECU driven by a recording.

## Release 15 — why, and how it is read

**The owner's word** (27/12/2026 night, on release 14's first stops read at the car and
replayed in the cloud; built on his word the same night, "only the target"): **the trim's target
by the ECU's own counts — cylinder 1 at −0.4 of a unit, 2 at −0.2, 3 at −0.1, 4 at
nought**, for 1 and 3 at −0.3 and 2 and 4 at nought. Was C67 of `../proposals.md`.
Cylinders 1 / 2 / 3 / 4 throughout.

**What the car showed** (C67, read at the car 27/12 on every warm standing idle of
releases 13 and 14, the trim at its rest; `evidence.md` S3, *The trim's target by the
counts*): the ECU's counts 0.41 / 0.44 / **0.09** / 0.32 a minute at mean roughnesses of
−0.11 / +0.09 / −0.16 / +0.18 and bytes of 130.0 / 126.7 / 138.2 / 132.1. **Cylinder 3
carries a fifth of any other's counts; 2 the most, with no target** — it is the
strongest of the four at equal fuel, the rule leans it until its mean reads level, and
on release 14's first stop it stood on 124, the range's floor, for two thirds of it. A
step of a cylinder's own fuel takes 36 to 53 % of its counts (2), 39 % (3), 40 % (4).

**The replay** (the cloud, 27/12 night; `lab/target.py`, which asks it again of
any stops): every evaluation the ECU sent on the warm standing idles, with
the four in force at it; one recorded at r under the bytes b is read as r − κ·(b′ − b)
under b′, κ each cylinder's units of mean roughness a step of fuel (0.152 / 0.191 /
0.161 / 0.136, `cylfuel.py model` on `55` to `142`); the trim's own rule run on the moved
evaluations from release 14's centre; a count is an evaluation of 4 units and over at
the idle's load; the error by resampling blocks of five minutes. **Releases 13 and 14,
148 minutes (`140`–`142`, `144`, `145`)**:

| target 1 / 2 / 3 / 4 | counts 1 / 2 / 3 / 4 | sum | the four at rest | minutes at a limit 1 / 2 / 3 / 4 |
|---|---|---|---|---|
| −0.3 / 0 / −0.3 / 0, release 14's | 58 / 66 / 10 / 49 | 183 (the car: 184) | 129.8 / 126.6 / 137.5 / 132.4 | 0 / 24 / 25 / 8 |
| −0.3 / −0.2 / −0.1 / 0, C67's | 58 / 39 / 21 / 46 | 165, −10 % (−14 to −4) | 129.9 / 127.6 / 136.4 / 132.5 | 0 / 8 / 3 / 11 |
| **−0.4 / −0.2 / −0.1 / 0, release 15's** | 48 / 38 / 20 / 50 | **156, −15 % (−20 to −9)** | 130.4 / 127.5 / 136.2 / 132.3 | 0 / 9 / 2 / 8 |

The weak strokes come 5 % fewer and `IdleHealth` 2 % lower with it; the four level, no
target at all, 2.5 % fewer counts than release 14's. A grid of targets has its fewest
counts near −0.43 / −0.23 / −0.06 / 0, flat about it: release 15's figures are that,
rounded, with cylinder 3 left a little more than the grid gives it (its swells come in
spells, and −0.3 was given it for them on release 6). Variants of the rule (the window,
the dead band, the steps) move the sum by 3 % at the most. **On release 12's stops the
same targets change nothing** (−4 to +3 %): the gain is the size of what one image's
stops can show, and no more.

**What the replay cannot say**: that a count answers its cylinder's fuel alone and by a
shift of the roughness, as fitted; what the intake air does — it moves the sum by a
fifth to a quarter in 10 °C, more than the target, and cylinder 4 less 2 by a unit
between cool air and hot (`evidence.md` S1, *Release 14's stops*); the seat. The weak
strokes, 0.4 to 0.7 in a thousand, are too few to move by a target.

**Asked for beside it and withdrawn the same night** (*the owner*): the four targets
moved over CAN, and an idle that alternates between two targets by itself, as the
settings' orders do. Two fours held against each other would switch the trim off, and
its following the stop is part of what is compared; an alternation of targets inside
the trim reads a difference of a few per cent of counts that come twice a minute.
**Left hardcoded**; the target is replayed again the same way once more stops on
release 15 are in (`../proposals.md`, *Declined, settled or tried*).

**What is built**: four words of the image (`ecu/README.md`, *Release 15*). The centre
stays 129 / 127 / 138 / 130: the rest the replay finds is within a step and a half of
it on every cylinder, and the reach of six holds it.

**Predicted** (27/12 late night, *reasoned*; on the drive `--before 144 --expect grade=
common_all= rpm= fuel_lh= air= advance= hunt_rpm= lambda= --record release15`: the image
moves none of these past what one drive shows):
- **the write and the first look**: `firstlook.py` GO before the start, the four 129 /
  127 / 138 / 130 and the image's own, 49 in force and none kept, the thrown windows
  0; GO on the first idle; the wheel RIGHT. *Miss*: NO GO — no start.
- **the mean roughness the trim rests at**, over the warm stop, each less the four's
  mean: about **−0.2 / 0 / +0.1 / +0.2** for release 14's −0.1 / +0.1 / −0.15 / +0.2,
  each within 0.1. **This is the one figure a single stop shows.** *Miss*: cylinder 2
  over +0.1 or 3 under −0.05 with no byte at a limit — the words are not what the rule
  uses.
- **the four at the stop's end**: against release 14's on the same air, **cylinder 2 a
  step higher, 3 a step to a step and a half lower, 1 half a step higher, 4 as it
  was** — in a cool stop like `144`'s about 129 / 125 / 135.5 / 134 for its 128.5 /
  124.5 / 137 / 134 (the replay of `144` itself), in hot air towards 131 / 128 / 136 /
  133. **Cylinder 2 on 124 for a third of a cool stop at the most**, for `144`'s two
  thirds; the thrown windows 0. *Miss*: 2 on 124 for half the stop and more.
- **the counts**: the four's sum some 10 to 15 % under what release 14 would give in
  the same air, **which one stop cannot show** (a stop scatters by 16 %, the air by
  more): 1.4 a minute on a stop like `144`'s for its 1.6. By cylinder, over the stops
  to come: **2's down by about four in ten, 3's up from 0.1 to about 0.15 a minute**,
  1's down a sixth, 4's as they were. *Miss*, on three stops and more together: 3 over
  0.3 a minute, or the sum over release 14's in like air.
- **`IdleHealth`, the grade, the scatter, the slow swing, the speed, the fuel, the
  air, the spark, lambda**: as `144`'s, each inside what a drive shows.
- **the weak strokes**: as they were, 0.4 to 0.7 in a thousand of the four's.
- **the lambda adaptation**: nothing of it — the four's sum is kept.

**How it is read**: the drive by `aftercapture.py`, the stop's rows by `cylfuel.py
stops CAPTURE --recipe NAME --write`; the counts and the mean roughness by cylinder
from the ECU's own evaluations in the stop, set beside `144`'s and `140`'s by the
intake air; **and the verdict on the target only once three warm stops and more on
release 15 are in**, by the same replay run the other way — release 14's target on
release 15's evaluations.

**Read** (28/12 night, `146`: the write 00:55–01:11, two warm stops of 25 minutes with
seven pulls between them, at his wish; `evidence.md` S1, *Release 15's stops*):
- **the write and the first look**: the four the image's own, `tooth48+early30` in
  force and none kept, no window thrown, the wheel RIGHT — **and three NO GOs that were
  the tool's**: two before the start (0x6B6 "too seldom" on the pass that sends 0x6B2
  too, of which the adapter catches half; GO at the third look) and one on the first
  idle (the secondary air's test ramping the controller off the loop, a hot start). He
  drove on his own decision. `firstlook.py` holds a pass to its own 0x6B4s and judges
  the controller on the loop since; all four looks of `146` are GO on it.
- **the mean roughness at rest**: −0.23 / +0.03 / +0.07 / +0.15 and −0.21 / −0.01 /
  +0.10 / +0.14 — **as predicted, every cylinder within 0.1, in both stops.**
- **the four**: 2 and 3 the way predicted and further, **4 some four steps under the
  figure given for hot air** (the first stop's mean 130.8 / 130.1 / 133.9 / 129.2, the
  second's 129.9 / 127.4 / 135.6 / 131.2); cylinder 2 on 124 for 3 % of the second stop
  and never in the first — no miss by the rule, the level of 4 not foreseen.
- **the counts**: 1.26 a minute (predicted 1.4 on a stop like `144`'s), 17 / 9 / 13 /
  33 in 57 minutes — 2's down by more than predicted, 3's at 0.23 a minute (predicted
  0.15, the miss over 0.3), **4's 0.58 for the 0.32 predicted "as they were"**, 26 of
  them in the warm first stop. **Not foreseen**; watched until a second stop in warm
  air repeats it. The replay the other way: release 14's target 5 % fewer on these
  evaluations (−12 to +1 %), the four level 8 % fewer — no verdict on 74 counts.
- **the eight figures**: all inside, the grade 23 for 27. **The weak strokes** 0.5 to
  0.6 in a thousand. **032** relearning from the write's nought, −3.1 / +4.7 at the end.
- **Left**: the third warm stop (*Next*), then the replay on the three.

## Release 14 — why, and how it is read

**The owner's word** (27/12/2026, on every open proposal for the ECU read one by one): a
new image into the plan and begun at once; into it C47, C49, C60 — the centre moved
straight away, the order in cool air made later all the same — C62, C63 and C64, the
freeze frame looked for in the ECU and put into a frame, an injector unplugged on the
next drive to file one. Not into it: C52, C53, C57, C58 and C66; C65 not yet, closed 28/12
(`../proposals.md`, *Release 14 ordered*). **Built the same day as release 14 and passed
by the gate** (`ecu/README.md`, *Release 14*; `ecu/changelog.md`). Where the build chose
a figure it says so here.

**1. The trim's centre: 129 / 127 / 138 / 130** (C60, its way (a)). With the injection
ended thirty teeth earlier cylinder 1 reads 0.12 of a unit rougher and 2 0.14 smoother,
so release 13's trim rested at 130–131 / 127–128 / 139–140 / 129–131 (`141`, `142`) for
the built 128 / 131 / 137 / 132 — **cylinder 3 on 140, the range's end, through the whole
of `142`'s order** (the audit's A022.3). Replayed on `141` and `142` from several
centres (`cylfuel.py trim --release 13 --centre … --target 1=-0.3 3=-0.3 --carry`) the
four settle at 130.5 / 128.0 / 138.7 / 130.7 and 130.8 / 127.2 / 139.9 / 130.2 whatever
the centre; `140`'s own replay is not used, its bytes moved through the stop.
**Chosen: that four with every byte one step lower.** The differences between the
cylinders are the measured ones; cylinder 3 has two steps to 140 for the one a centre of
139 would leave it, cylinder 2 three to 124; the reach of six holds everything `140`–`142`
showed. **The range's end is not moved**: 140 is the SET's limit, the kept records', the
tuning's and the display's too, and two steps of room cost nothing. **The price**: the
four together are 524 for 528, 0.8 % less fuel at the idle by the bytes, which the lambda
loop puts back — the idle's adaptation some 0.8 % higher by this alone
(`lambda-adaptation.md`). **Not waited for**: the order in cool air (run behind the first drive, `145`; *Read*, below);
either of its answers leaves the centre right for the setting the image runs.

**2. The idle's spark given back in warm intake air** (C47). The factory's curve at
`0x0BB36` takes 3° off the released pedal's spark at 60 °C of intake and 6° from 80 °C;
the car has it — 12.75° to 40 °C, 11.25 at 47–50, 9 at 62, the fuel 6 % up
(`evidence.md` S1). **Built 30 / 30 / 26 for 30 / 26 / 22**: all of it given back to
60 °C, where stops have been read (to 65 °C), and half kept at 80 °C, where none has.
**What speaks against it, read as the image was built** (27/12, `evidence.md` S1, *The
warm idle by the intake air*): **on the car the hot minutes are not the rougher ones.**
Release 13 at 58–65 °C of intake: the steps 2.34–2.35 rpm, the slow swing 2.6–2.9; its
own minutes under 40 °C, the spark at 12.75°: 2.39 and 3.6. Release 12 the same way.
And the idle's twin, asked for 2.25° earlier, gives the steps −4 % and **the slow swing
+44 ± 8 %**, outside what it was fitted on. So C47's "scatter −3 to −5 %" is the spark
images' line and not shown inside a stop; what is certain is the fuel. **It has no
switch**: the way back is a write.

**3. The spark at a light load** (C49): the main map's column of the load 30, 6°
earlier at 1,800 to 3,000 rpm and from there less to nothing at 4,000 (5.25, 2.25 and
0.75° at 3,200, 3,600 and 3,800), where the spark stood 5 to 12° under the ECU's own best
and release 7's raise had steadied the burn (−1 to −3 % of the roughness's scatter a
degree). The released pedal's table goes with it to its row at 3,000 rpm so that the
flag's turn steps the spark as little as on release 13; **its row at 4,000 rpm, which
stands for every speed above, is release 13's**. *The image was built twice the same
day* (the audit's A023.3, *the owner's* word; the first never ran): the first build
carried the raise to 4,000 rpm in both, and above it — the main map back at release
13's by 4,600 rpm, the table 6° over it — a pedal held on the switch would have stepped
the spark 3 to 9° earlier at each turn (`ecu/README.md`, *The flag's step above 4,000
rpm*). **Against, as the proposal had it**: the released
pedal's spark at the loads 26 to 30 is 3 to 5° earlier again, and release 7's raise made
the gentle lifts swing more (S31, closed as accepted 27/12); and these are the cells in
which cylinder 4's fuel was read on release 13.

**4. The trim's window held to a check** (C62), **5. and dropped where the idle's
setting changes** (C63): two holes the audit found (R6 E02.1, A022.6; A022.4), neither
seen on the car. Nothing on the car is expected of either; the count of thrown windows
is on the fault page and is to read 0.

**6. The freeze frames on the fault page** (C64). The ECU keeps, for the first
confirmed fault of 53 kinds, the engine speed, the air, the coolant, the road speed, the
lambda controller and the adaptation as they stood; nothing read them. The page now
sends every slot behind the records. **At the desk** the ECU's own program filed its
faults by itself and the slots came over the bus byte for byte; **on the car nothing has
filed one**, which is what the unplugged injector is for. **Why at once after the
write, before the drive** (*the owner*, 27/12, the same evening: behind the drive the
clearing would reset the adaptation the drive had just learnt; this step stood behind
the warm stop as first written): the write has set 032 to nought already, so a
clearing there costs nothing — as `92` and `93` did it for the fault page itself,
19/12. **Why no misfire has to be counted for it**: an unplugged injector files its own
open circuit — P1240 stood on the page 0.8 s after the connector came off on `92` and
was confirmed 4.3 s later — and that entry is one of the 53 that get a slot (the table
at `775B`, entries 4 to 7); what was first written here, that the crank wheel's bands
have to be learnt first, holds for a misfire's code alone, which may follow as a second
record with a slot of its own (P0304 and P0300 pending on `92`). **Why the engine is
not stopped for the connector** (*the owner*, 27/12: off and on again at a running
engine for six months, `79`–`92`'s cuts among them); it is stopped once, for the
clearing, which the ECU takes with the engine still. **Why the first idle's
look before it**: `firstlook.py --idle` holds the cells of a sound idle. **Why a
clearing**: the code would stay, and the lamp with it. **What the dead cylinder does in
that half minute**: the trim may step the four once or twice — it stands on its limits
with the car at rest and the idle under 1,200 rpm, cold as warm — and levels them again
on the drive; `ecufuel.py`'s line before the drive says where they begin. No fuel
reaches the catalyst from the cylinder that gets none (*general*).

**Predicted** (27/12, *reasoned*; on the drive by the protocol `--before 140 --expect
grade= common_all= rpm= fuel_lh= air= advance= hunt_rpm= lambda= --record release14`: over
a winter's 25-minute stop, 23 of its minutes under 40 °C of intake on `140`, the image
moves none of these past what one drive shows):
- **the write and the first look**: `firstlook.py` GO before the start, the four 129 /
  127 / 138 / 130 and the image's own, 49 in force and none kept, the thrown windows 0;
  GO on the first idle; the wheel RIGHT. *Miss*: NO GO — no start, the image back to
  the desk.
- **the trim**: the four at the warm stop's end within one step of 130 / 128 / 139 /
  131; no byte at its reach, and cylinder 3 not on 140 for ten minutes together; the
  thrown windows 0 on every fault page. *Miss*: 3 on 140 for ten minutes — the range's
  end is then looked at after all; any window thrown — the capture's 0x6B2 around it
  read at once.
- **the idle under 40 °C of intake**: as release 13's, the grade within what a drive
  shows of `140`'s 23. *Miss*: 31 and over on a stop like `140`'s.
- **the idle over 45 °C of intake** (the stop's last minutes, or any later stop; by the
  intake air, `evidence.md` S1): **the spark 12.75° to 60 °C and 11.25 at 65, for 11.25
  at 47–50 °C and 9 to 10.5 at 58–65 °C; the fuel 3 to 6 % less there; the air 1 to
  2 % less** — these three certain. The steps 0 to 5 % smaller, which a stop does not show. **The slow swing: up
  to the cool minutes' own**, 3.2 to 3.6 rpm for the hot minutes' 2.6 to 2.9, by the
  car's own minutes; the twin has more. *Miss*: the slow swing over 4.0 rpm in ten hot
  minutes, or `IdleHealth` there over the cool minutes' — then the curve goes back in
  the next image, and until then nothing can be switched.
- **the lambda adaptation**: the idle cell 0.8 % less negative than it would be, under
  what a drive shows (0 → −6.25 on `140`, −4.7 to −7.8 since).
- **a light held pedal** (`A6` 22–40 at 1,800–4,000 rpm, `closedflag.py`, `ecuframe.py`):
  the spark there 3 to 6° earlier than on `140` at 1,800 to 3,000 rpm (6° at a load of
  30), less from there and as on `140` from 4,000; the scatter of the
  ECU's roughness 3 to 10 % smaller, which ten minutes may not show; **no knock counted
  there** (the knock control's threshold lies over it). The flag's turn (the audit's
  A023.3: said by its range): **at 1,800 to 4,000 rpm and `A6` 26 to 40** the spark's
  step within 2.5° by the maps, as on release 13, in intake air to 40 °C — over 45 °C
  up to 3° more towards the released side, C47's; **over 4,000 rpm and at `A6` 22 to
  25 as on `140`, each read apart** (at 22 to 25, the column left alone, seven of
  `140`'s eight turns stepped over 4°, 11.25° at the middle one). Cylinder 4's counts at a
  steady light pedal under 1 a minute, as on `140` (0.25). *Miss*: a knock counted at a
  load under 60; the flag's step over 4° at 1,800 to 4,000 rpm and `A6` 26 to 40 in
  air to 40 °C, or over 4,000 rpm at `A6` 26 to 40 the spark over 4° earlier with the
  pedal released (eight turns in that corner on seven drives, none on `140`: most
  likely none to read); 4's counts back at 2 a minute.
- **the overrun with the pedal released, hot** (intake over 45 °C): the spark 1.5 to 3°
  earlier than release 13's there; nothing else expected.
- **the freeze frame**: with one injector off, that cylinder's open circuit on the
  fault page within two seconds, confirmed within ten, and a slot behind it within two
  whole rounds of the page more (5 s with one record and one slot, 10 with two of each;
  the audit's A023.4), read whole twice alike — **a slot not read by then is not a
  filing that failed until the reader says that none is shown, and the connector is
  never left off longer for it**: its code the record's, the engine speed the cold
  idle's as 0x280 has it at that second (within 40 rpm), the road speed 0, the coolant
  the capture's own to a step. A misfire's record may follow within the half minute,
  with a second slot. After the clearing: no record, no slot, the count one more.
  *Miss*: a record and no slot (the filing is not what was read — the desk's run then
  set against the capture); a slot whose cells are not the capture's; a slot left
  behind the clearing.
- **the converter's 9.1**: CylConfig 5555 on the new four, a fault's code on the display
  as before, a round of the slots later at the most.

**Read** (27/12 night; `143`, `144`, `145`; the evidence in `evidence.md` S1, *Release
14's stops*, `refuted.md` D21, *Release 14's drive*):
- **the write and the first look**: GO, once the tool's own two false NO GOs were set
  aside (a rare page counted too early; the positioner's pass after the write taken for
  the pedal — both mended in `firstlook.py` since); the four the image's own, 49 in
  force, none kept, the thrown windows 0; GO on the first idle; the wheel RIGHT.
- **the trim: missed.** The four at the warm stop's end 128 / 125 / 137 / 134, not
  within a step of 130 / 128 / 139 / 131: **cylinder 2 on 124, the range's floor, for
  64 % of the stop**, 4 on 135 to 136 (its reach) for more than half. Cylinder 3 never
  on 139 or 140; the thrown windows 0 on every page. **Why**: the centre was found on
  `141` and `142`, in intake air of 50 °C and over; in air under 22 °C cylinder 4 reads
  a unit rougher against 2 at the same bytes, on release 13 as on 14 (`evidence.md`
  S1). The centre is right for a hot stop and three steps off on 2 and 4 for a cool
  one; the reach of six holds both.
- **the idle under 40 °C of intake**: inside — the grade 27 for `140`'s 23, all eight
  figures of the `--expect` as predicted.
- **the idle over 45 °C of intake, and the overrun hot**: **not read** — a winter's
  stop reached 33 °C (`144`) and 46.5 °C in its last minute (`145`).
- **the lambda adaptation**: 0 / 0 after the write to −3.9 / +6.2 (`144`), −4.7 / +6.2
  (`145`); −6.25 / +7.81 before it. Nothing against the 0.8 %, and nothing for it.
- **a light held pedal**: the spark 4.5° earlier at 1,550 to 2,700 rpm, as built; **the
  flag's step 0.0° over the cells moved** (692 turns, none of 6° and over), −0.75° at
  `A6` 26 to 30, +4.5° at 22 to 26, the column left alone; over 4,000 rpm no turn at
  `A6` 26 to 40. Cylinder 4's counts at a steady light pedal 0.21 a minute (`140`:
  0.25). The scatter of the roughness there: not read. **A knock by the letter of the
  *Miss***: one event on cylinder 2 half a minute after the warm stop, intake 33 °C,
  the pedal let go in 2nd from a load of 75 — a retard of 3° at a load of 75, where the
  spark is release 13's, and the tool's one counted knock 1.8 s later at a load of 52
  (+0.75°), on the way down. It began where this image moved nothing; a knock in the
  cells it moved was not seen. Watched on the next drives.
- **the freeze frame**: the injector of cylinder 4 off for 47 s — P1240 on the page
  0.9 s after the first count, confirmed, its slot shown 2.4 s after the record and
  **read whole twice alike after 12 s, not 5**: 0x6B6 was caught on 43 % of its
  passes. Its cells the capture's: 868 /min (0x280: 867), the coolant 28 °C (27.75),
  the road speed 0, both trims 0. Cleared over CAN after: no record, no slot, the
  count 1.
- **the earlier injection in cool air** (`145`, the order behind the drive): under
  30 °C of intake 16 pairs, `IdleHealth` 36.9 with `tooth48` and 39.0 with
  `tooth48+early30`, +2.1 ± 2.9 — **ALIKE**, and alike at 30 to 45 °C and over the
  whole order. By the rule written before it (its line 4): the earlier injection does
  not bring the cool minutes' gain; it stays the image's own setting, and no image is
  made for or against it.

## Release 12 — why, and how it is read

**The owner's word** (24 and 25/12/2026): the data look promising, so the new law for
the idle's spark by itself and not on request, switched off and on over CAN; the first
start with it in force. It was C42, C43 and C44 of `../proposals.md`; the evidence and
the image are `../../ecu/README.md`, *The idle's settings, tried against each other*.
**Written 25/12, about 03:14.**

**What is in it**: release 11, its maps to the byte, and (1) the idle's timed spark told
the crank's last tooth, `tooth48`, up to 1,024 rpm and nowhere else; (2) an order in
which the ECU itself changes between two settings, block by block; (3) the coils'
interrupt mended; (4) a gentler curve in the venting valve's test. **(3) and (4) no
setting switches off**: only release 11 written back does.

**Why the pulls are not due and the warm stop is**: from 1,024 rpm up every spark is
release 11's (*the desk*), and so are the maps; the coils' mend cannot reach a stroke
the ECU does not lose today (*the desk*, at the car's pace: margin, no cure); the
venting valve's curve runs once a drive, at a standing idle.

**Predicted before it is made** (25/12/2026; every figure of the law's is *modelled*,
no such spark has ever fired on this car):
- **the order, `abtest.py`, tooth48 against 0 within one stop**: the steps from stroke
  to stroke 10 to 14 % smaller, `IdleHealth` 20 to 25 % lower, the falls over 10 rpm to
  about a half, the slow swing no larger. 25 minutes know the steps to 1.5 % and
  `IdleHealth` to 2.9 (one standard error). *Miss*: *no difference*, the steps within 5 %
  either way — the law then does nothing here and stays or goes by his choice; tooth48
  rougher — the spark's lever is over some three times what was measured, or the wheel's
  two figures are not right: `--stand 0`.
- **the wheel, `--wheel`**: +23.75 rpm before cylinders 1 and 4, −4.0 before 2 and 3,
  each within 4 rpm; read so on all twelve captures `120` to `132`. *Miss*: further off,
  or the two the wrong way round — the gain is lost and the spark can stand 9° apart
  between the pairs.
- **the trim's four under the law** (the drive's 25 minutes, not the order, in which the
  trim waits): about a step more for 3, two thirds of a step less for 1 and 2, 4 as it
  was, within the 1.3 steps they wander from stop to stop; on releases 10 and 11 they
  stood at 129–132 / 124–130 / 134–138 / 132–137 on 1 / 2 / 3 / 4. *Miss*: a byte two
  steps and more outside those, or at its reach for ten minutes together.
- **the drive's warm stop**: `--before 108,109,115,120,130,132 --expect grade-
  common_all- rpm= fuel_lh= air= advance= hunt_rpm= --record release12`. **"Not shown"
  is what one drive should say of the first two**: the grade 38 before it and 29 to 31
  predicted, where a drive shows a move only from 17 down; the scatter 3.1 and 2.7, from
  2.5 down. The order is what decides; the `=` are what the drive is for.
- **the venting valve's test**, some 18 to 26 s into the drive's first long warm stand:
  the leanest 2 to 3 % for 5 to 6, no P0440. *Miss*: P0440 filed.
- **What `132` left of release 11** keeps its predictions, in the next section: the knock
  in warm intake air, the mixture in 5th, cylinder 4 at a light pedal.

**What is not comparable across the law**, before the write and after it, and between the
two halves of the order: **the ECU's own misfire counts** (`misf_ecu`, the display's
DrvMisfIdle) and its roughness by cylinder, which DrvWeakCyl and DrvWeakBy are made
of. *Predicted* (to 25/12): the spark steps in sooner, a weak stroke reads less rough,
and three to five times fewer are counted without a better burn. **The car said the
other way** (below): the roughness scatters a fifth more and no fewer are counted.
`IdleHealth`, the steps and the falls are the crank's own and are compared.

**What the night of the write answered** (25/12, `133`–`135`; `evidence.md` S1, *The last
tooth read on the car*; S3, *The roughness under the last tooth's law*):
- **the order: as predicted, at the better end.** The steps −15.2 ± 2.5 % (10 to 14),
  `IdleHealth` 38.8 → 28.7, −26 % (20 to 25), the falls over 10 rpm 4.6 → 1.4 a thousand
  (about a half), the slow swing 3.41 → 2.64 rpm (no larger). 31 of the 32 pairs of
  blocks calmer on the law. It stays in force.
- **the wheel: as predicted.** +25.2 / −2.5 rpm on `134`, +23.7 / −3.3 on `135`.
- **the misfires: against what was written, and not a miss of the law's.** 0.88 a
  minute on the old law, 1.74 on the new while the trim waited and 2 ran lean, 0.73 with
  the four level after it; the roughness's scatter +19 % on every cylinder.
- **the venting valve's test, its first run** (`134`, 8 to 20 s into the stand): the
  valve to 30 % of its opening for the 40 to 55 before, the answer 12 s after it began
  to open, the front probe lean for six seconds and rich for six, **no P0440**, and the
  steps × 50 at 35 to 37 before, through and after it. One run: the seven points it
  used to cost are a mean of fourteen.
- **the trim's four: a first sign, the drive's stop decides.** From the 130 / 127 / 136
  / 135 the order held to 131 / 130 / 135 / 132 in 19 minutes: 2 three steps up, 4 three
  down, inside where they stood on releases 10 and 11, no byte at its reach. *Not as
  modelled* (3 a step up, 1 and 2 two thirds down): under the law the weak cylinder
  reads rougher and the one after it smoother, and 2 was the weak one.
- **the stand after the write**: *After every write*, below.

**What the drive by the protocol answered** (`136`, the same day's late night; `evidence.md`
S1, *The protocol's stop on release 12*):
- **the warm stop**: the seven `--expect` as foretold, five as predicted and the grade (31
  for 38) and the scatter (2.68 for 3.07) "not shown", as one drive should say.
- **the trim's four: a miss as written.** 128 / 131 / 137 / 132, no byte two steps outside
  the older stops', but 2 at its reach for 24 minutes together. What follows from it:
  S1, *What the four ask for since release 12*, *Release 13*, below.
- **what `132` left of release 11**: next section.

**What the first drive may not be read as**:
- **The first stops after the write hang over the idle speed and ring, whatever the
  image** (*After every write*): not the law's doing, nor against it.
- **The first minutes of a cold or a fast idle**: at 840 to 900 rpm the wheel's figure
  for 1 and 4 is six to seven rpm short, and those two fire up to 1.7° late there; the
  law is read warm.
- **One stop's `IdleHealth` against another day's**: it moved between 33 and 53 from drive to
  drive on releases 6 to 11 with nothing of this changed. A calm evening proves nothing,
  a rough one neither; the order does.
- **Fewer misfires**: above.

**What a lost memory does** (*the desk*): the setting kept is one byte and its check in
the ECU's kept RAM. Nothing kept, a battery off, a write or a damaged pair: `tooth48`,
the image's own, 0x6B6 saying *lost* where it was damage. **One turned bit in a byte of
that memory where nothing of ours stands** makes the ECU take the whole of it for
somebody else's: the idle then runs at 0, the image's own four are fed, and no request is
taken, at this start and every later one, until the battery has been off or an image is
written. Release 11 does the same with its own requests. Neither is dangerous; both show
on `firstlook.py` and `ecutry.py`, not on the display.

## Release 13 — why, and how it is read

**The owner's word** (26/12/2026, on `136`–`138` read): the trim's centre and its reach both,
the step at 5,000 rpm and a little fuel for 4 are to be in the next image for certain, and
are not to be forgotten; what the cylinders need is meanwhile only watched. **The quicker
trim and the display's 1 and 9 as well** (the same day). They were C54, C55, C41 and C48 of
`../proposals.md`. **That evening: every proposal that makes sense in one image, the
injection's end thirty teeth earlier as its own setting among them, and his word on the nine
below; later the same evening a tenth, the RESTORE.** **Built the same night as release 13
and passed by the gate** (`ecu/README.md`, *Release 13*; `ecu/changelog.md`); what each
point says of "the next image" is that one, and where the build chose a figure it says so.
**Written 26/12, 20:35–20:52, and driven the same evening** (`139`–`142`): *What the night
of the write answered*, at the end of this section.

**1 and 2, the trim's centre and reach.** Since release 12 the four ask for some 127 / 132 / 138 / 131, and four
steps from 131 / 127 / 136 / 134 do not hold it (`evidence.md` S1, *What the four ask for since
release 12*). Replayed on the 29 warm stops of `115`–`138` from today's centre, how far off
their targets the four stand, in units of the ECU's roughness:

| | all | a stop's first 3 min | `136`–`138` |
|---|---|---|---|
| as it is | 0.145 | 0.231 | 0.158 |
| the reach 6 | 0.126 | 0.233 | 0.112 |
| the reach 8 | 0.126 | 0.234 | 0.110 |
| the reach 4, the window a quarter as long (C48) | 0.113 | 0.144 | 0.140 |
| **both, 6 and a quarter** | **0.094** | **0.139** | **0.093** |

- **The moved centre with a reach of four does as much as a reach of six from the old
  one** (0.109 to 0.113 on `135`–`138`); both together leave room should the need move
  back or on. More than 6 gives nothing.
- **The centre is not to be taken from here blindly**: three captures of one evening made
  it. `cylfuel.py trim` and a replay on every capture there is by then; the sum stays 528.
  **Built with 128 / 131 / 137 / 132**: the four the car's own trim stood on through the
  whole of `137`'s stop and the second half of `136`'s second, and the best of the replay
  on all 29 stops; no capture came between.
- **The bytes' own bounds are 124 and 140** (`cylfuel.LOWEST`, `HIGHEST`): from 137 cylinder
  3 has three steps up, not six. It stood at 140 once, for a minute (`137`); a bound of 144
  brought nothing in the replay, so 140 stays.
- **What it touches**: `TRIM_REACH` in `ecu/m59tel.py` and `ecu/cylfuel.py`, the live page,
  and **canfuel's CylConfig**: a digit is 5 ± 4, and at a step of five or six the converter
  to 9.0 says "not known". From its 9.1 on 1 and 9 stand for four or more (*the owner*, 26/12).
  **The sum tells the rest** (his): the four steps add to nought, so four digits add to 20; where
  they do not, a cylinder is past its digit, and with one alone there, which is all he has
  ever seen, its step is what the other three leave.
- *What it may not be hoped to give*: `137` stood at its reach and was the calmest stop on file.

**3, the quicker trim.** What a stop wants cannot be foretold, only followed faster. *The
owner's* question (26/12): with steps of two today, could it take up to four, in proportion
to the gap between the weakest and the strongest? Replayed on the same 29 stops with the new
centre and the reach of six; a step moves one cylinder up and the other down by it, so one
closes about 0.3 of a unit of the gap:

| the window, evaluations | the step by the gap, units | the distance from the targets | the first 3 min | gap over 1 unit | steps an hour |
|---|---|---|---|---|---|
| 256, today's rule | 1 from 0.3, 2 from 0.9 | 0.127 | 0.239 | 5.7 % | 38 |
| 64 | 1 from 0.5 | 0.099 | 0.170 | 2.3 % | 80 |
| 64 | … 2 from 0.9 | 0.094 | 0.151 | 1.8 % | 76 |
| **64** | **… 3 from 1.3** | **0.093** | **0.147** | **1.8 %** | **75** |
| 64 | … 4 from 1.7 | 0.093 | 0.147 | 1.8 % | 75 |
| 64 | the whole gap at once, 3 at most | 0.090 | 0.137 | 1.6 % | 97 |
| 64 | the whole gap at once, 4 at most | 0.091 | 0.139 | 1.6 % | 104 |

- **In proportion, yes; the fourth step brings nothing** (stop by stop −0.0006 ± 0.0010 of a
  unit for the third): ten seconds later the next step comes anyway. *Reasoned*, against it: in
  so short a window a misfire or two can make the gap, and a step of four is then eight
  steps of the fuel factor between two cylinders, for nothing.
- **Most of the gain is the shorter window's**, not the longer step's.
- The whole gap at once is a shade better and a third busier; not taken.
- It is code of ours turned (`trim_steps()`, `TRIM_DOUBLE`), not a byte, and goes through the desk.
- **Built so** (`m59tel.RULE_13`): the window 64, the dead band 0.5, a step of 1, 2 from 0.9
  and 3 from 1.3 units, the reach 6.

**4, the spark.** Release 11 gave the main map's row at 5,000 rpm one step from a load of 130
up, found over CAN on 63 s without a knock; `136` had 0.62 knocks a 10 s at 4,800–5,300 rpm
under 12 °C, on 2 and 3 (`refuted.md` D21, *Release 12's drive*). **The step back is the row as it
was in release 10**, 0.3 to 0.5 % of torque. The cylinders knock up to 5,900 rpm, where
the row at 5,600 has a part: it stays unless a drive before then shows it needs one too.

**5, the fuel.** Four steps less on 4 off the idle made the mixture level and the cylinder
weak at a light load: its roughness 1.03 for 0.5–0.7, the ECU's misfires at a steady light
pedal 1.6 a minute for 0.36. One to two steps back in the maps' cells from 1,800 rpm under
`A6` 48 alone, taken from 1 so that the sum stands; 5th at 65–85 km/h (`A6` 40–75) keeps its
level mixture above it, and the cells at the seam are chosen for that.
**Built so**: in the rows at 2,000, 3,000 and 4,000 rpm, cylinder 4 +2 at the load column 36
and +1 at 43, cylinder 1 −2 and −1; the column at 50 and everything over it untouched, the
ECU's own interpolation fading the step out between 43 and 50; the row at 1,480 rpm, the
idle's side, untouched. **So 1 and 4 stand up to four steps apart at 36 and two at 43**, a
step on each side of the pair.

**6, the injection's end.** *The owner*, 26/12 evening: thirty teeth earlier is what the
image runs by itself; the order once more tests it all the same, on the new image and from
the other side. *Measured* before the build, one order (`138`): the steps
−3.1 ± 3.4 %, `IdleHealth` −6.7 %, "not enough yet", the gain cylinder 2's alone while the
waiting trim held it lean (`evidence.md` S1, *The injection's end tried*). **It is not shown to
calm four level cylinders** — nor did the order on this image show it (`141`, below) —;
what makes it cheap to carry:
- **One byte, and the way back without a write**: `0x06CBD` 1 → 49, the recipe's `--stands
  tooth48+early30`. `ecutry.py --stand tooth48` keeps release 12's idle for every later
  start, and `--try tooth48+early30 tooth48` sets the two against each other as today.
- **Where it acts**: the car standing, the pedal let go, the engine under the trim's speed
  (1,200 rpm) and not in a start (`m59try.build_inject()`) — **at any coolant**. *Not known*:
  a cold standing idle with it; both orders ran hot. The factory's own start ends its
  injections 140–250° before that dead centre, thirty teeth make some 216 to 230°. The
  first cold start on the image is read for it.
- **The trim's centre** (1) is read on captures without it. Should the order once more show
  the end moving a cylinder's need, the centre is read again on a stop with
  `tooth48+early30` kept — release 12 keeps it on a STAND, no write. **It does move it**
  (`141`, below): 1 reads 0.12 of a unit rougher and 2 0.14 smoother under the earlier
  end, some two thirds of a step each way.
- **What it touches**: the recipe's `stands`, `firstlook.py --setting`, and **canfuel's
  `LAW_SETTING`**, 1 to its 9.0: the gesture's way back from 0 would keep `tooth48` without
  the earlier end. Answered by 10, below.
- **What it does to the lambda loop** (*measured*, the two orders): the loop's turn 0.1 s
  longer under the earlier end, 1.592 s for 1.492 at thirty teeth on `138` and 1.649 for
  1.558 at ten on `137` (`evidence.md` S1, *The injection's end tried*).
- Should the order once more say **B rougher**, the byte is his to say again.

**7, the clearing's frame** (was C21; the audit's A016.4). Every request of the fuel's, the
tuning's and the trial's is taken only as eight received bytes; **the clearing's frame
(`CLRFAULT`, bank 5, release 3's byte for byte) is taken whatever length the controller
received**. All eight bytes are compared, so a frame of seven could pass only on a final
`T` left in the object by a clearing before it, the engine stopped: a clearing nobody asked
for, 032 and the readiness reset with the faults. Small and unlikely; the length is looked
at (`CFG_3` against `8x`) before the key is compared.
**Run at the desk on both images**: frames of 7, 8, 7 and 3 bytes of the key, a wrong key
and 8 again clear 0, 1, 1, 1, 1 and 2 times on release 13 — **and 0, 1, 2, 3, 3 and 4 on
release 12**: behind one whole clearing every frame that brings the key's first bytes
passes there, more than the audit's reading gave it. Nothing on this bus sends 0x6B8 but
the tools and the converter's gestures, each eight bytes: no step for the car in it.

**8, the lambda loop's jump** (was C51). `0xA5E7`–`0xA5E8` `14 14` → `08 08`, 6 / 8 for 6 / 20:
the third step the same way after 10 / 34 → 8 / 28 → 6 / 20 (`swing`, `swing6`), the last of
which the loop's own rule foretold within a sixth.
- *Modelled* (the idle's twin with the burn's scatter as the warm stops taught it,
  `lab/calm.py`, two hours a rule, against release 12's rules): **the slow swing −8 %,
  `IdleHealth` −1.5 %, the loop's turn 0.12 s longer; the weak strokes and the misfires
  nothing** (+0.1 ± 0.9 %), which go with the mixture's mean and not with its swing (9).
- A jump of 4 gives −10 % for twice the slowing. Not a smaller ramp: 4 / 4 or 4 / 14 make
  the venting valve's test 8 % lean and more.
- The two cells are the map's first row at the loads 30 and 35: rolling with the clutch in
  under some 1,400 rpm they act as well, as at both steps before.
- **Too small for one drive or one stop to show**: held to the loop's own figures
  (`ecuframe.py --lambda`: the jump, the half cycles).

**9, the probe's threshold** (was C56; `lab/README.md`, *Step 5*). **The burn at the idle
goes with the mixture of its moment**: inside eleven stops the half turns with the lambda
controller over its own level have 2.6 ± 0.5 weak strokes a thousand fewer than those under
it, of 6.1; a network taught on what differs inside five minutes of a stop, and held to
captures it never saw, has −9 ± 1 % of the weak strokes for 0.3 % richer, −23 ± 7 for 1 %,
+39 ± 8 for 1 % leaner (27/12, the audit's A019.3: **on release 13's own three stops,
`140` to `142`, recorded after its weights, that network says no more than a line in the
controller alone** — `lab/README.md`, *The score*; what the stops say with no network
stands); and the ECU's misfire counts are weak strokes, a third of them counted. `refuted.md` C39 read the same on 24/12 and stays settled for its lever, the hold,
which buys the mean with a longer turn of the loop.
- **The lever**: the voltage from which the controller takes the probe for rich, `0x71A9`
  (125, 435 mV; 5 mV a count over 38; compared at `0x4C71`). Higher, rich is seen later and
  lean sooner, and the turn is no longer. That byte is the loop's at every load, so **it is
  a setting of the idle's trial** (`m59try.py`): `rich500` and `rich550`, the compare given
  138 or 148 while the car stands at the idle with the pedal let go, 125 everywhere else and
  by itself. The setting's bit 6; with it bit 2 chooses between the two, and without it
  is `half` as on release 12.
- **What it gives** (*modelled*, the same twin; its weak strokes are that network's word,
  and choose no setting since 27/12): at +0.27 % the weak strokes −7 ± 1.5 %, the
  misfires −6, `IdleHealth` and the steps nothing, the slow swing +1; at +0.53 % −14 ± 2.5,
  −9, +0.6 and +2. With the jump at 8 beside it (8): −15 % of the weak strokes, −12 of the
  misfires, `IdleHealth` −1.5, the slow swing −7. The two add; neither is much.
- ***Not known*, and only the car says: what shift a threshold makes on this probe.** It is
  a switch — 435 to 550 mV in 10 ms — so by the crossings alone 550 mV is +0.07 %. But at
  this idle its rich half turns reach 655 mV at the median and 590 at the lower quarter:
  16 % never reach 550 mV, and each of those is a turn in which the controller goes on
  adding fuel — more shift, and a swing less even. The twin's probe is slower and has +0.5 %
  for 550 mV (`lab/calm.py --probe`).
- *Against*: **a threshold the probe does not reach is a loop that runs rich to its limit**,
  and the plateau falls with a cool exhaust and an old probe — so never over 550 mV, and
  only standing at the idle, where the rear loop's integrator rests. More carbon monoxide
  at the idle (*general*; the emissions test reads it there; *not measured*), the idle's
  fuel up by the shift, and 032's idle cell would follow a setting that was kept: **nothing
  of it is kept before an order has shown the shift**.
- **How it is read**: `--try tooth48+early30 tooth48+early30+rich550` in one stop.
  `abtest.py` reads the four figures, and **the controller's mean under each is the shift
  itself**. A tenth of the weak strokes at two errors takes some five hours of alternation
  (`138`'s 24 minutes told the falls over 8 rpm to ± 18 %).
- **The built image on the desk's engine** (`m59loop.py`, the loop closed, burns without
  scatter): **0.21 % richer from 500 mV and 0.42 % from 550 mV**, the loop's turn no longer
  by more than 0.04 s. That engine's probe is a model's; the car's figure is the order's.
- **The pair stays 500 and 550 mV** (*the owner*, 26/12 night, asked whether the corroded
  wiring could have moved the probes' reading and a higher threshold be tried): on `136`
  both probes reach both ends — the front one 0 mV in 31 fuel cuts and 880 mV in 18 pulls,
  the rear one 10 and 820 — so no offset and no compression is seen
  (`lambda-adaptation.md`, *Settled*); 550 mV is under this probe's plateau at the idle,
  and a higher one would not be.

**10, the kept setting dropped by a request, RESTORE** (*the owner*, 26/12 night: the
converter's gesture is to respect the release's own setting, or the ECU is to have a
restore as the trim has — "anything, so that the converter is not rebuilt at every change
of a default"). Release 13 is the first image whose own setting is not release 12's, and
the converter's 9.0 asks for "the law on" by the value 1. **The third way was taken**: one
more request, operation `76`, that drops whatever setting is kept, so that the image's own
is in force at once and at every later start (`ecu/README.md`, *The order*). The
converter's 9.1 sends it for "on" and a STAND of 0 for "off" and knows no image's setting
but release 12's, which has no RESTORE and is asked for `tooth48` by name. *Why not the
other two*: a table of defaults by release in the converter is a new converter for every
image; the ECU sending its default is a byte of a frame and a rule to read it for what one
request does without either. **What it leaves assumed**: that an image's own setting has
the last tooth's law in it — Learn's digit and the gesture's direction go by that gain.

**Why the pulls and the warm stop both**: the row at 5,000 rpm is full throttle's, the fuel
for 4 the drive's at a light pedal, everything else the idle's.

**Why the converter after the drive** (*the owner's* order, 26/12 night: the ECU's write
and its drive first, the converter's 9.1 after them, the gestures tried there alone). A
captured drive has the converter out anyway. **Done in that order**: the drive 26/12
evening, 9.1 flashed the same night, within the hour of the drive's end; what 9.0 does on
release 13 — CylConfig "not known" for a cylinder five or six steps out, a parking-brake
gesture keeping `tooth48` without the earlier end — is 9.0's and gone with it. 9.1 is
right on release 12 too, should the order ever turn. **Checked in the car 27/12**
(*the owner*: the gestures tried, all in order; after the night's drive Learn 2222 —
the trim running, the image's own idle in force — and every page a real figure).
**Why the new requests are tried before the first start** (his, the same night: the frames
made anew verified over the USBtin, as every new frame is before a first start, 23/12):
the RESTORE and the clearing's length are code this image has for the first time, and the
desk is the only place they have run. With the engine stopped a request that goes wrong
strands nothing: `tooth48`, the STAND tried first, is release 12's idle, proved on the car,
and the write has reset 032 already, so the clearing costs nothing more. **Why the STAND
before the RESTORE**: a RESTORE with nothing kept changes nothing that can be seen; with
`tooth48` kept, "nothing kept, 49 in force" behind it is the request's own doing.
**What the gestures' test shows, and what it cannot**: Learn's digit turning says a request
was taken, not which — 9.0's STAND of 1 and 9.1's RESTORE both end at 2 — so the next
capture's first lines are held to "nothing kept". **Why the first cold idle is watched**:
thirty teeth earlier was never run cold (6). **Why `abtest.py --wheel` again**: the ECU has
no check of its own on the crank wheel's two constants, and the last tooth's law is in force
by itself.

**Predicted** (26/12, *reasoned*; on the drive by the protocol `--before 136 --expect grade=
common_all= rpm= fuel_lh= air= advance= hunt_rpm= lambda= --record release13`: the image by
itself moves nothing of these past what one drive shows):
- the trim: no byte at its reach for ten minutes together; the four's distance from their
  targets over the warm stop under 0.11 of a unit, 0.158 on `136`–`138`. `IdleHealth`: nothing one
  drive shows.
- the knock at 4,800–5,300 rpm under 12 °C no more than 0.3 a 10 s. *Miss*: over it in 60 s
  and more — then the row was not it, and 5,600 is looked at. **In intake air of 20 °C and
  over the spark at 5,000 rpm is now a step later than release 10's**: the intake-air map
  keeps release 11's step there (`ecu/README.md`, *Release 13*), 0.3 to 0.5 % of torque,
  the cautious side, nobody's wish; a pull in such air is read for it and not as a miss.
- 4's mean roughness at `A6` 22–48 down by 0.1 of a unit for each step, to 0.8–0.9, its counts
  under 1 a minute; the probe's 1 less 4 there **up to four steps apart at a load of 36 and
  two at 43** (5: the step is taken from 1 as well as given to 4; "two" was written before
  the cells were chosen), and level still in 5th, `A6` from 50.
- the injection's end (the figures of 25 and 26/12 stand): on the drive's warm stop nothing
  one drive shows — the idle's speed, spark, air and fuel as on `136`; in an order on the
  new image, `tooth48+early30` against `tooth48` with the four level, the steps 0 to 3 %
  smaller and "no difference" the likeliest verdict; the first cold start's misfires and
  its cold minutes' grade as on `136`. *Miss*: `tooth48` the calmer by more than its error,
  or a cold idle plainly rougher — then `--stand tooth48`.
- the loop's jump: the slow swing 6 to 8 % smaller, which one drive does not show
  (`hunt_rpm=`); **the jump itself a fifth to two fifths of release 12's** on `ecuframe.py
  --lambda`, which it does. **The loop's turn 0.2 to 0.3 s longer than on `136`'s stop**:
  0.12 s the jump's (*modelled*) and 0.1 s the earlier injection's (*measured*, 6), both in
  the one image — written 26/12 night, before any drive on it, in place of "the half cycles
  some 0.1 s longer" and a miss from 0.3 s, which counted the jump alone. *Miss*: longer by
  0.5 s and more, or the venting valve's test leaner than on `134`.
- the ECU's misfires at the warm stop (*reasoned*: 0.73 a minute with the four level on
  `135`, 2.35 on `136` with 2 at its reach): under 1.5 a minute. *Miss*: 2.35 and over.
- the threshold, off by itself: nothing. In an order, `rich550` against none: the
  controller's mean 0.07 to 0.5 % higher under it, the steps and `IdleHealth` no different
  in one stop. *Miss*: the controller at its limit, or the slow swing a fifth larger — the
  threshold is over this probe's plateau, and 500 mV is tried in its place.
- the clearing's frame: nothing on the car; `ecuclear.py --confirm` clears as before.
- the RESTORE: nothing by itself. `firstlook.py` before the first start has the setting
  49 in force and none kept; tried before the start, `tooth48` kept and then dropped,
  49 in force and none kept again; with the converter's 9.1 the gesture twice ends at
  Learn's last digit 2 and, by `ecutry.py` listening at the next capture, at 49 in force
  and none kept. *Miss*: any of the three requests refused or without an answer — no
  start, and the image back to the desk.

**What the night of the write answered** (26/12, `139`–`142`; `evidence.md` S1, *Release 13's
stop*, *The injection's end closed*, *The probe's threshold tried*; `refuted.md` D21, *Release 13's
drive*):
- **the write and the requests: as predicted.** `firstlook.py` GO before the start, 49 in
  force and none kept; the STAND, the RESTORE, both again over a key cycle and the clearing
  each accepted; `firstlook.py --idle` GO on the first idle; the wheel RIGHT (+24.4 / −3.1
  rpm on the whole drive).
- **the eight `--expect`: all as predicted** — the grade 23 for 31, all four's scatter 2.39
  for 2.68, the speed, the fuel, the air, the advance, the slow swing and the lambda
  controller inside what one drive shows. The grade is the lowest of 94 captures and under
  every earlier one; one drive, and the image is not set against release 12 in one stop.
- **the trim: no byte at its reach for ten minutes together, as predicted.** 2 stood at
  125, its reach, for parts of the six minutes of the stand after the write, the idle's
  air not yet learnt; in the warm stop 130–132 / 126–129 / 136–139 / 131–135, ending 131 /
  127 / 139 / 131. **The distance from the targets**: the replay's own figure is not made
  here; by a plain count over the stop — windows of 256 evaluations, each cylinder's mean
  less its target, the mean distance from the four's mean — 0.073 of a unit on `140`,
  0.097 and 0.116 on the two orders with the trim held, for 0.11 to 0.44 on the four stops
  of `136`–`138` by the same count. Nearer, as predicted, in that count.
- **the knock: not read where it was predicted.** At 4,800–5,300 rpm one knock in 55.5 s,
  0.18 a 10 s — every one of those seconds in air of 12 to 20 °C, none under 12 °C. The
  spark there 21.0° for `136`'s 21.75: the step is in force. **At 5,300–5,900 rpm, which
  the image left alone, 3 knocks in 94 s**, 2 of them in the 26 s under 12 °C. *Neither a
  hit nor a miss*. Both of those two are one pull's last seconds (the audit's A020
  K04.1). **No step at 5,600 rpm** (*the owner*, 27/12, after a night's pulls on the
  display, Knocks 4, cylinder 3 once in a long pull: the knock as it is is acceptable
  and watched; `refuted.md` D21, *The night's pulls on the display*; `../proposals.md`
  C59, closed).
- **cylinder 4 at a light load: the counts as predicted, the roughness not.** At `A6`
  22–48, a steady open pedal from 1,800 rpm, 239 s: one count on 4, 0.25 a minute, for
  `136`'s 2.05; its mean roughness 1.00 units for 1.02, where 0.8 to 0.9 was predicted.
  Four minutes; a second drive says whether the counts stay down.
- **the mixture: as built.** In 5th at 65–85 km/h 1 less 4 −0.4 ± 0.3 and 2 less 3 −0.4 ±
  0.3 of a step, level (`tunestep.py`: DONE). At a light load the ripple between 1 and 4
  is there where the cells were moved (3.6 mV at `A6` 30–40 for 0.7 on `136`) and gone
  from `A6` 50.
- **the injection's end, the drive**: the warm stop's speed, spark, air and fuel as on
  `136`; **the first cold start**: no misfire counted in its first nine minutes (three on
  `136`), `IdleHealth` 46 to 51 on the first idle, nothing said against it (*owner*).
- **the injection's end, the order** (`141`, `tooth48` against the image's own, the four
  level at 130 / 128 / 139 / 131): **no difference**, the steps −0.6 ± 4.6 %, `IdleHealth`
  21.3 → 21.2 — **as predicted** (0 to 3 %, "no difference" the likeliest). With `138`'s
  order −2.2 ± 2.7 %: under the 3 % of the rule the two orders were read by, "not worth it
  by itself". **The injection's end is closed**; the image keeps its setting (nothing
  shown against it either).
- **the loop's jump: as predicted; the turn a hair short.** The jump 0.39 % for 0.98, two
  fifths. The turn over the warm stop 1.81 s for `136`'s 1.63: +0.18 s for the 0.2 to 0.3
  written. The slow swing 3.60 rpm for 3.04 on the drive's stop and 2.72 and 2.49 on the
  two stops after it: nothing one stop shows, as written. The venting valve's test passed
  in the stand (828–838 s), the controller's move to the same ten counts as on `134`.
- **the misfires at the warm stop: as predicted.** 1.14 a minute (under 1.5); 0.80 and
  0.71 on the two stops after.
- **the threshold** (`142`, the image's own against itself with `rich550`): the controller's
  mean **+0.08 ± 0.13 %** under it, the steps +1.1 ± 3.2 %, `IdleHealth` 21.5 → 21.7, the
  slow swing 2.46 → 2.52, the controller nowhere near its limit — **as predicted, at the
  lowest end** (0.07 to 0.5 %): on this probe a threshold of 550 mV is the crossings'
  shift and no more, a fifth of what the desk's engine gave. Nothing kept, and nothing in
  it worth keeping: at a tenth of a per cent the twin's −9 % of weak strokes for 0.3 %
  richer is some −3 %, which no order of a stop can show.
- **the stand after the write**: *After every write*, below.

## Release 11 — why, and how it is read

**The owner's word** (24/12/2026, at the car): what was found that night fixed
in the maps, and the knock in warm air answered by the map of the spark by the
intake air, not by less spark in cold air.

**What is in it, cell by cell, and why each**: `../../ecu/README.md`,
*Release 11*. In short: the fuel and the spark as the correction gave them
(`refuted.md` D21, *The mixture by cylinder off the idle*, *The spark over CAN*);
the intake-air map's row at 4,000 rpm three steps down from 20 °C on and the
row at 5,000 one, since 4,572 rpm, where the warm knock came, is weighed 43 to
57 between the two and is floored; the idle's own four and the step of two on
the replay in S1, *The trim on release 10*; the image's own four on 0x6B6 (his
question, 24/12: does 5555 always say the same).

**The correction over CAN is not added twice** (his question): its record
closes with a sum begun from the image's release number, and a record that is
not whole is nought (`ecu/m59tune.py`, *The record*) — so release 11 does not
take release 10's. Every write so far has emptied that memory besides. Step 5
looks all the same.

**What its second drive was for was driven on release 12**, whose maps are these
(`136`, 25/12 late night). **The light pedal there** was for cylinder 4: rougher and with
more misfires at `A6` 22–48 over 2,000 rpm since it has less fuel there, but on
`132` most of that was driven with the A/C on. *Predicted*: its mean roughness
there again 1.0 to 1.3 units with the A/C off. *Miss*: under 0.8, as before the
fuel was moved — then it was the A/C. **It read 1.03: the fuel's** (`refuted.md` D21, *Release
12's drive*, with the rest of what `136` answered here: the mixture in 5th level; no knock in
air over 20 °C; **the knock under 12 °C 0.62 a 10 s at 4,800–5,300 rpm, a miss of the 0.3**).

**Predicted before it is made** (24/12/2026; what `132` answered is in *After a
change*, below): `--before 120 --expect rpm=
fuel_lh= air= wot_mg= wot_b7= misf_ecu= --record release11`. The four's sum is
528 as before, so the idle's speed, fuel and air stand; the spark's one per
cent of torque at full throttle is less than one drive shows. Beside it:
- **the ECU's own four on page 9: 131 / 127 / 136 / 134**, at every key-on, and
  0x6B2 the same before the first step of the trim (a write empties the trim's
  memory). *Miss*: any other.
- **the mixture by cylinder in 5th at 65–85 km/h** (`tunestep.py CAPTURE
  --release 11`): 1 less 4 and 2 less 3 each within one step of nought with
  every cell at nought, as `125` had them. *Miss*: over two — the maps then do
  not give what the correction gave.
- **the knock at full throttle**: in air under 12 °C no more than 0.3 a 10 s at
  4,000–5,300 rpm; **in air of 20 °C and over none at 4,300–4,800 rpm** in the
  pulls after the idle's quarter of an hour. One in 20 s would not decide it;
  two there are a miss, and the row at 4,000 goes a step lower. *`132` had two on
  1 at 4,077 and 4,105 rpm in air of 14 °C, half a second of a pull in 3rd: too
  short to count, the next pulls there say.*
- **the spark**: at full throttle the map's less the intake air's step within
  one step of 0.75 °CA (0x6B4 against `sparkmap.py`), 0x6B6's `spark_tune` 0.
- **the trim over the warm stop**: no byte at its reach for ten minutes
  together (on `130` 1 was for thirteen); at least one step of two in the first
  three minutes where the four begin 0.9 and more apart; the distance from the
  targets over the stop's first four windows under `120`'s and `130`'s; the sum
  528 throughout. *Miss*: a pair of steps of two going back and forth, which
  would say 0.9 is too near.
- **the advance at the idle is not named**: it goes with the stop's mean engine
  speed and the intake air over 40 °C, not with the image (*measured* 24/12,
  *What is left out of a comparison*, below; *this said the learnt idle air at
  nought after a write*).

**The converter's 7.1 to 7.3 never received 0x6B6** (*the owner*, 24/12, the
MFD's first time on any of the three: EcuVolt −0.1, IAT −50, CylConfig −1, Learn
10, the adaptations not known): ten identifiers and nine receive filters, the
tenth dropped by the hardware. The ECU was right throughout (`132`: 0x6B6 whole,
the trim running). Put right in 7.4, flashed the
same day, the display right with it (*the owner*); on the three before it the
brake's gesture did nothing and Knocks counted none that rose from nought
(canfuel's `changelog.md`).

**The converter's 7.1 halved the air** (7.2 in its place since 24/12, 7.3 the same day): the ECU halves the word it
stores as `CD6E` (`0x0DC57`) and makes the load of the one before
(`0x0DC5F`), so `CD6E` is as large as the `4E` the older frame sent; 7.1 takes
it for twice that. Its Air alone was wrong, put right in 7.2 (canfuel's
`changelog.md`): the consumption, the range and the torque are
made of other frames.

**Why the way back asks for `--expect image`**: release 9 does not know the
tuning's bytes in the kept RAM and takes them for foreign ones. Every write
so far has emptied that RAM; should one not, release 9 would run on its own
four, the trim off and every request refused, until the battery is off.

## `…-wot4-air-tel7` — why, and how it is read

**Asked by the owner** (21/12/2026, two things in one message and one
more after the answer to the first): **C15 started** — the front probe
in the ECU's frame more often than page 2's once in 40 ms
(`../proposals.md`, C15 until then) — and, **before it, the logs read
once more on whether the knock about 5,000 rpm is still too much and
whether the new image should take spark off there**; then, on the
answer (it rises with the intake air): **"adjust it so that it stands
within our limits of knock at an intake air over 30 °C too"** — the
summer in mind, when the intake reads 50 °C in a queue.

**What the logs said** (`refuted.md` D21, *The knock by the intake air*):
on the six frame captures on `wot4`'s maps (`94`, `97`–`101`) full
throttle at 4,800–5,900 rpm knocked **0.11 times a 10 s with the
intake air under 12 °C** (187.5 s, 2), **0.97 at 12–20 °C** (72.0 s,
7), **2.92 at 20–30 °C** (20.6 s, 6) **and 9.84 from 30 °C** (7.1 s,
7) — about threefold from one band to the next. In the winter's air
the row at 5,000 rpm is where `wot4` put it; in warm air both rows are
far over the rule, the row at 5,600 rpm (+3° over the original) the
more. **The original takes nothing off the spark by the intake air
from 5,000 rpm** (its map's last row is neutral; `ecu/README.md`, *The
spark by the intake air*), and that map is shown to act where it holds
anything (417 of 461 samples at 3,000–4,000 rpm in air of 20–40 °C).

**What is written**:
`cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7`, release 3, SHA-256
`d4e431f1…85d9`, 272 bytes from release 2 —
- **the intake-air map's row at 5,000 rpm at 30 / 30 / 26 / 23 / 22 /
  21 / 20 / 19** (0 / 9.75 / 20.25 / 39.75 / 50.25 / 60 / 75 / 90 °C):
  floored, 1 step of 0.75 °CA off at 12 °C, 3 at 16, 5 at 25, 7 at 35,
  8 from 40 to 50; nothing under 9.75 °C; the main map `wot4`'s, cell
  for cell. By a rate that about doubles with a step (1.9; `refuted.md` D21) the
  stretch at 5,300–5,900 rpm needs 2, 5 and 7 steps in the three warm
  bands to stand under 0.3 a 10 s, the stretch at 4,800–5,300 rpm 2, 3
  and 5. **Its cost**: half of it at 4,500 rpm (the rows at 4,000 and
  5,000 are weighed), where the knock asked for nothing, and a step or
  two more than the row at 5,000 rpm needed in warm air. Every step
  can be given back cell by cell (`sparkmap.py recipe … --air`) where
  a warm drive shows a row silent;
- **0x6B3**, the front probe of every pass of the running engine, six
  to a frame once in 40 ms (`ecu/README.md`, *The front probe at every
  conversion*): the ECU converts the probe once in 10 ms and sent one
  conversion in four. **Why not once a stroke**, as C15 had it: a byte
  latched at the stroke is up to 10 ms old and of no known age, four a
  cycle at the idle; every conversion is 15 a cycle, dated by the A/D
  scan's place in the frame. `…-tel6`'s code byte for byte beside it;
- everything else release 2's: the four maps, the idle's bytes and
  their requests, 0x6B0, 0x6B1, 0x6B2, the clearing over CAN. The
  records' compatibility is release 2's, so set B saved under release
  2 reads whole — **if the kept RAM outlives the write**, which was not
  known (release 2 went over an image with nothing saved): **it did
  not** — 0x6B2 said IMAGE after the write, and B was saved again on
  his word (21/12, before `102`).

**Why the pulls twice, and the stop**: the row moves nothing in air
under 9.75 °C, so pulls in December's night air (the intake at 8–16 °C
on `94`, `97`, `98`) read only that nothing else moved. **The warm
intake air is made by the stop**: `101`'s first pulls, six minutes into a
capture begun after the stop before it, ran at 44–36 °C and held ten
knocks in about 16 s of full throttle — the band the change is for,
in winter. The stop itself is 0x6B3's first reading at the idle (the
probe by cylinder is read on standing stops) and set B's second, with
`101` beside it.

**Predicted before it is made**:
- **the knock, by `ecuframe.py --knocks`' table by the intake air**
  (4,800–5,900 rpm at full throttle): **under 12 °C as before** — a
  stretch of 40 s or more at 0.3 a 10 s or under (the six: 0.11);
  **12–20 °C at 0.3 or under** where 0.97 stood; **from 20 °C, where
  12.5 s held 4 knocks and 7.1 s held 7 on `101`: none or one in each
  10 s of full throttle** (0.2–0.3 by the doubling). **A miss: three
  or more knocks in 10 s of full throttle with the intake over 20 °C**
  — then the steps were too few or the doubling does not hold in
  heat-soaked air. A band under 5 s on the drive is not read;
- **the spark itself**: 0x6B1's common spark a second and a half or
  more into a pull from 5,000 rpm stands on `sparkmap.angle()` less
  `sparkmap.air_steps()` at the frame's intake air (the main sum alone
  under 9.75 °C) — as 3,000–4,000 rpm stands on it today;
- **nothing else moves**: `--before 101 --expect rpm= fuel_lh= air=
  advance= d1= d3= d4= d2= weak3= misf_ecu= wot_mg= wot_b7= --record
  wot4-air-tel7` — the ring adds 199 bytes run once a pass and touches
  no cell the engine reads; the row lies above every engine speed of
  the idle. `pull_ratio` is left out: the warm pulls are fewer degrees
  on purpose. A figure that leaves its range is the code's until a
  second drive says otherwise;
- **0x6B3** (`ecuframe.py --probe`): 25 frames a second from the
  running engine's first pass, none before the start; its last sample
  the front probe of 0x6B0's page 2 of the same burst; **the scan's
  place one value, or two next to each other** — the pass locked to
  the scan, each pass a new conversion. A place that wanders through
  all thirty says they are not locked: then about one pass in ten
  repeats a conversion or skips one, the shared bytes count them, and
  the samples are dated one by one. The adapter's catch of 0x6B0 and
  0x6B1 is not to fall with 25 frames a second more
  (`ecuframe.py`'s report, `framecheck.py`).

**What it does not decide**: whether the ripple at 100 a second names
the cylinders better than page 2's — **read 21/12 on `102` and `103`:
the same ripple at half the error, the second harmonic the first one's
distortion, the pairs' means still unread** (`evidence.md` S1, *The probe
at every conversion*) — and the summer — these are heat-soaked
pulls on a winter night, small samples; `109`'s pulls (22/12) held
18 s from 30 °C with no knock (`refuted.md` D21, *Warm intake air on release
6*), and the summer is watched on the MFD (*the owner*).

## `…-tel6` — why, and how it is read

*Driven and read 20–21/12* (`98`–`101`): the base, A, F and B each had
its whole stop; **B kept in the ECU, no RESTORE** (*the owner*, 21/12);
the outcomes are in *After a change*, below.

*Written for `…-tel5` and kept: `…-tel6` does all of it* (below,
*Why `…-tel6` in `…-tel5`'s place*).

**Asked by the owner** (20/12: the audit's A012 taken in, the new
flash prepared): A012.5 and its design (`docs/audit/engine-health/A012-CAN.md`)
answer his wish to move the four idle bytes without a write and see
before the start what the ECU will use. **What it buys**: a set of
bytes tried on one drive and taken back at the ignition's next off,
with the image a write of them would make (`ecu/README.md`, *The
idle's four bytes chosen over CAN*: the same at every input, checked
at the desk) — several sets in one evening, a warm stop each, the
engine stopped between, no write and no 032 reset between.
**What it costs**: a write now, and code in the factor's path —
the wrapper's first instructions every pass, which the desk ran at all
65,536 inputs on the ECU's own lookup.

**Why `…-tel6` in `…-tel5`'s place** (*the owner*, 20/12 night, on the
audit's tel6 brief built the same day; `docs/proposals.md` C12 taken
in; `ecu/README.md`, *The idle's four bytes saved*;
`audit-responses.md`, tel6): the same choice before the start, and **a
SAVE kept in the ECU's retained RAM for every later start** until a
RESTORE, so a set runs over as many sessions and drives as it takes
with the laptop needed only to change it, and **the status says which
four, whose (IMAGE, TEMP, SAVED, FALLBACK) and the image's release
with the engine running too**. **A and B are saved, F is a SET over
the saved A** — the rougher one for its key cycle alone, the next
key-on giving A back (the brief's own order: a SAVE, a night with
nothing sent, a TEMP, a key cycle, a RESTORE) — and the RESTORE once
B's stop is held whole. **`--listen 5` with every request after a
drive**: the ECU judges nothing for 2 s after a key-on that follows a
running engine (the lock that holds through a stall and a restart), and
`ecufuel.py` sends nothing while 0x6B2 says locked. **What it costs beyond `…-tel5`**: bank 8's
code on every pass of the running engine (the lock bit once, the
status every 160 ms; the registers and the stack kept, at the desk),
and the records in RAM no instruction of the original names — **that
the RAM keeps them is the car's to show**: the first key-on after the
write IMAGE (FALLBACK would say something else keeps it, and nothing
is then sent), and A's SAVED after a night with nothing sent. *How
sure* (*reasoned*, the README's): the engine as on `…-tel4` with
nothing sent, about nineteen in twenty; release 2's status before the
start, about nine in ten; a request taken and read back, about nine in
ten of that; a SAVE there the next morning, about five in six.
The rollback is `cyl2860-…-tel4`, written as every image is.

**Release 2 — why** (*the owner*, 20/12 late night: look at it and put
it right; the recipe keeps its name and is written over). Release 1,
written at 21:37, **sent no 0x6B2** in the 60 s the session then
recorded with the ignition on and the engine stopped, and `ecufuel.py`
listening heard none: step 2 not passed, the engine not started on it.
*Found at the desk the same night* (`ecu/README.md`, *Release 1: two
statuses after the key*): before the start its code kept the burst of
the status it sent last and sent the next only on burst 0 **and** on
another burst than the one kept — true once, never after. The boot's
status and the first burst 0's went out within 160 ms of the key and
then none; a recording begun with the ignition on holds none, as the
car's did. The desk had run a burst and then the status's window, an
order the loop does not have, and never a second burst 0; release 1's
own image on the desk's loop as it is now run, turn by turn, sends two
statuses in a hundred passes, release 2's seven. **The status with the
engine running was not it** (his first guess that night): that part has
no such rule and is byte for byte release 1's, as are bank 8, the
wrapper and the fuel's maps — **124 bytes apart**, bank 5's part behind
the clearing, the release's byte, the checksum's balance.
- **What the capture gave beside it**: by 0x6B0's own clock the pair
  went as the count turned on burst 0, the status's, in 341 passes of
  341 — the wait is turning there, so the status's own window ahead of
  the pair is to be had; on burst 4 never (231 of 231 late). Release 2
  sends in the window, and where a burst has none, right behind the
  pair.
- **What no desk showed, the car did** (20/12 night, release 2): object
  13 sends — 0x6B2 before the start (124–430 statuses before each of the
  night's starts) and with the engine running, every request accepted
  and read back (`idle-log.md`, 20–21/12).
- **Nothing of the engine's differs between the two releases**: the
  steps, the sets and every `--expect` stood as written; `98`'s first
  frame read 032 0.0 / 0.0.
- **Release 1** was never started; release 2's first start (`98`,
  23:38) was the first of `…-tel6`'s code on the running engine's path,
  and moved nothing there (*After a change*, below).

**Why both halves of the protocol** (*the owner*, 20/12: the normal
protocol, the warm stop at its end): the code sits in the factor's path
at every engine speed — the wrapper's first instructions every pass,
from 1,480 rpm its jump to the lookup as before — so the pulls hold it
at full throttle and the warm stop at the idle; with no request both
should read as `cyl2860`'s. **The warm stop at the end is the second
stop on `cyl2860`'s four bytes** (`97` is the only one) **and the base
the two sets are read against**, the same evening, the same engine.

**The two sets — why these, from `97`** (`evidence.md` S1, *`cyl2860`
read*): **1 the strongest** (+3.0 % over the stop, +2.6 in its first 25
minutes) **with no misfire the ECU counted**; **2 the lowest** (−3.7,
about level in its first five minutes, −8.5 in its last — the drift
`94` showed on `fuel34b`, +2.8 to −3.4); **3 the most weak strokes**
(4.8 a thousand against 1.6–3.1) **and the most of the ECU's misfires**
(9 of 20 in minutes 0–25; 4 6, 2 5, 1 none). Both sets take two steps
from 1, the one with fuel to spare: **A gives them to 2, B to 3**.
- **The four's sum stays 528**, so the lambda loop's mean and 4's fuel
  after it do not move: **4 is the control in both**, and pair 1/4
  gives pair 2/3 0.75 % in both — on `97` the pairs were fed alike and
  1/4 stood 1.5 points over 2/3, about 3 points a per cent (`evidence.md`
  S1, *The four against their fuel*), so the pairs should come level.
- **A against B puts the same pair's fuel on 2 or on 3** — the question
  S1 left open, on which of the two what the pair lacks sits; and **A
  asks whether 2's sinking through the stop is its fuel**: if 2 sinks
  in A's windows as in the base's, it is not.
- **Two steps** (1.56 % of fuel) move a level by about 3.5–4 points by
  the fit's slopes; one step's 2 points is under a stop's spread
  (±2.6–3.6). Each set stays inside the fuel the stops already hold
  (`cylfuel.py model`: 1 −3.8…+3.8, 3 −0.8…+11.3, 2 −5.5…−0.8 %; A puts
  1 at −3.0 and 2 at −1.5, B 1 at −3.0 and 3 at +4.5) and inside
  `ecufuel.py`'s 124–140: no byte the fit has not seen.
- **What the fit says of them, plainly** (`cylfuel.py predict`): **A**
  levels 1 +1.1 → −2.6 and 2 −1.4 → +2.5, 3 and 4 unmoved, 1's weak
  strokes 4.3 → 6.9 a thousand, 2's 1.6 → 0.8 — **over the four +18 %**;
  **B** 1 +1.1 → −2.4 and 3 −1.9 → +1.3, 3's weak strokes 3.5 → 2.1,
  1's 4.3 → 6.9 — **+11 %**. No set within two steps of `cyl2860`
  lowers the four's weak strokes by more than 2 % (`cylfuel.py
  suggest`): the sets are for the levels and for each cylinder's
  answer read in one evening, not for a calmer idle by the count; an
  image is written from them only on what they show.

**Set F — why, and why before B** (*the owner*, 20/12, from the audit's
A014.5: "after the base and A, F"; `docs/proposals.md` C8 taken in):
**`1=130 2=128 3=128 4=130`, the factory's split at the warm idle** —
the same four the factory image gives at every input to 1,000 rpm and
`A6` 36 (962 of 962 at the desk, by `cylfuel`'s lookup against the
factory's mask and map; 5,678 of 65,536 over the whole map, so the
idle's alone), with today's spark, lambda gains, throttle model and
gate kept. **The question**: does 3's swell come back when 3 loses its
fuel on the current calibration? No stop since the fuel images has
shown one (`evidence.md` S1, *No swell of 3 since the fuel images*: the
deepest half minute −3 to −6 % on `85`–`97`, −22 % on `65` and `66`).
A swell back under F and gone on the base says the swell answers to
the fuel's split on this calibration — not which part (an injector,
the mixture's spread, a valve). The fit (`cylfuel.py predict`): 3 −1.9
→ −10.1 %, 1 +6.1, 2 +4.2, 4 −0.2, 3's weak strokes 3.5 → 13.4 a
thousand, the four's +68 %; the mean −2.3 %, which the closed loop
takes out. B, two more steps on 3, comes after: by A013.3 it expects
"not shown", where F's move on 3 is near a single reference's
threshold and its swell, if it comes, is unmistakable.

**Why the request is tried at once, before the drive** (*the owner*,
20/12): whether the RAM the records go to is clean (IMAGE at the first
key-on), whether the ECU takes a request and gives its own four back at
the ignition's next off needs no engine running — 0x6B2 says all three
with the ignition on — so it is known in two minutes after the write, not
after the two hours' drive and stop; the drive and its stop are then
read on an image already shown to choose and to forget. A SET serves
for it, so that nothing is saved before the drive. Set A's bytes
serve, being the first set the evening sends anyway; the ignition's off
before the start puts the image's own back, so the drive is still on
`cyl2860`'s four.

**How it is read**: `ecuframe.py` (its report, from `aftercapture.py`)
says the four 0x6B2 carried before the start — **the drive's IMAGE,
130 / 128 / 136 / 134 on cylinders 1 / 2 / 3 / 4; A's and B's SAVED, F's TEMP, each its own four**
(a capture whose 0x6B2 does not say so is not read as the set; the
lock bit, set for 2 s after a drive, does not matter).
**Only a settled status labels a capture** (the audit's A013.1):
the start seen, two statuses or more before it, the last two alike and
of the version, one start in the capture — **or, on `…-tel6`, more
than one with every status the first start's selection and one at least
after each later start** (*the owner*, 21/12, on `101`: the engine off
at a petrol station on the saved B is a valid run) — otherwise the report says
*NOT KNOWN for the run* and why, and the capture is not read as any
set; `cylfuel.py stops` refuses it. A status after the start
(`…-tel6` sends it with the engine running) is shown and labels
nothing — one with other four, another source or another release unsettles the run, and one whose CRC is not whole is no evidence either way (A015.3); a capture keeps its number by its bytes
whatever its file's name (`ecuframe.capture_id()`, A012.3). Then
`changecheck.py check NN --before 97` for the drive and `--before`
the drive for each set, with the `--expect` of *After a change*
(below); `cylfuel.py stops` on each, taking the bytes its 0x6B2 carried
— never the recipe's (a capture without 0x6B2 on this image is
refused). **A set splits a reading as a clearing does**: each is read
on its own bytes, never pooled with the image's. **A set's stop starts
from a calm drive that brought the intake air back to the start of the
stop before** (*the owner*, 20/12, on A014.3: a restart straight after
a stop starts at 40 °C and more and has none of the cool range), **the
base's from a drive with pulls**: minutes 15–20 and 20–25 are the ones
set side by side, 0–5 said with its history and the intake it started
at; 032 runs on through the three, read from the
frame at each stop's start and end.

**The same counts on every stop** (the audit's A013.2): the wheel's
pairs (`weak14`, `weak23`) need an overrun before the stop, which the
drive between two stops now gives as well — **the pairs are read by the camshaft's names**, `weak14n` and `weak23n` (1,000 × the pair's weak strokes over
its own strokes, the named warm windows pooled, as `weak3`), on all
three; the wheel's stay a cross-check where they read. Window by window
`cylscan.py --windows` gives each cylinder's level, its weak strokes
of its strokes and both pairs by name in 0–5, 15–20, 20–25 (25–30 only
if held whole) and 0–25, the windows never added; a window not held
whole is unavailable. The ECU's misfire counts beside them from the
frame, never added. The pairs by name have their own spread, from
`captures.csv` filled back for them (62 captures from `19`; the same
reading `add` makes): **1/4 ±1.35, 2/3 ±3.05 a thousand**, a single
reference's threshold 3.8 and 8.6 (the warm stops of
`cylinder-fuel.csv`, one image at a time, give ±1.1 and ±3.9).

**What one evening can show** (the audit's A013.3): **the fitted moves
are under one reference's threshold** — by `changecheck.py`'s rule
(twice a drive's spread × √2) A's 1 −3.7 against 6.2 and 2 +3.9 against
10.6, B's 1 −3.4 against 6.2 and 3 +3.2 against 9.1, 3's weak strokes
−1.5 against 13.7, the pairs by name +1.3 against 3.8 and −0.4 to −0.7
against 8.6: **"not shown" is the expected verdict for every level**,
and a "not shown" is no proof that nothing moved. The +18 % and +11 %
are the fit's mean weak rates, not a count from `97`. The model and the
base are **frozen before the evening**: `cylfuel.py`'s fit on
`cylinder-fuel.csv` as it stands with `97`, and the drive's own stop
as the base; each set read as its move in 15–20 and 20–25 with the
strokes it rests on, and the whole stop's pooled figure (`check`)
beside it, the two never mixed. **4 is a control only if the common
part held**: 032, the lambda controller's mean and its learnt state
from the frame at each stop's start and end, before 4's level is read
as unmoved — and 4's own trace beside it, since 4 has dipped by itself
for a minute with its byte fixed (`86`, `91`, `94`; A014.2). **The
windows are set side by side with the intake air, 0x6B1's `A6` and the
rear probe's state** (A014.3, A014.4): on `97` the intake rose 13.8 →
35.3 → 41.8 °C over 0–5, 15–20, 20–25 as 2 sank, and a restart starts
warm — hence the drive between two stops, which brings each stop's
start back to the same intake (*the owner*, 20/12; on `97` 42 → 10.5 °C
in about twelve minutes) — and a set's window is matched to the
base's by the intake as well as by the minutes; where they do not
overlap, no matched figure. If 2 sinks through A's stop as through the base's, the
shift of two steps did not stop it — which does not clear a share of
the fuel in it. The order (the base after pulls, A, F and B each after a calm
drive on its own bytes) is in every comparison; a second round
the other way round (`docs/proposals.md`, was C11) was dropped 22/12, the
trim having taken the fixed sets' place.
**A set in another session** is read against the base like the rest,
with the drive before it, the minutes the engine was off and the intake
said beside it; never against a set of another day as if the same.
**F's stop is read on the swell** (A014.3's criteria): every half
minute of 3 at −15 % or under, and the largest rise of 3 within 30–90 s
(8 points and more after a crossing is the old shape; a static deficit
is not), each reported apart, 202.3 by the frame beside it; 2 and 4
in view; around each such event two minutes either side kept whole
from the capture (both probes, 032, the spark, the load, the air, the
supply, the purge, the counts).

**The stop in fixed windows** (the audit's A012.1): minutes 0–5,
15–20, 20–25 and — if it runs 30 unbroken — 25–30, each on its own,
beside the whole 0–25; **never the last five minutes of a shorter stop
in 25–30's place**, no pause stitched to a later stop. With them, from
the capture: the oil, 032 and whether it had learnt, how much of the
stop the ECU's counter saw (the frame's catch), what was switched on or
off (the bus's states). Weak strokes, the ECU's misfire counts and a
fault code are three counts, read side by side, never added. Against
the stops after pulls on the same image in the same windows (`97`'s
2 fell 4.9 points from 0–5 to 15–20, `94`'s 6.2).
- **A swell within the 25 minutes, as after pulls** → `66`'s difference
  was the stop's length, not the pulls; the S1 ↔ the drive before
  relation weakens.
- **3 on its floor for all 25 minutes** → the pulls before a stop feed
  its swell; the relation firms, and the next question is what the
  pulls leave behind (the oil's and the head's heat, the deposits
  stirred, the adaptations).
- Either way one drive: a swell's first minute has ranged 0–17 into a
  long stop (median 2), so a calm 25 minutes is weaker evidence than a
  swell in it.

**Nothing changed, so nothing predicted** (`changecheck.py check`
without `--expect`). The air mass meter's state is read from its idle
figures only (003), there being no pulls.

## Step 3 — why, and how it is read

**Read on the image in the ECU** (*decision* of 11/12, made for
Stage Z and kept through every image since): a repair is read with
the captures on the same image as its baseline (today
`cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8`, release 9,
from `116`; at the idle release 7's `115` as well, the same there), or on the original written back before it.

**The owner's decision** (10/12 evening, after the review of 10/12, `../proposals.md`): Step 3
is **repair A** — the cleaner soaked in the chambers and inlet ports
through the plug holes and the runners, the upper intake off — **in
place of the cleaner drawn in through a vacuum hose**, **with no
leak-down or other reading before it** (*the owner*: the repair aimed
at 3's valves). What it was: canfuel's [`58982d9:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/58982d9/docs/engine-health/plan.md).

**Why this way** (*reasoned*, the review): drawn in, the cleaner
reaches all four as a mist; poured in, about 50 ml stand on **3's
chamber roof, both valves' heads and the edges of their seats** and on
the inlet valve's back, where the crust of the port photos sits
(`evidence.md` H1, 7/11) — **the place a valve of 3 that does not close
cleanly would be cured** (the review's odds about 65 % for that cause,
`../proposals.md`; chamber deposit about 10 %). **Filled to the plug's
thread** with the piston at the top on compression, because a soak at
mid-stroke lies on the crown only (`evidence.md` H1, *How the seat is
reached*). **3 and 4 first** (the ports and chambers rank 3 > 4 > 2 >
1); **one cylinder at a time** because only the cylinder at the top on
compression has both valves shut (*general*). **No maker's procedure
for this engine**; Kia/Hyundai's TSB 23-EM-007H and GM's bulletins are
the pattern; **no recovery rate** is known (`evidence.md` H13), and no
owner's report of one cylinder's idle misfire cured by a soak was
found. **Which product**: the owner's choice; the label wins.

**What it cannot mend** (*reasoned*): a seat face burnt or worn, a
guide worn, a tappet that sticks (the review's ~8 %), oil down a stem,
coolant — those want the camshaft out or the head off
(`../proposals.md`, *The repairs beyond it*).

**The top-ups, a reading at no cost** (*decided*): the chamber stands
at the plug's thread with both valves shut, so what it loses goes past
a seat or the rings. **Cleaner in 3's inlet port before any was poured
there** names its inlet seat; **3 needing more than 4 to stay full**,
with nothing in the port, points at its exhaust seat or its rings;
read only as 3 against 4. The plugs' photographs are `open.md`'s 8v
(H18; H20, settled 27/12, `refuted.md` C44).

**The rounds, the jars and the end** (*the owner*, 10/12 night).
**The colour is no proof by itself** (*reasoned*): the first round
comes out dark whatever the seat does, so what is read is **round
against round**; the jars are that record. **At most four rounds a
cylinder** (*decided*): each sends a little solvent past the rings, so
the oil change follows and **a few millilitres of oil go into each
soaked cylinder before the first turn** (*general*). **Each cylinder
drawn empty before the crank moves on**. **The port only to the
valve's back** (*reasoned*): solvent kept away from the stem seal's
rubber.

**Why the drive and the oil after** (*the owner*, 10/12): the step
changes the oil with BG EPR as on 26/10 (H13's ring form). **The
capture after reads the soak and the flush together and cannot tell
them apart** (*decided*); 26/10's flushes moved nothing known on the
idle (`idle-log.md`). **Why item 12**: on 26/10 the flushes left
P0507 and P1582, 055 at −2.78 g/s against VW's ±1.50; 055 learns only
at a warm standing idle and came back inside after about 13 minutes
(`vcds/vcds-step6a-055-relearn-014-055-001.csv`). The capture is read
on an idle air adaptation that has relearnt.

**What mending 3 would give, measured** (`58`, 3 level for 32 minutes;
`../proposals.md`): the grade about 36–42 instead of 60–65 (by the converter's rule
from 7.5; 61–67 by the older one), 014 about 0.3 a
minute instead of 3–5 — **not by itself the zero of *When S3 closes***.

**Predicted before it is made** (`changecheck.py check NN --expect
floor_d3+@H13 swells_h-@H1 grade-@H1 --record "Step 3 soak 3 and 4,
EPR flush"`): a deposit on 3's chamber or seat that the soak takes
brings 3's floor towards zero (H13); a valve of 3 that now closes
cleanly ends or thins the swells (H1), and the grade falls with them.
**Nothing moving** reads against the deposit forms the cleaner
reaches — a burnt seat, a stem, a tappet are left, and the review's
Stage 2 (the camshaft out) is next by return. **H1's first form is
now a valve late onto its seat, a stem dragging in its guide**
(*agreed with the owner*, 14/12 night; `evidence.md` B1): the port soak
wets the inlet valve's stem where it enters the guide and does not
reach an exhaust valve's, so nothing moving would not read against
H1 — Stage 2 is what cleans a stem and feels its guide. **With 1 and 2 soaked as
well** the list-A form of H13 adds `common-@H13` (`evidence.md` A2). 032,
055 and the full-throttle air are watched, predicted by nothing.

## The charger and the USBtin — why, and settled

**Settled 20/12/2026 night** (*the owner*: recorded as solved): the
USBtin's GND wired by one DuPont lead to the ground pin of the MFD's
connector B (a proper connector perhaps later, his choice). With the
laptop on its charger, the ignition on and the engine stopped, a minute
(52,730 frames) and then five minutes (259,232, the car's battery
charger plugged in too part of the way) held **no malformed line, no
`r`/`T`, no line twice, no identifier outside the bus's sixteen**, minute
by minute; the two minute trials the same evening without the ground
held 115 and 116 lines twice and 14 and 20 impossible identifiers. The
adapter flagged a data overrun (frames dropped whole, none damaged) at
the end of the five minutes: watched on the first drive on the charger.
**Every capture is checked after its first minute** with
`tools/framecheck.py` (*the owner*: should the lead ever be forgotten),
DAMAGED told him at once; it reads every capture of 19/12 clean and
every trial of 20/12 without the ground damaged.
The captures: `raw-captures`, `2026-12-20_usbcheck-gnd-tel6_…` (the
minute); the five minutes not kept.


*Measured* on 20/12, `97`'s session: with the laptop on its charger —
a 12 V inverter in the lighter socket and the laptop's own adapter —
about one line in a thousand came malformed and others twice, with
identifiers and figures that cannot be (knock retard of 191° with the
engine stopped). Two other USB plugs-in changed nothing; **the charger
out, it stopped at once, the charger in, it came back, the charger out,
it stopped again**, and the 55 minutes after held none. *The owner*: he
has recorded with the same charger for years, and the USBtin, wired
straight to the bus, has no ground connected.

*Reasoned*, not shown: without a ground the charger's noise returns
through the adapter and the CAN pair; a damaged frame would seldom pass
the bus's own checksum, so the damage is made in the adapter, behind
it. Why on this night and not before is not known.

**Every whole capture in the release looked through** (20/12, the
cloud session; a scratch scan, not kept, of each `.gz` streamed: lines
that are not a well-formed `t` frame with its length, `r`/`R`/`T`
lines, a line the same as the one before it, identifiers outside this
bus's eighteen): **none of the 71 before 20/12 holds the charger's
damage**. 58 have nothing; 13 a burst or two, of 4 to 100 lines inside
a few seconds, **at a key-off or a key-on and nowhere else** (0x050
repeated in the same millisecond as the bus goes quiet — a frame no
unit acknowledges is sent again — 0x000, 0x058, 0x078, 0x07F beside it
with 0x050's bytes; 0x767, 0x1FF, 0x1C7 at a wake), and at most two
`r`/`T` lines, at a capture's very end: the bus's own edges, which the
fixtures' filter drops or which carry no running engine.
**20/12's four**: the trials 1, 2 and 3 with 45, 19, 8 malformed lines,
90, 72, 45 `r`/`T`, 587, 431, 282 twice and 30–40 identifiers that
cannot be; capture 4 the same until line 61,236 (14, 50, 280) and
**clean after it** — the fixture `97` has one 0x1A0 frame twice at
its line 395 and nothing else.

## The tools off VCDS's logs — why, and what was done

*Taken into the plan by the owner 20/12/2026* (`../proposals.md` F4
until then); **a captured drive needs no VCDS log** (*the owner*, 20/12:
"nahrávané jízdy už VCDS nepotřebuji"). **Why**: 0x6B1 carries 003,
004, 055 and 056 among others, held to VCDS on `94` and `96`
(`ecu/README.md`, *The second frame, read on the car*).

**Done 20/12/2026** (`tools/changecheck.py`, its docstring and
`second_part`; `tools/aftercapture.py`; `tools/minutetable.py`;
`tools/weakcontext.py --spark`): the idle's `air`, `throttle`,
`idle_reg`, `learnt_air`, `supply` and the pulls' `wot_mg` from 0x6B1
where no VCDS log gave them, `advance` and `spark_gain` from an image
ending in `-tel4` alone; each figure the frames gave in VCDS's place
named in the row's `src`, and `check` says where a series changes its
source. **The check, the same seconds** (`changecheck.held_to_vcds`,
`test_changecheck.SecondFrameTest`): on `94`'s standing 055.2 +0.002,
055.3 +0.004 g/s and 004.2 +0.001 V over 258 samples, 003.2 −0.012 g/s
and 003.3 +0.008° over 61, the pulls' air a stroke 515.6 against
517.8 mg over 162; on `96` (`-tel4`, a cold idle) 003.4 +0.12° over
999 samples and the spark's gain −0.190 against −0.195 °/rpm.
`-tel3`'s b6 at a standing idle read 1.4° over VCDS's: no advance from
it. **Where the series steps**: the frames read the whole warm idle,
VCDS's 003 only what its log covered — on `94` the plate 2.12° over
every warm minute against 1.51° over the 62 seconds of the 003 log
(1.50 by the frame on those seconds).

**Done 20/12/2026, the rest** (the owner's "Ano"): `knockscan.py`,
`loadaxis.py`, `altfactor.py` and `weakcontext.py --vcds` read a
capture with the frames where they read a log (`ecuframe.sampled()`,
`ecuframe.vcds_log()`): `knockscan.py` 020's four fields from 0x6B0,
full throttle by 0x6B1's plate, the spark from `-tel4` and under
`--cells` the ECU's own `A6` — on `91` 13 knocks, 5 on field 2 and 8 on
field 4, where `ecuframe.py --knocks` reads 5 and 7 and one value put
back; `loadaxis.py` the ECU's own `A6` and D, nothing inverted, and the
rebuild of D from `C00D` and `9A` held to the `CA92` it sends — 16,181
of 16,234 samples at the corner on `97`, 13,510 of 13,537 on `94`;
`altfactor.py` 003 and the load field from the frames with the ECU's
own `A6` — `--direct` on `94` and `97` every stable minute within 0.02
(medians −0.005 to +0.013), where 003's air for `A6` read −0.025 —
and `--check` on `97` *fits*, on `94` *does not fit*; `weakcontext.py
--vcds` the fields the frames carry every 0.1 s. **The session's
clock**: canfuel's `usbtin_capture.py` (`f520c7d`) writes the laptop's
date and time just before the first frame (`# host clock at the first
frame: …`, which every reader skips), `canlog.host_clock()` reads it,
and `changecheck.py add` dates a session by it where no VCDS log does —
`--date` only for a capture without the line, every one before
20/12/2026. The filtered fixture keeps the line (the filter's `^#`).
**Two ways
for the engine's fault memory** (*the owner*, 20/12: the VCDS cable is
quicker to plug in than the USBtin, which takes the MFD out): with the
USBtin in, read off 0x6B1 and cleared over CAN (`ecuclear.py
--confirm`, on his word); without it — a write alone, the MFD in — by
VCDS as before. **After a write the cluster's and the gateway's
sporadic "no communication" codes are left, and the basic setting 098
is not run** (*the owner*, 26/12: both out of the plan; options he was
asked about after every write from 20/12 until then; *After every
write — why*, below; after a battery disconnect or a throttle body 098
stays a step, `vcds.md`). **VCDS's alone**: the other units'
memories and any block neither frame carries.

## After every write — why, and how it is read

**The first ignition left alone, and no 098** (*the owner*, 26/12/2026, on the
reading of 098 in the image: `../../ecu/README.md`, *The throttle body's adaptation,
and what a write does to it*).
- **Why no 098**: the adaptation's eight values — both pots at the two ends of the
  positioner's travel and at rest — are in the ECU's serial EEPROM, which a write
  of the flash leaves alone. At the first ignition-on after a write the ECU takes
  them back by itself and runs the positioner over the six points between the ends
  (*run at the desk*, with a model throttle body and EEPROM). 098 finds the two ends
  anew: the same two. It was run after every write from `ecu8` to `cyl2860` and no
  effect of it was ever seen; optional from 20/12, out of the plan now.
- **Why the accelerator waits**: in that first second or so the positioner is moving
  through the points, and for 20.0 s from the key the ECU holds the plate where the
  start wants it and then lets go — the buzz and the click (*measured*: `120`, `134`,
  `136`, the plate at 7.4 to 11.3° and back at 5.6° at 20.02 s; every ignition-on has
  it, not a write's alone). At the desk a pedal pressed during the pass over the six
  points did no harm, and one pressed while the two ends were being found left
  "ERROR", a wrong closed stop and P1579 until the next 098. **The car's first
  ignition after a write was never captured from its start**, so the pedal is left
  alone until the positioner is quiet. An engine cranked in that first second left
  the six points as computed, not read, with no fault, at the desk.
- **How it is read**: a capture begun before that ignition shows the pass on 0x6B4's
  plate and the hold's end at 20.0 s; a fault of the throttle body on the fault page
  after a write (P0120–P0122, P0510, P1543–P1580) is the sign that 098 is wanted
  after all (`vcds.md`, *What the manual specifies*).
- **Why the other units' entries are left** (*the owner*, 26/12/2026): a write keeps
  the ECU silent on the bus for as long as it lasts, and the instruments (17), at
  times the gateway (19), store 01314, the engine's control unit without
  communication, sporadic
  (`../../test/fixtures/vcds/vcds-stagez8idle-after-write-faults-unit17.txt`,
  `-unit19.txt`). It lights nothing and bears on no reading; a sporadic entry that does not
  come back a unit of these years drops by itself after some 40 to 50 key cycles or
  drives (*general*; not checked on this car). They cannot be reached over CAN, so
  clearing them was the one thing that still brought the VCDS cable in after a write
  with the USBtin in. An 01314 read in those units later is held to the writes' dates
  (`../../ecu/changelog.md`); VCDS clears them whenever he chooses.

**The stand**: in the plan on the owner's word (24/12/2026); it was `../proposals.md` C45.
**Every write sets the learnt idle air to nought** (055.3, the word `C4CE`; the
battery off does the same; `../../ecu/README.md`, *The learnt idle air, and what
every write does to it*), a warm idle wants some −2,500 counts of it, **and the ECU
learns no more than 512 counts in one idle**: from 85 °C of coolant, after 20 s of
idling, towards where the regulator stands, with a time constant of 50 s. So it
took four to six warm stops (*measured*, `94`–`132`: ten stops moved it by exactly
512 each, in 10 to 31 s, beginning 20 to 49 s in), and until then the engine came
to every stop with too much air: 50 to 270 rpm over its target for up to 25 s,
swinging ± 20 to 27 rpm there.

- **An opening of the throttle begins a new idle for it**, with its own 20 s and
  its own 512 (*read in the code*; seen once on the car, on `96`: one blip at a
  stand, and 20 s after it the value went on). One stand can so do what the stops
  did; the 45 s between two touches are those 20 s and the step's own time.
- **Run at the desk** (24/12; release 11's own program on `ecu/m59loop.py`'s
  engine, given as much air too much as the car has after a write): it hangs at
  1,070 rpm and is at 845 after half a minute, as the car does (`132`: 1,050 and
  26 s); the first 512 are learnt 31 s into the idle, and each touch lets the next
  512 begin — −512, −1,024, −1,536, −2,048 —, **at the car's own pace as at the
  desk's quick one**. **A touch so light that the ECU still takes the throttle for
  shut, some four degrees of the plate, begins nothing**: hence about 1,700 rpm.
- **The coolant at 85 °C and over** is what its learning wants — it learns nothing
  under it —, and from 24/12 the stand was made on it; **from 28/12 the stand waits
  for the oil at 90 °C, band 1 and the converter's test** like any first stand (*the
  owner*; *The first stand of a drive — why*, above), by which the coolant is long
  over it. **The
  everyday state and the A/C off** because what it learns is the air this idle
  needs: a stand with another load on would teach it that load's (its limits are
  ± 5,120).
- **What is expected** (*reasoned*, and by the desk's run): 055.3 after the stand
  where four to six stops used to bring it, −2,200 to −2,800 counts; **the engine
  no longer hanging over its target, nor ringing there, at the first four to six
  stops after a write**; **the wait for a stop's own figure on the display
  shorter** — 8, 13 and 18 s on the three stops with the air learnt again, 17 to
  24 on the twelve without (*The converter's 7.5*, [`plan.md` at 5e59867](https://github.com/PoJD/aqyecu/blob/5e59867/docs/engine-health/plan.md)); and a drive after a
  write compared from its first stop on (*After a change*, *What is left out of a
  comparison*, below).
- **How it is read**: on a captured session from the bus — 055.3 a step of 512
  further some 20 to 50 s after each touch (**the live page's standing view says
  it as it goes**: the regulator, the steps left, and LEARNT once it has stood
  within ±0.20 g/s for 10 s; `tools/idleair.py CAPTURE` after it, stop by stop), and at the stops after the stand the
  seconds over 30 rpm above the target against the ten drives made after a write
  without it (`92`, `94`, `97`, `98`, `102`, `104`, `115`, `116`, `120`, `132`).
  With the MFD in, by `IdleHealth` at the stops after.
- **Done on the car for the first time after release 12's write** (25/12, `134`;
  *measured*, `tools/idleair.py` and the word itself): the car stopped with the
  learnt word at nought and the regulator at −2,900 counts; **the first 512 came by
  themselves a minute into the stand, and then nothing for two minutes, until the
  first touch**; the five touches (2,260 / 2,600 / 1,780 / 2,390 / 1,910 rpm, 48 to
  65 s apart) took it to −1,024, −1,480, −1,690, −1,890 and −1,955 counts, each
  step smaller as the regulator came home: **−0.07 g/s at the stand's end, eight
  minutes after the car stopped**, and `idleair.py` LEARNT five minutes in, before
  the fourth touch. Through `135`'s 44 minutes it went on to −1.30 g/s (−2,380), the
  regulator at −0.02. **As expected, a little short of the −2,200 to −2,800 at the
  stand's own end.** *A miss* would have been 055.3 standing still after a touch at
  85 °C and over, or a stop after the stand that still hangs.
- **Done again after release 13's write, and the stops after it read** (26/12, `140`):
  the stand from 807 s, five touches, `idleair.py` LEARNT at 1,155 s — six minutes —
  with the regulator at −0.11 g/s and the word at −1.05; −1.13 g/s at the drive's end.
  **The two arrivals after it do not hang**: at 1,814 s the speed 828 rpm at the highest
  and at 2,505 s, the warm stop's, 813, no second over 830 rpm at either, for 12 s of
  the first forty over it at `136`'s arrival of 2,383 s with the air long learnt. **As
  expected.**
- **The other way, a byte that lets one idle learn five steps, was not taken**:
  the stand costs nothing (`../proposals.md`, *Declined, settled or tried*).

## After a change — why, and how it is read

**Every change on the car is read by every reading the tools make, not by
`IdleHealth` alone** (*the owner*, 29/11). `tools/changecheck.py` measures
the capture after the change — the idle, cylinder 3 and the others, the
governor on the bus, VCDS and the ECU's own frame at the warm standing
idle, 032, the cold start, the drive off idle and the pulls, the
temperatures; about ninety figures —
into `docs/engine-health/captures.csv`, and sets each against **every
capture since 24/9** (*the owner's choice*, 29/11) and the captures
before the last change, in their own drive-to-drive noise.
`docs/engine-health/captures.svg` draws the twelve that read a change
best, the changes marked.

**Why the protocol goes by what the change can move** (*the owner*,
19/12/2026; from 29/11 until then every change got the pulls and the
25 minutes both): a figure compares only with the same figure taken
the same way, so each half stays as it was — and a half the change
cannot reach only spends the evening on showing that.
- **The warm stop belongs to a change that can move the idle** —
  anything the engine uses at 760 rpm on a load of 20–30: the spark
  and the fuel there (the cylinders' factors, the lambda loop, the
  adaptations), misfire detection's thresholds, the idle air; and
  every part of the ignition, the injection, the intake and the valve
  gear. The 25 minutes because 3's first swell comes 12–24 minutes
  into a warm stop (`evidence.md` S1, *The swell's shape*); **the longest
  stop is read in two fixed phases**, minutes 2–10 and 10–25.
- **The pulls belong to a change that can move full throttle** — the
  maps off idle (the spark under load, the enrichment, the throttle
  model, the cap on the load), the knock control, the air mass meter,
  the fuel's supply: the air a stroke at full throttle and the torque
  the acceleration needs show the meter's two states (H23, settled 27/12, `refuted.md` C46), with 003
  logged through them, and the knock control's retard rides them. A
  drive without pulls has no `wot_b7`; the meter's state is then read
  from the idle's air alone.
- **Both for a repair or a part**, whose reach nobody knows
  beforehand, and for a change that reaches both.
- **Which of them a change gets is written in its step in Part 1 and
  reasoned here, when it enters the plan.** A write resets the
  adaptations whatever it changes: that is a circumstance
  (`adapt_fresh`), not a reason for the stop.

**What VCDS still logs: nothing on a captured drive** (*the owner*,
20/12; 19/12 until then, below, for an image with 0x6B0 alone): on an
image that sends the ECU's own frame (`…-tel2`, `90` on) the
capture itself carries 014.4 and the misfires by cylinder, 020's four
retards, 033, 036, 032, 202, 204.1 and 006.4, and `changecheck.py`
reads them from it (`frame_part`); from `…-tel3` 0x6B1 carries the
rest (`second_part`).
- **On 0x6B0 alone, 003 is what the frame lacks**: the air, the plate and the spark —
  the idle's `air`, `advance`, `throttle` and the spark's gain, the
  pulls' air a stroke, the spark against a map's prediction. Logged
  alone it comes about three times as often as in a log of three.
- **There, 014 beside it on a drive read on the idle, for `misf014`
  alone**:
  that figure's series since 24/9 is what a prediction is read
  against, and the frame's own count (`misf_ecu` — every count, where
  VCDS's row a second catches some; `91`: 9 against 7) has one warm
  idle behind it. It leaves the log when `misf_ecu` has drives enough
  of its own to be read against.
- **055 is on neither 0x6B0 nor the display**: there 20 s of it at
  the end of a warm stop, for the idle regulator and the learnt idle air.
- **003 and 055 are both in 0x6B1 since `…-wot4-tel3`**, and the tools
  read them there (*The tools off VCDS's logs*, above): a captured drive
  on the image in the ECU logs neither, nor 014 — **`misf014`'s series
  ends at `94`**, and a change is read on `misf_ecu`.
- **032 is the frame's on a capture** (its first and last frame) **and
  the display's between** (Adapt1 and Adapt2 on page 6, live — the
  ignition on is enough — and photographed with every drive). Before
  a write he reads it off the display, because the write resets it
  and the capture begins after.
- **The fault memory**: on a capture with 0x6B1 its fault page, the
  first and the last (`ecuframe.py --faults`, `aftercapture.py`); by
  VCDS before a write and on an image without the second frame.

**One capture shows only a change larger than the spread between
drives** (the grade over minutes 2–10 of a long warm stop has run
45–70 since 12/10 with nothing changed); anything smaller wants a
second capture or the display's days. **The circumstances are figures
too** — the stop's length, the high revs before it, the oil, the
tank, whether 032 began at zero.

**What is left out of a comparison, or waited for** (24/12, *measured* on
`94`–`132`; `evidence.md` S1, *The jumps to 60 and 70*, *The electrical load*):
- **The first four to six warm stops after a write, or after the battery was
  off, arrive worse than the ones before it, whatever the image**: the learnt
  idle air starts at nought, and the engine hangs over its target and rings as
  it comes to a stand. `92`, `94`, `97`, `98`, `102`, `104`, `115`, `116`, `120`
  and `132` were driven so. An arrival is compared once 055.3 has come to about
  −1.1 g/s; until then the seconds over 30 rpm above the target are left out. The
  long stop itself, some minutes in, is not touched by it. **It can be had in one
  stand** (*reasoned* from the code, seen once, on `96`, and run at the desk): the
  accelerator touched begins a new idle for it, so five touches 45 s apart, the
  coolant over 85 °C and the A/C off, should take it nine tenths of the way —
  **in the plan after every write since 24/12** (*After every write*, above; *the
  owner*); done for the first time after release 12's write, 25/12 (`134`: −1.06 g/s
  at the stand's end, the regulator at −0.07).
- **Some fifteen seconds in the drive's first long warm stand**, from 18 to 26 s
  into it: the venting valve's test (7 points).
- **The radiator fan's runs**, 18 to 20 s in every 75 to 110, and any other
  electrical load: 13.7 points off the grade. Two stops are compared without
  those seconds, or with the same share of them.
- **The advance and the fuel** go with the stop's mean engine speed (−0.19° a
  rpm) and with the intake air over 40 °C (−0.17° a °C, the ECU's own curve): a
  step in either is read against those two first.

**Each change is predicted before it is made**, and the verdict is read
on the prediction (`changecheck.py check NN --expect ... --record
CHANGE`): with some ninety figures two or three shift by chance on any
drive, so a figure nobody predicted is only watched, and counts when a
second drive repeats it. *KEY+* and *KEY-* say which way a hypothesis
moves it, *KEY=* that it should not move, *@H* which hypothesis says
so; each outcome is kept in `docs/engine-health/predictions.csv`, and
`changecheck.py score` gives each hypothesis's record, read when the
ranking is.

- **Done, their predictions and readings kept** in `predictions.csv`
  and `idle-log.md` — every change from Step 1 (8/12) to `…-wot4-tel4`
  (`94`, 19/12: six of `…-wot4-tel3`'s seven `--expect` met, the
  advance by 003 above its range on the 17 s VCDS logged it at the
  stop — watched until a second drive; `96`, 19/12 late night:
  `…-wot4-tel4`'s 003.4 *agrees*, its prediction the frame's own); the
  text of each as it stood: this file at
  [`27bb6c3`](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/plan.md),
  `…-wot4-tel3`'s at
  [`2518fc7`](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md),
  `…-wot4-tel4`'s at
  [`ae227e4`](https://github.com/PoJD/aqyecu/blob/ae227e4/docs/engine-health/plan.md);
  **`cyl2860`** (`97`, 20/12: its `--expect d1+ d3+ d4- d2- weak3-
  weak14- weak23- rpm= fuel_lh= air= advance=` — the four levels the
  way predicted, none past a drive's spread, the weak strokes not
  shown, the idle's four `=` as predicted; *within the noise* was what
  it predicted of one drive) at
  [`b5fae0d`](https://github.com/PoJD/aqyecu/blob/b5fae0d/docs/engine-health/plan.md).
  **`tel4`'s warm standing idle** was not read on its own: its first,
  `97`, came on `cyl2860`, whose `advance=` stood for it — 9.6° from
  the frame through the whole stop, inside the range and beside the
  captures before (9.8°), so `94`'s 10.7° over 17 s was not repeated.
- **`…-tel6` and its three sets, read** (`98`–`101`, 20–21/12; the
  text of each as it stood: this file at
  [`c9eb29d`](https://github.com/PoJD/aqyecu/blob/c9eb29d/docs/engine-health/plan.md)):
  **`tel6`** (`98`, nothing sent, IMAGE 130 / 128 / 136 / 134 on 0x6B2,
  cylinders 1 / 2 / 3 / 4;
  `--before 97`): **all thirteen `=` as predicted** — the code in the
  factor's path moved nothing at the idle or at full throttle. **Set
  A** (`99`, SAVED; `--before 98`): **1 down as predicted** (2.1 → −4.6
  %, past one reference's threshold), 3, 4, the speed, the fuel and the
  air as predicted, 2 and both pairs by name not shown (2/3's out of
  reach by its threshold). **Set F** (`100`, TEMP; `--before 98`): the
  speed, the fuel and the air as predicted; **3's level, its weak
  strokes and its deepest half minute the way predicted, each short of
  its threshold** — not shown (−8.5 % where −8.86 would show it, 14.4
  a thousand for 15.8, −13.0 % for −14.1); 1 and 2 not shown; **4
  against** (−2.8 → +3.9 %, predicted unmoved — it rose as far on A with
  its byte unchanged); **the swell, read apart, did not come** (no half
  minute at −15 %, the largest rise within 30–90 s 4.2 points; `evidence.md`
  S1, *No swell of 3 since the fuel images*). **Set B** (`101`, SAVED across two starts, labelled on the owner's
  word; `--before 98`): **4, 2, the speed, the fuel and the air as
  predicted**, 1 down (2.1 → −1.5 %) and 3 up (0.3 → 1.3 %) the way
  predicted, neither past its threshold — not shown, as *What one
  evening can show* expected; 3's weak strokes out of reach, the pair
  1/4 by name not shown.
- **`…-wot4-air-tel7`** (the spark by the intake air from 5,000 rpm
  and the front probe's frame 0x6B3; the pulls and the warm stop both;
  *`…-wot4-air-tel7` — why*, above): `--before 101 --expect rpm=
  fuel_lh= air= advance= d1= d3= d4= d2= weak3= misf_ecu= wot_mg=
  wot_b7= --record wot4-air-tel7`; the knock by the intake air and the
  spark against the map read beside it, as written there. **Read on
  `103`** (21/12, `check 103 --before 101`; `refuted.md` D21, *Release 3
  read*): **eleven as predicted, the advance at the idle against**
  (10.2° for 9.0°, +2.3) — `101`'s warm intake air, to 54 °C where `103`'s
  stop had 24 at the most, not the row (*measured* 24/12, `evidence.md` *Where it
  stands*; *this said the write's reset of the learnt idle air*); **the knock
  at 4,800–5,900 rpm none in every band read** (46.5 s under 12 °C, 41.5 s at 12–20,
  25.5 s at 20–30; 30 °C and over not reached); **the spark the map's
  less the intake-air steps** within a step in 98 % of the pulls'
  samples; **0x6B3** 94–95 samples a second of the 100 converted (first
  read as 104–106, the frame's counter taken for eight bits where it
  turns at sixteen; `ecu/README.md`, *Read on the car*), its last sample page 2's
  front probe in 96–99.7 %, **the scan's place locked to the probe at
  the idle as predicted** (modulo ten, the probe being entries 1, 11
  and 21: one value in 81 % on `102`, two next to each other in 88 % on
  `103`) **and not above 3,000 rpm**, where passes repeat or skip a
  conversion; the catch of 0x6B0 unchanged at the idle and some 7–10
  points lower above 3,000 rpm. The warm stop 8 minutes, not 25, and
  30 °C and over not reached: **the rest of the step dropped** (*the
  owner*, 21/12: the knock watched on the MFD instead).
- **C18, the trim, read on `108`** (`check 108 --before 107`): **the
  speed, the fuel, the air and 3's weak strokes as predicted** (4.2 a
  thousand for 1.7: inside a drive's spread), the ECU's misfires inside
  the range, not read (1.07 a minute for 1.70); beside it the roughness
  met, the levels' spread met but no smaller than held, **3 at its reach
  15½ minutes — the miss**; the text: this file at [`20ea56a`](https://github.com/PoJD/aqyecu/blob/20ea56a/docs/engine-health/plan.md).
- **C14's sets, read on `110`–`114`** (`--before 109`; the same commit's
  text), "not shown" expected of a ten-minute stop: **2 less 3** (`110`)
  1, 4, the speed, the fuel and the air as predicted, 3, 2 and 3's weak
  strokes the way predicted, not shown; **1 less 4** (`111`) **all seven
  as predicted**; **pair against pair** (`112`) 1, 1/4's weak strokes and
  the `=` as predicted, the rest not shown; **F** (`113`) 1, 3, 4 and the
  `=` as predicted, 2, 3's weak strokes and its deepest half minute not
  shown, the misfires up (3.16 a minute for 1.13), not read for want of a
  spread; **B again** (`114`) **1 against** (−4.0 → +2.5 %), the rest as
  predicted — the two B's 9 °C of intake air apart, so what `110` says of
  1 turns with the one it is set against (the audit, 27/12). The probe's own verdicts: `evidence.md` S1, *One contrast at a
  time* — **the two axes 59° apart, a miss as written**.
- **Release 7, read on `115`** (22/12 night, a drive at a light pedal
  and a warm stop of 26½ minutes, no pulls asked; `closedflag.py`;
  `check 115 --before 108 --record closed-spark-target`; the text: this
  file at [`0b529d9`](https://github.com/PoJD/aqyecu/blob/0b529d9/docs/engine-health/plan.md)).
  **The spark's step at a flip gone, as predicted** (the median 0.00 °CA,
  one flip of 1,216 at 6 and over; at `A6` 22–26 4.5, under 22 13.9:
  both as predicted); **the episodes as before**, 2.06 a minute, as
  predicted; **the ECU's counts after a flip against it: 19 for two or
  fewer** — by the minute spent there no more and no fewer than with the
  step (`evidence.md` S3, *The same 64*), so the step was not what they
  count; the engine speed and the fuel as predicted, **the advance
  against** (9.2° for 7.7°: `108`'s stop ran in intake air of 32 to 62 °C,
  `115`'s in 16 to 50, as on `103`; *measured* 24/12), the ECU's misfires under
  their range (0.52 a minute, not read for want of a spread). **The target met**: 1 and 3
  0.28–0.30 of a unit under 2 and 4; (1 + 3) − (2 + 4) of the stop's
  mean bytes +4.9; 3 never at its reach; the sum 528; the weak strokes a thousand on
  1 / 2 / 3 / 4 1.8 / 0.6 / 2.0 / 1.6 for `108`'s 5.5 / 3.4 / 4.3 /
  1.3 — 3's and 1's under it as predicted, further than replayed, and
  on one stop. No knock at the pedal's cells, the fall after a blip not
  read. **Not foreseen**: what the kept RAM held did not outlive the
  write; the fuel cut at a held pedal, which the step had covered
  (`refuted.md` D19, *The fuel cut at a held pedal*).
- **Release 10, read on `120`** (23/12 night, the first drive: nineteen
  pulls, a warm stop of ten minutes, the correction at nought; `check 120
  --before 109 --record release10`; the text: this file at
  [`15309f1`](https://github.com/PoJD/aqyecu/blob/15309f1/docs/engine-health/plan.md)).
  **All six `--expect` as predicted**: the air a stroke, b7, the pulls'
  torque, the idle's speed, fuel and air. **The load's cap never under 150
  from 4,000 rpm, as predicted** — the lowest 158.7 on `120`, 152.6 over the
  whole night, 11,924 samples; no reopening in 3rd to 5th slow (`refuted.md`
  D20). 0x6B6's step at nought throughout, no FELL. **The pass over 5,200
  rpm** 11.89 ms on `120`, 11.71 on `129`, for 11.3 to 11.6 and at most 0.2
  more: a tenth over on one of the two, well under the half millisecond that
  was the miss; at the idle 10.6 as before.
- **The search over CAN, read on `120`–`130`** (the same text): **set 1 moved
  1 less 4 by a third of the three steps asked and 2 less 3 by two thirds, as
  the tool read them — a miss as written**, the tool's STOP — the tool's law, not the ECU (`refuted.md` D21, *The mixture by cylinder off the
  idle*); the fuel found all the same and kept. **The spark**: the row at 5,000
  ended at one step and those at 4,000 and 4,600 at two or three, as predicted
  (*one or two*, *two to four*); the warm air not clean, nothing kept.
- **Release 11, read on `132`** (24/12 night, 26 minutes moving, one pull in
  2nd and half a second of one in 3rd, a warm stop of ten minutes; `check 132
  --before 120 --record release11`; what was predicted: *Release 11*, above).
  Of the six `--expect` **four as predicted** (the idle's speed, fuel and air,
  the air a stroke at full throttle), b7 not read for want of a pull in 3rd or
  4th, the ECU's misfires 0.78 a minute for 1.10, not judged for want of a
  spread. **The own four 131 / 127 / 136 / 134** on page 9 and 0x6B2 before the
  trim's first step; **the mixture in 5th level** (1 less 4 +0.1 ± 0.3, 2 less 3
  −0.2 ± 0.3 of a step, 354 s); **the spark within a step of the map** through
  the pull, 0x6B6's step at nought. **The trim**: no byte over two steps from
  its centre, the distance from the targets over the first four windows 0.10 of
  a unit for `120`'s 0.29 and `130`'s 0.12, the sum 528. **Not read**: the step
  of two (the four never stood over 0.58 apart), the knock under 12 °C and in
  warm air, the stop past ten minutes. **Not foreseen**: cylinder 4 rougher at
  a light load (`refuted.md` D21, *Release 11 read*).
- **Release 12, read on `133`–`135`** (25/12 night; the write, a drive of 14 minutes
  to warm it with five pulls, the stand after the write, then the two laws against
  each other in one stop of 44 minutes; what was predicted and what came: *Release
  12*, above). **The order as predicted, the wheel as predicted, the misfire counts
  against what was written.** The drive by the protocol is the
  one recorded (`136`, below; `--before 108,109,115,120,130,132 --expect grade- common_all- rpm=
  fuel_lh= air= advance= hunt_rpm= --record release12`). `check 135` on the whole
  stop, the first 24 of its 44 minutes half on the old law: the grade 28 (the second
  lowest of 90 captures), the calmest minute 20 and cylinder 3's scatter 2.46 rpm
  (each the lowest read), all four's scatter 2.58 (the second lowest), 0.0 swells an
  hour; **one stop, on the night of a write, no verdict by itself**. `check 134`:
  b7 at full throttle 191 at 4,500 rpm, the meter's state high; one knock in five
  pulls (`refuted.md` D21, *Release 12's first pulls*). **The protocol's stop was read for
  three things more** (25/12, the research gone through again): where the trim's four
  rest under the law and what the front probe says of the mixture there
  (`probecyl.py --windows 5`; `135` ended at 131 / 130 / 135 / 132, still stepping);
  the stop into the twin's table, the first whole one on the law (`idletwin.py
  measure NN --image "release 12" --write`, then `fit --write`, `score --write`);
  and the crawl with the pedal up under 1,024 rpm, where the law works too (`evidence.md`
  S3, *The misfires counted while driving*). **The ECU's misfire counts and Rough1–4
  are not held against the captures before the write** (S3, *The roughness under the
  last tooth's law*).
- **Release 12, the drive by the protocol** (`136`, 25/12 late night, recorded as
  `release12`): the grade 31 for 38 and the common scatter 2.68 for 3.07 **not shown**, the
  speed, the fuel, the air, the advance and the slow swing **as predicted**. The twin,
  its burn from the other images, 8 % under the grade. **Not foreseen**: seventeen
  knocks in cold air on the spark that had given two (`refuted.md` D21, *Release 12's drive*).
- **Release 13** (written 26/12, 20:35; the pulls and the warm stop both; `140`,
  recorded as `release13`: `--before 136 --expect grade= common_all= rpm= fuel_lh= air=
  advance= hunt_rpm= lambda=`): **all eight as predicted**, the grade 23 for 31 and under
  every capture before it. The figures no `--expect` holds — the trim, the knock, 4 at a
  light load, the loop's jump and turn, the misfires, the two orders: *Release 13*,
  above, *What the night of the write answered*. The twin, its burn from the other
  images, 20 % over the grade (its usual miss 11 %): the stop was calmer than the
  image's rules alone account for, and the burn's own scatter the lowest of any image's
  (0.76; 0.82 to 1.06 on releases 2 to 12). **Not foreseen**: nothing.
- **Release 14** (written 27/12, 21:28; the idle and a light pedal, no pulls asked;
  `144`, recorded as `release14`: `--before 140 --expect grade= common_all= rpm=
  fuel_lh= air= advance= hunt_rpm= lambda=`): **all eight as predicted**, the grade 27
  for 23. What no `--expect` holds — the trim's rest (missed: 2 on the range's floor in
  cool air), the flag's step, the knock, the freeze frame, the order in cool air:
  *Release 14*, above, *Read*. **Not foreseen**: the trim's rest by the intake air.
  The twin, its burn from the other images, 4 % over the grade; the burn's own scatter
  0.87, for release 13's 0.76 and 0.82 to 1.06 on the images before it.
- **Release 15** (written 28/12, about 01:10; the idle alone, no pulls asked; `146`,
  recorded as `release15`: `--before 144 --expect grade= common_all= rpm= fuel_lh= air=
  advance= hunt_rpm= lambda=`): **all eight as predicted**, the grade 23 for 27. What
  no `--expect` holds — the mean roughness at rest (as predicted), the four's rest and
  the counts by cylinder: *Release 15*, above, *Read*. **Not foreseen**: cylinder 4's
  counts in the warm stop; and, off the image's subject, P0422 after the drive and the
  controller carried lean into a pull (`evidence.md`, *Other* and S32, reopened for
  it at his word).
- **Step 3, repair A — the soak of 3's and 4's chambers and inlet
  ports, and the EPR flush** (a repair: the pulls and the warm stop
  both): `--expect floor_d3+@H13 swells_h-@H1
  grade-@H1`, with `common-@H13` if 1 and 2 are soaked too (*Step 3 —
  why*, above).

**Between captures, the display** (*the owner*, 29/11): every drive's
summary (the drive's page, 7, from the converter's 3.0; 0x606's before)
is photographed into an album of its own and written into
`docs/engine-health/display.csv` by `tools/displaylog.py`; `compare` sets
the drives before a change against the drives after it. Ten drives a side
read a move about three times smaller than one capture; the display has
no phases, no 003 and no governor, so the capture stays the reading of
what moved, the display how far it holds. **From 3.0 it carries 032
after every drive** (Adapt1, Adapt2), the knock control's largest
retard and its knocks, and the ECU's own misfires by cylinder — what
took a VCDS session before.
