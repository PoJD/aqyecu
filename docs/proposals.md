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
[`engine-health/open.md`](engine-health/open.md) stays the evidence.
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

## Where the work stands, and what holds it up — 23/12/2026

**The image in the ECU holds the symptom, not the cause**:
`…-air-target-closed-cut-tel8`, release 9, a fuel factor for each cylinder,
the ECU trimming the four
itself at a standing idle (*the owner*, 22/12: left running) with a
target of their own for 1 and 3, the released pedal's spark at the
main map's, and the overrun's fuel cut held to a pedal let go. Its frames
carry what a drive used to need VCDS for, and the converter's 7.0 shows
it and switches the trim. What makes cylinder 3 short is not named (the
ranking: `engine-health/open.md`, *The idle's candidates, ranked*);
release 7 (22/12) took the spark's step out at a light pedal and release 9
(23/12, `116`) the fuel cut at a held one, and with them the jerking there
(S12, closed 23/12); the jerk as the pedal is released stays (S31).
**Release 11 is built and is the next write, with the converter that reads
it**: the load's cap that holds the engine after an upshift (S32), the frames
made anew and the spark and the fuel moved over CAN (C32; `plan.md`, *Next*).
Every new frame and request is checked before the first start (no audit: the
auditor's credits have run out); after it comes
the spring's session (`plan.md` Step 3).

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

**The whole engine, not the idle alone** (*the owner*, 22/12: the aim is
this ECU brought to this engine over all of its running, and not
everything has to learn by itself — some things are simply changed in the
flash). The eleven drives on the ECU's frame were read by engine speed and
load for it (`engine-health/open.md` S4, *The whole range on the frame*;
S3, *Off the idle on the frame*; S5; `engine-health/lambda-adaptation.md`,
*The loop by engine speed and load*). **What the data carry, strongest
first**: the fuel maps from 1,480 rpm,
never fitted, and read by cylinder since 23/12 (C23); the trim's four
through a cold start (C24); the knock at part throttle (C26, E12); the
crank wheel's pair in the ECU's roughness (C25);
the spark with the pedal released (taken into `plan.md` 22/12 night as
release 7; what it leaves is C30). **What they do not carry**: a
misfire under load — there is none — and a fuel cell that would give 4
or 3 its two to four per cent back. F9 keeps the reading as a tool.

**C23, C25, C26 and C29 read together, the data and the code first**
(*the owner*, 22/12 evening: all four, the gate at which 014 counts
last — the counts off the idle may be the car's jerk — and a proposal
for him to approve; C24 not yet). What the reading gave turned the
order round, and he took it up the same night: **C29 was taken into the plan** —
the ECU's closed-throttle flag turns on and off at a light held pedal
and steps the spark 11 to 15° with each turn; the image that takes the
step out is release 7, in the ECU since 22/12 night, S12 reopened on it (closed 23/12) and S31 added; **C26 and C23 with no
change to the ECU** (the knock at part throttle was three knocks and a
stored value — the rule that counts a knock was changed for it in
`ecuframe.py` and in the converter; the fuel factor runs at every
load, and nothing measured a cylinder's mixture off the idle then —
`tools/probedrive.py` does since 23/12, C23); **C30,
what release 7 leaves, and C25's gate last**, each on what release 7's
drive showed (22/12 night, `115`; **C33, the fuel cut held to a pedal let go**, came of it and was taken into `plan.md` by him on 23/12; **C34**, the cut's end, is what its image leaves, **C35** what the counts at the switch were traced to; **C36**, the load's cap that holds the engine after an upshift, C3 read to its end, was taken into `plan.md` by him the same day as release 10); **C31, a target of a cylinder's own for the trim**, read
and replayed the same night at his question, **taken by him into
release 7** and gone from this list (`ecu/README.md`, *The trim's
target*); **C28, the adaptations given where 032 stands**, reopened by
him the same night, read in the code and **closed by him again on what
it showed — the gain is small** (*Declined*, below). **Nothing more is built and nothing more enters `plan.md`
until he names it.**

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
below — **E14** (the display's own warnings, no code),
**E6** (the drive's trip set and the times), **E8** (the oil pressure),
**D2** (the logger, by name), **C32** (the spark and the fuel tuned over CAN),
**F10** (readiness). **Read and not proposed**: launch control, a
flat-shift limiter, a valet or anti-theft program and its PIN — nothing
for a cable throttle and 85 kW, and the car has its immobiliser; the
engine lamp as a knock or shift lamp — the display shows the retard,
and the lamp on 0x604 was declined (22/11); an idle speed set from the
seat (`refuted.md` D9); a rev limit by the coolant in the ECU — E14's
lamp says it with no image; the other units' fault memories from the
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
  (`open.md`, *The count that does not slip*), so 3 against 2 carries none
  of the wheel's own error.
- **What it settles.** H1's first form — a valve late onto its seat, the
  charge lost in the compression — against a charge that is all there at
  the spark and burns badly. Today that is *reasoned, not measured*
  (`open.md`, the ranking, B1). **3 short in its compression by about its
  deficit, more in a swell**: charge lost, a valve or the rings.
  **Compression like 2's and the burn short**: dilution, deposit or fuel
  (H1's dilution form, H13, H4), which A2 and A3 part further. (21/12:
  fuel short at 3 is against by the front probe read by cylinder —
  `open.md` S1, *The mixture by cylinder, from the front probe*.)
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
  Thompson's guides, `open.md`, *What the forums say*; *reasoned* for this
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
front probe read by cylinder answered it for the floor** (`open.md` S1,
*The mixture by cylinder, from the front probe*) — fed alike, 3's gas is
not lean of 2's, so its fuel arrives; what the clamp would still read is
a pulse dropping out in a swell, and no swell has come since `75`.

### A5. The plenum looked into through the throttle (was 0c)

Nothing to buy, 10 minutes: the borescope through the open throttle, the
engine off, straight after a drive with pulls. A pool of oil or condensate
on the plenum's floor that one runner could sip is the one thing outside
the head that could make a sawtooth with the air and the fuel right
(*reasoned*; on 17/11 a brown liquid stood at the backs of inlet valves 2,
3 and 4, `open.md` H18). Against it: the lower manifold was washed that day
and the swell came back at once. Chance: low.

### A6. The coolant's CO₂ (was 0d)

500–900 Kč the kit, 15 minutes. H20 has never had it (`refuted.md` C13); a
clear test does not clear a small weep. Put back while the level holds
(the independent review, agreed).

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
   (8v): 3 beside the others — oily (H18), washed clean (H20), sooted (a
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
| **bubbles** at the tank | the gasket or the head (H20) | cause known; the owner's decision |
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

### C19. The coil's charge at the idle

*New 21/12, the same question.* A stronger spark lights a diluted or a
lean charge more surely (*general*). The ECU sets the coil's charging
time by engine speed and the supply; longer at the idle is a
calibration change, both pairs (the coil fires 1 with 4 and 2 with 3).
*Not read*: where that table is, and how near the coil's limit the
factory's charge stands. The coil, the leads and the plugs are new and
moved nothing, so the spark's energy is not short by a fault — **a low
chance**, and cheap only if the table is found at the desk first.

### C20. When the fuel is injected, at the idle

*New 21/12, the same question.* If 3's fault is how its fuel is
prepared — deposits on the valve's back that soak it up and give it
back unevenly (H13) — then where in the cycle the injector opens
matters: onto the closed hot valve with time to evaporate, or into the
open port past the deposit (*general*). *Not read*: where the ECU sets
the injection's phase and whether a cylinder could have its own. A
desk step first; two cold stops bear on it (`102`, `107`: 4's extra over
1 absent cold on both, 2 less 3 the bytes' own on the first alone).

### C21. The clearing's frame held to its length

*New 21/12 night, from the audit's A016.4.* `…-tel8` from release 5 takes
a request (`F…`) only as eight received bytes; **the clearing's frame
(`CLRFAULT`) is still taken whatever length the controller received**
— its code is bank 5's, release 3's byte for byte, kept so on purpose.
All eight bytes are compared, so a frame of seven could pass only on a
final `T` left in the object by a clearing before it, the engine
stopped: a clearing nobody asked for would reset 032 and the
readiness. **Small and unlikely**; three instructions in bank 5
(`CFG_3` against `8x` before the key is compared) the next time that
bank is opened for something else — not an image of its own.

### C23. The fuel maps from 1,480 rpm — each cylinder's by a measurement

*New 22/12, from the whole range read on the frame (`engine-health/open.md`
S4, *The whole range on the frame*); **measured 23/12** with F8's tool,
`tools/probedrive.py` (S4, *The mixture by cylinder off the idle*).*
The four maps' rows at 800 and 1,000 rpm were fitted on this engine;
**the four rows from 1,480 rpm never were**. They are the factory's one
map — 130 to 132 where it feeds, made for the two end cylinders, 1 and 4
— handed to 3 and 4 when `fuel34b` moved the mask for the idle's sake,
and every image since has kept them (`ecu/README.md`, *A factor for each
cylinder*).

**What the probe says** (six drives, 38 minutes on the loop at
1,500–3,600 rpm): **off the idle the mixture is parted by our own rows,
and by little else.** They make 4 up to 3 % richer than 1 and 3 as much
richer than 2; the engine's own part beside them is about a step — 4 the
richer of 1 and 4 by 0.4 to 0.8 of a step (`116` alone 1.2 to 1.8),
2 and 3 level within 0.8. So 3 and 4 do not need there what they need at the idle, and
**with 1 and 4 fed alike, and 2 and 3 alike, both contrasts would stand
within about 1 %**.

**The change, an option: the four fed alike** (*the owner's* question,
23/12: 3 a little leaner again, and could 2, which knocks, be helped).
At a cruise each cell at the mean of what the four get today, so the
fuel together, and with it 032, stays where it is; at full throttle over
4,000 rpm all four at what 3 and 4 have. One map for 1, 2, 3 and 4 from
1,480 rpm (`cylfuel.py recipe … --set`, no code; the idle's rows stay):

| all four, by `A6` | 36 | 43 | 50 | 60 | 70 | 90 | 110 | 130 |
|---|---|---|---|---|---|---|---|---|
| 1,480 rpm | 130 | 130 | 130 | 129 | 129 | 129 | 128 | 128 |
| 2,000 | 130 | 130 | 130 | 130 | 130 | 129 | 130 | 130 |
| 3,000 | 129 | 129 | 129 | 129 | 129 | 129 | 128 | 128 |
| 4,000 and over | 130 | 129 | 129 | 129 | 129 | 129 | 132 | 132 |

At a cruise 3 and 4 get up to 1.6 % less than today and 1 and 2 as much
more; **at full throttle over 4,000 rpm 2 (and 1) 3.1 % more, 3 and 4 no
less**. It takes the place of the factory's split (`--share 1,4`),
written here first the same day: that levels the same two contrasts but
leaves 2 with the least fuel. **Release 11 carries it as its set 1, in
whole steps** (C32): at part throttle +1 / +2 / −1 / −2 on 1 / 2 / 3 / 4,
from 4,000 rpm at full throttle +4 on 1 and 2 — each contrast left within
about a step, the four's mean unmoved.

- **2's knock at full throttle is mostly gone already** (`ecuframe.py
  --knocks`, single steps at `A6` 128 and over): 13 on 2 and 8 on 3 on
  `97`–`101`, in 146 s at 4,800–5,900 rpm; **one each on 1, 2 and 3 since
  release 3's row of spark, in 218 s**. So more fuel on 2 is a margin
  for the summer's air and cannot be shown on a winter's drive. *Weak*:
  3 had the 3.1 % on those first drives and knocked 8 times all the same.
- **A further step, if this one runs well**: the spark release 3 took
  away in warm air given back a step at a time, 2's knocks the judge —
  the only way the fuel could turn into torque. A build of its own.
- **Predicted**: the ripple at 1,900–2,200 rpm and `A6` 60–75 from 11.8
  mV to 2 to 5; no change in the roughness, the idle or 032.
  Read on one ordinary drive (a drive reads each contrast to about a
  step), and the known step gives each contrast's gain off the idle.
- **What it is worth: a mixture some 3 % more even at a cruise, and
  nothing he would feel** — moving these rows once already changed
  nothing the crank can see (S4). It earns no write of its own; it can
  ride with one made for something else, and its reading (the probe)
  does not mix with release 10's (the torque after an upshift).
- **Or without an image of its own**: C32's first numbered correction,
  this against today's on one drive.
- **What it costs beside the build**: the kept records are bound to the
  maps, so the trim's learnt four start again from the image's own.

### C24. The trim's four kept through a cold start

*New 22/12, from the display's two daylight drives (`engine-health/open.md`
S1, *The trim on the car*).* The trim sums at any coolant (*the owner*,
21/12) and steps at every stop; by the display the four it leaves walk
— 1 and 3 at the reach a minute into the morning's first warm idle, 4's
byte 136 → 131 → 136 and 2's 126 → 131 → 127 inside two hours. A warm
stop so begins on what the last stop, short or cold, left. **One byte
of the recipe, no code**: `--trim-coolant 80` — the trim on a warm
engine alone, the four it learnt warm kept through the cold start.
*Not measured*: no cold start with the trim running is on a capture;
its steps are on 0x6B2 with the coolant beside them, so **one captured
morning says which stops moved the four, before any image**, and
`cylfuel.py trim` replays the rule over it. For the next image written
for another reason.

### C25. The crank wheel's pair in the ECU's roughness

*New 22/12 (`engine-health/open.md` S4, *The whole range on the frame*;
S3, *Off the idle on the frame*); read at the desk the same evening.*
With the fuel cut — nothing burning —
the ECU's roughness reads 1 and 4 a half to a unit and a half over
nought and 2 and 3 as much under, on every drive, band 1 learnt.

**The desk reading, 22/12 evening** (`ecu/README.md`, *Misfire
detection*, *Where the wheel's correction enters*; `open.md` S4, *The
pair's term*, *By the code*). **On the fuel cut the ECU stores each
segment's time uncorrected, by design** (`0x0DDE3`): the cut is where
it learns the wheel. With the fuel on the time is corrected, and the
pair's term at a steady light load is **+0.36 / +0.33 / +0.25 of a
unit at 1,520–3,000 rpm** (the cut's +0.62 / +0.81 / +1.09), −0.13 and
−0.63 above — against a threshold of 4 and more. A band never learnt
runs on band 1's correction; which of the bands above 2,520 rpm are
learnt is not on the bus. **So nothing in the wheel's handling is
wrong, and the wheel is not what makes the counts off the idle** —
they follow the closed throttle's flag (S3, *The same 64 against
the closed throttle's flag*), and not its spark (`115`). The display's Rough on the overrun is
the wheel's, as E12 has it.

**What is left to change, and last** (*the owner*, 22/12 evening: the
gate at which 014 counts is moved last — the counts may be the car's
jerk): misfire detection's load gate from 1,520 rpm (the curve at
`0x9380`: 31 / 31 / 32 at 1,520 / 2,000 / 3,000 rpm) raised to about
44, which would drop the counts at a flip and at a lift and leave the
idle's and every loaded cell's. **Release 7's drive is read** (`115`):
the spark no longer steps at the flag and **the counts did not fall with
it** — 3.0 a minute beside a flip at that load for 3.7 before (S3), though
what crosses the threshold there fell from 15 to 4 a minute; the 4 left
are weak strokes at the lean end of the lambda loop's swing at a light
load (S3, 23/12; C35). So
the gate would silence counts whose cause is not named and which he does
not feel as such; it gives the drive nothing, and **it stays last**. With that image, 204.1 whole (`C012`, `C013`) on a spare byte
of 0x6B1, for the bands.

**The trim's target at the wheel's term — replayed 22/12, at the
owner's question** (is nought the wrong target with the wheel in 202,
and what would the overrun's figures have done to `IdleHealth`;
`engine-health/open.md` S4, *The pair's term with the fuel counter
standing*; S1, *The target, were it the wheel's*). With the fuel
counter standing the term is one figure on every drive, to a few
hundredths: +0.49 at 1,500 rpm to +1.5 at 4,250. **At the idle about
0.15** (0.12–0.22, by its law and by the mark's level). Replayed over
eight warm stops with that as the target, the trim stands **0.7 of a
step lower on 1 and 4 and higher on 2 and 3**, the cylinders level by
the mark (highest less lowest 4.0 → 2.4 points), **the four's weak
strokes the same** (2.27 → 2.36 a thousand) **and `IdleHealth` 1.7 to
3.6 higher on every stop**: the grade is made of the bus's raw steps,
the same wheel whole in them. The overrun's figures as they read (0.5
and over) make every figure worse. **So for the trim: nothing** — a
target of a cylinder's own stays closed (was C22), now with its
figures.

**For what is sent, his other half of it** (the ECU works the term out
and the bus carries the figures less it): a curve of ten points by
engine speed, the same on every drive, taken off the four words. *In
the ECU*, before 0x6B0's pages are filled, 202 by VCDS left the code's
own — a few dozen bytes and the curve (*reasoned*, not written), with
an image written for another reason; taken off the words themselves it would move the counts
and the trim too, which is the desk reading's to judge first. *Or with
no image*: the same curve in `ecuframe.py` and in the converter (E12).
**What it gives**: Rough on the display that is the cylinders' once the
car moves, and the lift's counts no longer on 1 and 4 if the words
themselves are corrected. **What it shows then** (S4, half of (1 + 4)
− (2 + 3) under load against the overrun's): under load the pair reads
the other way — 2 and 3 the rougher by 0.3 to 0.4 a cylinder at
2,000–2,500 rpm and part load, by nearly 2 at 3,500–4,000 — which is
the engine's or the crankshaft's twist, not told apart. **Left as it
is** (*the owner*, 22/12, with the replay read: the trim's nought is
fine, and the figures are sent as the ECU has them); the desk reading
above stands as a proposal.

### C26. The knock at part throttle — read, and no cell to change

*New 22/12 (the display: Knocks 7 on each of the day's two drives, none
in the first's one pull and the second without a pull — the owner);
read on the frames the same evening (`engine-health/open.md` S4,
*`103`'s spell read step by step*; S5).* **`103`'s 28 knocks at part
throttle were three knocks and one stored value**: three single steps
at 3,925 rpm, `A6` 71–90, in 5th at 128 km/h, the retard to 10.5 °CA —
and that value put back about twenty-five times in the next three
minutes, each return over the control's load booked as a knock by
`ecuframe.py --knocks` until its rule was changed the same evening
(a knock is one step with the control working; `103` 7 knocks and 42
values put back by it). On all eleven drives with the frame:
2,680 s at part throttle over the control's load, cylinder 2 retarded
for 48 s (23 s by 6 °CA and more), 44 of them on `103`; nine single
steps at most. During the three knocks cylinder 2's window read 84–100
for cylinder 1's 32–36 — S5's noise, standing for seconds. **So no
cell of the spark map is proposed**: there is no cell that knocks, one
spell in 45 minutes of such driving, and its cost was a stored 10.5°
on one cylinder for three minutes. **What the display's 7 a drive
are** is not known without a capture — knocks, or a stored value
counted at each return (the converter counts every rise through its
version 6.0; the ECU's steps since 7.0, in the car from 23/12 —
`frames.md`, *0x607*).
**An option, not a recommendation**: the knock threshold for cylinder
2's slot (`0xA0B5`, a row an engine speed: 171 / 170 / 171 at 2,760 /
3,440 / 4,280 rpm, where its neighbours hold 174–176) raised to 174 on
those three rows — 4 to 5 % more of the window's level before a knock
is booked (`ecu/README.md`, *Knock control*, *What counts as a knock*);
it would take a second spell to say it is needed. *General*: 10° of
retard held on one cylinder at a cruise costs its work and heats its
exhaust; knocks that decay at once cost nothing.

### C30. The closed throttle's flag — what release 7 leaves

*New 22/12 night, with release 7 (`ecu/README.md`, *The closed
throttle's flag, and the spark it switches*, *The table brought to the
main map*, *Read on the car*). C29, the spark
with the pedal released, left this list for the plan the same night.*
Release 7 gives the released-pedal table the main map's spark in nine
cells — 1,800 rpm and over — and moves the table's second column from
load 30 down to 26 (**this proposal's first step, taken into the same
image by the owner the night it was written**, before any write: the
tool learnt the axis, `sparkmap.py --closed-load`). **What it does not
reach**: the flips at a load under 26 (of those in chatter at
1,550–4,300 rpm 4 % at `A6` 22–26, part of the step left, and 2.5 %
under 22, all of it), the flips at 1,300–1,550
rpm (5 °CA left, where the table runs down to the idle's row), and the
switch itself, which goes on turning — and with it whatever else reads
the flag (the overrun's fuel cut armed — held to the load since release 9 —, the idle air's
dashpot). **Release 7's drive** (`115`, 22/12 night;
`tools/closedflag.py`): the step gone at the median over the cells moved,
4.5 °CA left at a load of 22–26 (23 flips) and 13.9 under 22 (12); the
jerking at a held pedal gone, at a release the same, *the owner*. **So neither
is asked for by the held pedal**; the first is what is left of the spark's
part in S31's jerk — it falls from 25° to 10–16° in a tenth or two as the
load goes through 26 to 22:

- **The column at load 22 raised too** (*the owner*, 22/12 night: "by
  the drive's record") — the table from 1,800 rpm the
  main map's throughout, the flag switching nothing in the spark above
  the idle's rows. Takes every flip. *Against*: the plate really shut
  then runs on the main map's spark — the overrun before the fuel is
  cut, the fall to the idle with the clutch in — the engine pushes on
  a little longer and the speed falls a little slower into the idle's
  rows; `afterpull.py` and the start would be what it is read on.
- **A time on the switch, in the code** — the flag cleared only once
  the switch has stood open for some passes, or set only once it has
  stood closed (the routine at `0x18449`–`0x1849D`: today each in the
  pass that sees it). It would stop the chatter itself, for the spark
  and for everything else that reads the flag. *Against*: a patch in
  the factory's own routine, where every image so far has only added
  code beside it; the same flag arms the fuel's cut and the idle
  control, so a late flag is a late cut and a late catch of the idle —
  each to be read on the car; the audit before a write.

*Not recommended now*: with the clutch in the engine speed already rises
a little more on release 7 (48 rpm for 33 at the median, S31), and the
column at 22 raised would add to it; a time on the switch is the aim of
release 9 by a longer way.

### C34. The fuel back at a pedal taken up again under the switch

*New 23/12, found while release 9 was run at the desk (`ecu/README.md`,
*The overrun's fuel cut*, *What it leaves*).* Release 9 changes how the
cut begins, not how it ends: with the closed-throttle flag set it ends
only by the engine speed, about 1,320 rpm warm, the load not asked. So a
pedal let go for the wait, then taken up only as far as the switch,
finds the injectors shut until it goes past the switch. **The change
would be** the load asked at the end too (`0x215E3`), above a limit of
the same kind. *Against*: the room there is 23 bytes and holds it only
without the factory's guard against an overflow; and how often it
happens was not known. **Read on release 9's drive**
(`116`, 23/12): seven cuts in 21 minutes went on for 0.3 to 2.7 s with the
plate taken up 3 to 4° under the switch, eight on `115`; each ended as the
switch opened. **He felt no jerk at a held
pedal on that drive, so nothing asks for it**; the jerk at a release stays (S31).

### C35. A smaller swing of the lambda loop at a light load

*New 23/12, from the counts at the closed switch (`open.md` S3, *Read
again at the desk*).* Off the idle the loop still moves the fuel by the
factory's ramp and jump, about 3 % at a jump; the idle alone has had the
smaller ones, since `85` (`swing6`). At 1,450–2,500 rpm and `A6` 24–45
the weak strokes the ECU counts gather at the lean end of that swing: 13
of `115`'s 18 within 0.24 s after the jump back to rich. **The change
would be** the ramp and the jump lower in the light-load cells of the two
gain maps (`0xA593`, `0xA5E7`), their ratio kept, as at the idle. *What it
would give*: at most the counts there, from 4 to about 1.5 a minute if
the lean end behaved as the rest does (*reasoned*, on `115`; **on `116` only
three of nine fell there, so it would be less**); **nothing he feels is
tied to them**. *Against*: the loop slower to follow a change of load,
and the catalyst's own need of a swing; which cells, and how the change
sits beside the idle's, is not read yet. **Release 9's
drive** (`116`, 23/12) weakened it (`open.md` S3, *On release 9*); only if
the counts are worth an image to him.

### C32. The spark and the fuel tuned over CAN — a correction in RAM, tables chosen by number

*New 22/12 night as "a table chosen over CAN" (COBB's map slots, EcuTek's
modes); **worked out 23/12 at the owner's request**: a row of the spark
moved by a step over CAN, in RAM or the kept RAM, the fuel too, to find
the optimum by driving; and several versions in the flash, the choice
kept. **Taken up by him 23/12: the frames first, then the code. Both are
written and stand at the desk** (`ecu/m59bus.py`, `ecu/frames.md`,
`ecu/m59tune.py`), and **release 11 is the image with them** (`ecu/README.md`,
*The frames made anew and the tuning over CAN*; release 10's load cap in
it, C23 its set 1), built 23/12 and not written. The tools read its frames
(`tools/busframes.py`), one sends its requests (`tools/ecutune.py`), and the
converter reads them from its 7.1; **the write is `plan.md`'s, and every
frame and request is checked before the first start**.*

**The proposal: one correction added to the maps, not second maps.** A
small table in RAM, nought by default:

| | the cells | a step | held to |
|---|---|---|---|
| spark, full throttle | six: 3,000 / 4,000 / 4,600 / 5,000 / 5,600 / 6,200 rpm and over | 0.75 °CA | −8 to +4 off the image's own |
| spark, part throttle | four: 2,000 / 3,000 / 4,000 / 5,000 rpm and over | the same | the same |
| fuel, each cylinder | three: part throttle; full throttle to 3,000 rpm; full throttle from 4,000 | 1/128, 0.78 % | part −4 to +7, full 0 to +7 — never under the image's own there —, and 124–140 a byte |

Twenty-two cells of four bits, eleven bytes. "The row at 4,000 one step
down" is one request. Between the cells it runs in a line, as the map
does, by engine speed and by the load from `A6` 70 to 102; under the first
row it fades out, by 1,480 rpm at part throttle and 2,600 at full: nothing
of it reaches the idle.

**Read in the original for it** (23/12, `m96dis.py`):
- **The spark has one place for it**: `0x21065`, where the sum of the main
  map and the intake air's comes together (`SUB F0,#001E`, four bytes: a
  call and a NOP). It stands behind the ECU's mixing of its two maps
  (slots `0x0440` and `0x0448`, the weight `D08D`), so the correction
  holds whatever the weight, and ahead of the ECU's own hold to 0–255
  (`0x2107C`) and of each cylinder's knock retard. **The place is in bank
  8, where the trim is**: 2,658 bytes erased there in one piece, no
  trampoline.
- **The fuel's is the wrapper this project already has in the lookup**
  (bank 7, some 537 bytes erased).
- **The kept RAM has room**: 32 bytes of `C700`–`C77F` are the tuning's
  now (`C730`–`C74F`: the record in force and the copy a KEEP makes); the
  test for foreign bytes there knows them.
- **The answer back** (*the owner*, 23/12: the frames made anew, nothing
  sent twice, the raw cells, the sensor's own air): `ecu/frames.md` — the
  record on two pages of 0x6B6, the step in the spark on its page 0, each
  cylinder's factor as the injection took it on 0x6B5.
- **What it costs, at the desk**: a pass 208 instructions in the mean where
  release 10's code takes 148; with every cell of the correction set, some
  630 more at full throttle — *an estimate*, under a millisecond of the
  pass's ten, which above 5,200 rpm run 11.3 to 11.6 already (`75`, `115`).
  Read first on its first capture (`tools/bursttime.py`).

**Kept how long.** A step: until the ignition goes off. KEEP: the kept RAM,
every later start; **a battery off or a write of the flash loses it, and
the image's own comes back**. **For good: numbered corrections in the
flash** — eleven bytes each where a whole spark map takes some 290 — the
number kept in the kept RAM, the image's default after a battery off. So a
finished tune survives everything by being the next image's default.
**The ECU's serial EEPROM: no.** No routine of the ECU's that writes one
is identified here, the immobiliser's data are there (*general*), and
a write gone wrong is a car that does not start; the gain is one request
after a battery off.

**Its guards**: a change taken standing at the idle alone, as `-tel8`'s
running SET is — never in a pull, and nobody types at the wheel; one
step a request; more spark than the image's own by a step alone, not kept, until a
drive has passed it; **the ECU drops every added step by itself, to the
key's end, once a cylinder's knock retard reaches 6 °CA**; a record not
whole is nought; the knock control untouched.

**What it does not shorten: the pulls.** The rule is 0.3 knocks a 10 s;
a step about doubles the rate. Telling one step from the next takes
some 100 to 150 s at 4,800–5,900 rpm in one band of intake air, and a
drive of pulls has given 73 to 113 (`109`, `103`). **So a step a drive or
two.** What it saves is the write between them, and it reads A against B
in the same air. **And nothing on the bus measures a per cent of
torque**: the knock says how far the spark may go, not what it brings —
some 0.2 to 0.5 % a step (*general*), 1 to 2 % for all release 3 took
in warm air. The fuel's reading by cylinder is the part-load one
(`probedrive.py`); at full throttle only the knock.

**The order proposed — one write** (*the owner*, 23/12: release 10 alone
would bring a write and a drive more and nothing else): (1) at the desk:
the answer on the bus, the code, its desk checks, the audit. (2) One
image: release 10's load cap, this correction at nought and C23 as its
first numbered one, under a number of its own. At nought it feeds and
sparks as release 10 does, so the cap is read on its first drive all the
same (0x6B6), and the same drive takes one step down and sees it on
0x6B6's spark, then C23 against today's. (3) The spark from 4,600 rpm in
warm air, a step at a time. (4) What is found is an image's default.
**Release 10 as built stays the way back from the new code** that keeps
the cap; written alone only if S32 is not to wait for the desk. **Later,
if at all**: the ECU stepping the spark by its own knocks, as it trims
the idle; a correction for a tank of 95.

**What no image can do**: for a seat, a guide or a ring the software
only moves the margin — the fuel, the spark, the swing, the detection
gate already have. **A higher idle and a richer mean were tried or
settled** (`refuted.md` D9, C39). And a mask has a price if the cause
is an exhaust valve that does not seat: it stays hot where it leaks
and can burn its seat in time (*general*), whatever the idle feels
like — the spring's session (`plan.md` Step 3, B) is what reads that.

### C37. The spark at full throttle by cylinder — 2 and 3 held, 1 and 4 given back

*New 23/12, the owner's: 2 looks the best filled and so the one that
knocks, and the spark is taken from all four for it; could 2 have a
standing correction of its own, at load? **Not in C32's image, his word
the same day: it stays a proposal.***

**What the drives say** (`ecuframe.py --knocks`, single steps at `A6` 110
and over, 4,800–5,900 rpm, before release 3's row): **1 / 11 / 8 / 1
knocks on cylinders 1 / 2 / 3 / 4** (`97`–`101`; every one in intake air
over 12 °C). So it is the two middle ones, not 2 alone, and 3 is the weak
one at the idle. *The best filled* does not explain that; the middle pair
running hotter between its neighbours would (*general*), and the
compression was 12 bar on all four (17/9/2026). Since release 3 one knock
in 138 s over 12 °C: nothing left to cure, only spark to give back.

**What it would bring, by the ECU's own maps** (the best spark, slot
`0x0358`, and the curve of what a later one costs, `0x035A`; `ecu/README.md`,
*The torque bytes of 0x280*): in cold air the spark at full throttle stands
at the ECU's best within a step at 4,600–5,400 rpm and ahead of it at 6,000
— **more than that brings nothing on any cylinder**. What release 3 takes
in warm air, given back to 1 and 4 alone, is 0.2 to 0.3 % of the engine's
torque at 20 °C of intake air, 0.4 to 0.6 % at 30 and 0.7 to 1.0 % at 40,
at 5,000–5,400 rpm; under half a kilowatt but in a summer's pull. *Not
measurable on the bus.*

**Can it be done: yes, in one place.** The ignition routine adds each
slot's own knock retard to the common spark at `0x0F1F2` (`LDBZE
F0,CDF7[F0]`, five bytes, `E0` the slot); a signed step of the cylinder's
own is added there, from four cells reckoned once a pass beside C32's
spark, with 855 bytes erased in the same bank (`0x0FCA9`). The knock
control goes on as it is, over it. **Its cells have room without a new
frame**: C32's four "full throttle low" fuel cells are nought in every set
thought of; they become the four cylinders' spark at full throttle, fading
in from 4,000 rpm to 4,600. Held to −4 to +4 steps, ahead of the ECU's best
never.

- **It would be a write of its own**, and the kept record would mean
  another thing (its seed, the release, tells the two apart).
- **To read first**: which registers the ignition routine has free there —
  it is the most time-bound code of the ECU —, and that 0x280's `b4 − b1`
  (`knockbus.py`) then shows the standing step as well as a knock's.
- **Judged by** the knocks of 1 and 4 in warm air, the rule 0.3 a 10 s.

---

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
  stops in place of nineteen (`open.md` S1: nothing measured follows
  them); S32's rare reopenings with no "teď"; a hot day's pulls with no
  laptop; no photographs of the display (`tools/displaylog.py`).
- **No K-line needed**: 032, the misfires by cylinder and the fault
  memory are on the ECU's own frames 0x6B0 and 0x6B1 (since 19/12), so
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

### D3. A ring of the last drives in the EEPROM, read out over CAN

*From canfuel's ideas, 29/11; not started.* About thirty drives' records
written once at a drive's end and sent on a request frame from the USBtin,
so that the laptop collects them now and then. It takes the EEPROM's map
(224 bytes free of 1,024), one more write a drive against D120, a frame
the converter answers (it transmits only on its own schedule now), a dump
tool and the coupling to `mfd15`. **Only if D2 is not built** — D2 carries
the same and more with no program memory (*reasoned*).

---

## E. The converter

### E5. Figures for the open symptoms

*New 18/12.* 0x606 and 0x607 are full, so these are a frame of their own,
rows in the TRI file and a longer drive record (224 bytes of the EEPROM
are free). Need the program memory: E7, or what is left at 5.0.

- **Slow reopenings a drive** (S32; of use only if release 11 leaves any): `tipinscan.py`'s rule — a
  full-throttle reopening whose torque takes half a second or more to come
  back.

### E6. Figures a car shows today

*New 18/12, the second aim; read again 22/12 night with `mfd15` and
against what is sold.* With code (the memory: E7): **the drive's own
trip set** — distance, mean consumption, time and the fuel burnt
standing since the start, beside the tank's (0x600 and 0x602 count from
the fill alone; 0x609 keeps the drive's idle and knocks, nothing of its fuel):
the first set of every trip computer read, ScanGauge's current trip
beside its tank, UltraGauge's short trip, VW's own two memories
(*general*) — a frame, rows of the TRI and RAM; 0–100 and 80–120 km/h
times (the first perhaps the display's own, E14); mean speed; a
reminder of the oil-level check every 500 km (`open.md`, *Routine*) off
the odometer; and a watch on tyre pressure from the four wheel speeds
of 0x4A0. **Gone from here, 22/12**: the gear — the display's own
GearCalc since firmware 4.0's file, and off page 8 at his word (mfd15's
`docs/pages.md`); the warning on high revs with cold oil — E14, with no
code. Perhaps with no code at all, as rows of the TRI file on the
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
  armed by engine speed (E14). **It bears on no open symptom by
  itself** (*reasoned*) — a health figure, read beside S22's tick and
  H1's tappet if either is taken up. *Not checked*: the thread and the
  room at the switch on this engine; VW's figures for the AQY.

Written as worth doing only if those questions were still open after the
timing belt; the belt is done (8/12), S19 is watched, H7 stands low in the
ranking.

### E12. The display off the idle — what the pages cannot say today

*New 22/12, from the whole range read on the frame and the day's two
drives on the display (`engine-health/open.md` S4, *The whole range on
the frame*; S3, *Off the idle on the frame*).* Three figures mislead or
are missing once the car moves; each needs program memory (E7).

- **Rough 1–4 while driving carry the crank wheel's pair**: 1 and 4 read
  over nought and 2 and 3 under with the fuel cut, a half to a unit and
  a half, so "4 the roughest, 2 never over nought" is partly the
  wheel's. What the wheel cannot make is **1 less 4 and 3 less 2** —
  two figures of the converter's from the frame's four words; or the
  four rows held at a standing idle alone.
- **DrvMisf by where it fell**: standing against moving. Four counts in
  five are the idle's; the rest fall as the pedal is released, on 1 and
  4, and are no cylinder's failure.
- **The knock outside a pull**: `Knocks` counts them (7 on each drive of
  22/12) with no engine speed, load or cylinder kept — the largest
  retard outside a pull with its cylinder and the engine speed it came
  at, on page 5 beside the pull's. C26 needs it or a capture.

**The gesture that switches the ECU's trim and the four bytes on the
display** (were E10 and E11 here) **are in the car since 22/12/2026**:
canfuel's 6.0, its `frames.md`, *0x6B8 … switched by the brake* and
*CylConfig* — the ignition on, the engine stopped, the brake three times
within seven seconds: a FIX while the ECU trims, a RESTORE while it is
saved off; CylConfig a digit a cylinder, its step from B (5555 is B);
Learn's units 1 while the trim runs. **Both stay through a step of the
trim** (was E13 here): in canfuel's code since 22/12/2026 (`fbe895f`, its
`frames.md`, *CylConfig*), **not in the car** — the converter's 6.1, cut
22/12/2026 and not flashed (canfuel's `changelog.md`). The other way to a −1,
statuses missing for over 500 ms, stays: `ecu/README.md`, *A run's four are
known only while 0x6B2 is heard*.

### E14. The display's own warnings and its lamp — no code

*New 22/12 night, from the display's manual and its firmware's changelog
read against what is sold; the first of them was in E6 as code.* **The
MFD15 warns by itself, and nothing of it is in use**: in mfd15's
`tri/S-AQY.TRI` no row has Blink set, and Fault alone has Pop, the
pop-up's time at nought (*the owner*, 20/12: it flashed and covered the
bottom row). **The lamp over the screen is not the pop-up** — Pop and
Blink are columns of their own (the manual's Table 1; the changelog's
4.100a, 4.101: the lamp for a lower and an upper limit, the two options
apart) — and **a warning can be armed by a second row**: RefSensor and
RefValue, the limit live only while that row stands over the value
(the manual, §8.2.2, its example a low oil pressure over 3,000 rpm). So,
each a row's limits in the TRI and nothing in the converter:

- **High revs on cold oil**: a second row on 0x420 b3 (`OilCold`), Min
  about 60 °C, RefSensor RPM, RefValue about 3,500 — the lamp while the
  oil is under 60 °C and the engine over 3,500 rpm. The byte's 0xFF with
  the engine stopped reads 195 °C, over any Min.
- **The supply with the engine running**: EcuVolt, Min about 13 V,
  RefSensor RPM, RefValue about 1,000 — a belt or an alternator before
  the cluster's lamp (*general*). "Not known" reads under any Min, so
  the lamp would say a lost 0x6B1 too.
- **The coolant and the oil hot**: OilTemp's Max is 115 °C already
  (*the owner*, 15/10), CLT a Max over what the fan's cycle reaches
  (100.5 °C on the recordings, canfuel's `can-decoding.md`) — Blink on.

**It costs one row** (`OilCold` in the place of a row no page shows,
mfd15's `docs/sensors.md`, *Overview*); every threshold is his. *Not
checked on the display*: that the lamp blinks with the pop-up's time at
nought; how a warning shares the lamp with the rev LEDs he has on and likes
(*the owner*, 22/12); the lamp at night. **The manual also names a Performance Meter** — a
widget of a page, set on Speed (§9.4) — which is none of the seven views
mfd15's `docs/tri-proposal.md` lists: if firmware 4.112 offers it, E6's
0–100 km/h is the display's own, at the price of one of the eight
pages. *Read and left*: the paid licences — the live log of every row
to a phone's browser (mfd15 knows it), and the CAN switches, six named
switches of the display sent on 0x702 (the manual, §6.1.9), which could
stand where the pedal's gestures do or mark a moment in a record; the
gestures cost nothing and are built.

---

## F. The tools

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

### F9. The whole range in one tool — `enginemap.py`

*New 22/12.* The reading of 22/12 (`engine-health/open.md` S4, *The whole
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
what C25, C26 and C30 would be read on (C23 has `tools/probedrive.py`).

### F10. Readiness in words

*New 22/12 night, from what every reader sold shows (ScanGauge lists the
tests not yet run by name).* 0x6B1 carries VCDS 100's cells since
`-tel3` (`C51D`, `CD2A`, `C128`; `ecu/README.md`, *A second frame*) and
`ecuframe.py --vcds` holds them to a log bit by bit, but no tool says
which of the ECU's own tests have run since the last clearing. A
clearing — by VCDS, over CAN or by the pedal — puts them back with 032
(`ecu/README.md`, *How the fault memory is cleared*: `C51D` to `6D`),
and an emissions test reads them (*general*; *not checked*: what the
Czech test does with an incomplete set on a car of this year). **A line
in `ecuframe.py --faults`, in `ecuclear.py`'s listening and on the live
page**: the tests complete and the tests left. *Not read*: which bit of
`C51D` is which test — 100.1's eight digits against the label — and
what a write of the flash leaves of them.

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
  3's slot −3 ± 7 rpm over 44 starts (`open.md` S1).
- **A richer idle bias** (`refuted.md` C39) and **a higher idle**
  (`refuted.md` D9).
- **A trim that steps on the weak strokes, not the mean roughness**, and
  its variant with a target of each cylinder's own (was C22) — closed by
  the owner, 22/12: the trim stays as it is; **a target at the crank
  wheel's term, and the roughness sent less it**, replayed the same day
  and left by him too (C25). The ECU's count is the tail
  of a cylinder's mean roughness, so a rule on the counts would settle
  within a step of the rule that runs; the four's count is the same on
  the base, on B and trimmed, and a second trimmed stop did not take 3
  down (`engine-health/open.md` S1, *The four together, set by set*, *The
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
  (`open.md` S1, *The mixture by cylinder, from the front probe*), and
  no reading asks for a raised resistance in 3's branch.
- **The altitude factor taken out of the idle air, the two throttle
  bodies on the bench, the original body back for a drive** (were C4, C5,
  C6) — closed by the owner, 22/12: the model fitted to the new body is
  in the ECU and nothing has shown the factor in the idle's figures
  (`open.md` H23).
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
  tries, nothing kept (`open.md` H13).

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
| coolant into 3 (H20) | about 2 % (3) | A6; bubbles at the tank in the leak-down |
| injector 3's wire or driver (H4) | 2 % at most (*disputed*, item 2) | A3 |
| something not on the list | about 7 % | — |

**Re-read 10/12 evening** (*agreed with the owner*; `open.md` S1, *What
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

**What the fuel maps' days hold up to** (`open.md` S1, each image's
*read*):

- **Held**: extra fuel on 3 takes its swells away (three images, three
  stops); the cylinder the factor leaves out goes weak; the weak strokes
  of 2 and 3 sit in the lambda loop's lean half, 2.5–3.8 to one.
- **The factor moves fuel between cylinders, it adds none at the idle**
  (*reasoned* from 032): the loop takes the image's mean back. One value
  and a mask cannot feed all four — a map for each cylinder, taken into
  the plan, written and driven 20/12 (`engine-health/open.md` S1,
  *`cyl2860` read*).
- **The cause is where it was**: the images treat the margin; what holds 3
  under the others is read only with the intake off (*B*) — or by A1 and
  A2.

**The altitude factor, traced** (`open.md` H23; `ecu/README.md`): the
meter's "low state" was the ECU's cap on the load; the factor that moves
the cap is learnt from the meter against a throttle model and stood at
0.60–0.78 since the throttle body of 2/10. **The meter is sound.** Its one
path into the warm idle is the idle air — a path in the code, not an
effect in the data. **Since the model's fit** (17/12, `85`): 006.4 −1.6 %,
every pull high; whether the factor now stands still is read on 006 at a
session's start and end. C4, C5 and C6 were what was left of it (closed 22/12).
