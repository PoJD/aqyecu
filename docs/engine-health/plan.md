# Engine health — the planned fixes, in order

**Part 1 is what to do, in order, with no explanation.** It is what goes
to the car. **Part 2 is why, and how the results are read.** Keep it that
way (*owner's decision, 8/10/2026*). An instruction goes in Part 1 and its
reason in Part 2, never mixed. Why each step exists at all lives in
`open.md`; what was done lives in `vehicle-history.md` and `idle-log.md`.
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
of the cylinders in `open.md`. `…-wot4-tel3` (`wot4`'s row at 5,000 rpm,
the second frame, the clearing over CAN; `92`–`94`), its fault made on
purpose and its reading: this file at [`plan.md` at 2518fc7](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md).
`…-wot4-tel4` (one byte of the second frame, the spark VCDS shows at a
standing idle; `96`, 003.4 agreeing as predicted), its reasons and
predictions: this file at [`ae227e4`](https://github.com/PoJD/aqyecu/blob/ae227e4/docs/engine-health/plan.md),
*`tel4` — why*. **`cyl2860`** (the fuel factor a map for each cylinder,
written and driven 20/12; `97`, every level the way predicted, none
past a drive's noise — `idle-log.md`, `open.md` S1, *`cyl2860` read*),
its reasons and prediction: this file at
[`b5fae0d`](https://github.com/PoJD/aqyecu/blob/b5fae0d/docs/engine-health/plan.md),
*`cyl2860` — why*. **C18, the idle's four bytes trimmed by the ECU
(`…-air-tel8`, release 6), and C14's evening, the bytes in four sets**
(both done in one evening, 21–22/12; `104`–`114`), their steps, reasons
and predictions: this file at [`20ea56a`](https://github.com/PoJD/aqyecu/blob/20ea56a/docs/engine-health/plan.md); what
they gave is `open.md` S1, *The trim on the car*, *One contrast at a
time*, and `idle-log.md`. "020 with the pulls at about 20 °C" and `calm1`
left the plan the same evening, on the owner's word. **Release 7**
(`…-air-target-closed-tel8`: the released pedal's spark at the main
map's, the trim's target for 1 and 3; written and driven 22/12 night,
`115`), its steps, reasons and predictions: this file at
[`0b529d9`](https://github.com/PoJD/aqyecu/blob/0b529d9/docs/engine-health/plan.md);
what it gave is `refuted.md` D19, *Release 7 read*, `open.md` S1, *The trim with its
target*, and *After a change*, below. **Release 9**
(`…-air-target-closed-cut-tel8`: the overrun's fuel cut held to a pedal
let go; written and driven 23/12 night, `116`), its steps, reasons and
predictions: this file at [`b07af0d`](https://github.com/PoJD/aqyecu/blob/b07af0d/docs/engine-health/plan.md);
what it gave is `refuted.md` D19, *Release 9 read*.

---

# Part 1 — what to do

## Next — release 10 and the converter that reads it, together

`cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-cap-tel9`,
SHA-256 `3a341476…a590`, **written 23/12/2026, 22:12** (steps 1 to 4); the
converter's **7.1** is in the car. **5 to 10 are GO** (`117` to `119`; every
request taken): **go on from 11.** *The numbers stay as they were until the drive is read.*

**The check before the first start** (the USBtin in, the MFD and the
converter out; the ignition on, the engine stopped). **Anything not as
written here: the engine is not started, nothing more is sent, the
recordings go to GitHub and the ECU's code is put right.** To have the car
meanwhile: the way back, below.

5. **What the ECU sends.** `python tools/usbtin_capture.py --seconds 40
   --out <downloads>/look1_z1.txt`; while it runs **the accelerator once
   slowly to the floor, held there two seconds, released**. Then `python
   tools/framecheck.py` on it — CLEAN — and `python tools/firstlook.py
   <downloads>/look1_z1.txt --release 10` — **GO**.
6. **What the ECU takes, one request at a time, each on his word for that
   one**; every line with `--confirm --out <downloads>/ask-N.txt`, all but
   the first with `--release 10`:

   | | the line | the answer |
   |---|---|---|
   | 1 | `ecuclear.py` | cleared, the memory empty before it too: the count one more, 032 at 0 / 0 |
   | 2 | `ecutune.py --cell "full 4600=-1"` | accepted: full 4600 −1 |
   | 3 | `ecutune.py --load 1` | accepted: set 1's six cells |
   | 4 | `ecutune.py --keep --persistent` | accepted: kept over the key |
   | 5 | `ecufuel.py --set 1=128 2=130 3=136 4=134` | accepted: these four, this key's |
   | 6 | `ecufuel.py --save 1=128 2=128 3=136 4=134 --persistent` | accepted: these four, saved |

7. **The ignition off for a minute, then on; listening alone**: `python
   tools/ecutune.py --release 10 --expect "fuel 1 part=1, fuel 2 part=2,
   fuel 3 part=-1, fuel 4 part=-2, fuel 1 high=4, fuel 2 high=4"` and
   `python tools/ecufuel.py --release 10 --expect saved 1=128 2=128 3=136
   4=134` — both as expected: what was kept stands, the SET is gone.
8. **Back again, the same way**:

   | | the line | the answer |
   |---|---|---|
   | 7 | `ecutune.py --load 0` | accepted: every cell at nought |
   | 8 | `ecutune.py --keep --persistent` | accepted: kept over the key, at nought |
   | 9 | `ecufuel.py --fix --persistent` | accepted: 128 / 128 / 138 / 134 saved, the trim off |
   | 10 | `ecufuel.py --restore --persistent` | accepted: the image's own, the trim on |

9. **The ignition off for a minute.** The drive's own capture started, the
   ignition on, twenty seconds with the accelerator once to the floor as in
   5; `firstlook.py` on the file being written: **GO — the correction at
   nought, the image's own four, the trim on. Now the engine is started.**
10. **A minute standing at the idle**, nothing touched: `firstlook.py …
    --release 10 --idle` on the same file: **GO — now the car is driven.**

**The drive**
11. **The pulls, on the warm engine only**: twenty minutes of driving first
    and the oil at 90 °C, **five of them held in 5th at 65 to 85 km/h**,
    then three full-throttle pulls in 4th from 3,000 to 5,300 rpm and, where
    it is safe, **ten changes up from high revs — the pedal floored to about
    6,000 rpm in 3rd and 4th, a quick change, floored again at once
    and held three seconds**; "teď" at once if the engine hesitates. No
    request before them, and no clearing.
12. **A warm stop of ten minutes** in the everyday state, nothing touched.
13. **At that stop, on his word for that one request**: the capture
    stopped, then `python tools/ecutune.py --cell "full 4600=-1" --confirm
    --running --release 10 --out <downloads>/ecutune-1.txt`; accepted — a
    new capture, and one pull in 3rd from 3,500 to 5,500 rpm. It may wait
    for another drive; refused, not taken in or no answer: nothing more
    sent that day.
14. The fault memory at the end: the capture's last fault page. The
    ignition off puts the correction back to nought; **no KEEP on the
    drive**.

**The converter**
15. **7.2 in place of 7.1**, any time before 16, the ignition off: `git -C
    ../canfuel pull --ff-only`, then in canfuel `python tools/flash.py
    --power-from-programmer --preserve-eeprom`; its `flashed:` line says
    version 7.2, hex `51866610…893b`. The MFD's file stays. It may wait:
    7.1 has Air alone wrong.
16. **The MFD in, the ignition on, before the engine is started**: Adapt1,
    Adapt2 and CylConfig show figures, Learn ends in 1. Adapt1 and Adapt2
    said, then **the accelerator three times to the floor within seven
    seconds with no fault in the memory: both go to 0**. The brake three
    times: Learn ends in 0; three times again: in 1, CylConfig 5555. Then
    the engine: Air, Load and Rough1–Rough4 show figures and not −1. **Air
    about 2.5 to 3.5 g/s at the warm idle**; on 7.1 half of that (Part 2).

**The way back**: release 9 (`eff80e17…43ca`) **and the converter's 7.0**,
both; with release 9 alone the MFD shows "not known" wherever a figure is
the ECU's own, and nothing worse. After that write, the ignition on and
before the start: `python tools/ecufuel.py --release 9 --expect image` — as
expected; if it says *fallback*, the battery off for a minute, then again.

## After that drive is read — the fuel and the spark found over CAN

**The owner's word** (23/12): the values found by driving, a step at a time,
then kept, or written for good by the next image. **Only once the cloud has
read the drive above and found nothing against release 10.** The USBtin in,
the MFD out. **100-octane in the tank, as always**: with 95 in it no search,
and spark that was kept goes back to nought until the next full tank of 100
(*The way back*, below). **The ignition stays on from the first request to the
last**: off, what was not kept is gone and is asked for again. **The live page**
(`tools/livepage.py`) shows it as he drives, by itself on this image: the
spark now and the step in it, each cylinder's fuel and its step, green
where the fuel is being read, red where the guard fell.

**One round**, the same each time, standing at the idle:
1. The capture stopped.
2. `python tools/tunestep.py <every capture of this search so far, in
   order> --release 10 --lang cs`, with `--fuel` or `--spark` — seconds; its
   verdict told him: **DÁL, VRÁTIT, HOTOVO, ZATÍM MÁLO or STOP**.
3. What it names asked for, **each request on his word for that one**:
   `python tools/ecutune.py --cell "<name>=<step>" --confirm --running
   --release 10 --out <downloads>/ask-N.txt` — accepted. Refused, not taken
   in or no answer: nothing more sent that day.
4. A new capture, the live page started on it anew (`--no-open`: the
   browser's page stays), and driving on.
5. **On the drive the captures are only saved.** Uploads, fixtures and the one
   commit after his "konec", all rounds together.

**The fuel — first, about an hour**
1. Twenty minutes to warm; then **five minutes held in 5th at 65 to 85 km/h,
   a flat road, the pedal still**.
2. Standing, on his word: `python tools/ecutune.py --load 1 --confirm
   --running --release 10 --out <downloads>/ask-1.txt` — accepted: set 1's
   six cells. A new capture; five minutes held the same way.
3. The round with `--fuel`. **ZATÍM MÁLO**: held on for as long as it says.
   **DÁL** or **VRÁTIT**: the cells it names, five minutes, the round again.
   **HOTOVO on both pairs**: found. **STOP**: the mixture did not move as it
   was asked to; nothing more is asked for, the cloud reads it first. Three
   rounds at the most that evening.
4. **Kept, on his word**: `python tools/ecutune.py --keep --confirm
   --persistent --running --release 10 --out <downloads>/ask-keep.txt` —
   accepted: kept over the key. The spark's cells are at nought then.
5. The fault memory: the capture's last fault page.

**The spark at full throttle — two or three drives, the first the same day as
the fuel if he likes, only once the fuel is kept** (its step 4); no KEEP — STOP,
or not done in three rounds — and the spark waits for the cloud's reading. Dry
and where the road allows, the oil at 90 °C first
1. Standing, three requests, each on his word: `full 4000=1`, `full 4600=1`,
   `full 5000=1`. **The rows at 3,000, 5,600 and 6,200 rpm are left.**
2. **Six pulls, all in 4th** (*the owner*: in 3rd it hardly knocks): from 3,000
   to 5,300 rpm, the pedal to the floor at once and held to the end, some 16
   seconds. The tool counts no seconds of 2nd and 3rd.
3. The round with `--spark`, row by row. **DÁL**: one step more, **to seven
   at the most**; he may stop a row at any step before, past the fourth it
   brings little. **VRÁTIT**: one less, and that row is done. **ZATÍM MÁLO**:
   more pulls. **HOTOVO**: left alone. Then the same pulls again; **a row's
   last step wants a minute of full throttle, some eighteen pulls** — the warm
   ones count in.
4. **All rows done, or stopped: the warm air.** Fifteen minutes standing at
   the idle, the engine running, then four pulls at once; the round once more.
5. **Kept, on his word, only where the round's last line says PŘEDSTIH, JAK
   STOJÍ, SE MŮŽE ULOŽIT** (the line of the fuel's step 4). ZATÍM NEUKLÁDAT:
   nothing is kept; the ignition off, and the fuel stays.
6. **POJISTKA ZABRALA**: **two more pulls first, through the same engine
   speeds** — nothing is added then, and they use up the retard the ECU has
   stored, which would trip the guard again. Then the ignition off and on, and
   the cells asked for again a step at a time as the round lists them, that row
   a step lower. A second time the same evening: no more that evening.
7. **Another evening begins at nought**: the cells up again as the last
   round's line says (*zpátky nahoru po kroku*), each on his word, some ten
   seconds a request; `tunestep.py` is given the earlier evenings' captures
   as well.
8. The fault memory: the capture's last fault page.

**Whether he feels it — only if there is time, after the KEEP**, the same day
and road, the live page closed. Six runs of one pull in 4th, the session
drawing the order, three of each: before every run the ignition off and on,
then on his word for that run either the correction at nought (`python
tools/ecutune.py --load 0 --confirm --running --release 10 --out …`) or
`ecutune.py` listening alone — he is not told which. He says which
three pulled better; then the order is opened. It decides nothing.

**The way back**, on his word: `ecutune.py --load 0`, then `--keep
--persistent`; a battery off for a minute does the same. **The spark alone at
nought and the fuel left**: `--load 1`, then `--keep --persistent` (and what
the fuel's rounds moved from set 1).

**Then what was found becomes the next image's own**, in the cloud.

## The trim — left running

**The owner's word, 22/12: the trim stays on**, since release 7 with a
target of their own for cylinders 1 and 3. The way to B held, should he want it later: the ignition
on, the engine stopped, two seconds' wait, **the brake pressed three times
within seven seconds**, released between; **Learn goes from 11 to 10** and
CylConfig reads 5555. The same again is the way back to the trim (both
tried in the car, 22/12). By the laptop, on his word: `python
tools/ecufuel.py --release 9 --fix --confirm --persistent --out
<downloads>/ecufuel-fix.txt`; the way back `--restore`.

## Between the sessions — the image in the ECU

`cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8`,
**release 9** (written 23/12, 01:49, SHA-256 `eff80e17…43ca`, over
release 7): release 7's maps, frames, ring and trim, set B — 1=128
2=128 3=138 4=134 — the image's own four, the released pedal's spark at
the main map's from 1,800 rpm, the trim's target 0.3 units under 2 and 4
for 1 and 3, and the overrun's fuel cut only at a load of 22 or under.
**The trim running**: every warm standing
idle moves the four, at most four steps from B; 0x6B2 says which.
**Every line at the car carries `--release 9`.** The way back: release
7 (`10fdeee6…b6cf`), one write.
Refused, not taken in or no answer to a request: nothing more sent that
day.
1. **The MFD back in, the converter on 7.0** (flashed 23/12, with its
   TRI file; canfuel's `changelog.md`): CylConfig and Learn kept through
   a step of the trim, Knocks counting the ECU's steps; **DrvMisf (page
   4) is now every misfire of the whole drive, and the misfires a minute
   of warm idle, DrvMisf until then, are DrvMisfIdle (page 7)** — the
   one written as `--drv-misf-idle`; **1 and 3 resting
   about 0.3 under 2 and 4 on page 3 is the trim's target met, not a
   fault**; after each
   drive its pages photographed into the display's album, as before —
   **CylConfig on page 3 and Learn on page 4** (what the trim has done:
   5555 is B, each digit a cylinder's step from it; this line had both on
   page 4 until the photographs of 22/12), **Knocks (page 5) and DrvRetard
   (page 7) read with each drive** (`displaylog.py add`): cylinder 2's
   knock at part throttle, new on `103` and not back on `109`, watched
   there — **Knocks 7 on each of 22/12's two daylight drives, none in
   the first's one pull, the second without a pull (*the owner*), the
   cylinder not shown** (`open.md` S4) — and the knock in warm
   air (*the owner*, 21/12: the knock watched on the MFD).
2. The fault memory read at each session — on a capture its fault
   page (0x6B1), else by VCDS; **any P0301–P0304 said to him at once,
   the lamp lit or not**; on a capture the
   cylinders are the ECU's own (0x6B0), on the display the converter's.
3. **Every captured drive keeps the four frames** (`grep -E
   '^t(1A0|280|288|320|420|480|520|6B0|6B1|6B2|6B3)'`; **0x6B2 from
   `…-tel6`'s write on, 0x6B3 from `…-tel7`'s**), and is read by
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
     in by `ecuclear.py` listening (the image in the ECU sends 0x6B1;
     *the owner*, 20/12: whichever is plugged in); on a captured drive
     alone the capture's first fault page (0x6B1) is it.
2. The USBtin capture from before the ignition, **no VCDS log** on an
   image with both frames (`…-tel3` to `…-tel8`, the image in the ECU, and
   `…-tel9`)
   unless the step names groups. On an image with 0x6B0 alone: 003,
   014 003 on a drive read on the idle; without the frame: 014 001
   003.
3. A drive of at least 20 minutes to oil 90 °C.
4. **A change that can move the pulls**: a motorway stretch and
   **three to five full-throttle pulls in 3rd or 4th** to about
   5,500 rpm, where it is safe.
5. **A change that can move the idle**: **a warm stop of at least 25
   minutes** in the everyday state, the A/C off, the parking brake on,
   nothing touched; on an image without 0x6B1 **055 for 20 s** at its
   end.
6. **A change that can move both, or whose reach is not known — a
   repair, a part**: both.
7. The fault memory at the end: the capture's last fault page on an
   image with 0x6B1; else by VCDS, and on an image without the frame
   032 and 055 for 20 s before it.

---

# Part 2 — why, and how it is read

## The rule — the owner's decision, 27/9/2026, amended 18/10/2026

**The idle comes first**: the unsettled idle (S1) and the misfires 014
counts at idle (S3). **Fix, then look**: each step is a repair, and the
only readings taken are the ones that decide the next step. **Idle
solved → stop and record** (`open.md`, *When S3 closes*; S1 closes with
it since 26/11 night; each drive with the air mass meter's state beside
it, from a few pulls, *the owner*, 9/12). `open.md`'s tests are reference, **not a to-do
list**; what goes into this plan is the owner's choice. Run the engine
as the day needs it: the idle's misfires heat the converter by tens of
kelvin at most (`open.md` S3, *What it costs the converter*).

## The trim, kept or switched off — why

*Written on release 6's one stop; with the target of release 7 the
stop of `115` has 3 at 136 or 137, never at its reach, and 1's and 3's
weak strokes under `108`'s (`open.md` S1, *The trim with its target*):
nothing asks for FIX now.*

**What the evening gave** (`108` against `107`, `109`, `114`; `open.md`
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
ways to name (`open.md`, *Naming the cylinder*). The ECU sends the two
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

## Release 10 with the converter — why, and how it is read

**One write, the owner's word** (23/12/2026): the load's cap
alone would bring a write and a drive more and nothing else. So one image,
one number, carries the cap (S32, asked by him the same day), the ECU's frames made anew
and the spark and the fuel moved over CAN (`../../ecu/README.md`, *The
correction, its cells and its limits*), with the four cylinders fed alike
off the idle as its first numbered set.

**No audit before it** (*the owner*, 23/12/2026: the auditor's credits have
run out; until then his review came first). It is some 6,600 bytes of new
code, on every pass of the ECU and in the path of its spark and fuel, and
each of `…-tel8`'s first two builds was held by a review (A016, A017). What
stands in its place: a second reading of the code by a session that did not
write it, asked only to find what is wrong (**done 23/12: nothing that stops
the engine; two weaknesses, both put right in this build** — the knock guard
of the spark added over CAN stood still with the ECU off the bus, and a kept
record's cells were not held to their limits at a start; `../../ecu/README.md`,
*The frames made anew and the tuning over CAN*), the gate at the desk, and the
check before the first start.

**The gate at the desk** (*the owner*, 23/12/2026: an emulator of the ECU, its
checks passed before any image is written; `../../ecu/README.md`, *The gate
before a write*). **No image but the original is written without a passed
verdict of `ecu/preflash.py`**, which runs it whole from its reset on the ECU
rebuilt at the desk; release 9, the way back, has its own. **It has earned its
place already**: release 10 as first built took every request for the spark
and showed it on 0x6B6, and never moved a coil at full throttle — the hook
stood where the program passes with the pedal released. The second reading
had run that hook by itself 60,000 times and found it right, which it was;
nothing asked when the ECU comes to it. The check before the first start could
not have seen it either: the engine stands. The search for the spark would
have run its two or three drives with pulls on nothing. Put right in four
bytes, the image built anew under the same number. **What the gate does not
show** is the write itself, the electrics and how the engine answers: the
check before the start and the drive stay as they are.

**What the check before the start said, and why it was wrong** (23/12, `117`,
`118`): 0x6B6 came 12 and 7 times a second for the 25 asked for at the least,
NO GO. The desk's ECU sends its 50, and on `117` it came on 339 of the 386
passes whose 0x6B5 the adapter had missed: **the USBtin loses the third frame
of three back to back** (the factory's 0x480 too). `firstlook.py` judges it
behind that gap now, and `ecutune.py` and `ecuclear.py` listen 8 s where 2
and 3 would mostly have heard too little. **So a capture holds about a quarter
of 0x6B6**: page 0, the cap, some six to twelve times a second of 25, the
others about once in 1.3 s. The converter takes the frame itself. No
`--filter` for these captures: `split` lost more of it.

**The air at the first idle** (23/12, `119`): NO GO, the air half of the load.
**The image is right, the reading was wrong.** The ECU halves the word it
stores as `CD6E` (`0x0DC57`) and makes the load of the one before
(`0x0DC5F`), so `CD6E` is as large as the `4E` the older frame sent; the
tools and the converter took it for twice that. The image run at the desk
gives both 250 at a steady 3,000 rpm; with the factor put right `119` reads
1.007 of the load and 4.9 g/s for 2.3 l/h, the rich mixture of a cold engine.
**The converter's 7.1 halves it still**, its Air alone, put right in 7.2
(canfuel's `changelog.md`; built 23/12, not flashed yet): the consumption, the
range and the torque are made of other frames. The two fuel factors the
laptop saw a unit low stood over 1,000 rpm, where their map runs down;
`firstlook.py` judges them at 1,000 and under.

**Why the way back asks for `--expect image`**: release 9 does not know the
tuning's bytes in the kept RAM and takes them for foreign ones. Every write
so far has emptied that RAM; should one not, release 9 would run on its own
four, the trim off and every request refused, until the battery is off.

**Why the check before the first start** (*the owner*, the same day: every
new frame, what the ECU sends and what it takes, before the engine is first
started and not after a drive; anything not right, no drive and the ECU's
code is put right). It is possible because the ECU sends all it has with the
ignition alone, and takes every request then:
- **What it sends** (`tools/firstlook.py`): with the engine stopped nearly
  every cell stands at one known number. The older frames carried the same
  cells through that state on 18 captures, `90` to `116`: the lambda
  controller 32,768, the spark 96, the cap 0, every roughness, misfire
  and retard 0 on all of them; the air's new word is 40, read in the
  ECU's code. A byte in the wrong place, a word turned round or a wrong
  cell shows there. The plate is moved by the pedal, against 0x280's own.
- **What it takes**: each of the eight requests once — the clearing, CELL,
  LOAD, KEEP, SET, SAVE, FIX, RESTORE — and what is kept, through the key.
  Run in this order on the image's code at the desk
  (`ecu/test_m59tune.py`, *The check before the start*), it answers as the
  plan's tables say and ends where it began.
- **What it cannot show**: a cell that rests at a constant is the right
  constant, not yet a cell that moves. That is the minute at the idle,
  `--idle`, before the car is driven: the roughness, the air against the
  load the maps read, the knock sensor, each cylinder's fuel factor against
  0x6B2's, the cylinder counter against the engine speed. A request refused
  while driving is the desk's alone.

**The correction at nought is not the adaptations at nought.** *At nought*
here is the correction of the spark and the fuel sent over CAN: no request
made, the maps as they are in the image. Nothing in the plan needs 032 at
nought and no pull is made cold: the write itself puts 032 back to nought,
and twenty minutes of driving come before the first pull. The clearing over
CAN does the same, with no fault needed in the memory — the ECU never asked
for one, the converter's gesture did until 7.1 — and only with the engine
stopped, before a start.

**Why the converter the same day**: it reads the new frames alone and the
image sends no other (7.1; 7.0 reads the old ones alone). Neither is harmed by the other's absence — the display
says "not known" (canfuel's `frames.md`, *The ECU's own frames*).

### The load's cap

**What holds the engine** (`open.md` S32, *What holds it*): the ECU works
the cap on the load out in its slowest loop, a second a turn above 5,000
rpm; a cap taken with the plate shut near 6,000 rpm, 115 to 134, stands on
into the next gear, where the air asks for up to 155. All six slow
reopenings since the frames carry the cap are this.

**What the image does** (`../../ecu/README.md`, *The load's cap at the top
row*): nine cells of the cap's map in both its tables, no code; a shut
plate's cap is 155 at the least from 4,000 rpm at the factor 0.97. An old
cap is as old as before and no longer cuts. **Run through at the desk 23/12**
(the same section): release 9 loses 17 % of the fuel for the 0.6 s, release 10
none — at the car's factor; at the one a write leaves (0.898) the shut plate's
cap is 142 and may still show under 150 until it has learnt.

**What it can move**: full throttle, in the second after the pedal is
floored again. The idle's cap is the same
byte for byte, its load 27–33 under a cap of 155 and more.

**Predicted before it is made**:
- **the cap itself, the reading that decides** (0x6B6's page 0, every 40
  ms): from
  4,000 rpm **never under 150**, at any plate, once the altitude factor has
  learnt (006.4 at about −2 %). On eight of nine captures the lowest is
  115 to 139 today; the ninth, `116`, had 68 samples up there and 152. It
  needs a lift near 6,000 rpm, not a slow reopening, so one drive shows it.
  **A miss: any cap under 150 there** — then the ECU takes the cap from
  somewhere this reading of the code does not know;
- **no reopening in 3rd to 5th from 4,000 rpm at half a second or more to
  95 %** (`tools/tipinscan.py`), and `A6` at the meter's own load from the
  first frames. **Ten changes do not prove it**: six of the 46 with the
  frames were slow, so ten clean ones come by chance about one drive in
  four; the cap above is what says it;
- **the pulls unchanged**, by the `--expect` below; the knock at 4,800–5,900 rpm by the
  intake air as on `103` and `109`. The cap was never reached on a fresh
  one at full throttle, so a pull held from low revs has nothing to gain;
- **the fuel at a reopening** right from the first tenth or two: no 6 to
  17 % missing.

**What is weighed against it**: the cap is the guard against an air mass
meter that reads too high, looser by a quarter at 6,240 rpm and full
throttle, as loose as the factory has it at 4,000–5,000. And **no gain in
the car's acceleration was measured** where the cap held it, so he may feel
nothing: if the second or two he speaks of stays with the cap out of the
way, S32 has another cause and goes on without this one.

### The frames, and the correction at nought

**What they can move: nothing, if the desk is right** — at nought the hook
adds nothing at any speed and load, and the maps' four bytes come out of the
ECU's own lookup at every one of 65,536 points (`../../ecu/README.md`,
*release 10*). The pulls because the cap reaches them; **the warm stop of
ten minutes because new code runs on every pass**, the idle's too, not because
the idle is meant to change. The drive's order puts
all of it before its first request; those of the check before the start are
gone with the key and their RESTORE.

**Predicted before it is made**: `--before 109 --expect wot_mg= wot_b7=
pull_ratio= rpm= fuel_lh= air= --record release10`, on the first capture. `air=`
is a check of its own: the figure is now half the meter's own word, which at a
steady idle is the old one exactly. And on the frames:
- 0x6B4 and 0x6B5 a hundred a second and 0x6B6 fifty at the idle, by the
  ECU's counter, the adapter's catch no worse than 0x6B0's and 0x6B1's;
  0x280's no worse;
- **the pass** (`tools/bursttime.py`): 10.0 ms at the idle, and above 5,200
  rpm no more than 0.2 ms over `75`'s and `115`'s 11.3 to 11.6 — sixty
  instructions more at the desk, about a tenth (*reasoned*). **A miss: half a
  millisecond or more**, and then no set is loaded for full throttle before it
  is explained;
- the trim going on as on `115`: 1 and 3 about 0.3 of a unit under 2 and 4,
  at most four steps from B;
- the tuning's step on 0x6B6 nought throughout, no FELL.

### The first request

**"full 4600=-1"**: accepted; on 0x6B6 the step nought at the idle and at
part throttle, one step (0.75 °CA) later at 4,600 rpm at full throttle,
fading to nought at 4,000 and 5,000; 0x6B4's spark later by as much. **It is
tried to see the way work**, not for what it does: one step on one pull says
nothing of the knock or the torque, and he will not feel it.

**The five minutes held in 5th** are read on that drive already:
`tools/tunestep.py` on its first capture, the correction at nought, has to
say **1 less 4 −3.5 and 2 less 3 −2.9, each within a step** (`109`: −3.5 and
−2.3, `116`: −3.5 and −2.8). The new frame brings the probe once a pass with
its age unknown. **A miss**: the way to the probe is fitted anew in the cloud
(`tunestep.py --law`) before any fuel is asked for.

## The fuel and the spark found over CAN — why, and how it is read

**The owner's word** (23/12/2026): each step read on the laptop at once — not
the whole drive by the protocol, that step alone — so that what is left at the
end are values that can be kept or written as final. It is the one reading
made at the car besides the first minute's check; the rest of it stays the
cloud's, every round's capture uploaded and registered as any other, and
`tunestep.py` run there again on all of them.

### The fuel at part throttle

**What is looked for**: cylinders 1 and 4 fed so that they burn alike, and 2
and 3 (`open.md` S4, *The mixture by cylinder off the idle*). On the maps as
they are 4 stands 3.5 steps over 1 and 3 some 2.9 over 2, a step 0.78 %.

**How a round is read**: the front probe's ripple once an engine cycle over
what a step makes of it there, on 2,000–2,700 rpm and `A6` 40–75, where the
`part` cells act whole. In 5th at 65–85 km/h the load stood in that band 82 %
of the time on six drives, in 4th 14 %; so 5th. **Three minutes read a
contrast to about 0.3 to 0.6 of a step**, and one drive differs from another
by 0.3 to 0.5. A step is asked for only where the contrast is off by more
than half of one and the error together: under that it could as well make it
worse. An error over half a step never says *done*.

**Predicted before it is made**:
- set 1 (+1 / +2 / −1 / −2 on 1 / 2 / 3 / 4) moves both contrasts by +3, **read as
  +3 within 0.8**, and leaves them within a step of level: done in the first
  round, or after one step more. **A miss: a move under 2 or over 4** — then
  the scale is wrong, and no further cell is asked for before the cloud has
  read it (the tool's STOP);
- the idle, the roughness, 032 and the fuel together unmoved: the `part`
  cells fade out by 1,480 rpm and their sum is kept at nought;
- **nothing he would feel**: a mixture some 3 % more even, and moving these
  rows once already changed nothing the crank can see.

**What it does not read**: the pair 1 and 4 against 2 and 3, and the four
together, which the lambda loop sets. **At full throttle nothing reads a
cylinder's mixture**: set 1 gives 1 and 2 there, over 4,000 rpm, what 3 and 4
have (+3.1 %), and that is left as it is.

### The spark at full throttle

**After the fuel, the same day or another** (*the owner*, 23/12: both in one
day). The two are read apart — the fuel's rounds on the steady minutes, the
spark's on the pulls — and the order is what matters: set 1 changes what 1 and
2 get at full throttle over 4,000 rpm, so the knock is read on the fuel that
stays; and a key off, after a fallen guard or for the night, leaves the kept
fuel standing.

**What is looked for**: how much earlier each row can burn within his limit,
**0.3 knocks a 10 s**. Since release 3's row none came in 251 s at
3,000–5,300 rpm, one in 91 s at 5,300–5,900 and two in 17 s over that — so
the rows above 5,000 rpm are not raised.

**What there is to gain, by the ECU's own maps** (`ecu/sparkmap.py best`; the
spark it holds to be the best and what a later one costs): in cold air the
spark at full throttle stands 7 to 9 steps after it at 4,000–5,000 rpm, 4 at
3,000–3,300. **A step brings 0.3 to 0.5 % of torque there, four 1.0 to 1.4 %,
seven 1.3 to 1.9 %** — two to three newton metres, a kilowatt or a little over
—, at 3,000 rpm 0.4 % in all, so that row is left. **In warm air more**,
today's spark standing later there: at 5,000 rpm and 35 °C four steps 2.4 %,
seven 3.9. What the bus reads in a knock agrees: four steps of retard cost
3 to 4 bits of some 187, where at the best spark they would cost under one.

**Up to seven steps, 5.25 °CA** (*the owner*, 23/12: why four, with the best
seven higher). Four was caution, not a limit of the engine or of the code;
seven is what a cell holds, reaches the best spark at 4,000 rpm and stands one
short of it at 4,600 and 5,000 at full throttle, in any air.

**It acts from a load `A6` of 110, whole from 138** (an audit of this plan,
23/12, before the write; release 10 built anew, two bytes of the code). It was
whole from 102, and there the maps stand at the ECU's best already: seven
steps would have gone up to nine past it at 100 to 120 — nothing to gain, only
knock, and at a pedal short of the floor, where no pull reads it. What full
throttle has to gain begins at about 110 (0 steps after the best at 4,000–5,000
rpm in cold air, 1 or 2 at 120, 4 at 130, 6 or 7 at 140), and the correction
now rises with it: seven steps on all three rows pass the best by two at the
most. The pulls stand at 136 to 148 there and have it whole, or within a
step.

**The map's own spark is not raised
beforehand**, his other thought: nought is then what is known to hold the
rule, and it is what the ECU falls back to by itself — at its guard, at a
record broken, at a battery off. The map is raised by the next image, by what
was found.

**In 4th** (*the owner*, 23/12: in 3rd it hardly knocks). *Measured*, full
throttle at 4,800–5,900 rpm in intake air under 20 °C, `91`–`101`: **3rd 50 s
and one knock, 4th 135 s and six, 5th 225 s and twelve — 0.2, 0.45 and 0.53 a
10 s**. And in 4th it comes late in a pull: one in the 99 s of the first five
seconds, twelve in the 196 after. So a second in 3rd is not a second in 4th,
and `tunestep.py` counts the seconds of 4th and 5th alone, the knocks of every
gear.

**How a round is read**: seconds and knocks at the step that stood, by
stretches of engine speed; **only where that step acts, or one short of it** —
between two rows it runs in a line, and from 3,000 to 4,000 rpm up from nought
—, and a knock wherever added spark acted, the pedal to the floor or not. Two
knocks are over the limit whatever the time; twenty seconds without one, or
a minute within the limit, go on; the last step of a row wants a minute. **A pull in
4th from 3,000 to 5,300 rpm is 8.1, 3.5 and 4.3 s** of 3,000–4,300, 4,300–4,800
and 4,800–5,300 rpm (*measured*, the medians of 2, 16 and 22 pulls), of the
first some 4 s at a step of four and 3 at seven: **six pulls a step, some
eighteen the last**. A knock over the limit at 5,300–5,900 rpm sends the row
at 5,000 back, which reaches to 5,600.

**What so few seconds say** (*reckoned*): twenty without a knock shut out, at
95 %, only a rate over 1.5 a 10 s, a minute with one over about 0.8. With the
knock doubling a step (19,200 searches run by the tool's own rule, the rate at
nought anywhere over a doubling) a row ends within his limit in eight searches
of ten, over 0.6 a 10 s in one of fifty, after about eight rounds; with forty
seconds for the last step it was six of ten and one of fourteen. **So what is
found is provisional**:
the ECU's knock control stands behind it, every later drive's Knocks (page 5)
is held against it, and the summer reads it again.

**Predicted before it is made** (*reasoned*, the knock about doubling with a
step, S4): **the knock ends each row before the seventh** — the row at 5,000 at
one or two steps, those at 4,000 and 4,600 at two to four. At nought the
stretch at 3,000–4,300 rpm, its spark the same on every capture with the
frame, had one knock in 179 s (`94`, `97`–`103`, `107`, `109`, `116`; cylinder
2, in warm air), 0.06 a 10 s: two or three doublings from the limit. **A row
that goes further says the doubling does not hold there**, and is free to go
on to seven.

**What a drive cannot say is what a step brought**: a third of a per cent is
under anything the bus reads. *The owner* expects to feel the whole of it, 1 to
2 % (23/12); what he reports is written down, the knocks decide.

**The warm air, and why keeping waits for it.** The knock rises steeply with
the intake air — before release 3 from 0.11 a 10 s under 12 °C to 9.84 from
30 (S4, *The knock by the intake air*). **The ECU's map of the spark by the
intake air takes that off already**, as he says, and goes on doing it under
the correction: at 5,000 rpm 3, 5 and 7 steps at 16, 25 and 35 °C, which by
the doubling brings every band to the same 0.1 a 10 s — so a step that holds
in December should hold in July there. **At 4,000 rpm it takes nothing under
40 °C**, at 4,600 about half: these two rows are what the warm pulls are for.
A quarter of an hour at the idle heats the intake (66 °C after 41 minutes,
`109`; 32 and 36 °C after a quarter of an hour on two December stops), and the
pulls straight after it read the step there, the first two or so before the
intake is under 20 °C. **Twenty seconds from 20 °C over the three rows, five on
each, without a knock, or it is not kept.** 20 °C is not July: that is the
summer's to read.

**What stands guard**: the ECU's own knock control as ever, and the
correction's own — a cylinder's retard at 6 °CA while spark is being added
drops every added step to the key's end. **The stretch it fell in is over,
whatever brought the retard there**: a knock counted; two between two frames
(9 °CA at once, which the tools book as a stored retard put back); or a stored
retard itself. **The store is why two pulls come before the key**: a knock
leaves what it met plus two steps in the ECU's memory by engine speed and load
(`../../ecu/README.md`, *It remembers by region*), it outlives the key, and
two knocks within two seconds leave 6 °CA — the next pull would trip the guard
with no knock at all. A pull or two at nought through the region uses it up
(*reckoned* by the code's rule: 6 to 10.5 °CA gone in one, 15 in two).

### How it becomes final

- **KEEP** holds it over the key, until the battery is off or the flash is
  written. Enough to drive with, not for good.
- **The next image** has the fuel in its maps (`cylfuel.py`) and the spark in
  the main map's rows (`sparkmap.py recipe … --step`), its own correction at
  nought again. It joins whatever else is ready then; it earns no write alone.
  With the fuel's maps changed the trim's learnt four start again from the
  image's own (its kept record is bound to the maps).
- **The correction's shape goes with it, not the row alone**: the map's rows at
  3,200, 3,600 and 3,800 rpm by a fifth, three fifths and four fifths of the step
  at 4,000, and by the load a third of a step at 120, seven tenths at 130, the
  whole from 140. The map already stands 2 steps over the original at 4,600, so
  `sparkmap.py` asks for `--beyond` over two more there and over four at 4,000
  and 5,000: his word then.
- **The fuel's recipe is made on the `…-tel8` base** and the `-tel9` one on
  that: `cylfuel.py` takes no `-tel9` base.
- **Where a step was not read clean in warm air** the ECU's map of the spark by
  the intake air could take it off again from 20 °C (`sparkmap.py recipe …
  --air`) — **at part throttle too**: that map knows no load, and would hold
  warm air at 3,000–5,000 rpm that much later at every pedal. Sooner a step
  less in the main map; decided with the figures.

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

**What the logs said** (`open.md` S4, *The knock by the intake air*):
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
  for cell. By a rate that about doubles with a step (1.9; S4) the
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
distortion, the pairs' means still unread** (`open.md` S1, *The probe
at every conversion*) — and the summer — these are heat-soaked
pulls on a winter night, small samples; `109`'s pulls (22/12) held
18 s from 30 °C with no knock (`open.md` S4, *Warm intake air on release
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

**The two sets — why these, from `97`** (`open.md` S1, *`cyl2860`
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
  1/4 stood 1.5 points over 2/3, about 3 points a per cent (`open.md`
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
shown one (`open.md` S1, *No swell of 3 since the fuel images*: the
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
(`open.md` H1, 7/11) — **the place a valve of 3 that does not close
cleanly would be cured** (the review's odds about 65 % for that cause,
`../proposals.md`; chamber deposit about 10 %). **Filled to the plug's
thread** with the piston at the top on compression, because a soak at
mid-stroke lies on the crown only (`open.md` H1, *How the seat is
reached*). **3 and 4 first** (the ports and chambers rank 3 > 4 > 2 >
1); **one cylinder at a time** because only the cylinder at the top on
compression has both valves shut (*general*). **No maker's procedure
for this engine**; Kia/Hyundai's TSB 23-EM-007H and GM's bulletins are
the pattern; **no recovery rate** is known (`open.md` H13), and no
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
(H18, H20).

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
`../proposals.md`): the grade about 36–42 instead of 61–67, 014 about 0.3 a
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
(*agreed with the owner*, 14/12 night; `open.md` B1): the port soak
wets the inlet valve's stem where it enters the guide and does not
reach an exhaust valve's, so nothing moving would not read against
H1 — Stage 2 is what cleans a stem and feels its guide. **With 1 and 2 soaked as
well** the list-A form of H13 adds `common-@H13` (`open.md` A2). 032,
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
sporadic "no communication" codes and the basic setting 098 are
optional, and he is asked each time** (*the owner*, 20/12 night: kept
as an option for good; they bear on no reading, and no effect of 098
after a write was ever seen; after a battery disconnect or a throttle
body 098 stays a step, `vcds.md`). **VCDS's alone**: the other units'
memories and any block neither frame carries.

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
  into a warm stop (`open.md` S1, *The swell's shape*); **the longest
  stop is read in two fixed phases**, minutes 2–10 and 10–25.
- **The pulls belong to a change that can move full throttle** — the
  maps off idle (the spark under load, the enrichment, the throttle
  model, the cap on the load), the knock control, the air mass meter,
  the fuel's supply: the air a stroke at full throttle and the torque
  the acceleration needs show the meter's two states (H23), with 003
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
  minute at −15 %, the largest rise within 30–90 s 4.2 points; `open.md`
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
  `103`** (21/12, `check 103 --before 101`; `open.md` S4, *Release 3
  read*): **eleven as predicted, the advance at the idle against**
  (10.2° for 9.0°, +2.3) — the write's reset of the learnt idle air,
  which the advance has followed on every image, not the row
  (*reasoned*; `open.md` *Where it stands*); **the knock at 4,800–5,900
  rpm none in every band read** (46.5 s under 12 °C, 41.5 s at 12–20,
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
  predicted. The probe's own verdicts: `open.md` S1, *One contrast at a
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
  step (`open.md` S3, *The same 64*), so the step was not what they
  count; the engine speed and the fuel as predicted, **the advance
  against** (9.2° for 7.7°, the learnt idle air reset by the write, as
  on `103`; *reasoned*), the ECU's misfires under their range (0.52 a
  minute, not read for want of a spread). **The target met**: 1 and 3
  0.28–0.30 of a unit under 2 and 4; (1 + 3) − (2 + 4) of the stop's
  mean bytes +4.9; 3 never at its reach; the sum 528; the weak strokes a thousand on
  1 / 2 / 3 / 4 1.8 / 0.6 / 2.0 / 1.6 for `108`'s 5.5 / 3.4 / 4.3 /
  1.3 — 3's and 1's under it as predicted, further than replayed, and
  on one stop. No knock at the pedal's cells, the fall after a blip not
  read. **Not foreseen**: what the kept RAM held did not outlive the
  write; the fuel cut at a held pedal, which the step had covered
  (`refuted.md` D19, *The fuel cut at a held pedal*).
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
