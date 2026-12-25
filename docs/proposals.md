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

## Where the work stands, and what holds it up — 24/12/2026

**The image in the ECU holds the symptom, not the cause**:
`…-air2-target-closed-cut-cap-tel9`, release 11, a fuel factor for each cylinder,
the ECU trimming the four
itself at a standing idle (*the owner*, 22/12: left running) with a
target of their own for 1 and 3, the released pedal's spark at the
main map's, the overrun's fuel cut held to a pedal let go and the load's
cap raised at the top row. Its frames
carry what a drive used to need VCDS for, and the converter's 8.0 (in the car since 25/12) shows
it and switches the trim. What makes cylinder 3 short is not named (the
ranking: `engine-health/open.md`, *The idle's candidates, ranked*);
release 7 (22/12) took the spark's step out at a light pedal and release 9
(23/12, `116`) the fuel cut at a held one, and with them the jerking there
(S12, closed 23/12); the jerk as the pedal is released stays (S31).
**Release 10 was driven the night of 23–24/12**: the load's cap holds the
engine after an upshift no more (S32, closed); **the fuel at part throttle was
found with it over CAN and kept, the spark at full throttle found and not
kept** (C23 and C32, done). **Release 11 is in the car** (written 24/12, 03:38, `132` its first drive): both
in the maps, the warm air's knock answered by the intake-air map, the trim's
centre at 131 / 127 / 136 / 134 with a step of two (was C39), the image's own four
and the scan's place sent. **Release 12 is to be written** (*the owner*, 25/12;
`plan.md`, *Next*): the same maps and a new law for the idle's spark (C42 to C44, below),
what is left of release 11's second drive driven on it. **No
image is written before it has run whole at the desk and passed** (*the owner*,
23/12: `ecu/preflash.py`); no audit, the auditor's credits have run out. After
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

**The whole engine, not the idle alone** (*the owner*, 22/12: the aim is
this ECU brought to this engine over all of its running, and not
everything has to learn by itself — some things are simply changed in the
flash). The eleven drives on the ECU's frame were read by engine speed and
load for it (`engine-health/open.md` S4, *The whole range on the frame*;
S3, *Off the idle on the frame*; S5; `engine-health/lambda-adaptation.md`,
*The loop by engine speed and load*). **What the data carry, strongest
first**: the fuel maps from 1,480 rpm,
never fitted, and read by cylinder since 23/12 (C23 until then; found by
driving the night of 23–24/12); the trim's four
through a cold start (was C24); the knock at part throttle (was C26; E12); the
crank wheel's pair in the ECU's roughness (was C25);
the spark with the pedal released (taken into `plan.md` 22/12 night as
release 7; what it left was C30, closed 24/12). **What they do not carry**: a
misfire under load — there is none — and a fuel cell that would give 4
or 3 its two to four per cent back. F9 keeps the reading as a tool.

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
begun on the centre and C41; **C42 and C43 new the same day**, at his question
what could still calm the idle. **Late the same evening** (*the owner*, on the
day's reading): **C39's stop begun on the centre and C46 closed, C30's column at
load 22 dropped** — C30 is gone with it — (*Declined*, below); **C45's stand after
every write taken into `engine-health/plan.md`**, its byte not needed with it; C53
stays "not now"; the captured cold start C50 waits for is postponed.

**The idle read whole, the same day** (*the owner*: more time on it, the idle now
and then at 30 and lower and still jumping to 60 and 70, and whatever else in the
engine's running is worth mending). What the recordings and the code gave is in
`engine-health/open.md` (S1, *The jumps to 60 and 70*, *The electrical load*; S3;
S30; S31) and `ecu/README.md` (five sections from *When the fuel is injected* on);
**what could be done about it is here**, each with its bytes. Strongest first:

- **C42**, the stabiliser's answer to the last tooth: the one change of the ECU's
  seen that reaches the largest share of the high readings; built at the desk with
  **C43** as release 12, in force by itself, **to be written** (*the owner*, 25/12;
  `engine-health/plan.md`, *Next*).
- **The ribbed belt's drive**, the first suspect and no more: a third of the
  scatter's variance goes within two seconds of the radiator fan coming on, on all
  four alike, and nothing of the ECU's was found to do that; read again 25/12, what
  goes is real motion that leaves no trace at the front probe (`engine-health/open.md`
  S1, *The electrical load*). Its tensioner's film is in the plan (*the owner*,
  24/12, `engine-health/plan.md`); **A8** is what could prove the drive — a calm idle
  without the belt — though not clear it.
- **C44**, one curve that takes a known part out of a drive's first stops: in
  release 12 as well. What every write does to those stops is the plan's since the
  same evening: one stand after every write (`engine-health/plan.md`, *After every
  write*; was C45).
- **C20**, the injection's end, a few per cent at best and unknown: by C43 only.
- C47 to C53 are small, uncertain, or only on top of something else; each says why.
- **Gone through and in order, nothing to change**: full throttle, the cruise, the
  injectors, the probes, the air path, the start and the warm-up
  (`engine-health/open.md` S4, *The whole range gone through*).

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
**D2** (the logger, by name), the spark and the fuel tuned over CAN (C32,
since in `plan.md`),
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
and against it: `engine-health/open.md` S1, *The electrical load*). The belt and the alternator are of 8/12, its tensioner is not, and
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
  - **Read again 25/12**: the charge is out already (`engine-health/open.md` S1), so it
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
  (*modelled*, the recordings run again). **Worth it if the film names the drive or
  leaves it open.**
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

