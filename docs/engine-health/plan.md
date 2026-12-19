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

---

# Part 1 — what to do

## Next — 020 with the pulls at about 20 °C

`fuel34b-adv8-swing6-throttle-gate-wot3`'s maps stay in the ECU, with
the frame's code (`…-wot3-tel2`, written 19/12 night), the row at
5,000 rpm as it is (*the owner*, 18/12 night).
1. **020 with the pulls once more on the first captured drive at about
   20 °C outside or over** — a few months off — by the protocol
   (below), VCDS **014 003 020** throughout. **If it shows more knock,
   a new image then** (*the owner*, 18/12 night).

## Between the sessions — the image in the ECU

`fuel34b-adv8-swing6-throttle-gate-wot3-tel2.bin` (written 19/12 night:
`wot3`'s maps, and the ECU's own frame 0x6B0 with the ignition on and
the engine running).
1. **The MFD back in**; after each drive its pages photographed into
   the display's album, as before.
2. The fault memory read at each session with VCDS; **any P0301–P0304
   said to him at once, the lamp lit or not**; on a capture the
   cylinders are the ECU's own (0x6B0), on the display the converter's.
3. **Every captured drive keeps 0x6B0** (`grep -E
   '^t(1A0|280|288|320|420|480|520|6B0)'`) and is read by
   `tools/aftercapture.py`.

## Later, no date — `calm1`, a gentle drive and a long stop

The laptop session, the MFD out:
1. 032 and 055 for 20 s and the fault memory, cold, before the start.
2. The USBtin capture from before the ignition, **VCDS 014 001 003
   throughout**.
3. **A gentle drive, never above 3,000 rpm, no pulls**, until the oil
   reads 85 °C.
4. **A warm stop of at least 25 minutes** in the everyday state, the
   A/C off, the parking brake on, nothing touched.
5. 032 and 055 for 20 s and the fault memory at the end.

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

One captured drive, the laptop session, the MFD out (*the owner*,
29/11):
1. 032 and 055 for 20 s and the fault memory, cold, before the start
   — **before a write, before the black cable goes in**.
2. The USBtin capture from before the ignition, **VCDS 014 001 003
   throughout** unless the step names other groups.
3. A drive of at least 20 minutes to oil 90 °C, with a motorway stretch
   and **three to five full-throttle pulls in 3rd or 4th** to about
   5,500 rpm, where it is safe.
4. **A warm stop of at least 25 minutes** in the everyday state, the
   A/C off, the parking brake on, nothing touched.
5. 032 and 055 for 20 s and the fault memory at the end.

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

## The captured drives with nothing changed — why, and how they are read

**Since 10/12** (*the owner*): `first1` done (`65`); `first2`'s groups
rode on Step 2's captured drive (`step2`, `66`, read 10/12); Step 2's
reset ends the reading of the garage's reset, and the drives after it
read 032's idle cell back in its band (−6.3 after the fourth, −5.5
after the fifth, 10/12; `refuted.md` C27); `first3` (014 003 020)
**left the plan 17/12**: the low state it was to log 020 in was the
cap on the load, gone with the throttle model's fit, and 020 rode
with `gate`'s pulls and rides with every image's after it (*The spark
at the top*). What follows is the reading as written for the three.

**The owner's decision** (8/12 evening, after Step 1's drive): the MFD
stays out and a few drives are captured before anything else is
touched — **032's idle cell has not gone back to its usual band since
the earth point C and the garage** (8/12: −1.6 cold, −0.8, −1.6;
`lambda-adaptation.md`), and **the idle is watched more closely** with
the belt settled (`refuted.md` C34). The first came the same evening,
after the owner cleaned and sealed the throttle body's plug
(`changecheck.py check 65 --record "throttle plug"`: H0's `common=`
and `grade=` met, H8's `hunt_rpm-` not shown — no effect, as the
owner expected). **Nothing else is changed, so nothing is predicted.**

