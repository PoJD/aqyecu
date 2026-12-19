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

---

# Part 1 — what to do

## Next — one write, `…-wot4-tel4`: the second frame's spark as VCDS shows it at the idle; the idle after the start with VCDS 003

*The owner*, 19/12/2026 night (it was `../proposals.md` F5: built at
his word, the write on the laptop to follow).
`fuel34b-adv8-swing6-throttle-gate-wot4-tel4`: the image in the ECU
with **one byte of the second frame filled another way** — b6 of
0x6B1's pages 0 and 4 the ignition byte, or the timed spark's own
while the ECU fires the idle's spark by time. No map, no hook, no
other byte of either frame. One laptop session. **It can move neither
the idle nor the pulls** (the protocol, below): **no pulls, no
25-minute stop, no drive asked for** — five minutes of idling after
the start with VCDS 003 beside the capture read the byte.
1. **In the garage, the ignition on, the engine off, the MFD still
   in**: he reads Adapt1 and Adapt2 off the display's page 6 and says
   them, or photographs the page. Then the converter out, and **the
   fault memory read by VCDS before the black cable goes in**.
2. **The image built on the laptop** (`m59img.py shaped ORIGINAL OUT
   --recipe fuel34b-adv8-swing6-throttle-gate-wot4-tel4`), its SHA-256
   **`12c9196bbf0b5e7d4e771a8ff8cb3902e9404ade8bd7b283f49f96fea3b2f1a5`**,
   `m59img.py verify` OK; **written** with `flash_m59.py write … --recipe
   fuel34b-adv8-swing6-throttle-gate-wot4-tel4 --slow`; the cable out,
   the ignition off a minute. Then he clears the "no communication"
   codes and runs 098 by hand, the ignition off and on, as after
   every write.
3. **The capture started, then the ignition on for half a minute
   with the engine stopped, then the start**, VCDS **003 alone** — its
   fault reading before the log is the memory after the write. **With
   the ignition on the ECU's two frames come** (the ECU's own rows in
   the minute table): **none — the ignition off and on once; still
   none, `…-wot4-tel3` written back before the engine is started.**
   The engine holds its idle for a minute, the engine lamp out. **It
   does not start, does not hold its idle or the lamp stays lit:
   switched off, `fuel34b-adv8-swing6-throttle-gate-wot4-tel3` written
   back** (SHA-256 `ae64df76f575711fd676dac9b7ede602897e146417da8852d4a3d728ce0e5789`:
   the image that has run since 19/12 evening), **nothing else
   tried**.
4. **Five minutes of idling, standing, nothing touched — but two
   presses of the pedal, each held at about 2,000 rpm for three
   seconds**: the first once VCDS's log runs after the start — the
   session says when — the second before the log is stopped. He says
   each.
5. **"konec"** — or he drives on, the capture and 003 running, with
   nothing asked of the drive, and says it later: the fault memory by
   VCDS, VCDS closed, the capture stopped. Then one command, its line
   for 003.4 said to him — *agrees* or *DISAGREES* — and nothing read
   beyond it: `python tools/ecuframe.py CAPTURE --vcds LOG`. **The
   image stays either way.** The raw upload, the fixture at the next
   free number filtered with **0x6B0 and 0x6B1** kept (`grep -E
   '^t(1A0|280|288|320|420|480|520|6B0|6B1)'`), the log, one commit,
   one push — step 1's two figures, the times of the two presses, the
   fault readings and that line in its message.
6. **The MFD back in**: its pages 5 to 7 looked at once with the
   engine running — the ECU's rows live as before.

## After it — 020 with the pulls at about 20 °C