### C20. When the fuel is injected, at the idle

*New 21/12; read at the desk 24/12 (`ecu/README.md`, *When the fuel is
injected*).* If 3's fault is how its fuel is prepared — deposits on the valve's
back that soak it up and give it back unevenly (H13) — then where in the cycle
the injector closes matters. **It ends 36–42° before the top dead centre between
the exhaust and the intake stroke, the latest end on the whole map** (from 1,600
rpm 80 to 98°): the last of the fuel arrives about as the inlet valve begins to
open (*reasoned*; this cam's angle and the way from the injector are not at hand).
**No recording holds another end**, not even by accident: the "1 and 4 a turn away
in the cold" that stood here was the desk's, and a warm standing idle leaves the
map's first row in 0.12 % of its strokes. Only the car can say.

- **Tried would be** an end ten teeth earlier (the map's 52, what it holds from
  2,000 rpm on: 96°, 12.6 ms more on the closed valve). Later is not to be tried:
  into the open valve every source finds large drops and a ragged burn.
- **What to expect** (*reasoned*): closed-valve timing is a plateau in every
  source read (Yamaha's TR 44; Han and Hwang 2013 at 800 rpm; SAE 972988,
  2006-01-3400), so 0–5 % of `IdleHealth`, 7 % and more one chance in seven, as
  much worse less likely than that.
- **Built so** (six bytes and a cell of our own; run at the desk): Bosch's own way
  in, `0x106C6`–`0x106C8` `32 8B 1A` → `FD FD FD`, `0x106CB`–`0x106CC` `CB D3` →
  the cell's address, `0x106D2` `80` → `00`. The cell is teeth earlier, nought the
  image as it is; 433 injections through ten switches, none lost, none twice.
  Written only standing at the idle. **Not in the map** (16 bytes from `0x98FC`):
  its first row serves the car rolling with the clutch in as well, and there a
  quick blip would leave one to three strokes 11 to 55 % short (3 of 15 openings,
  *modelled* on the recorded ones).
- **Read** by C43 in a 25-minute stop, a minute against the next, the trim held:
  7 % of `IdleHealth` shows, under 3 % is not worth a map. A third setting, thirty
  teeth, in a second stop parts "the last of it comes late" from "too little time
  to evaporate". **If neither moves anything, C20 is closed for good.**

*Worth it* once C43 stands, not before.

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

### C41. Cylinder 4 given a step or two of fuel back at a light load

*New 24/12, from release 11's first drive (`open.md` S4, *Release 11 read*).*
The four are fed for one mixture off the idle, and for it 4 has four steps less.
At a light load over 2,000 rpm its strokes are weaker for it: the ECU's
roughness of 4 0.5–0.7 units before, 1.05–1.15 since, and more misfires counted
there. **The change would be** one or two steps back on 4, the sum held by 1, in
the maps' cells under a load of about 48 alone; the correction over CAN knows
one `part` cell a cylinder, so it can try the step on the road but not the
light load by itself. *What it would give*: an evener light cruise; *against*:
the mixture there a step or two apart again, and nothing he feels is tied to it.
**`132` looked at again, 24/12**: of 4's 16 counts off the idle 12 came within
0.4 s of the pedal's closing, five of those in five seconds of the closed-throttle
flag's chatter at some 2,235 rpm, and two at a steady pedal. Over ten drives 4's
roughness follows its factor, 0.1 of a unit a step (r −0.83); **its counts do
not** (1.1 a minute before, 1.0 on four steps less). *Not urgent*, and not an
image of its own; the second drive with the A/C off still says whether `132` was
the A/C's (`plan.md`, *Next*).

### C42. The idle's spark stabiliser given the last tooth's speed — in the plan since 25/12, release 12

*New 24/12 (the owner: what in the ECU could still calm the idle — the misfires,
the cylinders' unrest, `IdleHealth`), rewritten the same day: the halved curves
and the smaller lambda swing that stood here do not carry it.* The stabiliser as
it is: `ecu/README.md`, *The idle's spark stabiliser and its air regulator*.

- **The limit is the age of the speed, not the gain.** 98.5 % of the sparks go by
  a speed one stroke old (*measured*). On that speed no law, of any shape, takes
  more than 5 % off the stroke-to-stroke steps without giving the slow swing back
  (*modelled*: the best linear law on the fitted engine). **The curves halved**, 15
  bytes, are such a trade: steps −3 to −7 %, the grade −6 to −14, the slow swing +20
  to +47 — and the twenty images the car has had speak for the worse end: their swing
  goes with the stabiliser's gain by the power −1.22 ± 0.09 (*measured*, 47 captures).
- **The ECU holds a fresher one**: the last tooth's time, which its spark
  interrupt divides by anyway and which the bus has carried all along (`D348`).
  It already knows 40 % of what the next frame's speed will miss its forecast by,
  and nearly all of a deep fall (*measured*, 95,967 strokes of `119`–`132`). Why the
  factory did not use it: `ecu/README.md`, the same section — chiefly the wheel's
  own error in that tooth, which on this one car is measured.
- **The law**: today's curves, and 0.23° for every rpm the last tooth stands off
  the half turn's mean, the wheel's own error taken out, held to ± 20 rpm. The
  tooth is **the mark's own two edges**, `0448` less `0446`, and **from 1,024 rpm up
  nothing is added**: every spark there is release 11's. 176 bytes in the interrupt
  with its switch (113 alone), no RAM, 45 µs a stroke at the car's pace. Against
  release 11:

  | | steps | the grade | slow swing | falls over 10 rpm |
  |---|---|---|---|---|
  | the recorded stops run again, by the stop | −12 to −14 % | −20 to −24 | −16 | −73 to −80 |
  | the ECU's whole program closing the loop, six recorded blocks | −11 | −25 | | |
  | a second engine, built apart (`ecu/README.md`, *An engine on its crank*): the whole program on it at the car's pace, three times 75 s | −11 | −23 | −11 | −39 |
  | the same engine under the rules alone, `tools/idletwin.py`, an hour | −14 | −27 | −13 | −42 |
  | **a reader who had not seen any of this**, the question alone: a replay of their own on 16 stops, and on 20 older ones | −10 | −25 | −13 | −46 |

  All *modelled*; what the desk cannot show is the engine. The spark's lever taken
  for half to two and a half times what was measured, it stays 9 to 19 % better; at
  four times it would be worse than today's. **The deep falls go to about a half, not
  to a quarter**: a deep fall is the burn before, done already as the spark is set, and
  the replay lets an earlier spark mend it. The figure hangs on the measure too — against
  a mean of two seconds −46 %, against one of 0.6 s −72 (the first line's).
- **What the reader's check adds** (24/12, *measured* unless marked): the last tooth
  explains 21 % of what the past leaves unsaid of the next half turn, over half with
  the byte's rounding taken off, and nothing when shuffled or made up; the wheel's
  own error is +23.6 rpm before 1 and 4 and −3.8 before 2 and 3, the same to half a rpm
  from stop to stop, two more with the A/C on, and six to seven more on 1 and 4 at
  840–900 rpm — **a cold or a fast idle would have those two fire up to 1.7° late**.
  A tooth read with 5 rpm of jitter would cost a third of the gain; today's is clean
  (no false one in 94,940 half turns). As the clutch takes hold it changes next to
  nothing (*modelled*, seven of them). On the wrong half of the wheel the gain is lost
  and the halves fire 9° apart, which only `D348` shows.
- **Will the ECU keep up** (*the owner*, the same evening: simulate it at the car's
  pace too, in case the factory had a reason): yes. The candidate's image, 1,589
  strokes of the warm idle: the spark is set 0.98 ms after the mark for 0.93, 7.6 ms
  before the coil has to be charged; nothing is lost and nothing else waits longer.
  Slowed further, the ECU gives way at the same places with the term and without it,
  the spark last, at more than four times slower. Why the factory's way is as it is,
  and the tables: `ecu/README.md`, the same section.
- **What that check found, and mended.** The law as first written divided the
  ring's *newest* tooth, as the ECU's own limits do. That is the tooth before the mark
  at the idle, by some 0.15 ms; from about 1,000 rpm it is the one after, without the
  wheel's error, **and cylinders 1 and 4 would have fired 8 to 14° before 2 and 3 at
  1,200–2,100 rpm with the pedal released**, where this spark runs on the car too. No
  run at the idle, at either pace, had shown it. Mended, the image's sparks from 1,024
  to 2,400 rpm are release 11's to half a degree in the mean, both pairs alike; at the
  idle the two forms are one (the same two minutes −8.6 and −9.0 % of the steps, the
  curves halved beside both), and the table above holds.
- **A tooth read wrong** (the loop closed at the desk; one stroke in eleven): 10 %
  off moves the next strokes by 3 to 6 rpm, where it is 1 or 2 in release 11; at half
  and at one and a half times its length the ECU's own limits fire the stroke 10 to
  13° off in every image. On the car none of 122,837 steady strokes was 10 % off, 48
  more than 5 (*measured*). Noise of 1 % on every tooth, ten times today's, takes the
  whole gain; 3 % makes the steps 17 % larger than release 11's. **An error of the
  wheel's that has moved is the one to fear**: every tooth 1 % longer (8 rpm) takes half
  the gain, 3 % makes the steps 39 % larger than release 11's. So **after anything done to
  the crank's sensor, G28, or its sender wheel on the crankshaft the two constants are
  read anew**, off one captured idle (`D348` against the time), the setting at nought
  until then. Not for the flywheel or the clutch: they have no part in the wheel's error,
  and one look at a warm idle after one of another mass is enough (`ecu/README.md`, *The
  idle's settings, tried against each other*).
- **The ECU will count fewer misfires at the idle** (*modelled*, 480,000 strokes of
  `94`–`132` run again): its roughness stands over 4 units 0.12 times in a thousand strokes
  for 0.71, over 5 0.02 for 0.11, and its mean where it stood, so the trim sees nothing.
  A part of that is the spark stepping in before a weak burn has shown, not a better
  burn: **`DrvMisfIdle` before it and after is not the same yardstick.** A burn that fails
  altogether reads as before, 8 units, on its own cylinder 26 times of 26.
- **With the curves halved beside it** the replay has a little more in the steps
  (−15 to −18), the second engine nothing, the reader a point, and all three give the
  slow swing back (−5, +20 and +1 %); and off the idle, rolling with the pedal
  released at 1,000–2,400 rpm, they move the spark 1 to 3° earlier (the desk), which
  the term does not: **the last tooth alone**.
- **The lambda swing is out of it**: with none at all the slow swing would lose 14 %
  and `IdleHealth` 0.8 (C51).
- **How it would show**: by C43, two minutes against two in one stop, where the same
  setting against itself differs by 1.9 %. The spark fired is on the bus, so a wheel's
  error put on the wrong half shows within a second.

**Taken into the plan by the owner, 25/12** (`engine-health/plan.md`, *Next* and *Release
12*, how it is read and what it should bring; the evidence stays here until it has been
driven). Built into release 12, with C43, **in force by itself** (his wish, 24/12) **and
at setting 0 release 11's idle, switched over CAN** (`ecu/README.md`, *The idle's
settings, tried against each other*). Two readers who had no part in it
read the image from its bytes and ran it on their own: one found that the law lost
sparks at a supply under 7.5 V, which is mended; of the image as it stands both say
that it may be written, and it has passed the gate, 53 checks of 53. Not in the car
yet. **What only the car can show**: whether
the idle is calmer; where the trim takes its four under the law (*modelled* on 15,900
strokes a cylinder of six captures: about a step more for 3, two thirds of one less for
1 and 2, no more than it wanders by from stop to stop); and how many misfires the ECU
counts then, which is another yardstick, not a better burn.

### C43. Two settings against each other in one stop, the ECU changing them — in the plan since 25/12, release 12

*New 24/12.* C20 and C42's like are a few per cent each, and two drives differ by
about that: the burn's scatter by 6 % from drive to drive, the steps by 4. **In
one 20-minute stop, one minute against the next with nothing changed, the two
halves differ by 2.3 and 2.6 %** (22 pieces of ten captures; `IdleHealth` itself by
5 to 7 % in ten minutes, 3 to 4 in twenty-five). So the ECU would
change between A and B by itself every two minutes and say which on the bus: the
stabiliser's law, the injection's end, the swing. A difference of
5 % shows in one stop, 3 % in three. *What it takes*: our code behind the
lookups and cells in the tuning's record, all at nought until asked for;
the design first, the gate as ever. **It is also what the idle's twin lacks**
(`tools/idletwin.py`): changes made on purpose. **Built with C42 into release
12**: `tools/ecutry.py` asks for it, `tools/abtest.py` reads
it. **The radiator fan is to be read off the
supply and its windows kept apart**: at 13.7 points it is larger than anything the
ECU could change (A8).

### C44. The venting valve's test opened more gently — in the plan since 25/12, release 12

*New 24/12.* Once in every drive, 18 to 26 s into its first long warm stand, the
ECU opens the tank's venting valve faster than its lambda loop can follow
(`ecu/README.md`, *The venting valve's own test*): the cylinders run 5–6 % lean for
two to three seconds, and `IdleHealth` stands 7.4 ± 1.7 points higher over the
fifteen seconds about it (*measured*, 14 runs), at 60 and more in 8 of the 14.

- **The change**: four bytes of the curve `0x98E8`, `0x98F5`–`0x98F8` `1F 40 9C FE` →
  `18 24 50 B2`. The answer comes half a second later and the leanest is 2.3 % for 4.9
  to 6.4 (*modelled* on the loop's own rule; the curve run on the ECU's code).
- **Not the first three alone**, as this was first written and built: with full opening
  still at 14 s the valve makes up its gentle start at the end, and a sound valve's
  weak answer, a quarter of the car's usual one, is filed as P0440 where release 11
  passes it (*the desk*, 24/12). The fourth byte moves full opening to 17 s; the
  weakest answer that passes is then release 11's or a little weaker, and a stuck valve
  is filed after 17 s for 14 (`ecu/README.md`, *The idle's settings, tried against
  each other*).
- The test itself stays as it is — its answer, its limits, P0440. *The other way*,
  the answer taken at 6 counts for 10 (`0x7CF3`), weakens it.
- **What it gives**: most of those seven points, once a drive. **In release 12**;
  it was worth a place on the next image, not an image.
  Read on 070 and the fifteen seconds in every drive's first long stop.

### C47. The idle's spark given back on warm intake air

*New 24/12.* A curve on the intake air takes spark off with the pedal released:
`0x0BB36` (slot `0x0452`, read at `0x21069`), 0 / 3 / 6° at 39.75 / 60 / 80.25 °C, the
factory's. *Measured* on four captures alike: the idle at 12.75° to 40 °C, 11.25 at
47–50, 9 at 62, and the fuel 6 % up; a fifth of this winter's warm idle stood over
40 °C, a summer's will mostly (*reasoned*).

- **The change**: `0x0BB3C`–`0x0BB3D` `1A 16` → `1E 1E`, or half of it, `1C 1A`. At
  60 °C 3° back, the fuel about −6 %, the scatter −3 to −5; under 40 °C nothing.
- *Not known*: what Bosch had it for. The knock control stood at nought throughout,
  but it sleeps at this load. It acts on the overrun as well.

**Not now**: a rider for a summer, once its first warm stops show the need.

### C48. A quicker trim

*New 24/12.* The four's level is a third of the time at 60 and more, and what a stop
wants cannot be foretold (was C39, *Declined*), only followed faster: the trim's window 64 evaluations
(10 s) for 256 (39 s), and one, two or three steps at a gap of 0.5, 0.9 or 1.3 units.
*Modelled* on the recorded strokes against release 11's rule: the mean 0.2 ± 0.1 of a
point lower, the time at 60 and more 0.5 ± 0.35 of a point less, in a stop's first 90 s
10.5 % for 13.2, for 73 steps an hour in place of 45. Four levelled perfectly would
leave 2.0 % for 3.1, so **the trim has most of what a trim can give already.** It is code
of ours turned, not a byte. **Not now**; a rider if the trim is opened for something else.

### C49. The spark at a light load, brought nearer the ECU's own best

*New 24/12.* Under a load of 40 off the idle the spark stands 5 to 12° under the best
of the ECU's own (`sparkmap.py best`; 2,000 rpm: 12° at `A6` 30–34, 8° at 34–38).
Release 7's raise in these cells steadied the burn there: −2.9 % of the scatter of the
ECU's roughness a degree (nine drives against twelve; within one drive, speed and load
held, −0.9 ± 0.7, so **−1 to −3 %**).

- **The change** (on release 11): the main map's column 30 at 1,800 / 2,000 / 2,600 /
  3,000 / 3,200 / 3,600 / 3,800 / 4,000 rpm (`0x0B781` and every sixteenth byte to
  `0x0B7F1`) 61 63 65 65 65 67 67 67 → 69 71 73 73 73 75 75 75; the released pedal's
  table brought along so that the flag's step stays as it is: `0x0B85C`–`5D` `0A 08` →
  `04 0E`, `0x0B870`–`71` 61 63 → 66 69, `0x0B874`–`75` 66 69 → 72 75, `0x0B878`–`79` 68
  70 → 73 76, the balance at `0x0BD5D` 95h → 33h. Run at the desk, not through the gate.
- **What it gives**: 3 to 10 % less scatter in the 15 % of the driving it touches,
  0.1 % of the fuel; to the seat probably nothing. *Against*: the released pedal's
  spark 3 to 5° earlier again, and release 7's raise made the gentle lifts swing more
  (S31).

**A rider at the most, never an image of its own.**

### C50. The cold start's first half minute

*New 24/12.* The one rough stretch of a cold start is its first 30 to 45 s, and it goes
with how much air the engine gets (`engine-health/open.md` S1, *The first half minute
of a cold start*). Two ways to less of it:

- **The heating's extra idle air halved**: `0x0A51E` 0 4 8 8 0 → 0 2 4 4 0, `0x0A512` and
  `0x0A536` 0 4 6 6 0 → 0 2 3 3 0. By the regression −16 % (10 to 29) of the grade for 45
  s; *against*: the catalyst lights later.
- **The air regulator three times as quick over its target**: `0x8111`–`0x811D` 1 1 2 2 2 2
  3 3 3 4 4 4 5 → 3 3 6 6 6 6 9 9 9 12 12 12 15. −20 % (10 to 35), after a write as well;
  *against*: it acts at every return to the idle 30 rpm over the target, and a deeper dip
  there has not been modelled.

**Not now**: no ordinary cold start on release 11 is on record — with the learnt air kept
the first half minute may be calm as it is. **A captured one would say**: an ordinary
cold start, no write and no clearing since the drive before, captured from before the
ignition for two minutes, shows the learnt air kept, the surplus of air that is really
left, and whether the first 45 s are rough at all now; without it the two gains above
are a regression's, not a measurement's. **Postponed by the owner, 24/12/2026**: it
stays here, and neither way is taken up before it. Looked at and *not* proposed: the timed spark
kept off in the heating (`0x7216` 0 → 1; refuted as the cause) and the heating half as long.

### C51. The lambda loop's jump cut to a fifth

*New 24/12; what is left of C42's swing.* The idle's jump `0xA5E7`–`0xA5E8` `14 14` → `04
04` (6 / 4 for 6 / 20): the cycle a third slower, **the slow swing −9 ± 3 %, `IdleHealth`
−0.6**, the return from a real error 2.6 s for 2.2 (*modelled* on the loop's own rule,
which gave the step from 10 / 34 to 6 / 20 within a sixth; the idle's twin has −6, and
beside C42 −20 for −13). Not a smaller ramp — 4 / 4 or
4 / 14 make the venting valve's test 8 % lean and more (C44). Two hours of C43's
alternation to see it. **Only as a rider**, and only while a stop is being alternated
anyway.

### C52. The air let go more slowly as the pedal is released

*New 24/12.* The kick at a release comes as the net torque goes through nought and the
drive's play is taken up from the other side (`engine-health/open.md` S31, S30), not at
the fuel's cut nor from the spark's table. What is left to the ECU is how fast the torque
falls: the dashpot, `0xB036`, 12 / 14 / 16 / 22 / 28 / 34, its decay a pass by engine
speed, bigger faster (`0xB052` in its place while bit 0 of `C5` is set). **One and a half
times as slow** would take 34 % off the swing at gentle lifts and 11 at hard ones
(*modelled*).

*But that model has failed the one test it was put to*, release 7's spark: 15 % less was
foretold, 19 more measured. *Against*: the engine hangs in every change of gear, unless
it is code that asks for a gear first. **Not now** — a guess with a certain price; most of
the kick is the play, and no map takes that out.

### C53. The stabiliser on from the moment it is armed

*New 24/12*, found on the engine at the desk and then on the car (`ecu/README.md`, *An
engine on its crank*). Come to a stop with too much air, the engine hangs over its
target and swings ± 22 to 26 rpm every 1.2 s: the spark's stabiliser is armed but waits
until the speed has once been under the target. Where it has, the same hang swings ± 8.

- **The change**: two bytes. `0x2140A` `0B` → `00`, the jump that keeps it waiting goes
  nowhere; `0x7215` `FF` → `5A`, the byte the factory left for it: not from 900 rpm up.
- **What it gives**: that swing at 40 to 70 rpm over the target from ± 35 to 7–10 (the
  image's whole program on the fitted engine, two arrivals; C42 beside it 4–5). The hang
  lasts as long, the air has still to be taken away. Without the swing 60 and over would
  be 3.5 % of the time for 4.0 (`engine-health/open.md` S1, *The jumps to 60 and 70*).
- *Not known*: rolling in gear at 780 to 900 rpm with the pedal released it would be on
  as well, where it is not today.
- **The stand after every write takes the hang itself away** (`engine-health/plan.md`,
  *After every write*; was C45), and then there is little left to swing.

**Not now**: only beside another change, and only if a car with its idle air learnt
still hangs.

**What no image can do**: for a seat, a guide or a ring the software
only moves the margin — the fuel, the spark, the swing, the detection
gate already have. **A higher idle and a richer mean were tried or
settled** (`refuted.md` D9, C39). And a mask has a price if the cause
is an exhaust valve that does not seat: it stays hot where it leaks
and can burn its seat in time (*general*), whatever the idle feels
like — the spring's session (`plan.md` Step 3, B) is what reads that.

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
  them); a slow full-throttle reopening with no "teď" (S32's, closed 24/12); a hot day's pulls with no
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
are free). Need the program memory: E7, or what is left (254 bytes at 8.0).

- **Slow reopenings a drive** (S32's, closed 24/12 with none left on release
  10: of use only if it comes back): `tipinscan.py`'s rule — a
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
- **DrvMisf by where it fell**: standing against moving — **half done in the
  converter's 7.0** (23/12): DrvMisf every misfire of the drive, DrvMisfIdle
  those a minute of warm idle. Four counts in
  five are the idle's; the rest fall as the pedal is released, on 1 and
  4, and are no cylinder's failure.
- **The knock outside a pull**: `Knocks` counts them (7 on each drive of
  22/12) with no engine speed, load or cylinder kept — the largest
  retard outside a pull with its cylinder and the engine speed it came
  at, on page 5 beside the pull's. Without it only a capture says.

**The gesture that switches the ECU's trim and the four bytes on the
display** (were E10 and E11 here) **are in the car since 22/12/2026**:
canfuel's 6.0, its `frames.md`, *0x6B8 … switched by the brake* and
*CylConfig* — the ignition on, the engine stopped, the brake three times
within seven seconds: a FIX while the ECU trims, a RESTORE while it is
saved off; CylConfig a digit a cylinder, its step from the image's own four (5555 is
those; to 7.2 from B);
Learn's units 1 while the trim runs. **Both stay through a step of the
trim** (was E13 here) since the converter's 6.1, in the car since 23/12/2026
(canfuel's `changelog.md`; `frames.md`, *CylConfig*). The other way to a −1,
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
  the lamp would say a lost 0x6B6 too.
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

### E15. The idle's spark law on the display, and its switch by the parking brake

*New 25/12/2026* (*the owner*: the law's state on the display, a switch with
the converter alone, Learn put in a new order; the proposal only). **Nothing is
built, and it is best left until release 12's first drive is read**: if the law
(C42) does not prove itself, neither is needed; until then
`tools/ecutry.py` switches it from the laptop.

- **Learn as four digits, each 1 or 2, 1111–2222**, the ECU's own learning
  first and ours behind it: the crank wheel's band 1; the idle's air learnt; the
  trim running; **the last tooth's law in force**. 2222 is the usual reading, 2221
  the law off, 2122 or 1122 after a write. The new digit is `trial_now`'s bits 1–0
  on 0x6B6's page 9 (`../ecu/frames.md`) — what is in force, not what is kept, so
  that a foreign window's fall to 0 shows; 1 on an image before release 12.
- **It no longer fits its byte** (0x604 b6, 255 at the most): 0x609 b5–b6 are free
  (canfuel's `docs/firmware/frames.md`). The display's file changes with it, so the
  two go into the car on one day.
- **The switch**: the parking brake (0x320 b1 bit 1) pulled three times, released
  between, the ignition on and the engine stopped, as the two gestures there are.
  One STAND on 0x6B8 (`75`): 0 with the law in force, `tooth48` with it off, kept
  for every later start; the digit is the acknowledgement. Nothing is sent to an
  image before release 12, on a state not known, or while an order runs. The ECU
  would take it at the standing idle too; left out, since the parking brake is
  used there every day. On a slope: in gear, or a foot on the brake.
- **To settle first**: the program memory, 254 bytes free in 8.0 against some
  200–350 needed (*estimated*, nothing compiled); the gestures' slot, 0.48 ms of
  its 0.5; the request's number, which has to differ from the last one in the
  tuning's record (0x6B6), a page the converter does not read; and from the
  recordings, that 0x320 comes with the engine stopped and shows a quick pull.
- **No fifth digit**: a fault or readiness is nothing learnt.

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
what C30 would have been read on (closed 24/12; the fuel by cylinder has
`tools/probedrive.py`).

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
`94`–`132`): a write opens them all (`6D`) and its first drive completes every one
but bit 3, **the secondary air's**, which has stood open since `94` for want of a
cool start on a kept memory — no fault (`engine-health/open.md` S4, *The whole
range gone through*). *Not read*: the other bits against the label's digits.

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
  after a write (`engine-health/plan.md`; was C45), C50, C53, the regulator's bytes
  over the target — before the car is.
- **What no fit gives**: what a valve does, knock, the drive's play.

*Reasoned*: a day of a session. **Of use when one of those is taken up**, not before.
F11 is its other half: the ECU driven by a recording.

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
  gave ×1.19 ± 0.03, and he felt the same (`engine-health/open.md` S31) — so the same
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
  `engine-health/open.md` S4, *The pair's term*). The display's side is E12.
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
- **The trim's reach from 4 steps to 6** (was C39's second half) — little left
  for it with release 11's centre, and CylConfig would have to be made anew.
- **A time on the closed throttle's switch** (was C30's second half) — a patch in
  the factory's own routine that would delay the fuel's cut and the catch of
  the idle too; release 9 reached its aim, the held pedal, another way.

**Looked at and dropped at the desk, 24/12/2026** — none was ever in the car, and
none is worth finding again:

- **The fuel drawn back less as the pedal closes** (the wall film's part of the
  transient, `0xB4FC`–`FD` 147 160 → 86 86, `0xB51C`–`1D` 58 74 → 32 32) against the
  stroke lost there — it does what it is meant to, and the mixture is not what loses
  the stroke (`engine-health/open.md` S3, *A stroke lost at a quick closing*).
- **The lambda loop closed sooner after the overrun's cut** (`0x71F4`, 200 × 10 ms) — no
  gain shown, and the first half second still holds the cut's air.
- **The spark's damping of the driveline used over 2,200 rpm** (`0x6D1F` 55, `0x6D20` 24,
  the bounds) — at the load of a release a step of spark is worth too little.
- **The idle air regulator's bytes at the warm stop**, the switched-off part on the
  speed's change included (`0x0A31B`) — the air comes ten to twenty strokes late
  (`ecu/README.md`, *The idle's spark stabiliser and its air regulator*). What it does
  over the target after an arrival is the stand's after every write
  (`engine-health/plan.md`; was C45) and C50's.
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
- **mfd15's `odss.py` checking that the display's values make sense** (was
  F13, a few minutes of 24/12) — dropped by the owner: the script sees the
  configuration alone, not a value (oDSS shows those on its paid Live Log).
  He looks at the pages himself after every flash (canfuel's `CLAUDE.md`).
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
  and left by him too (was C25, above). The ECU's count is the tail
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