**How they are read** (`first1` read 8/12 night, `65`):
- **032's idle cell, drive by drive**, with that day's cold starts, the
  minutes of oil above 90 °C, the last warm idle's length and the
  outside temperature (`lambda-adaptation.md` T2). **Back to −4 to −9**:
  the garage's reset relearning, as on 1/12 and 5–7/12. **Above C27's
  band (−3.9 to −9.4 since 16/11 but 25/11's −1.6) at the end of all
  three**: the causes read again with the owner, the new alternator
  first (13.56 V where the old one gave 12.72; M3, H22), the earth
  point C second. *`first1`*: −1.6 cold → −2.3 after 43 minutes of oil
  above 90 °C and a 28.7-minute stop.
- **The idle**, each capture through the whole cloud reading
  (`changecheck.py check`, `cylscan.py`, `cylshare.py`) against every
  capture since 24/9: the common part and the grade (H0); 3's floor and
  swells, **the time in swells read raw** — since the sixth research
  (9/12) nothing measured predicts it (`open.md` S1, *From the
  beginning*); 014 by cylinder, pooled over 30 days.
- **Figures nobody predicted, watched until a second drive repeats
  them**: the full-throttle air low after Step 1's drive (442, 439 mg)
  — **repeated on `first1`** (418 mg, b7 157), so it counts (`open.md`
  H23, *Not one night*); `step2` low for nine pulls and high from its
  tenth, so **read pull by pull** (`wot_pulls`, 10/12); the spark's
  gain on `64` and the stroke-to-stroke coupling, not repeated on
  `first1`. From `first1`: 4's level at the warm stop +8.2 %, not
  repeated on `step2` (+1.5 %); 014's load 33.5 % — part of S3, not a
  symptom of its own (*the owner*, 9/12), 28.9 after Step 2's reset.
  From `step2`: **1 at −10 to −14 % for the first two minutes of the
  stop after the pulls**, and **3 less 2 at a light pedal −27 %**,
  below every capture (`open.md` S1, *After high revs*).
- **The groups of `first2` and `first3`** (*the owner*, 9/12): VCDS
  logs three groups at once, so 001 gave way to 004 on one drive and
  to 020 on the other, the pulls asked of both. **004 at each pull**:
  the ECU's supply as it reads it (`open.md` H23, *Not the ECU's earth
  either*) and **G42**, the air at the meter (the air box draws from
  the front by the driver's headlight, *the owner*, 9/12; `open.md`
  H23, *The intake's temperature*). **020 at each pull**: does the low
  state retard more above 5,300 rpm (`open.md` S4, *Against the
  meter's two states*). Nothing predicted. **`first2`'s, read on
  `step2`** (`66`, 10/12, low for nine pulls, then high): 004
  13.37–13.86 V at the pulls against 13.79 at part load, the same in
  both states — no sag; G42 7.5–10.5 °C, the outside air's, in both
  states — **the warm intake settled** (`refuted.md` C35).
- **The display** is out, so these drives have no 0x606; the captures
  read the same figures from the raw frames (`idledips.py`).

## The ECU's own figures on the bus — why, and how sure

*The owner's choice*, 18/12/2026 evening, from the review of that day
(`../proposals.md`, where this was C1): of everything it proposed, this
first. The recordings with the intake on (A1, A2 there) do not draw him
for now and stay proposals; the larger PIC (E1) he orders, days off.

**Why.** What names a cylinder, counts its misfires and shows its knock
is in the ECU already, and reaches us only through VCDS: three groups
in a sample every 0.9 s, with the laptop in the car and the display
out. The same cells sent in a frame would be in every capture at the
frame's own rate and — read by the converter — on the display on every
drive. The converter's own estimates could then give way: the
camshaft's mark (the ECU's counter names the cylinder outright),
`Misfires` (the ECU's count and each cylinder's roughness;
`../proposals.md` E2 and E4 fall away if this works), b4 − b1 (each
slot's retard as 020 shows it) — and their program memory comes back
(*reasoned*; how much is counted when the frame's layout is fixed).

**What it stands in for, and what it does not** (*reasoned*):

- **VCDS 014, 202, 020, 033 and 032 on an everyday drive**: the same
  cells, so yes, each every 20 or 40 ms. The fault memory, and any cell
  not put in the frame (026's levels among them), stay VCDS's.
- **The cylinders' names**: yes, outright.
- **"Is the probes' harness sound"** (`open.md`, kept for later: 8e's
  checks, 6n's wires): **in part**. The frame carries each probe **as
  the ECU reads it**, after the harness and the ECU's own input: a
  dropout or a noise the ECU sees would stand in every frame through a
  swell and a floor, where VCDS shows one sample in 0.9 s. It cannot
  tell the harness from the probe, and a joint that does not change the
  reading stays unseen. Those checks stay kept for later; a clean
  reading takes most of the reason for them away.
- **The crank sensor** (6r; `../proposals.md` A1): **in part, and not
  in the four pages**. The ECU's segment time is one figure for 180° of
  crank — what 0x280's engine speed is made from, but the ECU's own
  count, with the wheel's adaptation beside it — and would take a page
  of its own. It is not every tooth: 3's compression against its burn
  (A1) is not in it.

**What the desk found** (18/12 night, the original image read with
`m96dis.py`; all of it in `ecu/README.md`, *The ECU's own figures on the
bus*):

- **The CAN controller has seven message objects free**, and the ECU
  sends its four frames one after another in every 10 ms pass, 0x488
  last: seven bytes of the processor's all-ones and
  the altitude byte.
- **Bank 5 — the send routine's, and the loop's the ECU runs before
  the start (*"the main loop" here until `89`*) — ends in 1,790
  bytes of erased flash**, reached by a plain call. The running ECU
  sums its own flash all the time while it waits for the next pass, so
  the patch's bytes are balanced like any recipe's cells.
- **The misfire code keeps a count for each cylinder** (`CC06` …) — the
  cells 015 and 016 would show if the car answered them — and 014.3 is
  a weighted total, which is why it steps in twelves. The roughness is
  worked out for all four cylinders together once in 720°: the likely
  cause of the camshaft's mark (*reasoned*).
- **The adapter loses most of what stands near the ECU's burst**: of
  the four frames it catches 0x280 always, 0x288 in 84 % of the passes,
  0x488 in 73 %, 0x480 in 23 %; of the brake unit's 0x1A0, 46 % are
  missing in the millisecond of a burst and under 1 % from 3 ms after
  it.

**A frame of its own, not 0x488's bytes** (the desk's proposal, **agreed
by him 18/12 night** with the word to build it; his word of the evening
had been for 0x488 — "nothing in the car is known to read the seven, and
the image before can always be written back"). With an object free the question of
who reads 0x488 need not be asked at all: 0x6B0 is an identifier
nothing on the bus sends, the highest of them, so it delays no other
frame; it carries eight bytes where 0x488 had seven; and 0x488 goes out
inside the burst, where the adapter would lose a quarter of it and more.

**Four pages, not the cylinder just computed** (the first sketch, in
git, had one cylinder a frame). The roughness is renewed for all four
at once, once in 720°, and the retard by its slot — so the frame
carries all four of each, and the batch's counter tells a new set from
the last. One frame for each burst, 100 a second, each page every
40 ms: at an idle of 780 rpm a set of roughness stands for 154 ms and
is seen three or four times. The cells: `ecu/README.md`, *The design*.

**About 5 ms after the burst, by a note of when the burst was sent.**
That is what keeps the frame clear of the adapter's loss; it is why a
second call is changed (that loop's call of the send routine, to
note the time). The frame is sent only when the ECU's own burst
counter has stepped, so it is silent whenever the ECU's frames are.

**What changed in what it stands in for**: 026's reference levels and
the segment's time are **not** in the four pages — each is a candidate
for a page 4 to 7 (`ecu/README.md`), his to ask for.

**How sure** (*reasoned*; the estimates of 18/12 evening, made before
the reading, are in git):

- **That it can be done: as sure as the listing** — a free object,
  room in the right bank, every cell, the checksum.
- **That the first image written sends the frame as designed with the
  engine running as before: about four in five.** 404 bytes, 94
  instructions in two straight pieces, every opcode in a form the
  factory's code of the same bank uses, the message object driven with
  the factory's own bytes; read back through `m96dis.py` and run at the
  desk on an interpreter written for it — every page's bytes right, no
  write outside the object, the way back right, the checksum kept on
  today's `wot3`. Against it: **no changed instruction has ever run on
  this ECU**, the interpreter is the desk's own, and the controller is
  named by its register layout.
- **That the engine runs as before whether or not the frame is right:
  about nineteen in twenty.** A wrong frame or none costs nothing: the
  identifier is new. The patch takes of the order of 50 µs in each
  10 ms.
- **What failing costs.** An engine that does not run is put back by
  writing the image before it, in the write session pin 43 selects —
  its loader is not in the flash a write erases (*reasoned*;
  `ecu/README.md`, *The procedure*). **That has not been tried on an
  ECU whose code does not run.** So the likely worst is an evening at
  the car; the unlikely one — an ECU that will not take a write — is
  not zero.
- **That the adapter catches about 99 frames in 100** at an idle and
  at part load; in the pulls, where a pass can run over its 10 ms,
  less, by what the first capture shows. The frame counts itself (b0),
  so the loss is read off every capture.
- **The converter** (canfuel's; not looked at): on today's PIC, with
  174 bytes free, the new reading cannot stand beside the old — it
  takes its place in one version, or waits for the larger PIC.

**Built 18/12 night, at his word** ("build it as a recipe in
`m59img.py`"): the recipe `fuel34b-adv8-swing6-throttle-gate-wot3-tel`,
SHA-256 `dd047d82…0274` — `wot3`'s 215 cells as they are and 408 bytes
of code. `m59img.py verify` passes it, the tests hold its bytes against
the listing and run the desk's checks, and `tools/ecuframe.py` reads the
frame (`ecu/README.md`, *The build*).

**Written 18/12 night — `89`: the frame with the ignition on, and
none with the engine running** (*the owner* at the car: "the frames
come with the ignition on only"; `ecu/README.md`, *The first write*).
The engine started in 736 ms and idled 128.8 s as on `wot3`, no fault
but the write's own; the frame's bytes were right — 020's four fields,
014.4 and 032's two agree with VCDS in every sample, after two faults
of the reader were corrected (032.1 is a signed byte; the status
byte's bit 7 says "not counting") — and **the last frame came 54 ms
after the crank first turned**. **The desk's reasoning below this had
the cause in it**: "both changed calls are in the main loop, which
runs from the ECU's first 10 ms" — it runs from the first 10 ms **until
the crank turns**, and with the engine running the ECU runs another
program, whose 10 ms pass is entered through a dispatcher in the common
area and calls the send routine from a place the desk had left "not
read". The frame before the start proved the frame's code and said
nothing of the running engine. The session ended there, at his word;
the standing checks (202, 033, 036 against a running engine) were not
made.

**The fix, built the same night at his word — `…-wot3-tel2`**
(`ecu/README.md`, *The fix*): `…-tel` byte for byte, and the one jump
that enters the running engine's pass (`0x022FB`) turned to 376 bytes
in bank 6's erased flash — the same frame, sent at the start of the
pass for the burst the last pass sent, then on to the pass's first
instruction with the stack and every register as they were. **No rule
of time**: *the owner*, on the proposal, that a frame the USBtin loses
is no loss — the converter loses none — so the one place farthest from
the burst is enough, and the larger design (four places and the 3 ms
rule) is not built. SHA-256 `72119708…b460`.

**The write is a step** (*the owner*, 18/12 night; Part 1, *Next*), **and
its session is his**: the ignition, the start, the frame with the
engine running — then the standing idle that night or at the next
session, his choice. **Not the protocol's drive.**

- **Why the first seconds after the start decide, this time.** Before
  the start the image is `…-tel`, which the car has shown. What is new
  is one jump and 87 instructions in front of every pass of the running
  engine; the first pass runs all of it but the three pages that
  follow in the next 30 ms. **It is the first changed code that runs
  with the engine running**, in front of a pass whose own first
  instructions check the stack and the register file — a patch that
  disturbed either would send the ECU to its fault path at once, not
  later (*reasoned*). The engine's own work — the spark, the injection
  — is in interrupts the patch does not touch.
- **Why the ignition first, the engine off.** The ECU sends its frames
  with the ignition on (`88`: the lamp's frame from 0.1 s, the engine
  started at 140 s), so the frame is on the bus before the starter
  turns. An ECU that does not send, or does not answer VCDS, has a
  program that does not run as it should, and is written back without
  an engine turning on it.
- **What the standing checks**, field by field against VCDS
  (`ecuframe.py --vcds`): 202's four fields against the four roughness
  words — the cylinders' order with them — 033 and 036 against the
  controller and the two probes, 032 and 006.4 against the adaptations
  (0 / 0 after a write) and the altitude factor, 204.1 against the
  band's bit (not learnt after a write), 014.4 and 020 from the log of
  the way there. **202, 033 and 036 move, so their log sets itself on
  the capture by its own values**; the others go by the laptop's clock
  from it. The logs are a few minutes long because VCDS writes a log
  only when it is stopped.
- **Why a field that disagrees does not stop it.** A cell read wrongly
  costs the frame, not the engine; it is found at the desk from the
  same recordings. What sends him home on `…-wot3` is an engine that
  does not run or an ECU that stores a fault of its own.
- **Why the other units' memories.** 0x6B0 is new on the bus; they have
  had the converter's 0x600–0x607 and stored nothing (*reasoned*), and
  this reads it.
- **What the standing leaves open** (*reasoned*): the frame in the
  pulls — how many the adapter loses when a pass runs over its 10 ms;
  the retards with a knock in them (at an idle all four read zero, so
  020 checks the cells, not their order — the order is the code's);
  the misfire counts by cylinder, which wait for the wheel's band 1 to
  be learnt on the overruns. **None of it holds the converter's work
  up.** An ordinary captured drive — no protocol, no VCDS: `knockbus.py`
  and the camshaft's mark check the retards and the cylinders from the
  capture alone — would close them and give the converter's tests real
  frames under load; *the desk's proposal, not a step* (was
  `../proposals.md` C1) — **closed by `91` itself**, which drove on
  from the standing with twelve pulls (*`…-tel2` read*, below).
- **The protocol's 25-minute stop** is not asked of this session (*the
  owner*): the image changes no map, and the `--expect` below is read
  on the standing as far as it reaches.

**Predicted before the write of `…-tel`** (*reasoned*, 18/12 night),
**and before `…-tel2`'s the same, the frame's timing apart**:
`changecheck.py check NN --expect d2= d1= cover014= fuel_lh= rpm=
advance= air= --before 87-88 --record tel2` — the image changes no map,
so the idle, the fuel and the spark stand where `wot3`'s two drives
left them (014's cover once band 1 is learnt, as after every write; on
a standing of ten minutes the figures that want the 25 are not read).
**`89` read none of the seven** — no warm standing idle in its 129 s —
**and `--record tel` was not made**; what it read (the crank to the
first firing 736 ms, 3 at a cold idle −3.5 %) is inside the range.
**The frame**, by `tools/ecuframe.py`:

- **in the capture whenever 0x280 is** — *on `89`: with the engine
  stopped alone* — **on `…-tel2` nine in ten or more of 0x280's frames
  at the idle and at part load**, and about half above 5,500 rpm, where
  the passes follow without a wait (`ecu/README.md`, *The fix*); **none
  sent twice**;
- **4 to 6 ms after 0x280** before the start, as on `89`; **with the
  engine running 4 to 5 ms after it at a warm idle** (the pass's start),
  1 to 3 ms in the one pass in six that starts early, and nearer with
  engine speed — 2 to 3 ms at 3,500–4,000 rpm; page 0's last byte 0,
  or 192 and over in an early pass;
- **VCDS's own cells, to the count** (`--vcds`: every field
  "agrees"): 202's four fields the four roughness words, 020's the
  frame's four retards at every sample (fields 1 to 4 are cylinders 1,
  3, 4, 2), 033 and 036 the controller and the probes, 014.4 its
  counting bit, 204.1's fifth digit from the right its band bit, and at
  the idle 014.3 rises by twelve for each misfire the four counts add;
- **0x280 as before**: its pass 10.00 ms on the adapter's clock, the
  camshaft's mark found by `cammark.py` as before — and the cylinder
  the mark names weak the one whose count and roughness the frame shows
  (*the ECU's cylinder counter against the crank is read here, once*);
- **no code stored in any control unit.**

**Against it**: the engine not starting or not holding its idle (the
image before it goes back); no frame before the start, or cells that
disagree with VCDS's by more than a count — the patch is wrong, the
image before it goes back and the desk finds out why; **no frame with
the engine running on `…-tel2`** — the desk's reading of the pass is
wrong a second time: nothing is written back for it, and the desk
finds out why; a code in another unit that names the engine
ECU or the bus — his decision whether the frame stays; a figure of the
`--expect` out of its range on two drives.

**`…-tel2` read — written 19/12 night, `90` and `91`** (the start, a
short drive and a standing stop, then a drive with twelve pulls and a
nine-minute warm stop; *the desk*, 19/12, `tools/aftercapture.py`),
against each prediction above:

- **The frame with the engine running: sent** — both starts, every
  page, none sent twice. **The share caught: at the idle as predicted,
  at part load against it** — 94–100 % of 0x280's at a standing idle,
  but 72–89 % at 2,000–3,000 rpm and 40–67 % at 4,000–5,300 rpm
  (`ecuframe.py --minutes` on `91`; 78.7 % over the drive). The loss is
  the adapter's and grows with engine speed; the frame's own count
  dates every gap, and the converter's receiver is canfuel's (its
  `spec-3.0.md`, *the receiver's losses*).
- **When it is sent**: 1 to 6 ms after 0x280 (`90`: 3.6 / 17.9 / 29.4 /
  27.5 / 12.6 % at 1 / 2 / 3 / 4 / 5 ms), page 0's own clock 0.1 ms
  median — the start of the pass, as designed.
- **VCDS's own cells: every field agrees**, re-read here
  (`ecuframe.py --vcds`): 202's four 97.5–99.5 %, 033.1, 033.2 and
  036.1 100 % of 201 samples, 032's two, 006.4 and 204.1 100 % of 68,
  020's four and 014.4 100 % of 130 (`90`) and 1,927 (`91`).
- **The ECU's cylinder counter against the camshaft's mark — read,
  once, and the mark holds** (`ecuframe.py --bus`): in all four
  standing runs of `90` and `91` the counter names the mark's cylinder
  in 99 % of the frames in the first 0.7 of the stroke the mark dates;
  the rest, a step on, stand at 0.6–1.0 of it (most 0.8–0.9) — the
  counter turns before `cylscan.py`'s span ends, timing and not a name.
  **So every name the mark gave since 17/12 stands, and from `90` on
  the ECU names its cylinders itself** (the mark is a check).
- **No code stored in unit 01** at any of twelve reads; the lamp only
  at the two bulb checks. The other units were not read (*the owner*).
- **`--expect`** (`changecheck.py check 91 --expect d2= d1= cover014=
  fuel_lh= rpm= advance= air= --before 87-88 --record tel2`): **all
  seven as predicted** — 2 +4.7 %, 1 −1.2 %, recognition 100 %, 0.96
  l/h, 797 rpm, 10.2°, 2.79 g/s. The stop is read whole, the driver's
  door open for 54 s in it; **read only to the door** (`--until 1690`,
  3.5 minutes straight after the pulls) **the advance reads 10.8°, a
  shift of +3.0 — against**: the spark on a hot engine just off the
  pulls, *reasoned*; watched, not a move.
- **What the frame shows that VCDS could not**: the lambda loop update
  by update and the adaptations as they learn (`open.md` S1, *The
  swing measured*; `lambda-adaptation.md`); each cylinder's misfire
  count (the stop: 1 4, 3 4, 4 1, 2 0) and knock (S3, S4).

**Nothing counts against it**; the frame stays. What it opens:
`tools/aftercapture.py` reads a capture with it (the names are the
ECU's), `minutetable.py` shows the ECU's figures at the car, and the
converter's version 3.0 is specified on it (canfuel's `spec-3.0.md`).

## `fuel34b` — the four cylinders by pair: confirmed 17/12 evening (*the owner*), with the spark at the top

**Read 17/12 on `gate` (`86`): the fuel stays.** Over the warm stop's
first 25 minutes, named by 202 and by the mark alike (`open.md` S1, *`gate` read*): 1 −1.1,
3 −0.6, 4 +0.2, 2 +1.6 %; minutes 21–25 2 −0.4, 3 −0.6; nothing under
−3 % for five minutes; pair 1/4 3.16, pair 2/3 2.16, all four 2.66
weak strokes a thousand. Every "against" clear, so **stays**. Of the
figures written below, 4 alone is outside them (+0.2 under its +1 to
+8); 1 inside at its edge (−1.1 against −8 to −1). The `--expect`:
`d2+ d1- cover014+ fuel_lh= rpm= advance= air=` as predicted,
`weak23- weak14+` not shown, as written.

*The owner's question after `85`*: a way to level the cylinders at
the idle, without 3's swells and without 2's dropouts; the recipe to
carry misfire detection's load gate. **Confirmed by him 17/12 evening
as the next step, the spark's full-throttle corner in the same image**
(*The spark at the top*, below). Its split was tried once, at the full
step: `fuel34` (`78`, 15/12), 138 on 3 and 4; this one is three fifths
of that step (*Why this one*).

**What the images say, read together** (`open.md` S1, *The four
against their fuel*): a pair's level follows the pair's fuel — about
3 to 3.5 points for a per cent — and **2's −12 % is pair 2/3's
shortage against pair 1/4** (3.7 % of fuel on every 138 image),
sitting on 2 since `82` and on 3 before; the pairs stood level on
`fuel34` (`78`), which fed them alike, pair 2/3 its calmest (2.1 weak
strokes a thousand, no swell) and the cost on 1, 7.5 % under 4
(−9.7 %, pair 1/4 7.0). Levelled, the four would take about 1 −1,
4 +1, 3 +3, 2 −3 % after the loop: three numbers, and the mask with
its one map has one.

**The image**: `fuel34b-adv8-swing6-throttle-gate` — the image before
it with **the factor on 3 and 4 alone (mask `06`) at 134** and the
gate's two cells; 18 cells differ (the mask, sixteen fuel cells 138 →
134, and the gate's two less — 199 cells from the original, SHA-256
`cf9e15fc…a434`, built and verified in the cloud 17/12 with its test).
After the loop **3 and 4 +2.3 %, 1 and 2 −2.3 %**:

| | 1 | 3 | 4 | 2 |
|---|---|---|---|---|
| today, 138 on 1, 3, 4 | +1.8 | +1.8 | +1.8 | −5.5 |
| **the next image, 134 on 3, 4** | **−2.3** | **+2.3** | **+2.3** | **−2.3** |
| `fuel34` (`78`), 138 on 3, 4 | −3.8 | +3.8 | +3.8 | −3.8 |
| levelled, by the model | −1 | +3 | +1 | −3 |

**Why this one**: the pairs fed alike, which took the pair's shortage
off 2/3 on `78`; **3 above the +1.8 % before it**, so nothing is taken
from what keeps it off its swells; 2 back from −5.5 to −2.3 %, inside
the −3.8 % where it held on `77` and `78`; and 1 — the strongest of
the four on every image, +8 to +12 % — pays three fifths of what it
paid on `78`. **134 and not 132 or 133**: the code keeps
2 × floor(m / 2), so 133 runs as 132; 132 (±1.5 %) is the flattest by
the model but puts 3 under the fuel before it, and his condition is 3.
**Not 138 on 3 and 4 again**: `78` showed 1 the weak one at −3.8 %.

**What it cannot do**: it moves the shortage, it does not remove it —
by the model 1 goes from +9 to about −5 % and 4 to about +5, and pair
1/4's weak strokes rise from 1.2 a thousand. The model promises the
levels, nothing for the count of weak strokes.

**The prediction** (*reasoned*, 17/12, before any write):
`changecheck.py check NN --expect d2+ d1- weak23- weak14+ cover014+
lambda_sd= fuel_lh= rpm= advance= air= --before 85 --record
"fuel34b-adv8-swing6-throttle-gate"`. In figures, over the warm stop
by the cut's names: **2 between −6 and +6 %** (−11.7), **3 between
−6 and +6 %** and their sum within ±5 (−11.2); **1 between −8 and
−1 %** (+9.0), **4 between +1 and +8 %** (+2.2); pair 2/3's weak
strokes **2–4.5 a thousand** (6.5), pair 1/4's **2.5–5** (1.2), all
four's no more than today's 3.9; no swell of 3 (no five minutes of 3
under −10 %); recognition on for 95 % or more of the stop; the
swing's detrended spread as `85`'s (0.70–0.91 %), the fuel, speed,
advance and air unmoved; 032's idle cell a point or two less negative
(the factors' sum 524 against 542: 3.4 % less fuel written in).
**Against it**: pair 1/4 above 6 a thousand or 1 under −10 % — 1's
margin is as thin as the others' and two levels cannot serve the
four; 2 still under −10 % for five minutes on end — its weakness is
not the pair's share of fuel; 3 into a swell — 3 needs more than
2.3 %. **The rule it is read by** (a decision, his to change): the
image stays if 2 and 3 both end inside −8 %, no swell, and pair 1/4
reads under 6; on any "against" `fuel134-adv8-swing6-throttle-gate-wot`
goes on — today's fuel with the gate and the same spark — and the
next step is the factor for each cylinder (*the rule made exhaustive
and the image that follows set by both readings: "How it is scored"
below and* The spark at the top, *17/12 night*). **The names**: this
image moves the factor between cylinders, so the strongest slot names
nothing; the camshaft's mark names them, on any image (*The camshaft's
mark names the cylinders*, below).

**How it is scored — amended 17/12 night, before the write** (the
audit's A011.6 and A011.1, accepted, `audit-responses.md`; the
prediction above stays as first written, and its ranges stand):
- **The window** is the first 25 uninterrupted minutes of the warm
  stop, from its first engine-speed step, on both drives; whatever follows
  is outside it. **`85`'s first 25
  minutes** (2,051–3,551 s of the capture; the mark's names, the
  cut's and 202's, which are the same): **1 +8.2, 3 +1.0, 4 +1.7, 2 −10.8 %**;
  weak strokes a thousand **pair 1/4 1.40** (28 of 19,935), **pair
  2/3 7.07** (141), all four 4.24. The figures quoted in the
  prediction (−11.7, 6.5, 1.2, 3.9) are `captures.csv`'s — 2's level
  pooled over every warm window, the pairs over the 30 minutes before
  the cut — and not what the new drive is set beside (2 by the cut
  alone: −12.3; `open.md`, *Naming the cylinder*).
- **A level and a rate are said apart**: on `85` 2 read −5.5 % with
  14 weak strokes in the stop's first five minutes and −13.4 % with
  11 in minutes 21–25.
- **`--expect` describes, it does not decide**: by the history's own
  noise through `85` (`changecheck.needs`) `weak23-` cannot score at
  all (it would need a rate below zero), `weak14+` only from 14.1 a
  thousand — past the 6 that reads against the image — `d2+` only
  from −1.0 %, `d1-` already from +2.8 %, `cover014+` from 76 % where
  the target is 95. It is printed and recorded as before; **the
  decision is on the counts and levels below**.
- **"Ends"** means minutes 21–25 of the 25.
- **Against** — any one of these, wherever in the 25 minutes, and a
  later recovery does not undo it: pair 1/4 at **6.0 a thousand or
  over**; 1 under −10 % over the 25 minutes; 2 under −10 % for five
  minutes on end; 3 under −10 % for five minutes on end.
- **Stays** — none of those, and 2 and 3 both at −8 % or over in
  minutes 21–25.
- **Undecided** — everything else: 2 or 3 ending between −10 and
  −8 %; or **no names** (the mark names no run of the stop: on the
  corpus it named 354 of 358) — then only the pairs are read, pair
  1/4 at 6.0 or over still reads against the image, anything else is
  undecided. An undecided drive changes no image; the next captured
  drive repeats the stop.
- **014's rate and 014 by cylinder are read only where 204.1 showed
  the wheel's first band learnt before the stop**, the engine not
  switched off since (*Misfire detection's load gate*); 204 is no
  longer logged in the stop (18/12, with 202), so unless a drive logs
  it
  recognition's cover and the bus' figures are read and the rate is
  left out, as on `85`.

**The step** was written 17/12 at 11:01 and read on `86` (*`gate` read*): `…-wot`, this image with the
spark map's nineteen cells (218 cells, SHA-256 `e16cf98e…3d82`). **Its
`--expect` is the one above with `--record
"fuel34b-adv8-swing6-throttle-gate-wot"`**: the spark's corner is
read on the pulls and on 020, which no figure of the warm stop
touches (*The spark at the top*), and the two are read apart. **033
gives way to 020 on this drive**, so the swing's spread is not read
on it (`lambda_sd=` is left out of the reading, never counted as
met); 006 is read at the end only. **Which image follows which
reading** is *The spark at the top*, *Fuel and spark, decided
apart* — the fuel's verdict and the spark's each pick their own
half of the next image.

**Behind it — a factor for each cylinder** (`ecu/README.md`, *A
factor for each cylinder*; read 17/12): the factor's loop rewritten
inside its own 28 bytes to weigh the map for each cylinder from four
bytes of erased flash — the levelled split above, with nothing traded.
**It is a change to the ECU's code** (the first designed; the first
built is the frame of 18/12, *The ECU's own figures on the bus*, and
none has run on the ECU); a design read back
through the disassembler, not built, with three things to prove first
(the registers free, `0x80` as "no factor", the weights' range). Only
on the owner's word, and after this image has shown whether the model
holds. **A richer mean** (the bias map) is dropped (*the owner*,
18/12 night; `refuted.md` C39): tens of steps for a few tenths of a
per cent, and the rear loop not asking for it.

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

## Which image stays — why, and how it is read

**Cylinder 2 — watched, not chased with the factor** (*the owner's
question and decision*, 16/12; `open.md` S1, *`fuel134` read*,
*`fuel134b` read*, *`fuel134-adv8` read*). **134 on 1, 3, 4 did not
help 2**: for 2.1 points more fuel its level read −9.1 % on `80`
against −7.8 on `79` and −7.0 on `81`; **the weakness moved inside
the pair, not out of it** (pair 2/3 4.9, 5.5, 7.5 a thousand); one
drive each. **Why the factor cannot do it** (*reasoned*): it moves
fuel between cylinders and the loop takes the mean back, and 2 and 3
are both at the lean edge. **`alt1` read** (16/12 evening; `open.md`
S1, *`alt1` read*): **no P0302**, the lamp only with the cut — 2 the
weak one by the cut's names, −13.7 % over 57 minutes, 69 of 014's 91
rises, 3 level; not concentrated in the loop's lean band (low over
high 1.35, 3's 2.11). **What a stored P0302 says** (A008.3, accepted):
the cylinder and nothing else — not when, how often, or which of
014's rises were its; so **any return is said to the owner at once,
the lamp lit or not**. 014's rises are counted **at a standing idle
and off it, each over the time recognition was on**. A rise is named
only in a run the camshaft's mark names (*The cut of 4*, below; `open.md`
S3, *The four fuel drives whole, by cylinder*; the wheel names only
the pair, `pairscan.py`).

**136, asked again** (*the owner*, 16/12 evening) — **134 against 138
for 2** (*measured*; `open.md` S1, *134 against 138, state for
state*): the four stops hold two states — 3 level with 2 low, 3 down
with 2 higher — and 134 read no better than 138 in either (3 level: 2
−16.5 % on `80` against −10.7 and −14.4; 3 down: −6.6 against −4.8
and −6.7). The weakness is the pair's; the lever then named for giving both
more, the richer mean, is dropped (18/12, `refuted.md` C39). **Decided: 138
stays for now** (*the owner*, 16/12 night) — since superseded by
`fuel34b` (above).

**The spark series is read** (14/12; `open.md` S1, *The spark series
read*; `idle-log.md`, 13/12 and 13–14/12): five spark settings at the
warm stop from −4.4° to +9.8° left 3's floor where it was — **the
spark is not 3's cause** (`refuted.md` C37). Per degree of advance
(*measured*, thirteen captures): the charge 1.7 % and the fuel 2 %
less, the slow swing +0.11 rpm rms, the others' scatter −0.046 and
the grade −3.6 — **the grade overstating the late images** (`open.md`
S1, *The spark series, cylinder by cylinder*: after top dead centre
2 stands 15–18 % of a stroke over the mean, a steady pattern). So
**later spark** — felt calmer on `73` — **costs fuel and fine steps;
earlier spark** — `72` — **a larger slow swing** felt as unrest. Which
matters more is his (*decision*, 14/12; the series' text as it stood,
canfuel's [`8a72062:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/8a72062/docs/engine-health/plan.md)).
The images that followed: `stagez-10.bin` kept (14/12), then **`ecu7`
straight away** (*the owner*, 14/12); **`ecu7` read** (`74`): `steep.bin`
does not stay; `ecu8` read (`75`): no calmer than `73`; **the owner
chose `ecu9`** (`advance-4.bin`; **the exhaust's heat at 10 later sits
badly with him**). **Rejected, the reverse tilt** (*the owner*, 14/12:
"unnecessary"): over 31 captures a weaker spark gain goes with a larger
slow swing (rank −0.58), a correlation, not a trial.

**On the exhaust's heat** (*reasoned*; no gas temperature is
measured): later spark hands more of the charge's heat to the exhaust;
at −4.4° (`73`) tens of kelvin at the manifold at an idle's small
flow, not a hazard; a misfire is what harms the converter, so 014 and
the lamp are watched. The coolant and oil on `73` sat inside the
original's (99.4 and 98 °C at most).

**Every candidate has its captured drive already** (the original's
December stops, `67`/`69`, `71`, `72`, `73`), so writing one back is
read on the MFD's days, not on a new capture (*decision*, 14/12).
**How the MFD's days are read**: `displaylog.py compare --at` the day
the image went in, DrvHealth (the grade's scale) and DrvMisf against
the original's drives of December; DrvHealth follows the fine steps,
so on a late image it reads worse than on the original (*reasoned*),
not a fault. **The start**: no longer crank from the image is shown
(1,120–1,440 ms on Stage Z 4's `67`, `69`, inside the original's own
1,152–1,376 ms; the rows are the idle's 600 and 760 rpm, `ecu/README.md`,
*Which rows the idle runs on*).

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## One image or two — the swing and the throttle model's fit

**Read 17/12** (`85`; *After a change*, the image of both): **both
halves kept** — the swing's gauge met, 2 not worse, no fault stored
by a diagnosis, 006.4 inside its band and every pull high; the fit's
second gauge, the factor standing still, **has no drive of its own**
(*the owner*, 17/12 evening: the next image goes on instead, and a
write resets the factor) — it is read on 006 at the end of the next
image's drive and at the start and end of the sessions after it.

**Decided: one image** (*the owner*, 16/12 evening, to the cloud's
view and its four conditions — `alt2` a second baseline, 014 033 003
on the drive with 032 055 006 before and after, each half on its own
gauge, an idle that moves called "the image's"): each change has a
gauge the other does not touch — the swing's the detrended spread of
033.1 at the stop, the fit's 006.4 settling near −4 % and standing
still, the load field under its top code at every pull, the pulls
high. **`alt2` and `alt3` both fit** (16/12 at 23:34; `open.md` H23,
*`alt2` and `alt3` read*); `alt2` had no stop, so `81` stands in for 2.

**The order of the rules** (A009.7):
1. **Both halves back, `fuel134-adv8.bin`**: his outright word; 2
   worse by its rule (its level over the whole run to the cut, or
   P0302 in the memory read **before** the cut — what the cut itself
   stores does not count); a fault stored by a diagnosis.
2. **Otherwise the swing on its own gauge**, the first 1,500 s of the
   stop, unrounded: 0.97 % or under met, 1.14 % or over not met (its
   cells back: `fuel134-adv8-throttle`), between them one more stop
   with 033.
3. **And the fit on its own** (*After a change*): not met, its cells
   back and the swing's kept.
4. **Not enough evidence is said as that** — a range no sample
   covers, a pull without a paired sample, a dip of the rebuilt
   product alone — and takes nothing back.

What moves with neither gauge — the grade, the weak strokes, the
levels, 014 — is **the image's**: one image cannot say which half did
it, nor that the factor reaches the misfires.

**A warm write and start** (*the owner*, 16/12 night): nothing read
on the drive needs a cold start; the phase after a cold start and a
cold start's cranking are left to the first cold start captured for
another reason.

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## The throttle model's fit — why, and how it is built

**The owner's order** (16/12; `open.md` H23, *What measures the
factor*, *Why the factor is low*): **the throttle body of 2/10 stays**
— its stop is better than the worn original's and its idle switch can
be heard (*owner*) — so the ECU's model is fitted to it. **Why, the
idle apart** (`open.md` H23, *What the factor reaches*): while the
factor is wrong so are the ECU's own corrections — the load cut at a
pull with its fuel and advance, the cranking fuel, the phase after a
cold start, four diagnoses, the idle air's gain; and **the display**:
0x280's b7 follows the cut load, so the MFD's torque and power read
low at a pull whenever the factor stands under about 0.75. **014**:
not shown at an idle (the load there is far under the cap); at a wide
throttle the load 014 is read against is the cut one (*reasoned*).
Built 16/12 night; read on `85` with the swing (*One image or two*),
its second gauge still owed.

**What was fitted, and how** (`tools/altfactor.py --fit`,
`ecu/m59img.py`'s `THROTTLE_REMAP`, `ecu/README.md`):
- **The misfit is an angle, not a factor**: where the throttle reads
  30° the engine takes the air the model holds at about 21°, at 1,840
  rpm as at 4,000 (*measured*). **So one curve is fitted, for every
  engine speed**: **15.2° → 14.3°, 20.0° → 16.9°, 29.9° → 20.8°, 35.2°
  → 27.3°, 39.9° → 38.2°**; 10°, 45°, 3° and 5° left, and nothing
  changed from 45° to 80°. Five numbers each held by 370 to 7,400
  samples, reaching the rows no log covers with the body's own shape.
- **The data**: 92 logs with 003 and a load field since 3/10, 103,726
  steady samples off the cap (A009.2); the intake air's term 006.3's
  where a log has 006, 0.98 elsewhere — a decision, as 0.96 is.
- **How the check is read** (16/12 night, A009.1; `altfactor.py
  --check`). The limits — from 1,800 rpm, 10.0 to 45.0° — are put to
  **the measured speed and angle, unrounded, before a sample is given
  its cell**; what they leave out is printed apart. A cell needs 8
  samples and 0.93–1.07, a bin of the window 20 and 0.90–1.05.
  **Fits**: at least one of each, all inside; **does not fit**: any
  outside; otherwise **insufficient evidence**. A fitted column a drive
  does not cover is named. A drive used to fit again is no longer a
  check. 006.3 is taken wherever a log has 006, and a reconnected log
  is read by each section's own header (A009.2).
- **Checked** (*measured*): after the fit every covered cell from
  1,840 to 4,000 rpm at 10° to 45° reads 0.97–1.04; two drives held
  out (`alt1`, `81`) 0.95–1.05, the factor the adaptation would settle
  at 0.95–1.02 where the original model gives 0.60–0.80; two disjoint
  halves of the logs give the same curve; `alt2` and `alt3` fit.
- **The recipe**: 68 cells a twin, each lower or equal;
  `fuel134-adv8-throttle` (193 cells), `fuel134-adv8-swing-throttle`
  and `fuel134-adv8-swing6-throttle` (197): SHA-256 `3c548758…`,
  `688ef9f1…` and `34aa1829…`. **The cap's map is left.**

**Who else reads the model** (`ecu/README.md`, *`D0D2`'s other
readers*): thirteen readers of the three bytes; **one reaches the fuel
— the transient term**; **none adds to the injection time or the
spark** otherwise.

**The transient fuel, before and after** (*computed*; `ecu/README.md`,
*The transient fuel term, sized*): a pedal moved from 10° to 30° was
dosed for 83 counts of load where the air rose by 52 — **its fuel
there falls by about a third to its calibrated measure**; from 30° to
40° dosed for 8 where the air rises by 38 — **there it grows to its
calibrated measure, by how much is not known** (A009.4). *Reasoned,
not measured*.

**What will change with it** (*reasoned*; its `--expect` and gauges in
*After a change*, the image of both): 006.4 between about −6 and +3 %
and still through a drive; the load field under 99.5 % and every pull
high; **the idle air at about 1.05 times its calibrated gain where
1.45 stands** (055 up 0.5–0.9 g/s after its relearn); 3's floor, the
weak strokes and 014 predicted unmoved — if they move, that is the
image's (A009.7, A010.4); the cranking fuel back (0.89 → about 0.99);
**the phase after a cold start runs again** (10–40 °C, the idle 100
rpm up); **four diagnoses run again at a warm standing idle — a check
silent since October may store a fault of its own**, read as that.
**The owner's hope, the hopping at a light pedal** (`open.md` S12):
since the fit it no longer happens to him ("maybe placebo"), S12
closed (`refuted.md` D18); the driveline's jerk (S30) still there, not
pursued. **The factor's proof**: 006 for 20 s before the start (006.4
−10.2 %, the reset value) and at the end, the factor rebuilt through
the drive from the load field and 003, settling near 0.96. **The
limits** (A008.4): no clean reference log before the body (`19`
through the old meter, 25/9 without load field or capture).

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## The lambda loop in the code — why, and how it is read

*16/12/2026, the audit's A006 answered* (`audit-responses.md`,
A006.1–3). **What the code is** (`ecu/README.md`, *The lambda
controller*): a switching controller on the front probe at a fixed
threshold, a **jump** of 16 × the map `0xA5D3` on each accepted
crossing and a **ramp** of the map `0xA57F` each update between them —
both quantised to 2 × floor(raw / 2) — with a **wait** set by the bias
map `0xA627` and the rear loop's term `C874`. At the warm idle the
corner cells are I 11 / P 35 → **10 / 34** effective.

**Why the operating point first**: the gain maps' load axis is `A6`,
which VCDS never shows; **006 alone carries `C00D` (006.4), `9A`
(006.3) and the load field together**, so one warm-idle window with
003 lets D be rebuilt and `A6` inverted (A007.2, A007.3).

**Where the idle sits on the gain maps — `loop1` read** (16/12;
`tools/loadaxis.py`): a 25-minute warm stop, 2,728 samples of 006 with
003, 5 rejected; **`A6` 27–33** (28.7 over minutes 0–5, 29.1 over
20–25), D 99 → 95, 006.4 −35.2 % throughout. Only the ECU's own
arithmetic on 006's values reads the log. **The later stop's higher
displayed load is the intake air, not the load**; `81`'s stop reads
`A6` 29–32 too (*reasoned*), so both stops ran in the first column.

**What it settles for a recipe**: at 720–800 rpm and `A6` 27–33 both
maps sit on their first row between load points 30 and 35, whose cells
are equal. **The edit: those two cells of each map's first row** —
`0xA57F` at 800 rpm, `A6` 30 and 35; `0xA5D3` at 840 rpm, 30 and 35 —
reaching by interpolation into the creep and queues at 1,000–1,300 rpm
and up to `A6` 46, none above (A007.3, A008).

**The gain's other input** (A007.5): the ramp and the jump are also
scaled by the curve `0xA82F` on `CF70`, which no group shows; its
warm-stop value is assumed, not read — below 0.90 both gains are
larger, up to 83/64.

**What a smaller swing is for, and what it is not** (`open.md` S1,
*The swing measured*, *The ECU's own command, off the bus*): on `81`
3's weak strokes run 18.3 a thousand in the loop's low band against
4.6 in its high; a smaller swing tests whether the low band's
excursions take 3 and 2 over the edge. **Read on** the detrended
spread of 033.1 over the stop's first 1,500 s (the rule in *After a
change*); the period on three minutes of 033 alone (A008.1). The
scenarios are an association within one stop, not a prediction
(A006.1).

**What the swing can take, said plainly** (16/12 night, *the owner's
question*; `open.md` S1, *2 and 3 by the fuel command*): **2's level
is not expected to move**; the weak strokes follow the command (2:
5.7 / 4.7 / 2.9 a thousand low / middle / high; 3: 8.6 / 5.1 / 3.4),
but the scenarios give a few per cent of the pair's weak strokes, not
a ceiling (A009.6). **What the bands point at more than at the swing
is the mean**, which stays behind for want of an instrument.

**A larger step, asked** (*the owner*, 16/12 night). **What sets the
cycle** (`ecu/README.md`, *The hold after a crossing*, *The cycle at
the idle*; `open.md` S1, *What sets the cycle*): the gas takes about
0.6 s from the injection to the probe and the half cycles measure
0.68–0.76 s — **a higher frequency is not to be had from a map, and
the swing's height is the ramp × the gas's time**. The steps the maps
allow (the jump over the ramp kept at the factory's 54 updates):

| ramp / jump | the swing | the detrended spread, `81` 1.17 % | an error taken back at |
|---|---|---|---|
| 10 / 34, the factory's | — | 1.17 % | 2.6 %/s, measured |
| 8 / 28, `fuel134-adv8-swing` | −20 % | 0.94–1.03 % | 2.1 %/s |
| **6 / 20, `fuel134-adv8-swing6`** | **−40 %** | **0.70–0.91 %** | 1.6 %/s |
| 4 / 14 | −60 % | 0.5–0.8 % | 1.0 %/s |

**His word, the same night: 6 / 20** (the cloud's view: its prediction
lies under every stop on record); the cost, a disturbance taken back
more slowly (5 % in 3.2 s where it took 1.9). 4 / 14 not proposed: its
jump is under one step of the display. **Read on `85`** with the image
of both: the swing's gauge met (*One image or two*).

**The three, and their order** (*reasoned*; the owner decides):
1. **The smaller swing** — done, 6 / 20.
2. ~~A richer mean through the bias map~~ — **dropped** (*the owner*,
   18/12 night, after `88`: the gain next to nothing; `refuted.md`
   C39, where its reading of the code and of 036/037 now lives).
3. **A three-level fuel factor** — a patch to the ECU's code, not a
   map: last, and only on the owner's word (since 17/12 *A factor for
   each cylinder*, `fuel34b` above).

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## `fuel134-adv8` — the owner's order, why, and how it is read

**The order** (*the owner*, 15/12 night): **138 stays** as the fuel
image; the spark **8 steps earlier at once** — `m59img.py --recipe
fuel134-adv8`, `fuel134`'s 17 cells and the 40 cells `stagez --steps 8
--advance` raises (`72`'s spark on 138). **He takes 8 for the finer
steps it gave on `72`**, knowing the seat may dislike it — **then the
spark is dropped**, not stepped back to 4 (`fuel134-adv4`, its recipe
kept, never run). No repeat of 138 first, so the drive reads the
spark's own figures and the seat, **not** whether the spark moved the
fault.

**Predicted** (against `79`, 15/12 night): `changecheck.py check NN
--expect advance+ air- fuel_lh- throttle- rpm= hunt_rpm+ common_all-
grade- weak14= weak23= floor_d3=@H1 --before 79 --record
"fuel134-adv8"` — the advance about 8.6° (8–9.5), the air about 2.86
g/s, the fuel about 0.97 l/h, the slow swing about 4.7 (4.3–5.1), the
grade 35–42, pair 1/4 under 3, 2/3 about 5–6, 3's floor and 2's level
unmoved, 014 not lower. **The seat decides** (A003.1): its word
written before any figure is read; dropped — `fuel134.bin` back — on
the seat worse, **whatever the grade**, or a new fault or the lamp.

**Read** (the cloud, 15/12 night, on `81`; `open.md` S1,
*`fuel134-adv8` read*; the cut of 4 named the stop, `KNOWN_CUTS`):
**as predicted** the advance (9.3°), the air (2.84 g/s), the throttle
(2.11°), the idle speed (798), pair 1/4 (1.13, below every capture),
pair 2/3 (7.47, inside the noise); **not shown**, each in the
direction written: the fuel 0.95 l/h, the slow swing 4.76, all four's
scatter 3.18, **the grade 33** (the second lowest of 53); **against**:
3's floor −5.5 % (`79` −2.3), attributed to neither change. No second
state; 2 never five full minutes under −10 %; the cycle unchanged
(detrended sd 1.16 %). **The seat** (*owner*, written before any
figure): **no worse than `79`'s; he likes the map**. 014 4.1 a minute
over the 43 % of the stop recognition was on (`cover014`, A005.1; why,
*Misfire detection's load gate*). **By the rule written before the
drive: kept.**

**No further advance** (*the owner*, 16/12): +10 or +12 steps
declined — about 1.5 % less air and fuel a degree, for a larger slow
swing (`81` already the largest, 4.76) and possibly less of 014's
coverage; nothing for 3 (`refuted.md` C37). The spark stays at +8.

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## The choice after `fuel134` — B chosen, why, and how it is read

**Why a choice** (*reasoned*, 15/12, on `79`): the mask gives one value
to every cylinder it names, so no image gives 3 more than 1 and 4
without taking it from 2. **He chose B** (15/12): the fuel value
first, settled by a second drive, then the spark, one change at a
time. **A** — keep `fuel134.bin` (the cloud's recommendation, the
calmest idle then on record); **B** — `fuel134b`, 134 on the mask
`07` (2 −3.40 %, 1, 3, 4 +1.13 % after the loop); **C** — back to
`fuel34.bin` or `fuel13.bin`, each leaving one of 1 and 4 without its
share (pair 1/4 7.0 on `78`, 9.1 on `77`).

**B predicted** (against `79`, 15/12): `changecheck.py check NN
--expect d2+@H0 weak23-@H0 weak14=@H0 d3-@H13 deepest-@H13 fuel_lh=
rpm= a032_idle_after+ --before 79 --record fuel134b`; **kept if** pair
1/4 under 3 and pair 2/3 under 4 per 1000, 2 with no long stretch
under −10 %, no swell of 3, the grade at about 50 or under, the seat
as calm as on `79`.

**How the terms and the command are read** (15/12, the audit's A001,
accepted: `audit-responses.md`). The drive is reported in **three
columns kept apart** — the figure, the term (met or not) and `check`'s
noise verdict — and a term is never read off the verdict: **the
verdict cannot judge the pairs from one drive** (with `79` alone as
baseline it needs a move of 17.4 per 1000 in pair 2/3, 15.5 in 1/4),
so the pairs are read on their limits alone. **2's level has two
baselines**: `cylinders-share.csv`'s `a2` (against 1, 2 and 4) and
`captures.csv`'s `d2` (against all four), each reported on its own.
**"A long stretch under −10 %"** (a decision, the owner's to
overrule): **five consecutive full minutes or more** of `cylscan.py
--minutes` with 2 under −10 % in the warm stop before the cut, **on
the unrounded value** (`deviation()` itself) and **no minute marked
"cut in it"**. **A term missed with 2 recovered and no swell** —
**undecided**; a repeat drive is discussed with the owner. The noise
threshold is not retuned for one drive.

**The scatter is read on all four** (15/12): `common` is the scatter
of cylinder 2's strokes alone, right only while 2 was the steadiest;
**`common_all`**, the median of the four's scatter, and each
cylinder's, `e1`…`e4`, are in `captures.csv` for every capture since
15/12 (back-filled). Every reading uses `common_all` and the four,
never `common` alone.

**The fuel value settled** (*reasoned*, before `fuel134b`): 134 stays
when its terms are met; 136 (`fuel134c`) when 2 recovers and 3 swells
again; **138 back when 2 stays under −10 % at 134**; undecided in the
case above.

**The spark on top** (*reasoned*, 15/12; *Which image stays*): a
comfort and fuel change, not a test of the fault — finer steps, about
5–6 % less fuel at idle, the slow swing up; 3's floor flat with the
spark (C37), the pairs not answering it. 4 earlier was predicted
(`--expect advance+ air- fuel_lh- throttle- rpm= hunt_rpm+ common_all=
weak14= weak23= floor_d3=@H1 --before FUEL --record "fuel + advance
4"`), superseded by 8 at once (*`fuel134-adv8`*). **He chose the spark
before the swing** (15/12 night, after A003.1): nothing of the loop
was found in the code then (found 16/12, *The lambda loop in the
code*).

**`fuel134b` read** (`80`, 15/12 evening; `open.md` S1, *`fuel134b`
read*): pair 1/4 1.82 — met; **pair 2/3 4.92 — not met** (under 4);
2's `a2` −11.5 % (`79` −9.3) — not met; **2 under −10 % for six full
minutes** (19–24, −11.8 to −18.1) — not met; no swell of 3; the grade
43 — met; the seat "better than some earlier maps" (*owner*); the fuel
1.15 l/h, above 1.05–1.10; 032 −4.7 % — met. **By the rule written
before it, 138 goes back**: 2 stayed under −10 % at 134. The weakness
moved within pair 2/3 in one step at about 18:08:20, 3 to +2 %, 2 to
−18 %, nothing on the bus or in VCDS moving with it (`open.md` S1).
**The second drive on `fuel134`** was predicted (`--expect weak14=
weak23= grade= fuel_lh= rpm= a032_idle_after= --before 79 --record
"fuel134 second"`) and **not run** (*the owner*, 15/12 night: the spark
at once, *`fuel134-adv8`*); kept unscored. **Reported beside the score**
from then on (A002.2): the time in each of the stop's two states, the
minute of the first sustained crossing, each cylinder's weak strokes in
the same windows.

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## `fuel134` — chosen (*the owner*, 15/12), the value the cloud's

**The value, a decision** (the cloud, 15/12): **138** on the mask `07`
(1, 3, 4), the map of `fuel13.bin` and `fuel34.bin`. With one map for
every masked cylinder, after the loop (*reasoned*, λ = 1 on the four's
mean) a fed cylinder gets `4v / (3v + 128)` of the mean, and 2 alone
pays about three points for each one the fed gain (the code keeps
2 × floor(m / 2), so an odd value runs one lower):

| v | sum | 1, 3, 4 after the loop | 2 after the loop | 3 against 2 |
|---|---|---|---|---|
| 134 | 530 | +1.1 % | −3.4 % | +4.7 % |
| **138** | **542** | **+1.8 %** | **−5.5 %** | **+7.8 %** |
| 143 | 557 | +2.7 % | −8.1 % | +11.7 % |
| 148 | 572 | +3.5 % | −10.5 % | +15.6 % |

**Why** (`open.md` S1, *The fuel factor series, read by pair*): every
image fed 3 and 3 swelled on none; every image left 1 or 4 without the
factory's share and pair 1/4 rose from the original's 1.4–8.4 weak
strokes per 1000 to 11.8, 9.1 and 7.0. Built from `original.bin`:
`d7c98f6b…37dd`. The mask acts beyond the idle's two rows too (*read
short: it reaches 133 at 1,480–2,000 rpm and 132 on its last row,
4,000 rpm*, The spark at the top, *Cylinder 1 at full load*).

**The prediction** (*reasoned*, 15/12): `changecheck.py check NN
--expect weak14- weak23= grade- fuel_lh= rpm= --before 58-66 --record
"fuel134"`; pair 1/4 1.5–4.5 per 1000, pair 2/3 1.5–3.5, no swell of
3, the grade 45–65, 2 not the weak one, the fuel 1.05–1.12 l/h;
**against**: pair 1/4 still 6–9 per 1000 (`open.md`, *One list*, H13).

**The cut of 4** (*the owner's decision*, 15/12; **since 18/12 the
camshaft's mark names every stop and no cut is asked for**, *The
camshaft's mark names the cylinders*): on an image that moves the fuel factor
`cylscan.py`'s rule of then (the strongest slot is 2) did not name the
cylinders, and the wheel names only the pair; one injector cut names
them for the whole standing run it falls in — the dead slot is 4, the
stroke after it 2, two after it 1 (its pair), three after it 3 (the
firing order 1-3-4-2). It comes **at the end** of the warm stop and in
the same run, because a cut ends a swell of 3's and the stop before it
is the reading; 30 s as on `44` and `46` (9/11). Read with `cutscan.py
--scan` on the capture (the cut's slot), its interval into
`cylscan.py`'s `KNOWN_CUTS` before anything is read. A cut cylinder
burns no fuel: the loop enriches the other three for those seconds and
014 counts the cut — both left out of the reading.

**Read** (the cloud, 15/12, on `79`; `open.md` S1, *`fuel134` read*;
the cut and the wheel's pairs agree): pair 1/4 1.45 — **met**: **1 and
4 both need their share**; **pair 2/3 5.5 — the *against***, by the
cut's names **2's (−7.8 %, 6.4 per 1000, 21 of 014's 58 rises) as
much as 3's (−3.9 %, 4.7, 32)** — 2 at −10 to −15 % for the stop's
last ten minutes, 3 sinking three times to −12…−15 % and back; no
swell of 3; the grade 43, the 3rd of 51; the fuel 1.07; 032 −7.0, the
image's extra 5 % taken back in full. **So**: 2 held at −3.8 % (`77`,
`78`) and not at −5.5 %; 3 at +1.8 % sinks short of a swell; 1 and 4
need the factory's share (*The choice after `fuel134`*).

**Each cylinder against the original** (*reasoned*, 15/12): the map
gives 138/128 = +7.8 % before the loop; the original gives 130/128 to
1 and 4; the sum 542 against 516, **+5.0 %, which the loop takes
back**. After it, **against the original: 3 +2.6 %, 1 and 4 +1.1 %,
2 −4.8 %** (3 +2.8, 1 and 4 +1.2, 2 −5.1 % if the correction adds the
same time to each; where the ECU applies the factor against 032 is not
known).

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## `fuel34` — why, and how it is read

**What it was**: mask `06` — 3 and 4 at 138, 1 and 2 at 128 (after the
loop fed +3.8 %, unfed −3.8 %), after `fuel13` (`77`) left pair 1/4's
weak one weak. **Predicted** (15/12 night): `changecheck.py check NN
--expect d4+ weak_others- grade- fuel_lh= rpm= --before 58-66 --record
"fuel34"`, pair 1/4 2–5 per 1000, 2/3 about 3.5, the grade 50–70;
against: pair 1/4 still above 7.

**Read** (the cloud, 15/12, on `77` and `78`; `open.md` S1, *The fuel
factor series, read by pair*): `fuel_lh=` and `rpm=` as predicted;
`grade-` not shown (61 against 59; the calmest of the three images);
**pair 1/4 7.0** (the "against" from 7), **pair 2/3 2.1**; by the
small scatter the unfed cylinder of 1/4 the weak one — 1 −9.7 %, 4
+8.9 % (`cylscan.py`'s names, turned by 360°); the fuel 1.08 l/h; 032
−3.9. **`77` read again** (`check 77 --expect floor_d3+ d1+ fuel_lh=
rpm= --before 58-66 --record fuel13`): its stop unnamed (`NAMED_SHARE`),
the pairs 1/4 9.1, 2/3 3.5, the grade 83.

**Also open** (*reasoned*, 15/12 night, the owner's question): a 2
running rich would make the loop lean the other three; mask `07` was
that test (*`fuel134`*). **What it bears on**: each cylinder's margin
of stable combustion at the factory idle, spent first by a leaner
mixture, raises H13; a response to fuel says a cylinder is sensitive
to its mixture, not why. **The pulls of `76`–`78`** (read 15/12): no
difference from the map; what differs is the meter's state (`open.md`
H23).

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## `fuel13` — why, and how it is read

**What it was**: 1 and 3 at 138 on the 800 and 1,000 rpm
rows, the sum 532 as on `76` — **part of 3's fuel moved to 1, nothing
else changed**, `76` the control. `fuel3` (`76`) had mended 3 (floor
−0.8 % against −6.9, no swell in 24.5 minutes, 014's share on 3 6 %
against 83 %) and taken 1 down (−14.3 %, 61 % of the weak strokes);
`fuel3` moved the unrest from pair 2/3 to pair 1/4 (`open.md` S1, *The
fuel factor series, read by pair*). **Predicted** (15/12 night):
`changecheck.py check NN --expect floor_d3+ d1+ fuel_lh= rpm=
--before 58-66 --record "fuel13"`. **Read** (`77`, *`fuel34`* above):
pair 1/4 9.6 (`76` 11.8), 2/3 3.5; the fed cylinder of 1/4 rose, the
unfed stayed weak; 014 counted nothing in 22 minutes of the warm stop
(the detector's state after the flash suspected, not read).

**Watch**: `cylscan.py` named the cylinders by the strongest slot as
2, only 2.2 rpm clear on `76`; with fuel moved between cylinders the
naming may slip, so the figures that need no names are read beside
the named ones (since 18/12 every run is named by the camshaft's mark,
which agreed with every cut and every 202 log; *The camshaft's mark
names the cylinders*).

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## `fuel3` — why, and how it is read

**Why** (*the owner's question*, 14/12 night): **is 3 short of fuel?**
A 3 that burns better with more fuel is fuel-limited (H4, H7's local
mixture, or H1's diluting form); a 3 that does not move is short of
charge (B1's form, a valve late onto its seat). **What the image
changed** (`ecu/README.md`, *The per-cylinder fuel factor*): the map
`0x092CC` (128 = 1.0) acts only on the cylinders whose bit is set in
the mask `0x06D8C` (the original's `05`: 1 and 4, +1.6 % at idle);
`fuel3` set mask `02` (3 alone) and the 800 and 1,000 rpm rows at 148
(+15.6 %). **Predicted** (14/12 night): `changecheck.py check NN
--expect lambda- fuel_lh= rpm= advance= floor_d3+@H4 weak3-@H4
floor_d3=@H1 --before 58-66 --record "fuel3"`, read on **033 + 032's
idle cell together** (the write zeroes the adaptation). **Read** (`76`,
*`fuel13`* above): **3 mended**, 1 took the cost. The original was to go back after the
drive; the series went on instead.

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## `ecu8` — why, and how it is read (with `ecu7`'s groundwork)

**Asked by the owner** (14/12; built 14/12). The case is `open.md`
S1, *`70` read as what it was*; the tables, `ecu/README.md`, *The
tables*; the builder, *Shaped images*. **`ecu7`** (`steep.bin`) tilted
the idle's base spark `0x0B850` (flat 39 = 4.25° BTDC from 760 to
1,280 rpm in the original): more spark under the target, less over
it — `70` had done the upper half by accident and read the lowest slow
swing of 54 captures. **`ecu8`** (`idle860-z10.bin`): the idle at 860
rpm from 20 °C on `stagez-10.bin`'s spark (*general*: the flywheel
holds more at a higher speed, so the same weak stroke is a smaller
dip). Also built: `idle860-steep.bin`. SHA-256 (14/12, each `verify`
OK): `steep.bin` `7cee391c…450f`, `idle860-steep.bin` `4094663c…edea`,
`idle860-z10.bin` `fd6cbf0e…daae`, `stagez-10.bin` `87270dba…da77`.

**What the builder refuses** (`m59img.py shaped` and `verify
--recipe`): any source but the original (SHA-256); a cell whose
original value is not the one the recipe expects; a byte changed
outside the recipe's cells and the balance block; the whole-image and
`0x0000`–`0xBFFF` sums, the `0xBF00` word or the ident changed; an
image NefMoto's preparation would alter; a file not equal to a fresh
build of the same recipe. `flash_m59.py write --recipe NAME` sends
nothing `verify` has not passed, and refuses a shaped image without its
recipe or under another's (`ecu/test_flash_m59.py`).

**The tools at 860 rpm** (*checked* 14/12, the code read): every
standing-idle window takes 860 — `idledips.py`'s lowest bands 700–900
and 600–900 rpm, `cylscan.py` 550–1,150 (its resting throttle from
700–900), `livewatch.py`, `misfshare.py` and `weakcontext.py`
600–1,000 — and the converter's idle gate is standstill and the pedal
at rest, no engine speed ([`src/config.h`](https://github.com/PoJD/canfuel/blob/main/src/config.h), *The idle gate*). **What does
not carry over is every figure in rpm** (*reasoned*: a weak stroke's
dip is about 1/speed): `IdleHealth` and the grade, the slow swing and
the common part, 3's weak strokes and the cylinder shares
(`STROKE_RPM`) all read about a tenth lower at 860 for **the same
engine**. Decision: no tool is rescaled; an image at 860 is read on
the figures that are not rpm, and the rpm figures only with that tenth
taken back, never as an improvement.

**`ecu7` read** (14/12, `74`; `open.md` S1, *`74`, the steep spark,
read*): as predicted the spark's gain −0.33° a rpm, the slow swing
2.71 rpm rms, the lowest of 45 (in its noise); **but the swing moved
up in frequency** — 2–3.5 Hz half again to nearly twice the
original's, 3's weak strokes 43 per 1000 and the others' 9.8, both the
most of 46; **the owner felt it "rocking really unpleasantly"**. **So
`steep.bin` does not stay**; since then the 2–3.5 Hz band is read
beside the slow swing. The prediction as it stood: canfuel's [`76487c5:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/76487c5/docs/engine-health/plan.md).

**`ecu8` read** (14/12 evening, `75`; `open.md` S1, *`75`, the idle at
860 rpm, read*): `--expect rpm+ air+ fuel_lh+ advance= spark_gain=
--before 73 --record "ecu8 idle 860"`: the idle 878 rpm, the air 4.02
g/s and the fuel 1.50 l/h up; **against: the advance −6.1°**, 1.7°
under `stagez-10.bin`'s; with the tenth taken back the slow swing, the
2–3 Hz band and the common part read as `73`'s; **the seat "about the
same as `73`"** — **the flywheel was not the lever**; the coolant
101.9 °C and the oil 106 °C at the stop, the highest of 47. **The
proposal was `stagez-10.bin` back; the owner chose `ecu9`** (*Which
image stays*). The prediction as it stood: canfuel's [`f2665c6:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/f2665c6/docs/engine-health/plan.md).

## `calm1` — why, and how it is read

**Asked by the owner** (11/12, after two short gentle drives that read
the display's roughest idles). It is the test `open.md` S1, *After the
pulls and after a calm drive*, names as the one that would tell: on
`66` the stop after twenty pulls sat in 3's swell and the stop after
five calm minutes on 3's floor, while nineteen long stops say the high
revs before a stop predict nothing (t −1.3).

**Decided here**: the drive runs **until the oil reads 85 °C** (0x606's
warm gate, `HIST_WARM_OIL_C100`), however long that takes gently, so
the stop is a warm stop like the nineteen it is set against. **001 in
place of 020 or 004**: 001 reads the lambda controller beside 3's weak
strokes (*The lambda controller's swing*). **On Stage Z's map since
12/12**: `67`'s stop after four pulls had no swell at all (`open.md`
S1, *On Stage Z*), so `calm1` is read against `67` as well.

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

**Read on Stage Z's map** (since 12/12, `ecu2`; *decision* of 11/12):
a repair read after Stage Z is read with the captures after `ecu2` as
its baseline, or on the original written back before it.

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

## Misfire detection's load gate — why, and how it is read

**Read 17/12 on `gate` (`86`), the first of the two drives**
(`open.md` S3, *`gate`*): recognition on through 100 % of both stops;
the new band 9 rises over 464 s with 1 unmatched on the bus, and 15
over 550 s with none; the shared band 17 and 19 rises, 4 and 3
unmatched. Not "goes back"; the next captured drive is the second.
**Read 18/12 on `wot3b` (`88`), the second** (`open.md` S3): the
stop's 38 minutes, recognition on 100 %; the new band 20 rises over
1,134 s, 4 unmatched; the shared band 18 over 1,065 s, 3 unmatched —
1.06 against 1.01 a minute. Three or more unmatched, but not at twice
the shared band's rate, and not on both drives: **the gate stays**.

*The code*: `ecu/README.md`, *Misfire detection* (checked in the cloud
17/12, address by address).

- **Why 014 read zero all of `image`'s first drive**: a write forgets
  the crank wheel's adaptation, and until its first band is learnt
  again (the overrun fuel cut, 1,520–2,520 rpm, engine speed falling
  slowly) the idle's roughness threshold is 10 where it is 4 to 5 — a
  dead cylinder reads about 7, so **the cut of 4 that night stored no
  P0300/P0304**.
- **The load gate**: detection counts only with `A6` at or above 30
  at 800 rpm, 32 at 1,000 (the curve at `0x9376`). **It is the spark 8
  steps earlier** that put the idle under it, with its tenth less
  charge (not the throttle model's fit, which moved only the scale
  014.2 shows `A6` on): recognition was on for 98–100 % of every warm
  stop before, 31 % of `72`'s, 43, 56 and 74 % of `81`'s, `82`'s and
  `85`'s.
- **The change**: 30 and 32 → **26** — about 17 % on today's 014.2,
  under `85`'s lowest idle minute (17.6 %). Nothing the engine does
  is changed.
- **Expected** (`--expect cover014+`, with the image that carries it):
  014.4 `aktivováno` through 95 % or more of a warm stop in the
  everyday state (`85` 74 %). **014's rate is then read per minute of
  recognition and not scored against the +8 images** — they counted
  only the stop's stronger part, so more counts are expected from the
  wider window alone; against the images before the spark (98–100 %
  recognition) it reads as it stands.
- **The learnt wheel is read off 204.1's fifth digit from the right**
  (the audit's A011.5: the test at `0x125D4` is bit 0 of `C012`, and
  204.1 shows `C012` shifted four places with `C013`'s low four digits
  beside it — those flicker and are no band). On `85`'s way home **the
  band's digit first stood at 441.8 s, `00010001`** — about 4,989 s of
  the capture. **So the wheel is checked before the scored stop, not
  after it**: Part 1 logs 204 through the relearning and goes on only
  with the digit standing, the engine not switched off before the stop
  is over. Without that reading the stop's recognition cover and the
  bus' figures are read, and 014's rate and 014 by cylinder are left
  out. *Not known*: whether a restart loses a learnt band; the
  instruction does not lean on it.
- **When the gate goes back — by exposure over two drives, never on
  one count** (A011.5). **That happens on the old gate too**: on
  `85`'s stop at home, the wheel learnt, 014 rose with recognition on
  at a load of 22.6 → 21.1 % where the weakest stroke read −10.3 rpm,
  over the −12 that makes a weak stroke (`cylscan.py --vcds`). So each
  stop's rises are split by 014.2 of the sample before them — **the
  band the new gate lets in** (from about 17 % to under 19.5 % on
  today's scale) **and the band both gates count** (19.5 % and over) —
  and for each band are given the seconds of recognition, the rises,
  and the rises with no weak stroke on the bus. **The gate goes back**
  only if on each of two drives the new band holds three or more rises
  with no weak stroke and their rate a minute of recognition is over
  twice the shared band's. A rise the bus cannot match says nothing by
  itself about a false count (a decision, his to change).
## The spark at the top — why, how it is built and how it is read

**Where this section ends, 17/12 evening**: `wot3` — the top capped
at 29°, the row at 5,000 rpm two steps back — written before the
drive home and **read on it: one knock in 212 s of full throttle,
nothing steps, `wot3` stays** (*`wot3` read*, below).

**Read again 17/12 night, at the owner's objection: the corner stays
for the drive home, and "back by half" is withdrawn.** *The owner*:
the car pulled to the top, nothing heard; the retard up there was
always seen, on the original map too; spark out of the band above
6,000 rpm at most, not the whole corner. Checked three ways (`open.md`
S4, *By events*):

- **In the code** (`ecu/README.md`, *Knock control*): one knock is one
  step on its field — 3.0 °CA from 5,000 rpm, 4.5 at 2,520–5,000 —
  given back 0.75 °CA about every two seconds; a log of three groups
  shows one knock in four to six samples, so **the rule's "more than
  half of the samples" counted the decay** (18 of 20 samples above
  6,000 rpm were three pulls with one or two knocks each), and **both
  readings of 6.0 °CA were transients** (the first full-throttle
  sample after an upshift; a launch from a standing idle after the
  32-minute warm stop).
- **By events** (`tools/knockscan.py`, a rise between two samples at
  full throttle), 183 s on `gate`: 3,000–4,700 rpm none in 41 s;
  4,700–5,300 nine in 53 s, three of them tip-ins; 5,300–5,900 **two
  in 64 s**; **5,900 and over twelve in 25 s, nine of them field 2's,
  in five of the six pulls carried there**, the first at 5,980–6,220
  rpm with 003.4 at 30–34.5°.
- **Against the original map** (every 020 log since 21/10): from 5,900
  rpm 0–7.4 rises a 10 s by day (4.5–7.4 on 12/11–1/12) against
  `gate`'s 4.8; at 5,300–5,900 rpm 0–4.9 against 0.3. **The image
  knocks no more than the factory's map did, and less below 5,900
  rpm**; its own is field 2 in every pull to the top, about 130 rpm
  sooner.

**020's fields are named as fields here**: by the code they are
cylinders 1, 3, 4, 2 (`open.md` S4, *Which cylinder a field is* —
the code over the label at the owner's word, 17/12 night, no check
on the car); the older text below says "cylinder n" for field n.

**The aim, in the owner's words** (17/12 night): the ECU is made
right for **this car on this petrol** — the car is the yardstick, not
the original map; where the original knocked, the spark goes under
it. **Above about 6,000 rpm at full throttle the engine does not
sound quite healthy to him** (probably pinking, sounding different at
those revs; `open.md` S4, S8). **His third word**: which cylinder
knocks does not matter — **no knock anywhere, and the whole range of
engine speed made right**, consumption as well as power. So the
fields' order is not checked on the car and the map is read cell by
cell (*The whole map by cell*).

**`wot2` — never written, `wot3` below holds it** (`ecu/m59img.py`,
`WOT2_STEPS`; `fuel34b-adv8-swing6-throttle-gate-wot2`, SHA-256
`5ddb00cf…87f1`; eight cells apart from the image then in the ECU):
- **The cells**: the rows at 6,200 and 6,520 rpm **capped at 68
  (29.0°)** — 6,200 rpm 75 / 73 / 71 → 68 on load 110 / 120 / 130
  (the original's 68 on 140 put back); 6,520 rpm 79 / 76 / 74 / 71 →
  68 on 110–140. **Under the original by 5.25 / 3.75 / 2.25° at 6,200
  rpm and 8.25 / 6.0 / 4.5 / 2.25° at 6,520.** The rows at 4,600,
  5,000 and 5,600 rpm untouched.
- **Why 29°**: every first rise of field 2 at the top, on `gate` and
  on the original map, stands in a sample with 003.4 at 30° or over
  (a 0.9 s sample is about 3° of the map's climb: the knock at
  27–31°); at 5,300–5,900 rpm, at 25.4–28.3°, two rises in 64 s. So
  the line climbs from about 27.8° at 5,600 rpm to 29° at 6,200 and
  stays: about −2.5° at 5,900, −3.4 at 6,000, −5 at 6,200 against the
  image then in the ECU.
- **What it costs** (*general*): above 6,000 rpm a few per cent of
  torque, past the power peak (5,200 rpm), where a pull gains nothing
  over an upshift at 6,000.
- **It is also the test of what the sound and the rises are**: real
  knock goes when the spark goes; a noise the sensor takes for knock
  (the valve gear) does not.
- **The rule for the rows to 5,600 rpm** (*proposed*, on the aim;
  applied to `gate` alone for `wot3`, at his word, and from then on to
  the drives on an image pooled): **knocks** as `knockscan.py --cells`
  tells them (a rise the next sample holds; values put back and
  re-entries left out), all four fields, a 10 s of full throttle,
  **each row on its own stretch — the row at 4,600 rpm on 4,300–4,800
  rpm, the row at 5,000 on 4,800–5,300, the row at 5,600 on
  5,300–5,900: over 0.3 a 10 s one step (0.75°) out of the row's cells
  on load 120–150, over 0.6 two, over 1.2 three, over 2.4 four; at 0.3
  or under nothing, and no step is added.** A knock rate about halves
  with each step (*general*; a decision, checked by the drive after);
  0.3 is one knock in a drive's half-minute on a row. A stretch with
  under 40 s of full throttle is not judged. `gate` reads **none in 18
  s, 1.0 in 50 s (five knocks on fields 1, 2 and 4) and 0.3 in 66 s**:
  so **the row at 5,000 rpm gives back two of its steps** (+2 +4 +4 +2
  becomes 0 +2 +2 0; `wot3`).

**`wot3` — the rule applied on `gate` alone, written before the
drive home** (*the owner*, 17/12 night: write the map made right over
the whole range now; no knock sensor test, no check of the order — the
code over the label. `ecu/m59img.py`, `WOT3_STEPS`;
`fuel34b-adv8-swing6-throttle-gate-wot3`, SHA-256 `69cc4028…8707`;
twelve cells apart from `gate-wot`):
- **The cells**: `wot2`'s eight at the top, and **the row at 5,000
  rpm at 63 / 62 / 60 / 57 on load 120–150** — the original's 63 / 60
  / 58 / 57 with +2 on 130 and 140, where `gate-wot` has 65 / 64 / 62
  / 59: **1.5° out of each**. The rows at 4,600 rpm (no knock in 18 s)
  and 5,600 rpm (0.3 a 10 s) stay; nothing added anywhere.
- **What is given up**: the second drive on `gate-wot` — the rule was
  to pool both; at 5,000–5,300 rpm half of what the corner gave S8
  goes back.
- **The drives before the fit say the row knocked before the corner**
  (*the owner's question*, 17/12 night): at 4,800–5,300 rpm and full
  throttle the six earlier logs with 020 and 003 hold 95 s and **ten
  knocks, all on field 4 (cylinder 2), 1.0 a 10 s, at 22.5° on four of
  them** — the original's spark, 2.3° under `gate`'s (`open.md` S4,
  *The row at 5,000 rpm before the fit*); `gate`: field 4 three in 49
  s, fields 1 and 2 one each. Not pooled into the rule (the fit changed
  the load and the mixture; under 4,800 rpm the knock fell sixfold
  with it). **Two steps back take out what the corner added (the
  knocks on cylinders 1 and 3); cylinder 2's knock on this row is
  older than the corner and is likely to stay.**
- **Predicted, before the write** (*reasoned*): `changecheck.py check
  NN --expect d2= d1= cover014= fuel_lh= rpm= advance= air= --before
  86 --record wot3` — the fuel, the gate and the idle untouched.
  **The spark**: 003.4 at full throttle about **22.6 / 23.9 / 26.8°
  at 4,500–5,000 / 5,000–5,500 / 5,500–6,000 rpm** (`gate` 23.3 /
  24.8 / 27.8; each within 0.7°) and **at or under 29° from 6,000
  rpm** (`gate` 33.0). **020 by `--cells`, knocks a 10 s of full
  throttle**: 4,800–5,300 rpm **fields 1, 2 and 3 silent, field 4
  between 0.4 and 1.0** (`gate` 0.6 on field 4 and 1.0 on all four;
  before the fit 1.0 on field 4); 5,300–5,900 rpm 0.5 or under (0.3);
  **from 5,900 rpm under 1** (`gate` 4.4), field 2 in one of the three
  pulls carried there at most; 4,300–4,800 rpm none; **under 4,800 rpm
  with the control awake two knocks or fewer in the drive** (`gate`
  one in 13 min; five or more a 10 min, as before the fit, and the
  autumn's knock is back); **no knock under 3,800 rpm at full
  throttle** in the pulls from 1,500 rpm (`gate` none in 38 s, before
  the fit five in 220 s). **Against it**: from 5,900 rpm still over
  2.5 a 10 s at 29° — then it is not the spark's knock: the cap goes
  back to the map's own and the noise is looked for at the engine (the
  valve gear, the sensor); 4,800–5,300 rpm still over 0.3 on a stretch
  of 40 s or more — by the rule the row at 5,000 rpm goes further
  down, one step over 0.3 and two over 0.6, **under the original's on
  load 130–150 if need be** (his aim is no knock, not the original
  map), and the row at 4,600 is looked at; a knock on field 1 or 2
  there again and the corner's last two steps go as well. **His ear**:
  the sound above 6,000 rpm, said after each of the three pulls carried
  there — gone with the knock, and it was knock he heard. **006.3, the
  intake air, at each pull**: a pull made in air well above the
  others' is said apart.
- **The next step is by the same rule**: a row's stretch over 0.3
  a 10 s gives a step, a stretch with under 40 s over this drive is
  not judged, and no step is added before two drives in air of
  20 °C or over.

**`wot3` read** (`87`, 17/12 evening, the drive home; `open.md` S4,
*`wot3` read*; 52 minutes of 020 beside 003 on two logs, nineteen
pulls, all high; the intake air 9–32 °C, 9 °C in the pulls to the
top):
- **The knock, by `--cells`, a 10 s of full throttle**: 4,800–5,300
  rpm **none in 38 s** (met, field 4 better); 5,300–5,900 rpm **0.2**
  (one knock, field 2 at 5,860 rpm, in 47 s; met); **from 5,900 rpm
  none in 31 s over eight pulls** (met); 4,300–4,800 none (met); under
  4,800 rpm with the control awake **two knocks in the drive** (field 1
  at 1,500 rpm, field 3 at 2,940; met); none under 3,800 rpm at full
  throttle in 58 s (met). **The "against it" did not happen**: the top
  went quiet when the spark went, so what 020 counted there was knock
  (*reasoned*).
- **The spark, 003.4 at full throttle**: 21.2 / 24.3 / 27.6 / 30.3°
  at 4,500–5,000 / –5,500 / –6,000 rpm and over (forecast 22.6 / 23.9
  / 26.8 / 29 or under, each within 0.7°): **met at 5,000–5,500 only**
  — 1.4° under at 4,500–5,000, 0.8° over at 5,500–6,000, and **flat at
  30.75° from 6,200 rpm**, 1.75° over the cap's 29.0 by `ecu/README.md`'s
  rule; the cap's shape is there. **Its level is the code's**
  (`ecu/README.md`, *What 003.4 is, by the code*): the ECU adds a curve
  on engine speed to the map, 3 steps from 6,000 rpm, that the rule's
  −22.0° averages away; 0.75 × (68 + 33 − 60) is 30.75°, every sample
  there to the step. The forecast's 29 was the rule's error, not the
  car's; the knock is gone at the angle the engine ran. 29.25° would be
  cells of 66 — the owner's to set only if he wants it.
- **By the rule nothing steps**: no row's stretch is over 0.3 a 10 s
  (the row at 5,000 rpm's 38 s is under the 40 s judged, and quiet);
  **`wot3` stays**, and a step is added nowhere before two drives in
  air of 20 °C or over (Part 1, *Next*).
- **His ear** (*the owner*, 17/12 evening): the pull cleaner, a hair
  less power about 5,500 rpm, the same above; the sound above 6,000
  rpm probably the engine's general noise at those revs, and S8 closed
  at his word (`refuted.md` D3). **The limiter**: 3rd held there 4.6 s
  at 6,220–6,340 rpm, 020 at zero on every field, 003.4 30.8°. The
  torque the acceleration needs over b7's 0.97, median of fifteen
  pulls (`gate` 0.90; `drivescan.py --pulls`).
- **The idle, untouched by the image**: `changecheck.py check 87
  --expect d2= d1= cover014= fuel_lh= rpm= advance= air= --before 86
  --record wot3` — all seven as predicted, on a five-minute stop (the
  25 minutes came with `88`, *`wot3b` read* below).
- **032 read 0 / 0 before the write** although `86` had ended at
  −5.5 / +8.6: the black cable had been in with the ignition on, the
  ECU in boot mode (*reasoned*, not proven); so the protocol's reading
  before a write comes before the cable goes in (Part 1, *The protocol
  after every change*, step 1).

**`wot3b` read** (`88`, 18/12 night, about 1 °C outside; `open.md` S4,
*`wot3b` read*; 62 minutes of 020 beside 003, twelve pulls, all high;
no 006 in the log, so the intake air is not read — the outside air
about 8 °C under `87`'s):
- **The knock, by `--cells`, a 10 s of full throttle**: 4,800–5,300
  rpm **two knocks on field 4 in 57 s, 0.35** (4.5 °CA each at
  4,960–5,000 rpm; one more rise there a value put back); 5,300–5,900
  **0.15** (one, field 4, 3.0 °CA at 5,360); **from 5,900 rpm none in
  34 s over eight pulls**; none under 4,800 at full throttle; two
  knocks under 4,800 rpm with the control awake (field 3 cold, and
  field 4's 6.0 °CA at 2,320 rpm on a part-throttle tip-in off a
  lugging engine, `A6` 54 — not the pull *the owner* took it for).
  Against `wot3`'s own forecast (field 4 at 0.4–1.0 on the row at
  5,000 rpm, the rest silent) every figure is met or better.
- **The row at 5,000 rpm against the rule** ("a row's stretch of 40 s
  or more over 0.3 a 10 s gives a step"): **on this drive alone 0.35 —
  over by a single knock** (one fewer and it reads 0.18); **pooled over
  `wot3`'s two drives 2 in 95 s, 0.21 — under**. The rule did not say
  whether a drive is judged alone or the image's drives together (on
  `gate-wot` it was to pool both).
- **The cloud's view** (*reasoned*; the owner decides): **no write for
  this alone.** The knock on this row is cylinder 2's, older than the
  corner (1.0 a 10 s on the original's spark, 0.6 on `gate`), and it
  is now a third of that; the control takes 4.5 °CA from one cylinder
  for about eight seconds and gives it back. A write resets every
  adaptation — the crank wheel, 014's counting, 032 — for 0.75 °CA on
  one row. **If he wants the row quiet** (his aim: no knock anywhere),
  the step is one (0.75 °CA) at 5,000 rpm on load 130–150, carried in
  the next image written for any other reason; the rule's next reading
  is the 20 °C drive.
- **Decided: the row stays as it is** (*the owner*, 18/12 night); the
  20 °C drive reads it by the same rule, and **if it shows more knock,
  a new image then**.
- **The spark, 003.4 at full throttle**: 22.2 / 24.0 / 27.8 / 30.0° at
  4,500–5,000 / –5,500 / –6,000 rpm and over (`87` 21.2 / 24.3 / 27.6 /
  30.3).
- **The idle**: `changecheck.py check 88 --before 87` (no change, no
  `--expect`): nothing outside its range; the grade 40, 3 on its floor
  all 38 minutes, `longest unbroken floor` moved, better.

**Which cylinder a field is — an unplugged injector cannot show it**
(*measured* 17/12 night on the three logs with 026 beside 003): 026's
four levels follow engine speed and **not the charge** — at
2,000–2,500 rpm 3.0 / 1.4 / 1.6 / 3.4 at 5 g/s against 2.6 / 1.3 / 1.5
/ 3.1 at 19 g/s on 25/9, the same on 9/10 and in neutral — so a dead
cylinder reads as a live one (`refuted.md` B2), and 020 needs load.
**What would show it** (not in Part 1): one knock sensor's plug off,
the warm engine at about 2,500 rpm in neutral for half a minute with
VCDS 026 — its two fields fall to the floor and P0327 or P0332 is
stored; by the code G61 (cylinders 1–2) takes fields 1 and 4 and
stores P0327, by the label fields 1 and 2. **Not done, at his word**
(17/12 night): one spark map serves all four, and **the code is
trusted over the label**; the documents name the fields' cylinders by
the code (1, 3, 4, 2).

**The whole map by cell — his aim read over every speed and load**
(*measured* 17/12 night, `tools/knockscan.py --cells`; the table is
`open.md` S4, *The whole map by cell*). Each pair of 020 samples goes
to a cell of engine speed by the map's load `A6` (from 003's air: `A6`
= 8.0 × g/s / rpm × 1000); **a rise is a knock only when the control
was awake before it and the next sample still holds it**; a value gone
by the next sample is a stored retard put back (`ecu/README.md`,
*Knock control*).
- **On `gate-wot`** (`gate`, 110 min): **under 4,800 rpm, 13.1
  minutes with the control awake, one knock**; at full throttle none
  on the rows at 4,000 and 4,600 rpm (19 s and 18 s), **1.0 a 10 s on
  the row at 5,000 rpm** (50 s), 0.3 on the row at 5,600 (66 s), **4.4
  from 5,900 rpm** (27 s, field 2 nine of twelve).
- **Before the fit** (seven logs, 163 min): under 4,800 rpm above the
  gate **5.4 knocks a 10 min**, field 4 eleven of sixteen — the low and
  middle speeds stood on this car's knock limit, at the spark the map
  still holds there (*reasoned*); `gate`'s quiet is the cool air's and
  the repairs', not a spark that could bear more.
- **So, for "the whole range"** (*reasoned*): **out** — the top and
  the row at 5,000 rpm, both in `wot3`; **nothing added anywhere** —
  where the control listens the map is at this car's limit less a step
  or two in winter air and on it in warm air, and best torque lies
  beyond the knock limit there on any petrol this engine is sold for
  (*general*), so "no knock" and "best consumption" are one line: a
  step under the limit; **under `A6` 50 untouched** — the control is
  deaf there, a 95 RON map stands on best torque at light load
  (*general*), and no reading on the car shows half a per cent of
  consumption from a degree.
- **What would let a step be added later**: two captured drives in
  air of 20 °C or over with no knock in a cell of `A6` 90 and over —
  then one step there, read on the next drive; Part 1's drive at
  20 °C is the first of them.
- **The drive's part**: its first three pulls start from about 1,500
  rpm, so the full-throttle line is read from the bottom.

**Other changes to the ECU, thought through at the owner's question —
none proposed for the next image** (*reasoned*, 17/12 night):
- **The knock step at 2,520–5,000 rpm** (4.5 °CA where the top takes
  3.0; four bytes at `0xA1C5`): not changed — with the map under the
  knock limit the size of the answer no longer matters; the thresholds
  are left alone.
- **The mixture at full throttle**: not without a wideband probe.
- **The spark at part load**: nothing to add; a step out of a cell
  under 4,800 rpm only if a drive shows two or more knocks in one cell.
- **The idle**: nothing further (*the owner*: it probably cannot be
  moved more); the fuel factor, the swing and the gate stay.

**`gate` as first read, 17/12** (its conclusion replaced above): 003.4
by band 23.3 / 24.8 / 27.8 / 33.0° (predicted 24.0 / 25.5 / 27.3 /
33.8, less the retard); above 6,000 rpm field 2 retarding in 18 of 20
samples, 6.0 °CA twice. The half-corner image that followed is not
built (*the owner*, 17/12 night).

*The owner*, 17/12: `85`'s pulls felt less willing above about 5,000
rpm — did the fit take fuel away under load? **Read** (`open.md` S8;
H23, *The pulls after the fit*; `ecu/README.md`, *Full throttle on the
fitted model*): no — the most fuel a stroke and the richest probe of
any drive; the torque by the acceleration as `alt2`'s and `alt3`'s,
0–5 % under `81`'s above 5,000 rpm, inside the method's spread; **the
spark 3.5–5° later at 4,500–6,000 rpm than on the days with the load
on the cap**, because the map is now read at the load the engine has.
The part-load cell is lower because the cap no longer clips the load
at a half-open throttle (`lambda-adaptation.md`).

**His order, 17/12 evening**: the spark at the top back towards what
it was, "or a little more", set by what this engine's knock control
has said, not by a figure from elsewhere — the corner of `gate-wot`,
since cut to `wot3` (above).

**What 020 has said** (`open.md` S4, eight drives): field 4 retards at
3,000–4,700 rpm on every drive, whatever the spark; above 5,300 rpm
the four drives on the capped load's extra advance read 1.7–8.7 °CA
summed (4 in 45–96 % of the samples, 2 in about half), the four on the
map's own spark 0.0–1.4 — **at the knock limit above 5,300 rpm on 4
and 2, clear of it on 1 and 3**, near λ 1; the fitted load runs open
and rich (033.2 0.865 V on `85`), which knocks later (*general*).

**The cells** (`m59img.WOT_STEPS`, `gate-wot`'s corner, under `wot3`;
the main spark map `0x0B72C`, engine speed × load `A6`, 0.75° a step)
— **as moved 17/12 night on the owner's word, before the write: each
row's steps on the columns its own pulls read** (*The load the pulls
stand at*, below):

| rpm row | load 110 | 120 | 130 | 140 | 150 |
|---|---|---|---|---|---|
| 4,600 | 65 | 62 → 63 | 59 → 61 | 57 → 59 | 56 |
| 5,000 | 66 | 63 → 65 | 60 → 64 | 58 → 62 | 57 → 59 |
| 5,600 | 69 | 66 → 68 | 62 → 66 | 59 → 63 | 58 → 60 |
| 6,200 | 75 → 76 | 73 → 75 | 71 → 73 | 68 → 69 | 65 |
| 6,520 | 79 → 80 | 76 → 78 | 74 → 76 | 71 → 72 | 68 |

Nineteen cells, at most four steps (3°); `wot3` replaces the rows at
5,000, 6,200 and 6,520 rpm (above). **Why by row**: `85`'s pulls stand
at `A6` 138–143 at 4,500–5,000 rpm, 135–139 at 5,000–5,500, 127–135 at
5,500–6,000 and **117–125 above 6,000** (10th to 90th percentile), so
the rows to 5,600 rpm sit one column right of the two above. **Left
alone**: the rows under 4,600 rpm (4's retard at 3,000–4,700 on every
drive); the cell at 4,600 rpm and load 150 (what the pulls read at
4,000–4,500, `A6` 141–147, S4's band); the columns from 160, which no
pull reaches. Every row still falls with load. (*As first built*,
never written: all rows on 110–140, `f9f57f23…d5fc`.)

**The load the pulls stand at, and what the cells give there**
(the audit's A011.2, accepted; `audit-responses.md`). The map's load
axis is `A6` (axis type 166, the register's address); **`85`'s pulls
stand at `A6` 140 at 4,500–5,000 rpm, 137 at 5,000–5,500, 132 at
5,500–6,000 and 121 above 6,000** — rebuilt two ways that agree to 2:
from 003's air a stroke (`altfactor.a6_of`; 518 / 505 / 486 / 447 mg)
and from 014.2 × the cap's map × the factor. **And 003.4 at full
throttle is this map and nothing else**: on `85` 0.75 × the map at
(engine speed, `A6`) less 22.0°, to 0.63° rms over 362 samples from
3,000 rpm; the second map the code can blend in (`0x0B986`, slot
`0x0448`, weight `D08D`, `0x20F99`–`0x20FD4`) carries no weight there
(fitted share −0.01 on `85`, within ±0.1 on `alt2`, `alt3` and 10/12's
two logs), nor the three-by-three map of slot `0x0454` (branch at
`0x20F85`). **What the cells give at the pulls' loads** (each 003
sample at 80° or more, new map less old):

| rpm | samples | `A6` | 003.4 on `85` | as first built | **as moved** | meant |
|---|---|---|---|---|---|---|
| 4,000–4,500 | 19 | 144.5 | 18.8° | +0.1° | **+0.25°** (0–0.75) | — |
| 4,500–5,000 | 113 | 140.4 | 21.8° | +1.1° (0.3–2.9) | **+2.25°** (0.7–2.9) | +2.2° |
| 5,000–5,500 | 133 | 136.9 | 22.5° | +2.0° (1.5–2.4) | **+3.0°** (every sample) | +3.0° |
| 5,500–6,000 | 60 | 131.8 | 24.4° | +2.4° (2.1–2.8) | **+2.9°** (1.8–3.0) | +3.0° |
| above 6,000 | 27 | 121.3 | 32.3° | +1.6° (1.2–2.0) | **+1.5°** (1.2–1.75) | +1.5° |

As moved, the image gives what was meant — **`81`'s spark to 5,500
rpm and 2° under it above**, 3° at most; the audit's request (not to
raise the cells) declined with *the owner's* word, 17/12 night,
before the write (`audit-responses.md`, A011.2). **The cost, said
then**: the spark that stood at the knock limit on 4 and 2 above 5,300
rpm on the capped days, on a richer mixture with no 020 read, in the
image that takes 1's fuel factor away; no cautious half left.

**Predicted before the write — for the corner as moved, 17/12 night**
(003.4 at full throttle against 0.75 × the new map at its speed and
`A6` less 22.0°, the difference being the knock control's): the
bands' medians, at `85`'s loads, **21.8 → 24.0°, 22.5 → 25.5°, 24.4 →
27.3°, 32.3 → 33.8°**, each within a step (0.75°) and less the
retard; at 4,000–4,500 rpm 18.8 → 19.1°, under 4,000 unmoved. **020,
by the bus' throttle**, above 4,700 rpm: 4 retarding in a third to a
half of the samples, 2 in under a third, 3 in under a tenth, **1 in
under a fifth**; the four's mean retard summed **1.5–5 °CA**. **The
pulls** by the acceleration 2–3 % over `85`'s above 5,000 rpm
(*general*: about 1 % of torque a degree) — **under what the bus can
tell apart**, said as it reads; `wot_b7` and the air a stroke unmoved.
(Read on `gate`: *`gate` as first read*, above.)

**Cylinder 1 at full load — the mask reaches there** (A011.3,
accepted). The factor's map is the factory's above the idle's two
rows: its last row, 4,000 rpm, held above it, reads 132 at load 110
and 130 — 3.1 % — and the pulls stand past its last column. The image
gives that to 1, 3 and 4 (the original to 1 and 4); **mask `06` takes
it from 1: about 3.0 % less fuel on cylinder 1 at full load, if the
factor runs there** — only with bit 6 of `7B` set and bit 2 of `88`
clear (`0x1F08A`), *not known* what those are. **Known**: 1 ran
without it on `76` (mask `02`, eight pulls, the load on the cap) and
`78` (mask `06`, six pulls), no 020 on either; the full-load mixture
on the fitted model is open loop and rich (033.2 0.865 V). A retard on
1 from the spark's corner and one from 1's leaner mixture come
together; **the audit recommends the fuel split and the gate first and
the spark's corner later, for that reason; the owner keeps both in
this image** (17/12 night, with that known). So 1 is read by name on
020, and a retard on 1 is answered as the rule says whichever made it.

**The rule as written before the write** (amended 17/12 night, A011.3,
A011.4). **Withdrawn as a trigger 17/12 night, after `gate`** (*the
owner*): its shares of samples count a knock's decay, so its "stays"
and "back by half" decide nothing any more; 020 is read by events and
by cell (*`wot3`*, above). As it stood:
- **The samples**: every 020 sample set on the bus by its own time
  (each part of a log by its own offset, `cylscan.align`; `85`'s two
  parts 143.4 and 1,825.1 s), kept where the bus' throttle is on the
  floor (`drivescan.PULL_THROTTLE`) and engine speed above 4,700 rpm —
  **not 014.2 at 80 % or over** (on the fitted model the load field
  reads 79–84 % through a pull; that filter drops 99 of `85`'s 290
  samples). A sample with no bus frame within 0.2 s is unpaired and
  said.
- **Said for every drive**, by pull and by band (4,700–5,300,
  5,300–6,000, above 6,000 rpm), for each cylinder: the samples, the
  share that retard, the largest retard, the longest run on end, the
  pulls it retards in.
- **Read at all** only with eight samples or more in each of the first
  two bands, from three pulls or more; **the rows at 6,200 and 6,520
  rpm only by samples above 6,000 rpm**, five or more — else *not
  read*, never passed.
- **Stays** if the summed retard is 5 °CA or under, no cylinder but 4
  retards in more than half of the samples, **no cylinder reaches 12
  °CA**, **no cylinder but 4 reads 6 °CA or over in two samples**, and
  nothing was heard; **a single excursion, a repeat or a missing band
  outranks a low mean**.
- **Goes back by half** (the steps halved) on any of those, or at once
  on pinking heard — and the pulls stop for that drive.
- **Not read**: nothing concluded, no second step, the next captured
  drive logs 020 with its pulls first. **Two captured drives on end
  without a reading and the corner goes back to the map's own.**
- **The second step** — the "little more" — only when two drives have
  read 1.5 °CA or under summed with every band read, and on his word.
- **Whatever it reads, 4's retard below 4,700 rpm is S4's**, not this
  map's, unless it grows against the eight drives of S4's table.

**Fuel and spark, decided apart** (A011.3: the fuel's fall-back
carries the same nineteen cells, so going back to it undoes nothing of
the spark). The warm stop reads the fuel (*`fuel34b`*, "How it is
scored") and the pulls the spark, each picking its own half of the
next image:

| the fuel \ the spark | stays | back by half | not read |
|---|---|---|---|
| **stays** | this image stays | `fuel34b…gate` + half the corner | this image, 020 first on the next drive |
| **against** | `fuel134-adv8-swing6-throttle-gate-wot` (`768c2be3…c1e7`) | `fuel134…gate` + half the corner | `fuel134-adv8-swing6-throttle-gate-wot`, 020 first |
| **undecided** | this image, the stop repeated with a cut | `fuel34b…gate` + half the corner, the stop repeated | this image, both repeated |

The images without the corner exist (`fuel34b-adv8-swing6-throttle-gate`,
`cf9e15fc…a434`; `fuel134-adv8-swing6-throttle-gate`, `9e93476a…35af`).
**17/12 night**: the fuel's row "stays" stands; the spark's columns
went with the rule — no half-corner recipe built; the corner became
`wot3`.

**020 has no bus signal**: the retard is seen only in VCDS, so "020
with the pulls" is in Part 1's steps for every captured drive on this
image; the fault memory is read at every session. **These drives read
on cool air**: 5–10 °C outside in the week of the write (*the owner*,
17/12) — the kindest air for knock (*general*), so clean drives now
say nothing of July. **A decision**: whatever spark stands then, 020
rides with the pulls again on the first captured drive at about 20 °C
outside or over and is read by events against the winter's drives; a
drive on 95 RON is outside what any of these read.

(the full text before 18/12: [plan.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/plan.md))

## After a change — why, and how it is read

**Every change on the car is read by every reading the tools make, not by
`IdleHealth` alone** (*the owner*, 29/11). `tools/changecheck.py` measures
the capture after the change — the idle, cylinder 3 and the others, the
governor on the bus, VCDS at the warm standing idle, 032, the cold start,
the drive off idle and the pulls, the temperatures; about sixty figures —
into `docs/engine-health/captures.csv`, and sets each against **every
capture since 24/9** (*the owner's choice*, 29/11) and the captures
before the last change, in their own drive-to-drive noise.
`docs/engine-health/captures.svg` draws the twelve that read a change
best, the changes marked.

**Why the protocol is fixed**: a figure compares only with the same
figure taken the same way. The 25 minutes because 3's first swell comes
12–24 minutes into a warm stop (`open.md` S1, *The swell's shape*); the
pulls because the air a stroke at full throttle and the torque the
acceleration needs show the meter's two states (H23), with 003 logged
through them; 014 001 003 for 014's misfires, the lambda controller,
the air, the advance and the spark's gain together. **One capture
shows only a change larger than the spread between drives** (the grade
over minutes 2–10 of a long warm stop has run 45–70 since 12/10 with
nothing changed); anything smaller wants a second capture or the
display's days. **The circumstances are figures too** — the stop's
length, the high revs before it, the oil, the tank, whether 032 began
at zero — and **the longest stop is read in two fixed phases**,
minutes 2–10 and 10–25.

**Each change is predicted before it is made**, and the verdict is read
on the prediction (`changecheck.py check NN --expect ... --record
CHANGE`): with some sixty figures one or two shift by chance on any
drive, so a figure nobody predicted is only watched, and counts when a
second drive repeats it. *KEY+* and *KEY-* say which way a hypothesis
moves it, *KEY=* that it should not move, *@H* which hypothesis says
so; each outcome is kept in `docs/engine-health/predictions.csv`, and
`changecheck.py score` gives each hypothesis's record, read when the
ranking is.

- **Done, their predictions and readings kept** in `predictions.csv`
  and `idle-log.md`: Step 1, the belt, the pump and the alternator
  (`63`, 8/12: H0's `common=` and `grade=` met, H24's not shown, H24
  settled); the earth point C (4/12, by hand: 004's gap and 032's idle
  cell not met, `refuted.md` C27); the throttle body's plug (`65`,
  8/12: H0 met, H8's `hunt_rpm-` not shown); **Step 2, the earth
  point's rings** (`66`, 10/12, `--record "Step 2 ECU earth"`: H22's
  `grade=` met, `a032_idle_after+` not met — −3.1, then −6.3 and −5.5,
  in the band; C27 stays settled). **`ecu2`, Stage Z at 4 steps** (`67`,
  12/12, `--record "ecu2 Stage Z 4 steps"`): `advance-` met (0.4°
  against 3.5), `rpm=` met; `air+ throttle+ inj+ fuel_lh+` not shown
  (each 2–5 % up, 055's learnt air −0.98 against −1.04 g/s); the
  cover's `weak3- misf014- swell_share- grade-@H1` not shown, though
  the stop had no swell (`open.md` S1, *On Stage Z*); prediction and
  session: canfuel's [`ca9ab29:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/ca9ab29/docs/engine-health/plan.md),
  *After a change* and *`ecu0`, `ecu1` and `ecu2`*. **`ecu2b`, its
  second drive** (`69`, 13/12, `67`'s `--expect`, `--record "ecu2 Stage
  Z 4 steps, second drive"`): `advance-` and `rpm=` met (0.3°); the
  four of the air not shown (3.22 g/s, 2.93°, 38.0, 1.16 l/h); the
  cover's four not shown — **`67`'s calm stop did not repeat** (a swell
  to −25 % from the fifth minute, then 17 minutes on the floor). The
  text as it stood: canfuel's [`d8cbf35:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/d8cbf35/docs/engine-health/plan.md);
  *Step 2's three drives*, canfuel's [`0f4f552:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/0f4f552/docs/engine-health/plan.md).
- **The spark series** (12–14/12), each image against the one before
  (predictions: canfuel's [`8a72062:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/8a72062/docs/engine-health/plan.md),
  the every-row images' predicted 14/12 in the cloud before
  `changecheck.py` read them; keys and outcomes in `predictions.csv`):
  **`ecu3`, idle rows only** (`70`, on its mechanism only, *decision*):
  `advance-` against (2.8°), the air, throttle, injection and fuel not
  shown, `rpm=` and `common=` met — **the image did not reach the warm
  idle**. **`ecu3c`, 8 later, every row** (`71`): `advance- air+
  throttle+ fuel_lh+ rpm= common=` met, `inj+` and `hunt_rpm-` not
  shown, `floor_d3-@H13` not shown, `floor_d3=@H1` met, `weak3+@H13`
  against. **`ecu5c`, 8 earlier, every row** (`72`): `advance+ air-
  throttle- inj- fuel_lh- rpm= common=` met, `hunt_rpm+` not shown
  (+1.9), `floor_d3+@H13` not shown, `floor_d3=@H1` met, `weak3-@H13`
  not shown. **`ecu6`, 10 later, every row** (`73`): `advance- air+
  throttle+ inj+ fuel_lh+ rpm= hunt_rpm-` met, `common=` against
  (+2.6), `floor_d3-@H13` not shown, `floor_d3=@H1` met, `weak3+@H13`
  not shown. **Read as one curve** (`open.md` S1, *The spark series
  read*): 3's floor −0.13 ± 0.09 points a degree, a slow burn's +0.4
  six errors away (`refuted.md` C37). `ecu3b`, `ecu4` and `ecu5` not
  run.
- **`ecu7`, the steep spark** (`74`, 14/12, `changecheck.py check 74
  --before 58-66 --record "ecu7 steep spark"`): `spark_gain- advance-
  common+ air= fuel_lh= throttle=` met, `hunt_rpm-` not shown (−1.6,
  the lowest of 45), `floor_d3=@H1` against (−9.4 %, −2.6); the fast
  band 2–3.5 Hz up, the seat worse — **not kept** (*`ecu8` — why*,
  *`ecu7` read*; `open.md` S1, *`74`, the steep spark, read*).
- **`ecu8`, the idle at 860 rpm** (`75`, 14/12, `changecheck.py check
  75 --before 73 --record "ecu8 idle 860"`): `rpm+ air+ fuel_lh+
  spark_gain=` met, `advance=` against (−6.1° against −4.4, −4.1); the
  seat and the swings with the tenth back `73`'s — **the flywheel not
  the lever** (*`ecu8` read*; `open.md` S1, *`75`, the idle at 860 rpm,
  read*).
- **`ecu9`, the spark 4 earlier on the original — superseded** (15/12:
  8 earlier on the fuel image instead, *`fuel134-adv8`*; kept for the
  per-degree figures; `advance-4.bin`, every row; *reasoned*, 14/12
  evening, from the spark series as one curve, *Which image stays*, and
  `72`): `changecheck.py check NN --expect advance+ air- inj- fuel_lh-
  throttle- rpm= common= hunt_rpm+ floor_d3=@H1 --before 58-66
  --record "ecu9 advance 4"`. In figures: the advance at the warm stop
  about 6–7° (the original's 2.7–3.5, `72`'s 9.8); the air about
  2.9–3.0 g/s and the fuel 1.03–1.06 l/h (`72` 2.78 and 0.99); the
  throttle 2.1–2.4°; 780 rpm, 797 on the bus (an independent review,
  14/12 night, the same: 6–7°, 2.9–3.0 g/s, 1.02–1.06 l/h, 014 not
  lower). The slow swing about a third of an rpm rms above the
  original's (+0.11 a degree): **likely inside its own spread, so
  `hunt_rpm+` may read "not shown"**; the common part and the grade a
  little finer. 3's floor where it was (`refuted.md` C37). **Cylinder
  by cylinder** (`open.md` S1, *The spark series, cylinder by
  cylinder*): on 3's floor 2 between −1 and +7.5 % and no minute of 4
  under −9 %. **Against it**: the seat calmer than on `72` and no worse
  than on the original — the image that keeps the fuel without the
  unrest; the seat as on `72` — the choice is between the original and
  `stagez-10.bin`.
- **`…-wot3-tel2`, the ECU's own figures on the bus with the engine
  running — read 19/12** (`90`, `91`; `changecheck.py check 91 --expect
  d2= d1= cover014= fuel_lh= rpm= advance= air= --before 87-88 --record
  tel2`): **all seven as predicted** on the nine-minute stop read whole;
  the advance above every capture's (10.2°, a shift of +1.8), and
  against on the stop's first 3.5 minutes alone (*The ECU's own figures
  on the bus*, *`…-tel2` read*). **Stays.**
- **`…-wot3-tel` — written 18/12 night, `89`: not read on its
  `--expect`** (the same seven, `--record tel`): the session was a
  start and 129 s of a cold idle, no warm standing idle, and every one
  of the seven read "not read"; nothing recorded. The frame came with
  the ignition on alone (*The ECU's own figures on the bus*).
- **`fuel34b…gate-wot3` — read 17/12 evening** (`87`;
  `changecheck.py check 87 --expect d2= d1= cover014= fuel_lh= rpm=
  advance= air= --before 86 --record wot3`): all seven as predicted;
  by `--cells` the knock under every forecast figure (none from 5,900
  rpm, 0.2 a 10 s at 5,300–5,900, none at 4,800–5,300); the spark at
  the top flat at 30.75°, not at or under 29° — the cap as the ECU
  computes it, the forecast's rule 1.75° low there (*The spark at the
  top*, *`wot3` read*). **Stays.** *Predicted 17/12 night, before the
  write*: the spark about 1° under `gate`'s to 6,000 rpm and at or
  under 29° above; by `--cells` 0.5 knocks a 10 s or under on the
  rows at 5,000 and 5,600 rpm, under 1 from 5,900 rpm.
- **`fuel34b-adv8-swing6-throttle-gate-wot` — read 17/12** (`86`;
  `changecheck.py check 86 --expect d2+ d1- weak23- weak14+ cover014+
  fuel_lh= rpm= advance= air= --before 85 --record`): `d2+ d1-
  cover014+ fuel_lh= rpm= advance= air=` as predicted, `weak23-
  weak14+` not shown; the fuel **stays**, the spark "back by half" by
  the rule as written and **withdrawn the same night** (the corner
  stayed for the drive home), the gate not back (*`fuel34b`*, *The
  spark at the top*, *Misfire detection's load gate*). Its predictions,
  written before any write: the fuel's, *`fuel34b` — the four cylinders
  by pair*, above (`lambda_sd=` not read, 033 giving way to 020); the
  spark's, *The spark at the top*; the gate's, *Misfire detection's
  load gate*.
- **The image of both — `fuel134-adv8-swing6-throttle`: read 17/12**
  (`85`; `changecheck.py check 85 --expect lambda_sd- weak23- weak3-
  weak14= fuel_lh= rpm= advance= air= wot_b7+ --before 81 --record
  "fuel134-adv8-swing6-throttle"`; `open.md` S1, *`image` read*, H23,
  *`image` read*): `lambda_sd-`, `wot_b7+`, `weak14= fuel_lh= rpm=
  advance= air=` as predicted, `weak23-` and `weak3-` not shown (out of
  one drive's reach). **The swing's gauge: met** — the detrended spread
  **0.78 %** (0.70–0.91 predicted; met at 0.97 or under), the probe
  switching (1,005 crossings), the three minutes of 033 alone 0.78 %,
  peaks +1.02 / −1.04 %. **2 not worse** (−11.7 % against −20.4; no
  P0302; the first 25 minutes −10.8, as `82`'s) — **so the swing's
  cells stay**. **The fit's gauges**: (1) 006.4 −1.6 % at the end —
  **met**; (3) every pull high, the load field 79–84 %, **six
  full-throttle samples at 99.5 %, each the first after the throttle
  reopened on an upshift**, none in a pull's steady part — said as it
  reads; **(2), the factor standing still, is the one gauge still
  open**: its morning's drive was dropped (*the owner*, 17/12 evening),
  so it is read on 006 at the end of the next image's drive and at the
  start and end of the sessions after — met if 006.4 comes back to
  within 5 points of zero after the write's reset and is within 3
  points between a session's start and its end. **Beside them**: 055's
  learnt air up 0.35 g/s by the stop's end and 0.61 by the drive's
  (0.5–0.9 predicted); the cranking 704 ms; no fault but the cut's
  P1240; the plain spread 1.16 % (the lowest of 39); the weak strokes
  3 77 of 11,713, 2 73 of 11,680, 1 and 4 26 of 23,384 — inside the
  spread between `81` and `alt1`; **the tip-ins not read** (no tool;
  *the owner* reports them cleaner); 014 at the stop not read (the
  crank wheel unlearnt, *Misfire detection's load gate*). **The
  prediction as written** (the swing at 6 / 20, *the owner*, 16/12
  night; *reasoned*, before the build; *The throttle model's fit* and
  *A larger step, asked*, above): `changecheck.py check NN --expect
  lambda_sd- weak23- weak3- weak14= fuel_lh= rpm= advance= air=
  wot_b7+ --before 81 --record NAME`. **Each half on its own gauge**
  (*How one image is read*).
  **The fit's**: (1) **006.4 at the drive's end between −10 and
  +5 %** (predicted −6 to +3; it starts at −10.2, the reset value);
  (2) **the factor standing still, on 006.4** (014 006 003): from the
  tenth minute of driving its stable minutes within a band of 0.08
  (`alt1`'s moved 0.63 to 0.90 in one drive); (3) **every pull high**
  (`wot_pulls` all H; `wot_b7+` against `81`'s 160 needs 180.2 on the
  history through `82` — 176.3 through `83`, 172.5 through `84`,
  A010.2; `85` read 192, every pull H) and no paired sample of a pull
  with the load field at 99.5 %, **pull by pull with its samples
  counted** (`altfactor.py` prints 003's own and the unpaired) — a
  pull with no paired sample is not read, never clear. **Met** with
  all three; **not met** if 006.4 ends under −15 % or falls under it
  after the tenth minute — the model still misfits and the half goes
  back; between, said as it reads, and a second drive settles it.
  **The trace rebuilt from 014 and 003 is the factor times the intake
  air's term** (A009.3; at `alt1`'s stop 006.4 −24.2 % while the
  product went 0.705 to 0.752): shown, judges nothing. **Read beside,
  not judged**: 055's learnt air after its relearn (predicted up by
  0.5–0.9 g/s), the cranking time, the phase after a cold start, any
  fault stored, and **the tip-ins** — weak strokes and the injection
  time in the second after the pedal moves to 15–45°, against `81`'s
  and `alt1`'s (the fit's risk is a lean tip-in; S30's crawl flicks
  predicted unmoved).
  **The swing's**: the item below, with two changes for 6 / 20 —
  **the detrended spread predicted at 0.70–0.91 %** where 8 / 28 has
  0.94–1.03, **met at 0.97 % or under**, not met at 1.14 % or over;
  for the three minutes of 033 alone **the jump about 1.0 %**, the
  ramp two fifths lower, the period as it was. **Read, not judged**:
  the plain spread and the share of samples at −1 % or under. 3's
  floor, the weak strokes and 014 at a standing idle are predicted
  unmoved by the fit; **if they move with the swing's gauge unmoved,
  that is the image's, and no proof that the factor reaches the
  misfires** (`../proposals.md`, C4; A009.7). **The three minutes of
  033 alone** carry no engine speed: checked standing on the bus, then
  `swingscan.py shape LOG --standing` (A009.5); never in the 25
  minutes' figure, which is `shape LOG --from S --to S+1500` (`81`:
  1.17 %, 1,150 crossings).
- **`fuel134-adv8-swing`, the lambda controller's smaller swing**
  (*reasoned*, 16/12, before the build; *The lambda loop in the code*,
  above): `changecheck.py check NN --expect lambda_sd- weak23- weak3-
  weak14= fuel_lh= rpm= advance= air= --before 81 --record
  "fuel134-adv8-swing"`. **The mechanism's own figure first** (A008.1,
  accepted): the jump 16 × 28 in place of 16 × 34 — 1.37 % of its
  unity where 1.66 % was — and the ramp a fifth lower, so **the
  detrended spread of 033.1 over the stop's first 1,500 s** (each
  sample less the mean within 5 s of it; before the cut) **about a
  sixth to a fifth under `81`'s 1.17 %: 0.94–0.98 %** — under every
  warm stop on record (1.14–1.38 %; `79` 1.21) and every five-minute
  window of `79` and `81` (1.14–1.25). **Met at 1.05 % or under, not
  met at 1.14 % or over, between the two not shown** (a decision).
  Beside it, not judged: the samples at −1 % or under of the detrended
  value (`81` 384 of 1,669, 23.0 %; `79` 24.7 %), and **033.2 still
  switching** (`81` 1,150 crossings of 0.45 V). **The plain spread,
  `lambda_sd`, is reported apart and decides nothing of the mechanism
  by itself**: it follows the mean's wander (`81`: 3.05 % in minutes
  0–5, 1.23 % in 15–20, the detrended 1.16 and 1.20); a cycle a fifth
  smaller brings 2.22 only to about 2.1, short of the 1.89 its score
  needs. **The period is not read** (0.9 s a sample). **Then the
  claim**: 3's and 2's weak strokes fewer than `81`'s 7.5 a thousand on
  the pair (3: 8.9) — the low band's share down, 3's deep ones (≥ 15
  rpm; `81`: 21) and 2's read apart — with 1 and 4 where they were
  (1.1), and the fuel, the speed, the advance and the air unmoved (0.97
  l/h, 780 rpm, about 8.6°). **`weak3-` and `weak23-` cannot score "as
  predicted" against `81` alone** (A008.2, accepted): with the spread
  of those rates (4.8 and 6.2 a thousand) a move would have to pass
  −4.7 and −9.9, under zero; they stay in the `--expect` and read "not
  shown". **The weak strokes are read as counts**, over the stop's run
  to the cut under the cut's names (`swingscan.py command`), against
  `81`'s: 3 **95 of 10,046** strokes (51 / 31 / 13 in the loop's low,
  middle and high band; deep 35), 2 **51 of 10,041** (18 / 26 / 7;
  deep 14), 1 and 4 20 of 20,071; **one drive of them is a
  description, not a verdict**, and the thresholds are reckoned again
  whenever `captures.csv` gains a row. 032's idle cell and 014 not
  predicted. **Two baselines for the weak strokes, and they disagree**
  (`81`, above; **`alt1`**, the same image, 53 minutes to the cut: 3
  **77 of 20,512** (31 / 32 / 14; deep 23), 2 **81 of 20,526** (24 / 40
  / 17; deep 18), 1 and 4 30 of 41,098 — 3's rate 3.8 a thousand
  against 9.5, 2's 3.9 against 5.1, nothing changed); for the loop's
  spread `81` and `79` and every warm stop before them, not `alt1` (no
  033); a move of the weak strokes inside the spread between drives is
  watched, not counted. **Against it**: the detrended spread unmoved;
  the low band's tail as on `81`; 2 worse.
  **The rule** (*the owner*, 16/12 evening, in answer to A008.1 — "the
  data first; the seat enters only when I say outright that I dislike
  it or that it is much worse; what I feel is secondary and very
  subjective"): **read on the detrended spread, not on `lambda_sd`**.
  **Met (1.05 % or under) and 2 no worse — the image stays** and the
  days read it on the display. **Not met (1.14 % or over) —
  `fuel134-adv8.bin` back**. **Not shown (between) — the image stays
  for one more reading** of the same stop with 033, which decides;
  never a third. **2 worse — `fuel134-adv8.bin` back**, whatever the
  spread. **Worse is** (*the owner's agreement*, 16/12 evening) **2's
  level over the warm stop** (`cylscan.py --minutes`, the cut's names,
  the whole run with the cut's strokes out) **lower than the lower of
  `alt1`'s and `alt2`'s by more than those two differ** — `alt1`'s is
  −13.7 %; **`alt2` had no stop a cut names (nor `alt3`), so `81`'s
  −7.0 % stands in for it** (*a decision*, reckoned 17/12): **worse is
  under −20.4 %** — **or P0302 stored on this drive** where `alt1`
  stored none (read before the cut); 2's weak strokes do not decide
  it. **Beside it, not judged** (A009.6): 2's and 3's level and weak
  strokes over the stop's first 25 minutes (2: `79` −6.7, `80` −8.1,
  `81` −6.6, `82` −10.8 %). A 2 not worse by this rule is not a 2
  shown better. **On the one image** the rule keeps or drops the
  swing's cells (*One image or two*, *How one image is read*). **The
  seat overrides only on his outright word** — he dislikes it or it is
  much worse: then `fuel134-adv8.bin` back, whatever the figures; with
  no such word it is not weighed.
- **Step 3, repair A — the soak of 3's and 4's chambers and inlet
  ports, and the EPR flush**: `--expect floor_d3+@H13 swells_h-@H1
  grade-@H1`, with `common-@H13` if 1 and 2 are soaked too (*Step 3 —
  why*, above).

**Between captures, the display** (*the owner*, 29/11): every drive's
summary (0x606) is photographed into an album of its own and written into
`docs/engine-health/display.csv` by `tools/displaylog.py`; `compare` sets
the drives before a change against the drives after it. Ten drives a side
read a move about three times smaller than one capture; the display has
no phases, no VCDS and no governor, so the capture stays the reading of
what moved, the display how far it holds.