`wot4`'s maps stay in the ECU, with the two frames' code.
1. **020 with the pulls once more on the first captured drive at about
   20 °C outside or over** — a few months off — by the protocol
   (below) as a drive read on the pulls: the pulls, no warm stop, VCDS
   **003 alone** throughout (020 is the frame's). **If it shows more
   knock, a new image then** (*the owner*, 18/12 night).

## Between the sessions — the image in the ECU

`fuel34b-adv8-swing6-throttle-gate-wot4-tel3.bin` (written 19/12
evening, SHA-256 `ae64df76…5789`: `wot4`'s maps, the ECU's own frames
0x6B0 and 0x6B1, and the clearing of the fault memory over CAN) —
**`…-wot4-tel4` from its write on** (*Next*, above: the same but one
byte of the second frame).
1. **The MFD back in**; after each drive its pages photographed into
   the display's album, as before.
2. The fault memory read at each session with VCDS; **any P0301–P0304
   said to him at once, the lamp lit or not**; on a capture the
   cylinders are the ECU's own (0x6B0), on the display the converter's.
3. **Every captured drive keeps 0x6B0 and 0x6B1** (`grep -E
   '^t(1A0|280|288|320|420|480|520|6B0|6B1)'`) and is read by
   `tools/aftercapture.py`.

## Later, no date — `calm1`, a gentle drive and a long stop

The laptop session — a drive read on the idle alone (the protocol,
below):
1. Cold, before the start: Adapt1 and Adapt2 off the MFD's page 6,
   said by him; then the converter out and the fault memory by VCDS.
2. The USBtin capture from before the ignition, **VCDS 014 003
   throughout**.
3. **A gentle drive, never above 3,000 rpm, no pulls**, until the oil
   reads 85 °C.
4. **A warm stop of at least 25 minutes** in the everyday state, the
   A/C off, the parking brake on, nothing touched.
5. 055 for 20 s and the fault memory at the end.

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
   - **The fault memory**, by VCDS.
2. The USBtin capture from before the ignition; **VCDS logs what the
   ECU's frame lacks** unless the step names other groups: **003
   alone** on a drive read on the pulls, **014 003** on a drive read
   on the idle. On an image without the frame: 014 001 003.
3. A drive of at least 20 minutes to oil 90 °C.
4. **A change that can move the pulls**: a motorway stretch and
   **three to five full-throttle pulls in 3rd or 4th** to about
   5,500 rpm, where it is safe.
5. **A change that can move the idle**: **a warm stop of at least 25
   minutes** in the everyday state, the A/C off, the parking brake on,
   nothing touched; **055 for 20 s** at its end.
6. **A change that can move both, or whose reach is not known — a
   repair, a part**: both.
7. The fault memory at the end; on an image without the frame 032 and
   055 for 20 s before it.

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

## `tel4` — why, and how it is read

**Asked by the owner** (19/12/2026 night, of `94`'s reading: the
second frame is VCDS's field by field but for the spark at a standing
idle — can that be put right?). **Read in the code the same night: it
can.** At a standing idle the ECU fires the spark at a time after the
reference, not at an angle — the idle's spark stabiliser — and VCDS's
003.4 is then `D348`, the angle that time comes to at the crank's
present speed, where `…-tel3`'s frame carries the ignition byte `7F`,
which fires nothing then (`ecu/README.md`, *The idle's spark is fired
by time*). Proposed as F5
([`proposals.md` at 0e63777](https://github.com/PoJD/aqyecu/blob/0e63777/docs/proposals.md)),
for the next image written for another reason; **built at his word
the same night, the write on the laptop to follow** (*the owner*).

**What is changed** (`ecu/README.md`, *The idle's spark on the second
frame*, has the listing and the desk's checks): where each part of the
second frame's code stored `7F` in b6 of pages 0 and 4, four
instructions make the choice VCDS's own handler makes — `7F`, or
`D348` while bit 7 of `8D` stands. Eleven bytes more in each bank, in
erased flash; the clearing's code 11 bytes further on, the same
instruction for instruction. No map, no hook, neither jump into the
code and no other byte of either frame.

**What it gives**: the idle's advance and the spark's gain from the
frame, 25 a second through every stop, where they are VCDS's 003 at
three or four a second today (`changecheck.py`'s `advance` and
`spark_gain`; on `94` 003 rode 17 s of the warm stop and both read
out of their ranges) — the last cell between a recording and VCDS's
logs: what is left is the tools' reading of it (`../proposals.md`,
F4). And the display's Spark right at an idle on the converter's 4.0,
which takes the byte as it comes (canfuel's `decode.c`).

**What it costs, and what could stop it** (*reasoned* unless marked):
- **A write**, with its check that the engine runs, and the
  adaptations reset by it — one drive's learning since the write of
  19/12 evening (`94` ended at −3.9 / +4.7).
- **Time in the pass**: two or three instructions more in the two
  pages of eight that carry the byte (*counted* on `m59tel.py`'s
  interpreter).
- **`7F` at the idle is given up**: while the spark goes by time no
  spark is `7F`'s; the angle asked for stays in b7 (`7E`).
- **A read between the bit's set and `D348`'s store**, a dozen
  instructions on, shows the spark before's value; VCDS's own handler
  can do the same.
- **The clearing over CAN stands 11 bytes further on**: it has run on
  the car at its old place alone (`93`). Its 56 instructions are the
  same and the desk ran the key and the four calls at the new place;
  it is not tried in this session — the first clearing he asks for,
  by `ecuclear.py` or by the converter's pedal gesture (its 4.0, in
  the car since 19/12), is its test.

**Why five minutes of idling, and no drive** (the protocol goes by
what the change can move): the code changes no map and no cell of the
ECU's, so nothing of the idle or of the pulls is asked to move; what
it could move is the pass's own time, by those two or three
instructions, and `…-tel3`'s code, which it is but for them, has
idled, held 5th at 5,000 rpm and pulled to 5,500 (`94`). **The idle
after a start is where the timed spark is**: on `94` VCDS's 003.4
stood 1.5 counts or more off the frame's `7F` in 817 of 1,110 samples
of the six minutes idled after its start (the coolant 58–76 °C), 53
to 97 % of each minute — and equal to it off the idle. **The two
presses of the pedal set VCDS's log on the capture**: a log taken
wholly at a standing idle has nothing to be set by but the field
under test (`92`'s 003 log of its idle, 680–920 rpm, could not be set
at all); with the engine speed over a span of 500 rpm the tool sets
it by engine speed and then holds the fields (*tried* on `94`: the
six minutes idled after its start, cut out of its 003 log with the
three seconds of the flare to 1,480 rpm in them, were set 0.06 s from
the whole log's place). They show both branches in one log as well —
by angle off the idle, by time back on it.

**How sure** (*reasoned*; `ecu/README.md`): that the engine starts and
runs as on `…-tel3`, about forty-nine in fifty; that b6 then reads
VCDS's 003.4 at a standing idle, about nine in ten — the cell and the
bit are the handler's own, but the frame takes them at the pass's
start and VCDS in its own task. A wrong byte costs that one field at
the idle, not the engine: **the image stays either way**, and
`…-wot4-tel3` goes back in only if the engine itself is not as it was.

**Predicted before the write** (*reasoned*):
- **003.4 *agrees*** under `ecuframe.py CAPTURE --vcds LOG` — nine
  samples in ten or more within what the frame showed 0.12 s either
  side, the median difference within half a count — **where the same
  six minutes of `94`, idled on `…-tel3` after its start, give 27 %
  (26 % at a wrong moment of the log) and a median of +4 counts**. A
  timed spark is a new value every spark, 37 ms apart at the idle, and
  the page comes every 40 ms: a sample of VCDS's is not always of a
  spark the frame showed, so it is read as a cell that moves between
  two frames, like the air — **with what a wrong moment of the same
  log gives beside it** (the tool's *elsewhere*): a restless byte
  agrees by chance more often than a still one, and the reading is
  the share above that.
- **b6 restless at the idle, b7 steady**: b6 moves from spark to
  spark over several counts (VCDS's 003.4 on `94`: 2 to 13°) and with
  the engine's speed, earlier under the idle speed asked for and later
  above it; b7 stays the angle asked for. **Off the idle b6 is
  `…-tel3`'s**: through the two presses it agrees as on `94` from
  1,000 rpm (97 %).
- **003.2 and 003.3 as on `94`**: the plate agrees; the air 85 % and
  98 % within 0.3 s, the tool's *DISAGREES* as it was.
- **Both frames with the ignition on and with the engine running,
  caught as on `94`'s idle** (0x6B0 nine in ten and more of 0x280's
  frames); every other page of 0x6B1 and all of 0x6B0 as before; no fault filed, the
  lamp out; 032 0 / 0 at the capture's first frame, by the write.
- **No `--expect` of the engine's figures on this capture**: it holds
  no warm stop and no pulls, and no figure of the engine is asked to
  move. **If he drives on to a warm standing idle** it is read as a
  drive after a change that moves nothing: `changecheck.py check NN
  --expect rpm= fuel_lh= d2= d1= air= advance= --before 87-88,91,94
  --record tel4`, as far as the stop reaches — `advance=` against the
  captures before `94`, whose 17 s read above the range.

**What would count against it**: 003.4 *DISAGREES* at the idle with
the log set by engine speed — then the byte is read sample by sample
against `7E`, the engine speed and the time law before anything is
concluded: whether it is `D348` at another moment of the pass, or
another cell. **The frames gone or the engine not as it was** is step
3's, and `…-wot4-tel3` goes back.

## After it — 020 with the pulls at about 20 °C: why, and how it is read

**The image stays from `wot4`'s write** (*the owner*, 18/12 night, of
`wot3`'s maps; the row at 5,000 rpm since changed at his word,
[`plan.md` at 2518fc7](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md), *`wot4` — why*; on `94` held in 5th at 4,800–5,300 rpm
0.15 knocks a 10 s over 65.8 s, as predicted): the spark at the top taken out (`87`, `88`:
from 5,900 rpm no knock in 34 s over eight pulls), the rows at 4,600
and 5,600 rpm as `wot3` has them. **These drives read on cool air**
(1–10 °C outside) — the kindest air for knock (*general*), so clean
winter drives say nothing of July.

**How it is read**, by the rule of the spark at the top: 020's retard
counted as rises, a 10 s of full throttle by the spark map's row —
**from the ECU's frame** (`ecuframe.py --knocks`: its four retards by
cylinder at the ECU's own `A6`, a stored value put back not counted),
and by `knockbus.py --gears`, which reads the drives before the frame
(`87`, `88`) the same way. **A row's stretch of 40 s or more over 0.3
a 10 s gives a step** (one step over 0.3, two over 0.6), a stretch
under 40 s is not judged; read by events against the winter's drives —
`87`, `88`, `91` and `94` — **and by gear**: a
row's stretch held in 5th is set against the same stretch held in
5th, never against pulls in 3rd and 4th, which under-read the row at
5,000 rpm about five times (`open.md` S4). **If it shows more knock,
a new image then** (*the owner*,
18/12 night). **No step is added anywhere before two captured drives
in air of 20 °C or over** with no knock in a cell of `A6` 90 and over;
this is the first of them. **VCDS 020 is not logged for it** (*the
owner*, 19/12: what the frame carries is not asked of VCDS): since
`90` the frame holds 020's four fields by cylinder every 40 ms,
agreeing with VCDS field by field (`ecuframe.py --vcds`), where VCDS
gave a row a second; 003 rides alone, for the spark against the map
and the air a stroke. A drive on 95 RON is outside what any of these
read.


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

## `calm1` — why, and how it is read

**Asked by the owner** (11/12, after two short gentle drives that read
the display's roughest idles). It is the test `open.md` S1, *After the
pulls and after a calm drive*, names as the one that would tell: on
`66` the stop after twenty pulls sat in 3's swell and the stop after
five calm minutes on 3's floor, while nineteen long stops say the high
revs before a stop predict nothing (t −1.3).

**Decided here**: the drive runs **until the oil reads 85 °C** (0x606's
warm gate, `HIST_WARM_OIL_C100`), however long that takes gently, so
the stop is a warm stop like the nineteen it is set against. **014
003, no 001** (19/12): the lambda controller beside 3's weak strokes
(`open.md` S1, *The lambda controller's swing and the weak strokes*)
is the frame's since `90`, update by update (`ecuframe.py --lambda`);
014 rides for `misf014`'s series (*After a change*, below). **Read on
the image in the ECU**: against the long stops
after pulls on the same image (`fuel34b…wot3`, `86`–`88`, `91`), the
captures before it only beside them.

**How it is read** (the whole cloud reading, `changecheck.py check`,
`cylscan.py --minutes`): **3's state minute by minute through the 25
minutes**, the time in swells against the long stops after pulls.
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
`fuel34b-adv8-swing6-throttle-gate-wot4-tel3`, from `94`), or on the
original written back before it.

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

**What VCDS still logs, and why so little** (*the owner*, 19/12): on
an image that sends the ECU's own frame (`…-tel2`, `90` on) the
capture itself carries 014.4 and the misfires by cylinder, 020's four
retards, 033, 036, 032, 202, 204.1 and 006.4, and `changecheck.py`
reads them from it (`frame_part`).
- **003 is what the frame lacks**: the air, the plate and the spark —
  the idle's `air`, `advance`, `throttle` and the spark's gain, the
  pulls' air a stroke, the spark against a map's prediction. Logged
  alone it comes about three times as often as in a log of three.
- **014 beside it on a drive read on the idle, for `misf014` alone**:
  that figure's series since 24/9 is what a prediction is read
  against, and the frame's own count (`misf_ecu` — every count, where
  VCDS's row a second catches some; `91`: 9 against 7) has one warm
  idle behind it. It leaves the log when `misf_ecu` has drives enough
  of its own to be read against.
- **055 is on neither the frame nor the display**: 20 s of it at the
  end of a warm stop, for the idle regulator and the learnt idle air.
- **032 is the frame's on a capture** (its first and last frame) **and
  the display's between** (Adapt1 and Adapt2 on page 6, live — the
  ignition on is enough — and photographed with every drive). Before
  a write he reads it off the display, because the write resets it
  and the capture begins after.
- **The fault memory is VCDS's alone**, before a write and at the end
  of every session with VCDS connected.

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
  and `idle-log.md` — every change from Step 1 (8/12) to `…-wot4-tel3`
  (`94`, 19/12: six of its seven `--expect` met, the advance by 003
  above its range on the 17 s VCDS logged it at the stop — watched
  until a second drive); the text of each as it stood: this file at
  [`27bb6c3`](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/plan.md),
  `…-wot4-tel3`'s at
  [`2518fc7`](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md).
- **`…-wot4-tel4` — the second frame's spark as VCDS shows it at the
  idle** (it can move neither the idle nor the pulls: five minutes of
  idling with 003, no stop and no pulls): no `--expect` of the
  engine's on that capture; the prediction is the frame's own, 003.4
  *agrees* under `ecuframe.py --vcds` (*`tel4` — why*, above). On a
  drive that reaches a warm standing idle: `--expect rpm= fuel_lh= d2=
  d1= air= advance= --before 87-88,91,94 --record tel4`.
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
