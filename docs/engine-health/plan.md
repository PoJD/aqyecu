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

**Release 19's write, the pulls and the ten minutes of overrun behind it** (30/12 evening; `165`,
`166`): the eight steps, and what waited for its first drive, in this file at
[`0d50b9a`](https://github.com/PoJD/aqyecu/blob/0d50b9a/docs/engine-health/plan.md); what they
gave is *Release 19*, below, *Read*.

**Release 20's write, the top of 4th and the pulling away behind it, and the coast-downs** (31/12 night;
`167`, `168`): their steps in this file at
[`0039aa1`](https://github.com/PoJD/aqyecu/blob/0039aa1/docs/engine-health/plan.md), steps 1 and 2; what they
gave is *Release 20* and *The touches and the coast-downs*, below, *Read*.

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
**The spark at full throttle back to release 15's with 2 and 3 later** (done 29/12/2026, `162` to `164`): its eight steps
and the settings weighed for it in this file at
[`f48dd6e`](https://github.com/PoJD/aqyecu/blob/f48dd6e/docs/engine-health/plan.md), step 1; read under *Release 18*,
below, and in `refuted.md` D21.

---

# Part 1 — what to do

## Nothing is next — the project rests

*The owner*, 2/1/2027, behind release 22's first drive: **he holds the project closed for
now.** Release 22 stays in the ECU, the MFD in, nothing kept over CAN. No step below is asked for and
none has a day. **They stand for the day he takes it up again**: the tests and the repair he had
agreed to, and the rules of a write, a drive and a stand.
**What he is still told at once, whenever photographs or a capture come**: a fault, the lamp, P0016, P0301–P0304, a soft tyre.

## The tyres' check — once, when he chooses

The converter's 10.0 is in the car since 31/12/2026, the display in order, the tyres taught
at the end of the first 70 km: Tire 0 (Part 2, *The converter's 10.0*).
- **No tyre ever under its pressure**: all four, cold, pumped 0.4 to 0.5 bar over
  their pressure (no higher than the full-load figure on the car's sticker and the tyre's own maximum); **the
  gesture** — ignition on, engine stopped, the accelerator held to the floor, the brake three
  times, Tire goes to −1 — and some 20 km over 50 km/h, Tire 0. Then ONE let down to its pressure,
  some 10 km over 50 km/h: **Tire has to name that wheel**. Then all four to their pressure,
  cold, the gesture and 20 km again.

## If P0016 ever comes

The engine off, the belt and its marks looked at before it is driven on (release 20's own fault for the camshaft out of
step with the crank — a belt that has jumped first of all; Part 2, *Release 20*). Whatever the edge reads by then.

## What `166` to `168` have left to give — a cloud session's, nothing at the car

1. **The compression's model held to the car** (`lab/compress.py`): the car's own scatter of a
   segment by engine speed in the place of the assumed one, and what a null then rules out in bar.
   Of *A compression that comes and goes*, below, the seconds since the last high revs and the oil are left.
2. **The road as a dynamometer**: `lab/dyno.py` taken from a study to a tool — releases 18, 19 and 20
   in the same gear over the same speeds, with the drive's own scatter beside the difference.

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
tools/ecufuel.py --release 22 --fix --confirm --persistent --out
<downloads>/ecufuel-fix.txt`; the way back `--restore`.

## Between the sessions — the image in the ECU

`cyli-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each6-idleair-belt-pace1-knock6-tel9`,
**release 22** (written 2/1/2027, 01:14–01:31, SHA-256 `90c96af8…45ea`; first driven that day, on the display; no capture of it running): release 21 with the pace of 1 its own. So, over release 20,
the air let go one and a half times as slowly at a release of the pedal, a cell of the tuning, cylinder 2's sound at 2,000 to 3,000 rpm no knock, 4 three steps
richer at a light pedal. The spark is release 19's: **cylinders
1 / 2 / 3 / 4 at 0 / −2 / −2 / 0** steps of 0.75 °CA at full load, 3 two more from 5,880 rpm, set 1 and the default; the
knock control's decisions and the camshaft's edge on page 11, the crank's teeth on the fuel cut
on page 12, how loud each knock was on page 13. The idle is release 15's: the trim's target by the ECU's counts — cylinder 1 at −0.4
of a unit, 2 at −0.2, 3 at −0.1, 4 at nought —, its centre at 1=129 2=127 3=138 4=130,
**`tooth48+early30`** by itself.
**Nothing is kept over CAN**: `python tools/ecutune.py --expect own --release 22` (the pace +1, cylinders 2 and 3 at −2). The battery off changes nothing of it. `--load 0` is
the maps without the cylinders' four and the pace of 0 — on his word.
**No setting of the idle kept**: the image's own is in force. The front probe's
threshold (`rich500`, `rich550`) is off and not kept.
**The trim running**: every warm standing idle moves the four, at most six steps from
the image's own and no byte past 124 to 140; 0x6B2 says which.
**Every line at the car carries `--release 22`.**
**The way back**:
- **Release 12's idle at once, without a write** (each request on the owner's word):
  `python tools/ecutry.py --stand tooth48 --confirm --persistent --release 22`, with the
  engine running `--running` besides; **release 11's idle**: `--stand 0` the same way;
  kept for every later start until another STAND, a RESTORE, a write or the battery off.
  **The image's own again**: `python tools/ecutry.py --restore --confirm --persistent
  --release 22`. **Without a laptop, on the converter's 10.0** (flashed 31/12; its
  gestures tried in the car 27/12, *the owner*: in order) **the parking brake's gesture is "off" and
  "the image's own"**.
  **If a kept setting is lost by itself, the image's own is back by itself**, and the bus
  says so (`ecutry.py --expect tooth48+early30 --release 22`). **Before any work on the
  crank's sensor or its sender wheel the idle goes to 0** by a STAND, and `python
  tools/abtest.py CAPTURE --wheel` says RIGHT on a warm idle after it before the RESTORE.
- **An earlier release by a write**, the converter as it is (9.1 is right on each): its
  own recipe, `preflash.py --verdict` *may be written* (the gate's format is 22 since 2/1:
  **every release before 22, 21 too, is run anew in the cloud
  first** and is refused until then; **release 21**, SHA-256
  `44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0`, the pace at 0 until asked for over CAN; **release 20**, SHA-256
  `816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62`, the factory's pace, 2's sound a knock again; **release 19**, SHA-256
  `7396aec8c4ac9746b6887a511041fb5e298db0e9f843e34c4ccac6bbf7ef5987`, the same spark and idle, nothing over CAN behind
  it; **release 18**, SHA-256
  `b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7`, begins on +2 / −2 / −1 / +2, and today's
  spark is asked for over CAN and kept behind it, `refuted.md` D21; release 17 begins on its own +3 for cylinder 1, SHA-256
  `0c3e085885ab08f37901c7b56571900ec44a97bcc78959522d1f60112c2a3b32`), every line then with its own
  `--release` — **release 16** (the spark at nought again: its cells are asked for over
  CAN, and nothing is kept behind a write), SHA-256
  `133934aa83c4f9aba529064257309a22c955e20a3e0ae9a473f8a713377e4428`; **release 15**
  (release 16 without its four: the pulls as they were before 28/12 evening), SHA-256
  `14a6bda0a99a547525ed977d671ee402686b6459540b994f2cb5c46c10881395`;
  **release 14** (the trim's target back at 1 and 3 at −0.3), SHA-256
  `3c219aa27503281a3564a8085e6b4c0798d42be705212c21774a5a7f6db47c3e`;
  **release 13** (`cylh-…-wot6-…-tooth-early-vent-tel9`),
  `19f75bf9dfdf72603f5d745ed1429bb5dbb40d5d10ccacd63a50d120b1743ce9`; **release 12**
  (`cylg-…-wot5-…-tooth-vent-tel9`),
  `1adba47d3248e893cbc3d7d43b5484fa47598bbbca4eecc579705bdf45f7be3f`.
- **The law off and no request taken** (`firstlook.py`, `ecutry.py`: the idle at 0, the
  request refused, though nobody asked for 0): the battery off for a minute.
Refused, not taken in or no answer to a request: nothing more sent that
day.
1. **The MFD back in, the converter on 10.0** (flashed
   31/12 with its own display's file, canfuel's `changelog.md`; in order): Knocks (page 1) the ECU's own decisions in
   the drive's pulls, Knock1 to Knock4 (page 5) the last pull's; **a knock on 1 again and again is told him**; **DrvMisf (page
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

## After every write — the first ignition left alone, then one stand, the accelerator touched once or twice at the most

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
2. **About five minutes at the idle, the accelerator touched to about 1,700 rpm once,
   twice at the most, and only while the regulator is not learnt** (*the owner*,
   29/12/2026; five times until then): the first minute nothing; the live page's
   standing view (or `idleair.py CAPTURE --now`) says LEARNT — no touch; a step left —
   one, let go at once; 45 s later still not learnt — the second, and no more.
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
   - The converter out where the USBtin goes in. **Adapt1 and Adapt2
     are not read off the MFD** (*the owner*, 30/12/2026); on an image
     without the ECU's frame VCDS 032 and 055 for 20 s, as before.
   - **The fault memory**: before a write by VCDS, or with the USBtin
     in by `ecuclear.py` listening (the image in the ECU sends its fault page;
     *the owner*, 20/12: whichever is plugged in); on a captured drive
     alone the capture's first fault page (0x6B6; 0x6B1 to release 9) is it.
2. The USBtin capture from before the ignition, **always with `--filter kept`**, **no VCDS log** on an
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
`../proposals.md`, F23). **Why**: the ECU's test of the converter takes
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

## Release 22 — why, and how it was read

*The owner*, 1–2/1/2027, behind release 21's three rounds: the pace of 1 kept, and made the image's own so that it outlives
the battery; if nothing else in the evening's captures wanted mending, built at once. **Nothing did** (*Release 21*, *Read*, below). **Built
2/1/2027** (`../../ecu/README.md`, *Release 22*; `../../ecu/changelog.md`): release 21 with `pace` at 1 in its numbered set 1, **one byte and its two sums**; through the gate, 83 of 83, format 22;
the code version 11, every map, the idle, the trim and the spark release 21's.

- **What the car does with it is what it did before**, on release 21 with the pace kept over CAN.
- **Written 2/1/2027, 01:14–01:31, and its first drive not captured** (*the owner*, 2/1/2027): it only makes the pace lasting in the image. An exception to *a captured drive after every change*: the gate and the drive beside release 21 found nothing else moved, and `170` was driven on
  this very pace. **The look before the first start stays**, twenty seconds with the USBtin: it is what tells that the image in the ECU is the one meant. No drive on release 21 was photographed, so the display's figures are set beside release 20's (`displaylog.py compare`); **what is predicted below is read on the next
  drive captured for any other reason**, `--release 22` in every line from the write on.
- **The first drive, on the display** (2/1/2027, photographed 11:02 to 11:06, five minutes of warm idle in it, full throttle too; `display.csv`; *measured*):
  DrvHealth 35 and the ECU's misfires 1.0 a minute at the warm idle, for 34 and 2.1 on release 20's drive of 31/12; seven misfires in the whole drive, the fewest the display has shown; **no knock**;
  Fault 0, so no P0016; the tyres 0; everything learnt (2222); 032 −3.91 / +3.91. Nothing in it speaks against the image, and the display says nothing of the kick: that and the other figures below stay unread,
  for a capture made for any other reason. IdleHealth's maximum of 195 came right after a start that cranked longer than usual (*the owner*, who leaves it; `evidence.md` S1, *Release 22 on the display*).
- **The look before the first start: as predicted**, GO, the pace at +1 from the image's own set 1, cylinders 2 and 3 at −2, nothing kept, the fault memory empty (*measured*, on `raw-captures`, `2027-01-02_tel9r22look_kept_z1`).
- **Predicted**: `liftscan.py` on the plan's releases in 3rd and 4th (2,000 to 2,800 rpm, a second and a half)
  the kick at `170`'s, 111 ± 10 and 72 ± 6 rpm, and under `169`'s 137 and 102; the fuel's cut 1.1 to 1.5 s behind the pedal, none over 2 s. The idle, the knock and 4 at a light pedal as on `169` to `171`.
- **Driven beside release 21 at the desk on `169`, foretold before the run: nothing named, in any state. Passed, as foretold, no figure apart.** The desk takes the throttle body's way at a release from the recording, so the slower pace has only the ECU's own
  count of it to act on, and the fuel's cut waits for the load and not for that; the spark, the cap and the controller have no part in it.
- **After the battery is off**: the pace stays at 1. `--load 0` (the maps alone) takes it to 0, `--load 1` brings it back.
- **Only if the drive holds a standing idle of four minutes**: `changecheck.py check NN --before 169,171 --expect grade= common_all= rpm= fuel_lh= air= advance= lambda= --record release22`; none is asked for.
- **The way back**: `python tools/ecutune.py --cell "pace=0" --confirm --running --release 22` and a KEEP, or release 21 by a write.

## Release 21 — why, and how it was read

*The owner*, 1/1/2027: the jerk at a release of the pedal softened as far as the ECU can, the engine braking and the
fuel's cut kept (S33), and with it every open proposal for the ECU; the same day, as it was being built: cylinder 2's sound at 2,000
to 3,000 rpm to be got rid of altogether — only there, and not at full throttle. **Built 1/1/2027** (`../../ecu/README.md`, *Release 21*;
`../../ecu/changelog.md`), the code version 11, **anew the same day** on the audit's A037.1a (cylinder 2's quarter by the plate, no more by the full-load flag) and for the fuel's cut, through the gate, 83 of 83, format 21 (1/1/2027 evening); **written 1/1/2027, 21:44–22:01**. Cylinders 1 / 2 / 3 / 4, a step 0.75 °CA.

**Read** (`169`, `170`, `171`: the same road at the pace 0, 1 and 2, 1/1 from 22:07 to 23:50, rain, the intake 10 to 22 °C), each beside what is written below:
- **The pace is kept at 1** (*the owner*): of the plan's releases the kick is **× 0.79 ± 0.05 at 1 and × 0.81 ± 0.04 at 2** (80 of them, 33 at 0), 0.86–0.89 and 0.79–0.83 predicted. In 4th
  the releases at 1 were made slower; set right for the engine speed and the torque let go it is × 0.85 ± 0.05 and × 0.89 ± 0.06. **A tenth and more at 1, and nothing more to be had at 2.** He felt hardly a difference between the
  three, but at 2 the revs hanging in a change of gear: 2 is out. `refuted.md` D30, *The three paces*.
- **The cut: as predicted or sooner**, 1.1 / 1.2 / 1.2 s behind the pedal at the median, 1.34 / 1.49 / 1.61 the latest, none over 2 s.
- **Into the clutch: missed, both**. At 1 the play was met before the clutch's opening as often as at 0 (six of six, eight of eight), and the engine was no higher over the new gear at its closing in a change up: +88 / −13 / −2 rpm for the
  340 and 670 foretold on top of 150. The model let the engine hang on the air alone; the foot and the clutch are quicker. To the good.
- **Cylinder 2's sound: as predicted**, no knock of 2's at 2,000 to 3,000 rpm at part throttle on the three captures. **Cylinder 1 had its first one there**, one event in 1st gear on `171` (`refuted.md` D21, *Release 21's drive*): watched.
- **Cylinder 4 at a light pedal: as predicted**, no count in some four minutes (two expected at release 20's rate), its roughness 0.71 for the 0.68 foretold, the lambda controller −0.8 ± 0.3 % for −0.6.
- **The idle: as predicted**, all seven figures inside on `169` and on `171`, the grade 24 and 26 for 28.
- **Nobody asked for and seen**: one stroke lost behind two in three quick releases, for one in three before. Not the pace's and not the image's (`evidence.md` S3, *A stroke lost at a quick closing*).

**The pace, and why it is tried over CAN** (was C91; what sets the kick: `refuted.md` D28, *Read again 1/1/2027*). The
engine falls through the driveline's play as fast as the idle positioner lets the air go; slower, the play is met more
softly and the engine hangs longer with the clutch open. Which of the two weighs more is his to feel, and a model of it
failed once (D28). So one image, three paces, one evening.
- **The fuel's cut goes by the air, so its wait is shorter in this image**: its count runs from the load's fall to 22, 0.4 s behind the pedal today, and a slower pace puts that off. With
  the factory's wait the pace of 2 would have cut at 1.98 s in 3rd at the median, over his 2 s in 12 releases of 91 (`../../ecu/README.md`, *The dashpot's pace over CAN*; the
  1.57 s this said until the evening of 1/1 was the desk's, whose load fell at once). **The wait in 2nd to 4th is 5th's 0.8 s now. Predicted**, 2,000 to 2,800 rpm, 0 / 1 / 2: the cut 1.2 / 1.4 / 1.6 s behind the pedal in 3rd and 4th, none over 2 s;
  today 1.6 and 1.45. **The three paces are set against each other on this image, never against release 20's drives**: the wait is another at 0 too. A release let go for less than 2.2 s without a
  cut says nothing of when it would have come (`liftscan.py` counts those apart).
- **Predicted** (`liftscan.py`, its rows by the pace that stood; *modelled*): in gear the kick × 0.86–0.89 at 1 and × 0.79–0.83 at 2, from
  95 / 91 / 90 rpm in 3rd / 4th / 5th; into the clutch the play met before its opening in some 135 of 146 today, in under half at 1
  and in a few of a hundred at 2; the engine at the clutch's closing in a change up some 340 and 670 rpm higher than today's 150.
- **Judged on the releases asked for and on no others** (the audit's A037.2a): 3rd and 4th, 2,000 to 2,800 rpm, a light pedal, held a second and a half —
  `liftscan.py`'s line "the plan's releases", with their number a gear at each pace; its other line, every release at a light pedal, 5th among them, decides
  nothing. Three in each of the two gears at each pace are wanted; short of that it is no answer.
- **It is kept** where the kick is a tenth down or more and he does not mind the hang; the pace he keeps is the next image's own,
  and S33 closes. **None of them worth it**: 0, and S33 closes all the same, on that.

**Cylinder 2's sound** (was C87). Every knock decided at 2,000 to 3,000 rpm on `120`–`168` was 2's; where the
plate was looked up (`146`, `156`, `166`, `167`) never past 112 of its counts, 49°, where the full-load flag comes up at 65 to 70°; page 13's thirteen on
`167` at 1.03 to 1.18 of the limit. **A quarter more there, for 2 alone, with the plate under 120 counts, 52°**, is over all of them.
**How loud it is does not tell a knock from a sound** (page 13 on `167` and `168`): at full throttle 2's one at 4,465 rpm stood at 1.13 of its
limit, 3's twenty-three at 6,350 to 6,385 at 1.05 to 1.26, and those are not settled as knocks either. What speaks for a sound is that
9° less spark did not end it, and that 1, 3 and 4 have none there. So **a real knock of 2's under the quarter is left out with it**. Behind it one cylinder alone is held back no more than 6° at 2,000 and 2,520 rpm —
**any of the four, and at full throttle as well**, the table having one row for all: he was told so and took it (1/1/2027). No knock of 1, 3 or 4
is on file there, `120`–`168`.
- **Predicted**: on the pull-aways of the three rounds **no knock of 2's at 2,000 to 3,000 rpm at part throttle** (`167` had thirteen), page 11
  counting none; at full throttle and over 3,000 rpm as before.
- **One or two still**: louder than any seen; page 13's level says by how much. **A knock he hears there**: told at once, and the quarter goes out again.
- **What it costs if it is a knock after all**: one of 2's within a quarter of the limit there is no longer answered — and the load can be high with the plate under 52°, `A6` 95 to 125 for most of them in 2nd and 3rd.

**Cylinder 4 at a light pedal** (was C90). **Predicted**: its counts at a light steady pedal (`closedflag.py`; `enginemap.py`'s `map_d14`)
0.1 to 0.3 a minute for 0.46; the lambda controller there −0.6 %. Two or three drives' worth: one drive's counts come in bunches.

**Cylinder 3 at the top** (was C89). Nothing to be seen in this air: 86 of its 3,147 firings up there on `166` lay at a load of 110 to 116, 3 of 4,771 on `167`. It is for the summer.

**The idle is release 20's**: `changecheck.py check NN --before 167 --expect grade= common_all= rpm= fuel_lh= air= advance= lambda=
--record release21`, where the drive holds a standing idle of four minutes; none is asked for.

**The way back** is release 20 by a write, nothing over CAN behind it; the pace alone is a request.

## Release 20 — why, and how it is read

*The owner*, 30/12/2026, behind release 19's first drive: the function that watches for the belt,
and cylinder 3 later at the top "if that is mainly where it knocks"; the rest of the spark left as
it is. **Built 30/12/2026** (`../../ecu/README.md`, *Release 20*; `../../ecu/changelog.md`), the
code version 10, through the gate at its format 19 and again at 20, 77 of 77; **written 31/12/2026, 00:24–00:41**. Cylinders 1 / 2 / 3 /
4 throughout, a step 0.75 °CA.

**Read** (`167`, 89 minutes, the pulls in air of 10 to 15 °C, the top of 4th, some 510 s of the fuel cut, four
coast-downs; `168`, 30 minutes for the tyres), each beside what is written below:
- **The fault for the belt: never came**, as predicted; the edge at 105 or 108 °CA throughout, the page
  empty, the lamp out but for the ECU's own lamp test at a start (2.4 s of the engine turning on `167`).
- **3,800 to 5,900 rpm: as predicted**, no knock at all in 192 s; one of 2's in 7 s on `168`.
- **Cylinder 3 over 5,900 rpm: by the letter missed, five knocks for the two allowed**, in 73 s of 4th for the
  forty planned; 1, 2 and 4 none, as predicted. **Where the two steps act alone they answer: 5,900 to
  6,300 rpm, none in 60 s for `166`'s four in 38.** All five lie at 6,349 to 6,384 rpm, and four of them where the
  front probe falls from 0.87 to 0.04 V at full throttle — the rev limiter leaving injections out, a lean
  cylinder at the hottest place there is (*reasoned*). With the mixture rich, over 5,900 rpm: one in 64 s for five in
  41. **So the plan's own next look, the row at 6,200 rpm or 3's fuel there, is not
  taken up**: no spark of the map's ends what the limiter makes, and he need not hold it there.
- **Cylinder 2 pulling away: as loud whatever the spark, as predicted; most likely a sound (*reasoned*).** Fifteen at part throttle, most at 2,000 to 2,500 rpm in 1st to
  3rd; page 13 has three runs, 33 / 32 / 33, 31 / 32 / 31 / 34 and 29 / 31, each within a fifth; the four of the second, each with a rise of the retard for its own, some one to
  three cycles apart (an estimate), while the spark went 9° later. The ten asked for (01:11–01:21) had none; it came in the second half of the drive.
- **Whether 3's own at the top are knocks page 13 does not settle**: 8 decisions within 1.25 s and 14 within 1.25 s, by the count, at
  1.05 to 1.26 times what they were held to, not ended by 4.5 to 5.25° less spark; in the first run the level fell a second
  later with the spark still late, in the second it lasted to the lift.
- **The compression a second and a third time: borne out** (*Release 19*, below): 1 less 4 −0.114 ± 0.010 and
  −0.125 ± 0.020 rpm for −0.108 ± 0.008; 3 less 2 +0.043 ± 0.009 and −0.005 ± 0.018.
- **The idle: all seven as predicted** (`check 167 --before 166`), the grade 28 for 30, 1.3 of the ECU's
  counts a minute for 2.2; the learnt idle air right behind one touch.
- **The look before the first start wants a minute**: with `--filter kept` and the engine stopped the
  adapter loses nine in ten of 0x6B6, and `firstlook.py` said NO GO on too short a stretch, GO once page 11 was in.

**The fault for a jumped belt, why it is made so.** `165` and `166` show this car's edge at 105 or
108 °CA behind the gap and nowhere else — one count and its neighbour, 94 % the lower (9,474 of 10,127 frames from
500 to 6,000 rpm), at every speed there from the first idle to the oil at 105 °C. The place is that near to the factory's
own 108 and that still, so **no reference had to be learnt**: the limits are fixed, 94 to 119 kept,
and a write, a battery off or a fresh start with the belt already out change nothing. A tooth of the
belt, 15 to 18° (*general*, not counted on this engine), leaves them on either side from either place; under a tooth
it goes by the side — 12° early is out from 105 and let be from 108, 12° late the other way (A036.3). Two seconds of the edge out
of its place running at the idle, some four at 2,600 rpm, judged at 520 to 3,000 rpm, the sender itself in order. **Predicted: it never comes.**
**A P0016 is the edge out of its place for 25 looks**: the belt, the crank's or the camshaft's wheel, or the
sender moved — no telling which, so the belt is looked at first (Part 1). **An edge at 105 or 108 beside the
record clears nobody**: the record is what was, page 11 the edge's last turn, and it says neither that an edge
came nor when (the audit's A036.1; "a fault of the program" was written here until then). On the capture the
two are read apart: whether the record is a present one or sporadic, when it was filed by the ECU's own time,
the page-11 edges of that minute, and whether the engine was then at 520 to 3,000 rpm, where it is judged. A
present record beside a minute of edges at 105 or 108 *at those speeds* is a reason to look at the program, no proof of its
fault: with either sender's own fault standing, or while starting, the ECU judges nothing and heals nothing either, and the
filing's own time is good to six minutes.

**Cylinder 3 at the top.** Five of `166`'s eight knocks at full throttle were its own, at 5,980 to
6,357 rpm in 4th, in 46 s there; none of the others'. The load is only 120 to 127 so high, and the
cylinders' own steps fade in from 110 to 138: its two steps later stood there as one. From 5,880 rpm
it now has two more.
- **Where the load stands under 117 it has none of them**: the two more hang on its own cell's one, which
  rounds to nought there. On `166` that was 3 to 7 % of the seconds over 6,240 rpm, so a knock of 3's up
  there is read with its load beside it; in warm air it would be more (release 21 gives them from 110 on).
- **Predicted**, on forty seconds over 5,900 rpm in 4th in air under 15 °C: **cylinder 3 knocks twice
  at the most** (5 in 46 s before), 1 and 4 not at all, 2 no more than once.
- At 3,800 to 5,900 rpm as on `166`: the four no more than 0.25 a 10 s, none of 1 and 4, one at most.
- **Still three and more of 3's there**: its step was not what it lacked, and the common spark's row
  at 6,200 rpm, or its fuel there, is looked at. **2 in its place**: the same step for 2.
- The torque is not asked: some 0.1 % of the engine's there, no drive shows it.

**How loud a knock was** (was C88, his word the same evening). Page 13 gives each decided knock's level over
what it was held to. Read on cylinder 2 pulling away at 2,300 to 2,700 rpm:
- **the level as high from cycle to cycle while the spark goes later**: a sound in its window, the exhaust's
  resonance the first suspect (S17) — the exhaust is put right first (*the owner*), nothing in the ECU;
- **loud once, and gone or much lower with the first step**: a knock, and the spark at 2,000 to 3,000 rpm is looked at.
- **Predicted: the first**, two and more decided in a row within a fifth of each other.
- *Not known*: whether he meets it at all in one drive; `166` had it twice.

**The compression a second time**: *Release 19*, below, *Read*. A second drive that says 4 less than
1 by as much bears it out; one that does not leaves it to `166`'s road. *(It did: above.)*

**The idle is release 19's**: `changecheck.py check NN --before 166 --expect grade= common_all= rpm=
fuel_lh= air= advance= lambda= --record release20`, where the drive holds a standing idle of four
minutes; none is asked for.

**The way back** is release 19 by a write, nothing over CAN behind it.

## The converter's 10.0 — why, and what it is to be

*The owner*, 30/12/2026, going through `../proposals.md`'s E: the ECU's knocks by cylinder on
the display, one figure for a soft tyre, the rest closed. **The pages below are
confirmed by him the same day, and so is the gesture; built 30/12/2026, flashed 31/12/2026
(canfuel's `flashing.md`) and in order by his word; Tire at 0 on the first drive's photographs, 68.6 km.** MAJOR: the display's file changes with it.

| Page | Tiles now | Tiles in 10.0 |
|---|---|---|
| 1 | CLT, OilTemp, EcuVolt, IAT, Unhealthy, RxLost | CLT, OilTemp, EcuVolt, IAT, **Tire**, **Knocks** |
| 5 | PullRetard, DrvRetard, PullCyl, DrvRetCyl, Knocks, Load | **Knock1, Knock2, Knock3, Knock4**, DrvRetard, DrvRetCyl |

The other six pages keep their tiles; PullRetard stays on 8.

- **Knock1 to Knock4**: the knocks the ECU itself decided (0x6B6 page 11, `knock_ref` and
  `knock_level`) in the pull running or the last one, from nought at the next. In pulls alone,
  so cylinder 2's low down at pulling away are not in them. A cylinder's count comes every
  1.92 s, 2.08 from release 20: the figure is some two seconds late, and a knock that much before
  a pull may be counted into it. Not known under release 19. The converter's own rule goes.
- **Knocks**, on page 1 (*the owner*: the whole drive's, to go with page 5): Knock1 to Knock4
  of every pull of the drive added up. Pulls alone, as on page 5, so that cylinder 2's low down
  do not swell it (his own objection to today's total); not the same figure as 9.1's, which
  `displaylog.py` has to know.
- **DrvRetard, DrvRetCyl**: as today, the drive's largest retard in a pull, and whose.
- **Misf1 to Misf4 live on the road too**: the last 60 s in which the ECU was counting,
  standing or moving. **DrvMisfIdle (the MisfAvg of old) stays the warm idle's alone**, DrvMisf
  the whole drive's.
- **Tire**: 0, or the wheel whose tyre is soft: **1 front driver's, 2 front passenger's, 3 rear
  passenger's, 4 rear driver's**; −1 until it is taught.
- **0x603 is sent no more**, its layout kept in a comment and in git; JP1 lights the LEDs as
  before. Its four rows go, and IdleSec, MisfIdle, CylWeak and WeakBy, which no page has.
- **0x6B2's age looked at every tenth of a second, not every second** (was E13), and **Learn's
  digit of the idle's air by the release** (was E14): the reset word `7800` from release 18,
  its pages every 400 ms from 16, 480 from 19 and 520 from 20.

**The tyres, measured** on twenty unfiltered drives of 24/9 to 28/12 (0x4A0, four words, the
low bit off, 0.01 km/h). The order is front left, front right, rear left, rear right: the first
two run 0.9 % ahead on hard acceleration, and in a left turn (0x5A0) the first and third are the
slower. A soft tyre rolls smaller and turns faster. The figure is (front left over front right)
less (rear left over rear right): a turn moves both alike and falls out. Over 50 km/h, in windows
of 4.7 km, 74 of them: **it stands within 0.04 % (one sigma), the furthest window 0.15 % from any
four in a row taken for the reference, two in a row 0.13 %.** So: 0.2 %, twice running — no false
alarm in the three months —, and which of the diagonal's two is said by the axle that moved.
A tyre put 0.3 % off in the numbers is named rightly in 99 windows of 100, at 0.2 % in half.
- *General, not measured here*: a quarter of the pressure gone is some 0.2 to 0.4 %. Hence the
  check with 0.5 bar between one tyre and the rest, **the three over their pressure and the one at it**
  (*the owner* asked for a safe one): the rule reads the difference alone. Tire at 0 there: the
  limit is looked at again.
- **A tyre blown harder than it was taught shows as its neighbour on the axle**, the softer of the
  two (*the owner* asked): the rule cannot tell one from the other.
- **It cannot see** all four soft alike, nor both of an axle, nor anything under 50 km/h: a
  slow puncture in town is not found. It says so some 10 km into a road, no sooner.
- **Taught once**, four windows, some 20 km, kept in the EEPROM's free bytes. **A soft tyre pumped
  back to where it was, or all four topped up alike, needs nothing**: the figure comes back by
  itself and Tire goes to 0. Taught anew after a change of tyres, wheels moved round, or pressures
  set otherwise than when taught; never with a tyre soft, which it would take for right. **The gesture**: ignition on, engine stopped, the accelerator held
  to the floor and the brake pressed three times.

**The tyres, measured again.** The twenty drives above were on tyres over their pressures, all four, by the
owner's check of 30–31/12; he let them down that night (neither the figures before nor whether they were cold
is told). So the rule was asked once more, of `168`'s capture without the filter (31/12/2026, 02:16, half an
hour, release 20 in the ECU), by canfuel's `test/tyre_scan.c`, the converter's own code (`make -C
../canfuel/test build/tyre_scan`). *Predicted: every window behind the reference within 0.15 % of it, no two
running over 0.2 %.* **Read: it holds, and 10.0 was flashed as it is.**
- Six windows of 4.7 km, two behind the four of the reference: **+0.047 and −0.005 %, Tire 0**; without the first
  window, the tyres warming, the one left −0.031 %.
- **It stands as still as before**: the six scatter by 0.045 % (one sigma) for the twenty drives' 0.039; in
  windows of 1.2 km 0.049 for 0.048.
- **The step from the three months' is small**: the mean −0.053 % for −0.010, inside what single drives
  differ by; held to the old reference no window is over 0.07 %. The four were let down by about the same share.
- **One wheel put faster in the numbers by 0.25, 0.3 and 0.4 % is named rightly each time**, all four wheels, at
  the second window behind the reference.
- **The figure rises with the road speed, and always has** (the laptop's own note on `168`): over the
  twenty drives −0.056 % at 50 to 65 km/h, −0.015 at 80 to 95, +0.030 at 110 to 125; on `168` −0.125, −0.066
  and −0.009, the same slope a little lower. *Reasoned*: the driven front pair slips a little with the pull.
  So a reference taught wholly on a motorway stands some 0.09 to 0.12 % off on a slow road: under the
  limit, no false alarm, but a soft tyre is then found sooner on one side and later on the other. **It is
  taught on a mixed road** (Part 1); the code stays.
- **What it is in pressure**, *general, not measured on this car*: a 185/65 R15 on a car's front axle on
  rollers rolled 0.88 to 0.95 % larger at 2.6 bar than at 1.4, near a straight line and the same from 20 to
  120 km/h ([Anghelache and Moisescu, 2017](https://doi.org/10.1088/1757-899X/252/1/012014)): **some
  0.08 % for 0.1 bar**, so the limit of 0.2 % is about 0.26 bar and 0.3 %, named every time here, about 0.4.
  A lower sidewall may give less.
- *What it does not show*: two windows are the least that says anything, and no tyre was soft. The check with one
  tyre 0.4 to 0.5 bar under the rest stays (Part 1).

**As built** (canfuel `365b0d2`, 30/12/2026): 214 bytes of program memory left of 32,768, RAM a third
used, the fast arithmetic not touched. Run over the captures the converter's count is right: on
`166` **8 knocks in the pulls, 2 of cylinder 2 and 6 of 3**, of the 1 / 15 / 6 / 0 the ECU decided on the
whole drive. The rear pair is let differ by 1/64 in a bend, not 1/128 as first drawn: the narrower
gate cut one side of the bends where a rear tyre is soft.

## Release 19 — why, and how it was read

*The owner*, 30/12/2026: the full-throttle spark kept over CAN "baked into the image" (was
`../proposals.md` C81), and everything open for the ECU with it — the knock control's decisions
counted (C83), the camshaft's edge on a page (C84), the crank's teeth on the fuel cut (C82).
**Written 30/12, 20:47–21:04**; its reasons and its predictions in full: this file at
[`0d50b9a`](https://github.com/PoJD/aqyecu/blob/0d50b9a/docs/engine-health/plan.md). Cylinders 1 /
2 / 3 / 4 throughout.

**Read** (`166`, 85 minutes, the pulls in air of 11 to 13 °C, some ten minutes of overrun for the
compression; `165`, its first idle):
- **The knock: as predicted.** At 3,800 to 5,900 rpm 0 / 2 / 1 / 0 in 560 s, **0.05 a 10 s** for the
  0.25 allowed; 1 and 4 none. **Over 5,900 rpm, where nothing had been predicted, cylinder 3 five
  times in 46 s** — release 20's (above; `refuted.md` D21, *Release 19's drive*).
- **Cylinder 2 at 12.75° of retard pulling away in 2nd**, twice, at 2,540 to 2,640 rpm: four decisions
  within a quarter of a second that 12° less spark did not end — by that the exhaust's resonance and no knock
  (*reasoned*; S17; *Release 21*, above).
- **The counts against the tool's telling: right.** The ECU's own 1 / 15 / 6 / 0 beside the tool's 1 /
  12 / 6 / 0 (cylinder 2's three more lie most likely in those two bursts, one cycle after the next,
  where a frame every 40 ms shows two rises as one, *reasoned*), stored retards put back 3 / 51 / 3 / 0 beside 3 / 40 / 3 / 0.
  None by the level outright.
- **The camshaft's edge: one value and its neighbour, as predicted**, 105 and 108 °CA, the learnt
  place 105 to 106 within ten seconds of the start.
- **The compression: not as predicted.** 1 less 4 **−0.108 ± 0.008 rpm, cylinder 4 gives back less**,
  the same in each third of the drive; 3 less 2 +0.029 ± 0.007, **no difference resolved, and not
  against 3**. By the rule written before it (*a miss*) the tool and the names are held first to a
  second drive before anything is said of the engine; the names have the gate's planted case behind
  them. **It is nought at 1,280 to 1,600 rpm**, where a leak would be plainest (*general*), and grows with the
  engine speed. **It is small**: 0.3 µs a segment at 1,600 to 2,000 rpm, where the model, not yet held to the car,
  gives a cylinder at 9.5 bar for 12 some 1.9. **Borne out by `167` and `168`**, with the same shape by engine speed: the three
  together −0.112 ± 0.006, and +0.019 / −0.125 / −0.158 at 1,280–1,600 / 1,600–2,000 / 2,000–2,560 rpm; 3 less 2
  +0.031 ± 0.005, +0.115 / +0.062 / −0.050. A trait that stands still from drive to drive and is not there at
  the low speeds: the wheel's teeth or the charge, no seal (*reasoned*).
- **The idle: all seven as predicted** (`check 166 --before 159`), the grade 30 for 25.
- Faults none, the converter's test at 560 s, no reopening carried lean of 28.

**A compression that comes and goes — read 31/12: it does not**, overrun by overrun, behind the cut or by strokes lost
singly, on `166` to `168` (`evidence.md` H1; `teethscan.py` prints it with every drive). Why it was asked (*the owner*, 30/12/2026: he suspects one that is right most of
the time and now and then not; H1's form, a valve that seats late or not cleanly — the garage's 12 bar
on all four does not speak against it, a tester holds the best of its strokes, *general*). `166` is
enough for it, all at the desk (Part 1, *What `166` to `168` have left to give*); the page sends sums of some 13
strokes a second at 1,600 rpm, not strokes. On the model (`lab/compress.py`'s crank at 1,600 rpm, its
sizes not held to the car: a stroke of 3 less one of 2 scatters by 4.5 µs, a cylinder at 9.5 bar moves
it by 1.9, one with no compression by 13):
- **in stretches of ten seconds and more** — one overrun's figure against another's, 4 bar down in ten
  seconds at some five errors;
- **over the seconds behind the cut** — a tappet or a stem that lets its valve home only slowly: every
  overrun laid on its start, those behind high revs apart;
- **strokes lost singly** — by the scatter from frame to frame, which grows for the pair that has them
  while the other's stays: 2 % of 3's strokes lost whole in ten minutes stand at three errors, 5 % at
  seven. A steady leak moves the mean and leaves the scatter.
**The other pair is the control**: what moves both is the road or the wheel.

## Release 18 — why, and how it is read

*The owner*, 29/12/2026, at the car behind release 17's first pulls: "start on release
18 — the auditor's finding and this change" (the learnt idle air's reset value, analysed
the same night as C77), "and in the end we shall take one more step off cylinder 1: at
+3 it still knocks". **Built 29/12/2026** (`../../ecu/README.md`, *Release 18*;
`../../ecu/changelog.md`), the code's version 8, through the gate at its format 14, 68
of 68; **written 29/12, 04:28–04:45**. Cylinders 1 / 2 / 3 / 4 throughout, a step 0.75 °CA.

**Read** (`158` to `161`, 29/12; `refuted.md` D21, *What the spark of each cylinder's own bought*;
`evidence.md` S1, *The idle behind the pulls*):
- **The knock: missed.** `159` at the image's four 5 / 2 / 1 / 1 at full throttle, 0.63 a 10 s
  at 4,300 to 5,900 rpm for the 0.3 foretold, cylinder 1 at four there; `160` with 1 at +1
  over CAN no better. Pooled with every pull on file: 1 and 4 knock because they
  were given spark, and no other cause is found.
- **The images searched at *the owner's* order** for a mistake: none (the same place).
- **The learnt idle air: met but for a hair.** The regulator −0.64 g/s at the first judged second
  for the 0.5 foretold; learnt in the first stand behind one touch; no arrival hanging over its speed. **−1.49 at the end is inside −1.6 to
  −1.0 and 707 counts from the word it began on, over the one step of 512 foretold as well** (A029.5):
  that part missed; the ECU's limit is a step an idle, and there were three.
- **The pass: met.** The burst at 5,200 to 7,000 rpm 1.17 and 0.95 ms over its idle's for 1.21 and
  1.25 on `156` and `157`.
- **The idle: seven of seven inside**, the grade 25 and 29.

**Release 15's spark with 2 and 3 later, over CAN on release 18** (*the owner's* choice behind his two motorway drives
of 29/12, Knocks 13 and 18; driven the same night, `162` and `164`; `refuted.md` D21, *Release 15's spark with 2
and 3 later, driven*):
- **The knock: met.** 0.10 a 10 s of the four at 3,800 to 5,900 rpm on `162` for no more than 0.2, none of 1 and 4 for no more
  than one; past an evening's first six minutes of full throttle no more than in them.
- **Cylinder 3 a step later still, at his word** (its own cell and not the common row, so that the others keep
  theirs): one knock for five, not told from chance; kept.
- **Ended by him there**, content with it; D21 stays closed. From 5,300 rpm 2 and 3 are at his limit, 0.34 a 10 s in 149 s:
  if the display's Knocks climb, the row there (`full 5600=-1`), or 2's own cell, each on his word.
- **On the display**: Knocks some 9 or fewer in ten minutes of full throttle where release 18's own spark had 13 and 18, and DrvRetCyl 2 or 3;
  **DrvRetCyl 1 or 4 is said to him at once**, and the kept cells are listened for (they may have been lost).

**Cylinder 1 at +2.** Release 17 took the four as the search over CAN left them, +3 / −2
/ −1 / +2, each found alone; together, on the first drive at them (`156`, eight pulls,
222 s of full throttle), the four knocked 5 / 1 / 3 / 1 — over `tunestep.py`'s 0.3
a 10 s, cylinder 1 over three in 100 s. With `cyl 1=2` asked over CAN (`157`, seven
pulls, 124 s at 4,300 to 5,900 rpm): 0 / 0 / 1 / 1, "may be kept", and kept. The image
takes what stands. **Predicted**: on 100 s and more of full throttle at 4,300 to 5,900
rpm the four under 0.3 knocks a 10 s and no cylinder at three in 100 s, as on `157`;
cylinder 1's retard at the pulls' end at nought. A drive that reads like `156` again is
told him at once, and that cylinder goes a step back over CAN.

**The audit's A028, mended** (`audit-responses.md`, A028 and its follow-up;
`../../ecu/README.md`, *Release 18*). Nothing of it is felt or read on the display; it
is the gate's to hold, and holds it with three checks that release 17 fails:
- **a fall of the load** — the ECU's four bytes made anew in the very pass that finds
  the load more than 4 under the one they were made at, so a step earlier is read at
  most in the pass the load fell in (release 17: up to three passes more, some 30 ms);
- **a retard at 6 °CA about that fall** — the guard sealed where a step earlier still
  stood in the bytes, left standing where none did;
- **a pass with a retard held at 6 °CA** — within the gate's 0.8 ms of the original's
  at 5,250 and 6,150 rpm, on the image's own four and on set 0 (release 17: 1.00 over).
**Predicted on the car**: the ECU's burst at 5,200 to 7,000 rpm (`tools/bursttime.py`)
no longer than on `156` and `157`; nothing else.

**The learnt idle air** (was C77; `../../ecu/README.md`, *The learnt idle air*). A
write leaves the learnt word at nought, and this engine wants −1.0 to −1.6 g/s of it
(54 judged warm stops on `133` to `154`; −1.28 behind release 17's write, `156`): until
it is learnt the engine arrives at every stop with that much too much air, the speed
hangs and swings, and the ECU takes it away in steps of 0.28 g/s, one an idle — which
is what the stand's five touches are for. **Release 18 begins at −1.1 g/s** (four of
those steps; the word `7800` in the place of `8000`, the A/C's own two cells left at
`8000`, under which they cannot stand). Learning goes on as ever, by the same steps and
limits, from there.
- **Predicted** on the first drive behind the write: at the first warm standing idle
  the regulator within 0.5 g/s of nought from its first judged second (behind every
  write so far it began 1.0 to 1.6 under), `idleair.py` "learnt" at the first or second
  warm stop where it was the third to the fifth, the speed not hanging more than 100
  rpm over its target for more than 5 s at an arrival; the learnt word at the drive's
  end between −1.0 and −1.6 g/s, one step from where it began or none.
- **How it is read**: `python tools/idleair.py CAPTURE`, and the arrivals by
  `tools/afterpull.py`; set against `156`, `146` and `143`, the writes before.
- **What the tools say meanwhile**: `idleair.py`, the live page and the converter's
  Learn call a word off `8000` learnt until an idle shows otherwise, so behind release
  18's write the idle's digit reads learnt from the first idle — true to within a
  step, and corrected by the rule's own 60 s if the engine wanted far less.
- **The stand's five touches are gone on the owner's word** (29/12/2026, at the first
  stand behind this write): one, two at the most, by whether the regulator is learnt
  (*After every write*). What stood on the live reading then (`159`, the laptop's; the
  drive's own reading is the cloud's): the regulator −0.64 g/s at the first judged
  second — the prediction said within 0.5 —, the learnt word −1.11 → −1.28, and LEARNT
  at −0.04 behind the first touch.

**The idle, the trim, the fuel and every map are release 17's**: `changecheck.py check
NN --before 156 --expect grade= common_all= rpm= fuel_lh= air= advance= lambda=
--record release18`. **The slow swing is not among them**: behind touches of the
accelerator the tool's figure is the touches' own (`evidence.md` S1, *Release 17's
idle*); the arrivals above are what is read of it. **The pulls are read on this capture
alone**, not together with `156` and `157`: `156`'s knocks are cylinder 1's at +3.

**The way back** is release 17 (the gate's checks from format 14 on are not asked of an image
before version 8); a write empties what is kept over CAN.

## Release 17 — why, and how it is read

*The owner*, 29/12/2026: "release 17, where we hardwire those values of the spark" —
with the reading of release 16's drives (`147` to `154`) asked for in the same breath.
**Built 29/12/2026** (`../../ecu/README.md`, *Release 17*; `../../ecu/changelog.md`),
the code's version 7, through the gate at its format 13, 62 of 62, **and written the
same night, 02:12–02:29**; the audit's review of it, A028, came after the write
(`audit-responses.md`: accepted, the mending the next image's). What the search found is in `refuted.md` D21, *The spark by
cylinder, found over CAN*; cylinders 1 / 2 / 3 / 4 throughout, a step 0.75 °CA.

**Why an image and not the KEEP alone.** What is kept over CAN lives in the ECU's kept
RAM under a CRC bound to the release: a write, the battery off or a spoilt record puts
it back to nought, and nothing on the display says so. In the image it is the reset
value, held by the gate with the rest, and the cells over CAN are free again for the
next search on top of it — as release 11 took the fuel and release 16 the first step
of the common spark.

**What goes in, and what it stands on** (`python tools/tunestep.py` on `148` to `154`
with `--spark --release 16`; the seconds are full throttle in 4th and 5th):

| | in the image | the seconds at it, its knocks | the step over it |
|---|---|---|---|
| the common spark, the row of 4,000 rpm | **+1** (on release 16's own +1) | 154 s at 3,000–4,300 rpm, knocks 1 / 2 / 0 / 0, 0.20 a 10 s; 35 s of it in air of 20 °C and over, one knock | not driven |
| the row of 4,600 rpm | **0** (release 16's +1 stays) | 170 s at 4,300–4,800 rpm | +1: 47 s, 0 / 1 / 2 / 0 with cylinder 2 at −1 — taken back |
| the row of 5,000 rpm | **+1** | 195 s at 4,800–5,300 rpm, 2 / 2 / 0 / 1, 0.26 a 10 s; 85 s at 5,300–5,900 rpm, 0 / 1 / 1 / 0 | not driven |
| cylinder 1 | **+3** | 65 s at 4,300–5,900 rpm, no knock of its own | +4: 114 s, 3; +5: 101 s, 5 |
| cylinder 2 | **−2** | 281 s, 3 | −1: 170 s, 3; nought (`147`, the common spark at nought too): 86 s, 4 |
| cylinder 3 | **−1** | 340 s, 1 | nought: 110 s, 2 |
| cylinder 4 | **+2** | 100 s, none | +3: 175 s, 2; +4: 65 s, 3 |

- **The order and the rule were his** (the laptop's commit `7e1402e`): 2 retarded
  first, the common spark on top, then 4 and 1, two steps at once to begin with; at a
  knock one step back and verified, one more down if it knocks again.
  **`tunestep.py`'s rule — two steps back from a cylinder's first knock — gives the
  same four**: 1's first knock at +5 (`152`) and again at +4, 4's at +4 (`151`) and
  again at +3.
- **The fold**: `m59tune.py recipe … --fold "full 4000=1, full 5000=1"`, as release
  16's and release 11's: the main spark map's full-load columns one step earlier at
  the rows of 4,000 and 5,000 rpm, the rows between getting their share by the
  tuning's own line between its cells — so the row of 4,600 rpm gets none of its own
  and a part of each neighbour's; the build says which cells move and by how much, and
  the gate holds each (`--changes maps`).
- **The cylinders' four have no map**: the ECU's own term (`D3CD` + slot) is written
  by our code from the tuning's cells every pass. For good they are **a numbered set
  of the image's made its default** (`--set '…: cyl 1=3, cyl 2=-2, cyl 3=-1, cyl 4=2'
  --default 1`; `../../ecu/README.md`, *The correction, its cells and its limits*):
  the record at reset reads those four, set 0 stays nought and is one request away
  (`ecutune.py --load 0`), and a cell has four steps of room left on 1 and five on 4.
  **The tools hold release 17 to them**: `firstlook.py` (a cylinder's own spark off
  nought is NO GO on release 16), `tunestep.py`, the live page, `ecutune.py --expect`.
- **The guard's order** (below, *The guard read before the common step is added*)
  comes with it: from release 17 a step earlier is a part of every pull, no longer a
  cell asked for in a search.

**What the build found: the cylinders' bytes cost a pass its time.** Release 16
writes the ECU's four bytes in every pass once a cell stands off nought — and the gate
weighed it with the cells at nought, as it was written. With the found four asked for,
a pass at full throttle takes 11.40 ms at 5,250 rpm and 12.87 ms at 6,150 rpm at the
desk, where the gate allows 10.96 and 12.03 (0.8 ms over the original's); **on the car
the same: the ECU's burst every 11.88 ms on `147`, the four at nought, and every 12.28
ms on `154`, the four kept, at 5,200 to 7,000 rpm** (`python tools/bursttime.py`). That
was the image in the car until release 17's write. Release 17 reads the four retards every pass,
as before, and writes the four bytes in one pass of four — at once in any pass that
finds a retard at 6 °CA —: **10.79 and 12.01 ms at the gate**
(`../../ecu/README.md`, *Release 17*). `tunestep.py --spark --release 17` reads a
found image: no step is searched, a cylinder with three knocks and more in 100 s goes
one step back.

**What is not known, said before it is driven**:
- **the four together have never been driven** — each stands on rounds in which
  another cylinder stood elsewhere: 1 at +3 on `151` alone (4 at +4 there), 4 at +2 on
  `150` and `154` (1 at +2 and +4);
- **cylinder 1 at +3 stands on 65 s**, and its next step knocked 3 times in 114 s;
- **`full 4000 +1` in warm air**: one knock in the 35 s driven at 20 °C and over
  (`tunestep.py`: not to be kept yet). The intake-air map takes spark back there as
  before; a night at 12 to 19 °C says little of July;
- **the stretch at 4,300 to 4,800 rpm is where the search knocked most** — 18 knocks
  in 252 s over `147` to `154`, 0.72 a 10 s, most of them on steps since taken back;
  on the kept four's own seconds there, pieced from the rounds: cylinder 2 at −2 none
  in 112 s, 3 at −1 one in 128 s, 4 at +2 none in 34 s, 1 at +3 none in 23 s.

**Predicted** (29/12, *reasoned*, before the build; `--before 147 --expect grade=
common_all= rpm= fuel_lh= air= advance= hunt_rpm= lambda= --record release17` — the
idle is not touched and one drive shows none of these moved):
- **the first look**: GO, the record "the image's own, from set 1" with `cyl 1 +3, cyl
  2 −2, cyl 3 −1, cyl 4 +2` and every other cell at nought, nothing kept. *Miss*: NO
  GO — no start.
- **the knocks at full throttle in 4th and 5th, the four together**: **0.1 to 0.3 a
  10 s at 4,300 to 5,900 rpm** (in 100 s one to three knocks: 2's and 3's at the rate
  of their kept steps, 0.11 and 0.03 a 10 s, and what 1 and 4 add), **under 0.3 at
  3,000 to 4,300 rpm**; by cylinder **2 the most, then 1; 4 none or one**. *Miss*: the
  four over 0.3 a 10 s on 100 s and more, or a cylinder with three knocks and more in
  100 s — that cylinder one step back over CAN and kept (Part 1, step 4).
- **the guard**: never fallen (no retard reaches 6 °CA; the largest of the search was
  4.5). *Miss*: it falls — STOP by `tunestep.py`, nothing more asked for that day.
- **the reopenings**: none LEAN in 3rd and up, as on release 16 (41 read on `147` to `154`, none).
- **the torque**: nothing a drive shows — 0.1 to 0.3 % of the engine's by the ECU's
  own curve for the common step, a quarter to a half of a per cent for the cylinders'
  (*Release 16*, C72). The road weighed no step of the search: with the slope and the
  wind taken out a round lies 8.5 Nm under to 6 Nm over the others at one engine
  speed, in no order of the steps (`lab/README.md`, *The road's slope from a phone*).
- **the fuel, the idle, the trim, 032**: as release 16's.

**Read** (29/12 night, `155` to `157`; `refuted.md` D21, *The four driven together*;
`evidence.md` S1, *Release 17's idle*):
- **the first look**: GO, as written.
- **the knocks: missed at the image's own four.** 0.50 a 10 s at 4,300 to 5,900 rpm for
  the 0.1 to 0.3 written, 0.32 at 3,000 to 4,300; **1 the most and not 2**. With cylinder
  1 at +2: 0.16 and none — inside. Release 18 takes that four.
- **the guard** never fell; **the reopenings** none LEAN of 13; the fuel, the trim and
  032 as release 16's: as written.
- **the idle**: seven of the eight figures inside; the eighth, the slow swing, was the
  tool's window on the touches, not the idle's: read clear of them 3.47 for 2.72, inside.

**How it is read**: `aftercapture.py NN --write` with the `--expect` above where the
drive has a warm standing idle of five minutes and more; the pulls by `tunestep.py
--spark --release 17` and `lab/knock.py weigh NN`, each cylinder's knocks beside its
kept step's on `148` to `154`.

### The guard read before the common step is added (was C74)

*The owner*, 28/12/2026 evening: not into release 16, which stayed as built anew; with
the next image — **release 17**.

- **What it is**: the audit's A027.1 was the cylinders' own step, which stood in the
  ECU's four bytes for the pass that found the guard fallen, and is mended in release
  16 (`audit-responses.md`, *A027*). **The common step — the `full` and `part` cells,
  in every `-tel9` image since release 10 — has the same order, and keeps it in
  release 16**: the spark's hook adds a step earlier by what the record says, and
  `step` reads the four retards behind it, once a pass.
- **Run at the desk** (`m59tune.Desk`, release 16): a cylinder's retard at 6 °CA from
  part load, `full 5000` at +2 — the first computation of the spark at full load adds
  the two steps, the guard falls on that pass, the next computation adds none. Some
  10 ms: a firing or two at 5,000 rpm with the steps the guard was about to take. The
  knock control's own retard stands over it throughout.
- **What it weighed in the search of 28–29/12**: a `full` cell asked for, for that one
  computation, where the retard stood at 6 °CA already as the step first acted — it
  never did: the guard did not fall on `148` to `154`.
- **What it will be**: the hook reading the four retards itself before it adds a step
  earlier, and `step` sealing the guard in that pass — some 45 bytes in bank 8, which
  has two left: the cylinders' test for nought moves to bank 9 for the room, or the
  retards' read into one routine both use. The gate's check of the guard
  (`preflash.guarded`) widened to the common step. **A step folded into the map is
  the map's, and no guard takes it back**: the knock control's retard is what stands
  over it, as over every cell of the map.
- **Predicted**: nothing in any figure of a drive — no `--expect` of its own; it is
  held at the desk, by that check, on the whole board.

## Release 16 — why, and how it was read

*The owner*, 28/12/2026: C71 B into the next image, **C72 with its tuning over CAN**,
**the common spark's step at 4,000 and 4,600 rpm**, and — the same day, with the build
under way — **C70, the converter's test on a page**. **Built 28/12/2026** (`../../ecu/README.md`,
*Release 16*; `../../ecu/changelog.md`). **Three things asked about beside them are not
in it:**
- **C69**, fuel for two cylinders at full throttle: taken with them and closed by him
  the same day on the network's answer — the fuel is not changed (`../proposals.md`,
  *Declined, settled or tried*; `refuted.md` D21, *The roughness by cylinder in a pull
  is the crank wheel's*, *The knock as a rate, by cylinder*).
- **C68**, the trim waiting out an arrival: taken for this image and **closed by him
  28/12 on the desk's replay**, which it brought nothing on (`../proposals.md`,
  *Declined, settled or tried*).
- **C73**, the overrun's bar of the loop whatever the load: left to the session to
  decide against C71 B (*the owner*, 28/12: no fall after a lift in a pull, and the
  smallest side effect). **Not taken**: one byte, and the same lift cured at the desk
  — but it takes the loop from every released pedal above 1,160 rpm at any load, the
  light held pedal's turns of the idle switch with it, where the hold of C71 B acts
  only with the plate wide open from 4,200 rpm. **Declined
  29/12**: none of the 41 reopenings on `147` to `154` was carried lean
  (`../proposals.md`, *Declined, settled or tried*).

**What is read first, and the `--expect`** (written with the built image, before any
of it is driven): `--before 146 --expect grade= common_all= rpm= fuel_lh= air= advance=
hunt_rpm= lambda= --record release16` — the idle is release 15's, and the image moves
none of these past what one drive shows. The pulls' own predictions are under each
heading below: **no reopening LEAN in 3rd to 5th** (`tipinscan.py`); the knocks at
3,800 to 4,800 rpm 0.15 a 10 s, within his 0.3 (`lab/knock.py weigh NN`), and from
5,300 rpm no more than `140`'s; `firstlook.py --release 16` GO, the four cells at
nought; page 10 beside `catscan.py`'s own reading of the test. *A miss that stops*:
NO GO; a reopening LEAN above 4,200 rpm; a knock on 1 or 4 with the cells at nought.

**Read** (28/12 evening and night, `147` to `154`: the write 20:36–20:53, the drive by
the protocol, then the search over CAN; `idle-log.md`, 28 December evening;
`evidence.md` S1, *Release 16's stop*, *Other*; `refuted.md` D29; `refuted.md` D21, *Release 16's
pulls*, *The spark by cylinder, found over CAN*):
- **the write and the first look**: GO, and GO on the first idle; page 10 comes, the
  four cells at nought; the fault memory empty through all eight captures.
- **the eight figures**: every one inside, as predicted — the grade 24 for 23, the
  scatter 2.47, 800 rpm, 0.97 l/h, 2.80 g/s, 9.6°, the slow swing 2.73, lambda −0.05.
- **C71**: **no reopening LEAN** — 41 in 3rd and up on the eight captures, the loop
  open into the pull in all but a few, and those with the controller at nought. As
  predicted.
- **the knocks with the cells at nought** (`147`, 128 s of full throttle in 4th and
  5th): **at 3,800 to 4,800 rpm one, on 3, in 62 s — 0.16 a 10 s for the 0.15
  predicted**; two on 2 just over 4,800 rpm; from 5,300 rpm two on 2 in 20 s, over
  `140`'s rate on a fifth of its seconds and not judged on them. **None on 1 or 4.**
- **C70**: the page reads — the count 25 to 1,494 of 2,500 in one drive, the amplitude
  figure 0.02 at the test's report and 0.14 at the trip's end against the limit's
  0.45 (115): **well under, as predicted**.
- **C72 and the common spark's second step**: found and kept (*Release 17*, above).
  **The model's test**: cylinder 1's first knock at +5 and its figure +3, inside the
  +2 to +5 foretold; **cylinder 4 knocked at +4 and at +3, where none was foretold
  within the cell's seven** — its level was a bound, and the bound was wrong by half.
- **Not foreseen**: a knock on 2 at a standing touch of the accelerator on `147` and
  again on `154` (1,714 and 2,284 rpm, the car standing) — cylinder 2's knock at part
  throttle, one a drive since release 10, where no map of release 16 differs
  (`refuted.md` D21); watched.

### C72. A spark of each cylinder's own at full throttle, found over CAN

*New 28/12, and taken into release 16 by the owner the same day*: the spark is tuned
by cylinder, the tuning over CAN with it.

**Why** (`refuted.md` D21, *The knock as a rate, by cylinder*; `lab/README.md`, *Step
7*; `python lab/knock.py limit`). What is watched in a pull is the knock control's
retard by cylinder, and the one spark map is set by cylinder 2, which knocks first.
By every pull on file from `90` (2,335 s from 3,800 rpm; knocks 3 / 36 / 21 / 0 on
cylinders 1 / 2 / 3 / 4) **3's limit lies one to two degrees of spark behind 2's, 1's
three to six, and 4 has never knocked.** The knock control only takes spark away, from
the cylinder that knocked: 1 and 4 run every pull that far under what they could
carry. Fuel does not level them: the one step of it on file (+3.1 % on 1 and 2,
release 9) left 2's knocks where they were within a factor of two, and the cell's
whole reach is one to two steps of spark at the kindest reading (C69, closed).

**Where it goes — the ECU has the term already** (found in the listing 28/12, at his
question; `ecu/README.md`, *A spark of each cylinder's own*):
- the routine that sums one ignition's spark (`0x0F0BB`–`0x0F504`) adds **a signed byte
  of the cylinder's own, `D3CD` + slot**, ahead of that cylinder's knock retard: 0.75
  °CA a unit, a negative one earlier; slots 0 to 3 are cylinders 1, 3, 4, 2;
- behind a switch (bit 2 of `8B`) that this calibration never turns: the adjustment of
  the tester the engine was calibrated with (*reasoned*);
- **run at the desk**, the switch's test left out in a copy in memory: a cell at −4
  fires that one cylinder 2.98° earlier at the coils at 3,000 to 6,300 rpm and full
  throttle, the other three unmoved; a knock retard goes on top as before; at the idle
  the coils do not move (fired by time); the cells are nought after every power on,
  and nothing in the running program writes them.

**What was built** (the code's version 6; `../../ecu/README.md`, *Release 16*):
- **three bytes of the factory's code** at `0x0F0D0`, the switch's test left out; no
  code of ours in the spark's path;
- **four cells of the tuning, one a cylinder**, a step 0.75 °CA, −8 to +7 as the
  common spark's, **all at nought in the image**: release 16 fires as release 15 does
  until a request;
- **our code keeps `D3CD` to `D3D0` every pass**: a cylinder's cell at full throttle —
  whole from 4,000 rpm and from a load of 138, fading out to 3,000 rpm and to a load
  of 110 —, nought everywhere else, the idle and part throttle with it; four `00`
  written straight while the four cells stand at nought;
- **the tuning's guards as they are**: a request taken with the car standing, one step
  a request, each on his word; every step earlier — the common ones and a cylinder's —
  dropped by the ECU itself, to the key's end, once a cylinder's knock retard reaches
  6 °CA; a step later stands; a record not whole is nought. **A cylinder's step is
  dropped in the pass that reads the retard, before it is written** (the audit's
  A027.1, the image built anew for it 28/12 evening); the common step for one
  computation of the spark more, as in every image since release 10 (*Release 17*,
  *The guard read before the common step is added*, above);
- **the record**: its room in the kept RAM is full, fourteen bytes and its copy. **The
  four cells took the place of the fuel's four at full throttle to 3,000 rpm**, never
  moved since release 10 (the build's first decision: no byte more, the record's
  layout and its copy as they were); a tool names a cell by the release
  (`m59tune.cell_names`), and `ecutune.py` refuses `cyl 4` to release 15 and `fuel 4
  low` to release 16;
- **the gate** (formats 11 and 12): each cylinder's cell stood on at 4,600 rpm and full
  throttle, that cylinder's coil 1.5° off for two steps and the other three still,
  nothing at part throttle; `D3CD` to `D3D0` are ours to write in such an image and in
  no other; **and the guard on the whole board** — a retard at 6 °CA from before the
  load and rising under the step, every write to the four bytes and every read of them
  by the ignition counted: no step earlier written nor read with the guard due;
- **the readers**: `7F`, 003.4, 0x280's b1 and 0x6B4's b4 carry a cylinder's own figure;
  `7E`, 0x280's b4 and 0x6B4's b6 do not. **`knockbus.py` says first where a cell stood
  off nought** and leaves the knock to `ecuframe.py --knocks`; **the converter's
  PullRetard, DrvRetard and Knocks are the four retards of 0x6B5 on a `-tel9` image
  and stay right** (read in canfuel's `compute.c`, 28/12: no new converter);
  `lab/pulls.py`'s rows carry each cylinder's step (`own1`–`own4`). The retards
  themselves (020, the frames' four) are as they were.

**How it is found** — as the common spark was on 23/12 (`refuted.md` D21, *The spark
over CAN*), one cylinder at a time, **cylinder 4 first** (it has never knocked),
**then 1**; 2 and 3 stay the map's, though all four cells are there.
- **What an evening can and cannot tell** (*reasoned*, the kept line): a cylinder that
  knocks as 3 does today knocks once in 160 s of full throttle at 5,600 rpm. No
  evening tells one step from the next at that rate. What a search finds is where a
  cylinder knocks *often*.
- **The rule** (in `tunestep.py` since the build, `judge_cyl()`, before any drive): one step
  earlier a request; **GO ON** after 40 s of full throttle at 4,300 to 5,900 rpm in
  4th and 5th with no knock of that cylinder; **at its first knock two steps back, and
  DONE**; at the cell's end, +7, 100 s without one and it stands; **STOP** where the
  four together pass his 0.3 a 10 s or the guard falls in.
- **So a cylinder's figure is two steps short of where it first knocks, not its
  limit.** Every step given to 1 or 4 adds knocks of its own to the four's count, and
  from 5,300 rpm the four stand on his 0.3 already (0.34 a 10 s on `140`, `144`,
  `146`).
- **Then it is watched**, drive by drive (`python lab/knock.py weigh NN`): a stepped
  cylinder's knocks no more than 3's.
- Some 600 s of full throttle for the two — more than any drive on file (`136`:
  396 s): two evenings, or one long one.

**What is predicted** (*reasoned*, the kept line of `lab/knock.py`, written before any
of it is driven; the `--expect` with the built image):
- **with the four cells at nought the pulls are release 15's**: the spark at the coils
  the same, the knocks from 5,300 rpm no more than `140`'s;
- **by the gaps**: 3 would knock as 2 does today two steps earlier (one to eight in
  nine of ten fits), **1 six steps earlier** (four to fifteen), as 3 does today at
  four; **4 not within the cell's seven** — 0.04 a 10 s there at 5,600 rpm, a third of
  2's; its level is a bound, not a measurement;
- **by the rule**, the rates weighed as the pulls spend their seconds: 1's first knock
  by +5 in half of such searches and by +7 in six of seven, its figure **+2 to +5**; 4
  with none to +7 in some six of ten, its figure **+7, or +5** where its first comes
  at the cell's end;
- **the torque**: four steps on a cylinder are 0.4 to 1.2 % of its torque in cool air
  at 4,000 to 5,400 rpm and some 2 % in warm, by the ECU's own curve (`sparkmap.py
  best`) — **a quarter to a half of a per cent of the engine's with 1 and 4 moved, one
  in warm air**; by the crank's own reading of a retard (0.1 % a degree) less. The
  road cannot weigh it: a drive parts from the next by 4 to 9 Nm;
- **the model's own test**: its gaps between the cylinders are held to what the search
  finds — the first time on file that one cylinder's spark moves alone.

**On release 15's common spark**: the figures above are on it. The step of the common
spark below acts at 3,800 to 5,000 rpm, the low end of the stretch the cylinders are
searched in, and is found first.

**Against, and what stays watched**: under one per cent, through a term nobody has
driven; cylinder 1's gap is wide (2.8 to 11°) and 4's a bound. **A knock on 1 or 4**
stays what is told him at once on any drive with its cell at nought, and is the
search's own answer on a stepped cylinder. Whether the tester's commands can reach the
cells from outside is not known; our code writes them every pass.

### The common spark at full load, 4,000 and 4,600 rpm — one step in the image, the second over CAN

*Put to him with the network's answer, 28/12, as two steps — the one stretch in which
the pulls on the maps in the car show no knock (none in 90 s at 3,800 to 4,800 rpm on
`140`, `144`, `146`) — and taken by him the same day, as proposed.* **Held to the
search of 23–24/12 before it was written here, the recordings hold one step, not two**
(`refuted.md` D21, *The room at 3,800 to 4,800 rpm*):
- **the seconds without a knock are mostly in mild air**, where the intake-air map
  holds one to four steps back; in air under 12 °C the map stands 1.3° earlier
  already (21.65° at 4,300 to 4,800 rpm, none in 53 s);
- **two steps more are 23.15° there — where `129`, four steps over the maps of
  23/12, knocked three times in 30 s at 22.97°, all on cylinder 2**; one step is
  22.4°, between what ran clean and what did not;
- at the row of 4,000 rpm two steps more are 21° in cold air, past the most ever
  driven there (20.6°, 28 s, clean).

**What was built**: **one step earlier in the main spark map at the rows of 4,000 and
4,600 rpm at full load** — the columns from a load of 140 whole, 130 by the tuning's
own fade (at 120 it rounds to nothing), as a correction found by driving is put into
the maps (`m59tune.py recipe … --fold "full 4000=1, full 4600=1"`), the rows of 3,600
and 3,800 rpm getting their share by the tuning's own line between its cells, as
release 11's fold gave it them: **19 cells, each one step**; the row of 5,000 rpm, the
intake-air map and everything else as release 15's. **The second step was looked for over
CAN** the same night, by the tuning's cells: at 4,000 rpm it stands, at 4,600 it was
taken back, and the row of 5,000 rpm took its first (`refuted.md` D21, *The spark by
cylinder, found over CAN*); what stood goes into *Release 17*.

**What is predicted** (*reasoned*, the kept line of `lab/knock.py`; the `--expect`
with the built image): at 3,800 to 4,800 rpm the four's knocks from none in 90 s —
0.11 a 10 s by the line — to **0.15 a 10 s, within his 0.3**: a knock in a minute of
full throttle there, on cylinder 2; over it on a night like `136`'s, the largest
charge on file. The stretch from 4,800 rpm, 0.07 a 10 s in mild air, gets half a step
at its low end; the row of 5,000 rpm nothing. **The torque**, by the ECU's own curve
(`sparkmap.py best`): 0.1 to 0.3 % there in cold air, 0.3 to 0.6 % in warm.

**The top stays as it is** (*the owner*, 28/12: left), the rows of 6,200 and 6,520
rpm on 68 — a step back towards the original was put to him beside the rest, and
nothing holds it: 18 s over 6,100 rpm
on every capture together, none knocking at 30°, and 16 knocks in 90 s at the
original's four to five steps above — by any slope between, one step stands at his
limit or over it, and a knock there would be seen late. A step of it stays one
request over CAN (`full 6200`).

### C71. The lambda controller not carried lean into a pull

*New 28/12*, **written at the owner's asking** (S32 reopened that day: whether
anything can be done about it in the ECU itself; `refuted.md` D29, S32 closed 29/12):
in a lift of some 0.8 s from a pull the loop closes on a probe still rich, the
controller runs to −25 %, and the pull begins on it for up to 1.1 s. Five of 68
reopenings in 3rd and up on the `-tel9` captures carry some of it; one was felt.
**Yes, something can, and the smaller way is two figures of the calibration.**

- **What carries it, measured** (`146`, 2,758 s): **in the lift the controller runs at
  25.2 to 25.8 % a second whatever the engine speed** — the ramp map's cell as the
  pull left it, 84 to 90 counts an update: it is looked up in the ECU's slow loop,
  which does not come round in the lift —, nought
  to −19 % by the time the plate opens; **in the pull at 22.4 % a second**, the ramp
  map's cell at full load there (`0xA57F`, the last column, `A6` 115: 71 to 98 counts
  from 4,000 to 6,000 rpm), to the limit of −25 % in another 0.3 s, held until the
  full-load enrichment opens the loop 1.1 s after the plate.
- **Why only some lifts** (read 28/12, `../../ecu/README.md`, *Who closes the loop, and
  when*): **the loop's closing and opening are the slow loop's verdict**, a turn of
  it 0.7 to 1.2 s at full throttle from 4,500 rpm. It closes where a verdict falls in
  the first tenths of a second of the lift (a released pedal bars the loop only with
  the load under 22) or as the pedal goes down again, and opens at the first verdict
  behind the full-load flag.
- **A, the calibration, no code**: both ramps turned down to some 20 counts (6 % a
  second; the idle runs on 6 counts) — the fixed one, and the map's last column in
  its rows from 4,000 rpm, where only the second before the enrichment stands. **By
  the arithmetic of `146`'s reopening**: −4 % at the plate's opening for −19 %, −11 %
  at the loop's opening for −25 %, the first second of the pull some 7 % short of
  fuel for 24 %. A recipe's cells, as `swing` is for the idle's two.
- **B, in code**: the controller held at nought while the full-load flag stands after a
  lift — the whole carry gone, a few instructions in the 10 ms update (put to nought once
  as the flag comes up, it runs lean again: *At the desk*, below); or the loop's closing
  held off for a second after the enrichment ends. **Built so in release 16**: twelve
  bytes of ours and three of the factory's update (`0x04BF7`), which take the ECU's own
  hold of the controller at nought with the full-load flag up — no cell, no timer.
- **Where the hold acts** (read with the build, `../../ecu/README.md`, *Who closes the
  loop, and when*; corrected 30/12/2026): the full-load flag rises **at once at any
  engine speed from a hundred seconds behind the start on**, before that only from
  4,200 rpm or after ten seconds of an open plate. Every reopening carried lean on file
  was above 4,200 rpm all the same (4,531, 4,854, 4,781 and 5,380 rpm).
- **The built image on `146`'s lift** (the command below): **carried into the pull at 0
  of 40 moments, release 15 at 3**; at −5 % and under behind the plate for 0.04 s at
  the most, release 15 for up to 0.70 s. The gate holds it besides: the plate opened
  on a controller driven off nought, at nought within 12.5 ms of the flag.
- **At the desk, before the build** (28/12, `ecu/m59replay.py --slow`: `146`'s own
  lift put on the board at forty moments of the slow loop; `../../ecu/README.md`, *The
  ECU at the desk driven by a recording*): release 15 carries the controller into the
  pull at 3 of forty, the original at 6 (the controller's own seconds at −10 % and
  under, 0.3 s and more; the audit's A027.5). **B's two forms, tried on release 15 at
  sixteen moments with the cells written from outside**: as it is 7 of 16 run lean in
  the pull, to −25 %, up to 0.70 s; **put to nought once as the full-load flag comes
  up, 3 of those 7 run lean again** (−13 to −19 %, 0.3 to 0.6 s: the loop is still
  closed, the probe still rich); **held at nought while the full-load flag stands,
  none of 16**. No state of `C911` is in it, and no fixed ramp: nothing of the
  overrun's cut is touched by either form. **The image's B is held to this lift the
  same way before the gate**: `m59replay.py IMAGE test/fixtures/146_tel9r15drive_z1.txt
  --from 2756 --to 2760.2 --lead 1 --slow 40`, "carried into the pull" at 0 of 40 for
  release 15's 3. *Not read*: the delay before the enrichment at a reopening.
- **What it does not touch**: the converter's test (its window ends at 3,200 rpm) and
  the loop anywhere a pedal is held steady — the map's columns from `A6` 35 to 92 stay
  as they are.
- **Against**: felt once in a week of pulls, and only at a shift made in under a
  second at high revs; a change in the lambda loop wants the gate's whole round and a
  drive with pulls and with overrun cuts read for the mixture after them.
- **Cost**: the reading (an evening), a recipe key and a desk test, an image —
  release 16, with whatever else it carries — and its drive.

**Variant B is his choice.** Of the two readings first asked for, the state behind the
ramp is read (there is none) and the enrichment's delay is not; of B's two
forms the controller put back to nought is the plan, the loop held off the other way
— **and by the desk it has to be held there while the full-load flag stands, not put
back once** (above).

**What is predicted** (*reasoned*; the `--expect` is at the head of this part):
`tipinscan.py` finds no reopening LEAN above 4,200 rpm, where five of 68 carried some
of it; the idle's figures as release 15's; the knock from 5,300 rpm no more than
`140`'s. *Not predicted*: whether he feels the shift from 4th to 5th differently — it
was felt once in a week.

### C70. The converter's test on a page

*New 28/12 with P0422 after `146`, taken into release 16 by the owner the same day.*
The ECU judges the converter on one figure (046.3, `C8C4`: the fault from 115) made
of the rear probe's amplitude against the front's, counted over 2,500 evaluations in
its window (1,720 to 3,200 rpm at a middle load, on the loop, the converter's modelled
temperature up); the bus carried only whether the test had reported. **Page 10 of
0x6B6 sends the figure, the count, the modelled temperature, the running bit and the
two amplitudes**: cells read and sent, no rule of the test touched. **Why**: the
figure by drive is the converter's trend before a fault is filed, and the count says
how far a test is — `standready.py` and the page's header still hold the first stand
to the ECU's own bit. `catscan.py` prints the page beside its reading of each trip.
**The cost**: 0x6B6 goes round in 400 ms for 360, every page a ninth less often.
*Predicted*: the count from 25 towards 2,500 only in the window; the figure well
under 115 on a drive that files nothing. *Not known*: what the figure reads on this
converter — no capture has it.

### The touches and the coast-downs — why, and how they are read

In the plan on the owner's word (28/12/2026; both were what `../proposals.md`'s F15
wanted of the car). **They are the learnt engine's and the road's, no part of an
image's check.** **The touches were made 28/12** (`154`, 158 to 365 s: nine touches
and three slow sweeps) and wait for `lab/`'s blind score; **the coast-downs were not:
wind**; they were made 31/12 (`167`, 4,897 to 5,326 s).

**Read** (`python lab/coast.py PHONE_DIR --capture 167 --air 3 --hpa 970`; the owner alone, dry, no wind
felt, the tank about 35 l; the phone's recording his and in no repository; `../../lab/README.md`, *The drag*):
- **Four whole ones, twice each way over one stretch**, 92 to 38 km/h in 56 to 64 s, neither brake nor pedal; two
  more broken off by the brake left out.
- **The drag is the published shape's**: 269 ± 5 N at 50 km/h for 255, 357 ± 3 at 70 for 347, **474 ± 5 at 90 for
  471**; drawn on by the square 620 ± 11 at 110 for 625 and 796 ± 18 at 130 for 809 — a newton metre at the crank in
  4th at the most. The two pairs by themselves 481 and 467 at 90. So `lab/`'s weighing, and every kept curve on it,
  stands as it is.
- **The wind along the stretch 0.7 m/s**, the height over it 2.3 m, the cabin 8.3 m higher at 144 km/h as
  on 28/12; the GPS 0.8 % over the bus's road speed for the 1.3 to 1.45 % of 28/12 — the tyres were
  let down between, though the speeds and the way it is read differ too.
- **The full throttle in 3rd before each, the slope known: 148 / 150 / 148 / 149 Nm** at 2,700 to 4,650
  rpm, the learnt curve's 147 to 148; the ECU's own figure 158 to 159. The four stand within 2 Nm of each other; pulls
  on other roads, taken as level, scattered by 16.

- **The touches.** The engine is over 1,200 rpm for 69 s of the 2.5 hours the engine
  models learnt from, and no capture among them has a standing touch. The five of
  *After every write* go to 1,700 rpm; these go on to 3,000, and the sweeps give the
  same speeds with the plate moving slowly. Read by `lab/`'s hybrid (`crank.py`) and
  `tools/twinbeyond.py dabs`; the peak and the fall are held to the kept weights first,
  as a blind score, and only then taught on.
- **The coast-downs.** The car weighs its own engine by its acceleration
  (`lab/road.py`), and the road's drag in that is the published shape's, not this
  car's. A coast out of gear is the drag and the slope alone; the two ways over one
  stretch tell the slope from the drag, and the full-throttle run in 3rd before each,
  40 to 90 km/h (about 2,000 to 4,450 rpm), then stands on a stretch whose slope is known.
  A phone's barometer and GPS give the slope of any road (*The road's slope from a
  phone*, below) — and not the drag: the coast-downs gave that.
- **The wind is not left out.** The two ways take the slope away exactly and the wind
  only in part: the car meets each place at another speed going back, and what the
  wind adds with the speed then passes for drag. *Modelled* (a scratch script, not
  kept: two runs each way from 90 to 40 km/h, a rolling stretch, gusts of a quarter
  of the wind; the error of the drag at 90 and, drawn on by the square, at 130 km/h):
  today's, from the published shape, some 50 and 75 N (*reasoned*: a quarter of the
  rolling drag, a tenth of the area); in calm air 11 and 37; at 2 m/s 24 and 74 with the
  wind left out, 17 and 51 with it fitted as one number; **at 4 m/s 38 and 113, or 21 and
  59; at 6 m/s 65 and 176, or 43 and 105 — no better at 130 than what is known without
  driving**. Ten newtons are 0.7 Nm at the crank in 4th. So calm air, and the wind
  fitted besides. Runs from 108 km/h would halve the error at 90 in calm air; 90 is
  the ordinary road's limit, and to 40 km/h on a motorway is not to be done.
- **A pull on another road keeps its wind**: 3 m/s along the car at 120 km/h are 7 Nm
  at the crank in 4th, 5 m/s 12 — as much as one per cent of slope. A pull is
  weighed by the road only where it was driven both ways.
- **Read from the capture**: the road speed and the brake (0x1A0), the engine speed at its idle
  with the car rolling for neutral; the place along the stretch
  from the road speed summed through the turn.

### The road's slope from a phone

*The owner*, 28/12/2026: the coast-downs not made for the wind, a phone recording GPS
and its barometer through the search instead (three recordings, over `148` to `154`).
**The recording is his and is in no repository** (it holds where he drives); `python
lab/slope.py PHONE_DIR... --captures NN...` reads its time, speed, height and heading
alone (`lab/README.md`, *The road's slope from a phone*).
- **Set in time by the speed**: the phone's clock 3.1 to 3.2 s ahead of the laptop's;
  **GPS reads the road speed 1.3 to 1.45 % over the bus's**.
- **The barometer in the cabin reads 7.6 to 8.3 m higher at 144 km/h** than standing
  (the pressure falls with the speed squared); taken out, its slope and GPS height's
  agree to r = 0.98.
- **716 s of full throttle in 42 pulls**: the road's slope there +0.13 % on the mean
  and 1.7 % about it (−4.2 to +4.3 %) — **18 Nm at the crank for a pull on another
  road**. The pulls at one engine speed stand 16.4 Nm apart on a road taken
  as level, **9.6 Nm with the slope, 6.6 Nm with a wind fitted besides** (2.5 m/s from
  the west-north-west, along the roads only); 4th and 5th at 3,500 to 5,500 rpm 127
  and 144 Nm level, 140 and 145 with both.
- **What it is for**: a pull on any road weighed by the road, the wind left as one
  number a drive; the coast-downs gave the drag, the published shape's (above).

### F2. The adapter with a filter set — read

Recorded 28/12 behind the write of release 16, the ignition on and the engine stopped,
a minute each (`python ../canfuel/tools/busload.py --catch`; the three files are on
the release `raw-captures`). The share of the ECU's frames caught:

| | 0x280 | 0x288 | 0x480 | 0x488 | 0x1A0 | 0x6B4 | 0x6B5 | 0x6B6 |
|---|---|---|---|---|---|---|---|---|
| no filter | 95.2 % | 83.2 % | 20.6 % | 74.1 % | 88.5 % | 89 % | 86 % | 25 % |
| `--filter kept` | 99.9 % | 92.0 % | 99.4 % | refused | 94.5 % | 98 % | 99 % | 43 % |
| `--filter split` | 100.0 % | 96.2 % | 99.9 % | refused | 90.2 % | 98 % | 99 % | 17 % |

**The loss is the adapter's, settled**: with the car's other identifiers refused,
0x480 goes from a fifth to all but whole and the ECU's own frames from nine in ten to
98 %; both filtered captures CLEAN by `framecheck.py`. **`kept` is the better**: it
holds more of 0x6B6 and of 0x1A0. *The owner*, 29/12: taken for the drives if nothing we need is lost by it, held
to a check at a short standing idle first: two
captures of a minute, `framecheck.py --against` — every identifier a fixture keeps as
often as without the filter. **Checked at the car 29/12, at release 17's first idle:
WHOLE** (0x480 99.6 a second for 24.4, 0x6B6 48.9 for 38.4, 0x6B4 100.0 for 93.2; the
laptop's commit `4445f27`), **and `156` and `157` were recorded with `--filter kept`**
— the first drives with it; their raw uploads are the filtered captures. On these three it says WHOLE of `kept` and MISSING of
`split` (0x6B6, 8.4 a second for 11.4). **What a filtered drive has no more**: 0x050,
0x0C2, 0x488, 0x4A0, 0x5A0, 0x5D0 and 0x5D8 — the airbag, the steering angle, an ECU
frame nothing here decodes, the wheels' speeds, the accelerations, a tester's session, the
car's identity — which no fixture keeps
and no tool here reads, and which were on `raw-captures` alone; and half of the
odometer's 0x520, which says the kilometres all the same. **Accepted by *the owner*, 29/12**: the
filter is used, at the price of those. **A drive so recorded goes to
`raw-captures` as it is, `_kept_` in its name in `_unfiltered_`'s place**; the
unfiltered way stood until the check had said WHOLE at the car. **What it won, on the
two drives: 0.18 and 0.19 % of 0x6B4 lost** where the unfiltered captures of the night
before lost 20 to 35 % (`147` to `154`), 0x6B6 97 % caught. **What that is worth** (29/12, *the owner* asked; `157` and `159` to `161`
read whole and again with the losses of `147` put into them at random): the knocks by cylinder, the pulls, the weak
strokes and `IdleHealth` come out the same — no reading of the nights before was wrong for the losses. Won: **the front probe's
ring in a fifth of the time** (33,000 samples of whole cycles in `157`'s 5.6 minutes, 30,000 in the 26 of `137` to `142`), so a stop of five minutes gives
as many samples as the long one did — **not the long one's answer**: the reading moves through a stop (2 less 3 on `138` −9.8 in minutes 0–5,
−12.6 in minutes 15–20, on the same four bytes), so two stops are compared over the same minutes on the same bytes (the audit's A032.1, A033.1); no silence of 0x6B6's pages over 1.2 s at an idle (to 7.6 s on `147`); the pedals, the lamp and the
fuel of 0x480 four times as often. And one fault of a tool's own, which losses had hidden (`evidence.md` S1, *The pairs of the front probe's
ripple*).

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
- **The third warm stop** (`147`, 28/12 evening, on release 16) **and the verdict on the
  three**: 1.22 counts a minute over 90 minutes for the 1.24 of releases 13 and 14 — the
  target met, no gain by it shown and none lost (`evidence.md` S3, *The trim's target by
  the counts*). It stays, in release 17 too (*the owner*, 29/12).

## Release 14 — why, and how it is read

**The owner's word** (27/12/2026, on every open proposal for the ECU read one by one): a
new image into the plan and begun at once; into it C47, C49, C60 — the centre moved
straight away, the order in cool air made later all the same — C62, C63 and C64, the
freeze frame looked for in the ECU and put into a frame, an injector unplugged on the
next drive to file one. Not into it: C52, C53, C57, C58 and C66; C65 not yet, closed 28/12
([`proposals.md` at 5945b0a](https://github.com/PoJD/aqyecu/blob/5945b0a/docs/proposals.md), *Release 14 ordered*). **Built the same day as release 14 and passed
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
  nothing** (+0.1 ± 0.9 % by the burn's network; −0.9 ± 0.2 % by the line that asks in its place
  since 28/12, `lab/README.md`, *Step 5*), which go with the mixture's mean and not with its
  swing (9).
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
  Four minutes. **Over the 30 minutes to `168` both came as predicted**: 0.85 and 0.46 a minute (`refuted.md` D21, *Cylinder 4 at a
  light pedal*).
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
**One touch, two at the most, from 29/12/2026** (*the owner*): release 18 begins the
learnt word at −1.1 g/s, four of the ECU's steps on, so a step or none is left where
five were; what follows is why five were asked for while a write began it at nought. An
image before release 18 written back begins at nought again.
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
  ignition on is enough — and photographed with the drive when he does).
  **Before a write or a clearing it is not asked for** (*the owner*,
  30/12/2026: it no longer moves from drive to drive; until then he read
  it off the display, because either resets it). What is lost where the
  album has no photograph is the last reading of the image before.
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
  controller carried lean into a pull (`evidence.md`, *Other*; `refuted.md` D29).
- **Release 18** (written 29/12, 04:45; `159`, recorded as `release18`: `--before 156
  --expect grade= common_all= rpm= fuel_lh= air= advance= lambda=`): **all seven as
  predicted**; the knock by cylinder, which no `--expect` holds, not (*Release 18*, above, *Read*).
- **Release 19** (written 30/12, 21:04; `166`, recorded as `release19`: `--before 159 --expect grade=
  common_all= rpm= fuel_lh= air= advance= lambda=`): **all seven as predicted**, and the knock at 3,800 to
  5,900 rpm, which no `--expect` holds; the compression not (*Release 19*, above, *Read*). **Not
  foreseen**: cylinder 3's knocks over 5,900 rpm, 2's 12.75° pulling away.
- **Release 20** (written 31/12, 00:41; `167`, recorded as `release20`: `--before 166 --expect grade=
  common_all= rpm= fuel_lh= air= advance= lambda=`): **all seven as predicted**; the knock over 5,900 rpm by the
  letter not, 2's sound and the compression as predicted (*Release 20*, above, *Read*). **Not foreseen**: the
  rev limiter's lean cylinders behind four of 3's five knocks.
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
