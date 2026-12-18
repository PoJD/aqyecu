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

## Where the work stands, and what holds it up — the review of 18/12/2026

*The owner's request* (18/12): the three repositories read for what would
move the car's open symptoms on — software first, hardware where it helps —
and, second, for figures the converter could show as cars do today, inside
the PIC's program memory. A change to what exists counts as much as
something new.

**The image in the ECU holds the symptom, not the cause** (*measured*,
`88`): the four cylinders within about 3.6 % of a stroke of their mean, 014
about one a minute, the grade 40. What makes cylinder 3 short is not named
— H13, H1, H4, H0 in the ranking's order — and the confirmed steps wait for
the spring (`plan.md` Step 3) and for a drive at about 20 °C.

**Three things hold the work up:**

1. **Nothing reads cylinder 3 with the intake on.** The bus carries one
   engine speed for every 180° of crank (canfuel's
   [`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
   Trap 6), so a stroke's compression and its burn cannot be told apart,
   nor the inlet valve from the exhaust valve; every reading that could
   name the cause sits behind the upper intake (*The review of 10/12*,
   below).
2. **Data come only when the laptop rides along**: 88 captures; 032 only
   with VCDS — 39 end-of-drive readings since 21/10 of a need that moves up
   to thirteen points from day to day
   ([`lambda-adaptation.md`](engine-health/lambda-adaptation.md)); an
   everyday drive leaves the display's photographs.
3. **The converter's program memory is full**: 174 bytes free of 32,768 at
   version 3.0 (canfuel's `README.md`, its generated block).

**The order the review proposed** (18/12/2026; *agreed with the owner*
as a review, its conclusions in full): E1 with A1 and A2 first, then D1,
then C1 at the desk, then the choice between C1 and D2; E2 and E3 with
the converter's version 3.0 before it is flashed.

**What the owner took from it, the same evening:**

1. **C1 first — the ECU's own figures on the bus.** It is a step now:
   read, designed and — at his word on the design — built as a recipe
   at the desk the same night (`ecu/README.md`, *The ECU's own figures
   on the bus*) and **written that night (`89`): the frame comes with
   the ignition on alone**. Its fix, `…-wot3-tel2`, was built the same
   night and its write is the step (`plan.md` Part 1, *Next*). If it
   works it stands in for VCDS on an everyday drive and names the
   cylinders outright.
2. **E1**: he orders the larger PIC; days off.
3. **A1 and A2 — the recordings with the intake on — not now**: they do
   not draw him for the moment. They stay proposals.
4. **E2 and E4 are held on C1**: the ECU's own count and its cylinder
   counter would take their place. E3 waits with them — the layout of
   0x605 and 0x606 changes with whatever the ECU sends.

The rest stands as proposed; the spring's session (*B*) and `plan.md`'s
other steps stand as they were.

---

## A. Cylinder 3's cause, read with the intake on

*The owner*, 18/12/2026 evening: **not now** — these do not draw him for
the moment, and the ECU's own figures come first (`plan.md` Part 1, *The
ECU's own figures on the bus*; what they stand in for of 6r and of the
harness checks, and what they do not, is its Part 2). They stay proposals.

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
  (H1's dilution form, H13, H4), which A2 and A3 part further.
- **Set on the capture by engine speed itself** — both record the same
  crank (*reasoned*); the camshaft's mark names the cylinders from the
  capture, so G40 is not needed and the second channel is free for A2.
- **Cost**: a USB sound card with a stereo line input and a few resistors,
  about 300–500 Kč; an evening for the tool; one session.
- ***Not checked***: G28's amplitude at idle and the threshold that reads
  it; where its wire is reached; whether the reading needs the factory's
  fuel mask (3 on its floor of −6 to −9 % and swelling) rather than the
  image in the ECU (3 at −3.6 % on `88`) — a write each way, each
  forgetting the crank wheel's adaptation (`ecu/README.md`, *Misfire
  detection*).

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
with an output is about 1,500–2,500 Kč; after A1 and A2.

### A4. The vacuum gauge again, filmed through a swell (was 0a)

Nothing to buy, 30 minutes. The gauge of 14–15/10 read steady, but the
swell was not known until 12/11 and nobody watched which state 3 was in.
The same gauge on the same tee, the engine warm, the MFD in and showing
3's share; the needle filmed in slow motion from 3's floor through a swell
and its fall. A regular flick once a cycle that comes with the swell and
goes with its fall names a valve of 3 (`open.md`, *How the vacuum gauge is
read*). Chance: low, about 1 in 4 if it is a valve; a steady needle says
nothing.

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

### A7. The six resistances at the ECU's plug (6n reshaped)

*The independent review's proposal (14/12).* With the ECU's plug off and
the injectors left on, each pair of control pins measures two branches in
series; six pairs give the four branches, `R13 − R12` and `R34 − R24` each
3's branch less 2's. Nothing to buy, **only when the plug comes off for
something else** — the plug off resets the adaptations; the pins (T80 73 /
80 / 58 / 65 for 1 to 4) are from a Golf's diagram, *not checked* on this
car. As a reading for the idle the review of 10/12 would not spend on it
(*The review of 10/12*, item 2).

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

### C1. The ECU's own figures on the bus — taken into the plan, 18/12

*The owner*, 18/12/2026 evening: a step. The desk read the image and
designed the frame that night (`ecu/README.md`, *The ECU's own figures
on the bus*: 0x6B0 from a free message object, four pages, 404 bytes of
code), and at his word built it as the recipe
`fuel34b-adv8-swing6-throttle-gate-wot3-tel` with `tools/ecuframe.py`
to read the frame. **Written 18/12 night (`89`): the frame's bytes are
right, and it comes with the ignition on alone** — its code stood in
the loop the ECU runs before the start (`ecu/README.md`, *The first
write*). **The fix, `…-wot3-tel2`, built the same night at his word**
(*The fix*: the same frame from the running engine's pass, one changed
jump), **its write the step** — `plan.md` Part 1, *Next*: the start,
and a standing check of the frame against VCDS; what the frame stands
in for and how sure it is, Part 2, *The ECU's own figures on the bus*.

**Proposed with it** (*the desk*, 18/12 night, *reasoned*): **one
ordinary captured drive on the image that sends the frame with the
engine running (`…-wot3-tel2`), no VCDS and no protocol**,
before the converter's version that reads the frame is flashed — the
laptop left capturing on the way on from the standing check would do.
The standing leaves three things unread: how many frames the adapter
loses in the pulls, when a pass of the ECU's loop runs over its 10 ms;
the four retards with a knock in them (at an idle all read zero), which
`knockbus.py` checks from the same capture; and the misfire counts by
cylinder once the wheel's band 1 is learnt on the overruns, against the
camshaft's mark. It would also give the converter's tests real frames
under load. Nothing about the engine waits for it.

**And after it, the routine after a capture made simpler** (*the desk*,
18/12 night, *reasoned*): on a capture with the frame the ECU names the
cylinders and counts their misfires itself, so once `ecuframe.py --bus`
has held the camshaft's mark to the ECU's counter on the first captures
(one step, the same in every run) and its pulls stand beside
`knockbus.py`'s, the steps of `CLAUDE.md`'s routine that estimate what
the frame carries — each cylinder named by the mark (`cylscan.py`,
`cammark.py`), the retard from b4 - b1 (`knockbus.py`) — would read the
frame instead on those captures, with `ecuframe.py --minutes`; the old
readers stay for every capture without it and as the check. A change
to the routine is his to name, on what `--bus` shows.

### C2. A factor for each cylinder

*Read 17/12, a design, not built* (`ecu/README.md`, *A factor for each
cylinder*): the per-cylinder fuel factor's loop gives every masked
cylinder one value, and the four want three; 27 bytes in its place read a
weight for each. On `88` 3 stands at −3.6 % and 2 at +2.9 % on the one
value there is. It is the same kind of change as C1 — **in one image with
it, the risk of a first code change is paid once** (*reasoned*). *C1 was
built 18/12 night without it, as designed; this would be a recipe on
top of it, or of its own.*

### C3. S12 traced in the code

*New 18/12.* The hesitation after an upshift with the pedal floored again
is, on the bus, the ECU's own torque byte coming back slowly: half a
second or more in 36 of 130 reopenings before the throttle model's fit, 2
of 33 since (`tools/tipinscan.py`; `open.md` S12). Which limiter holds it
— the transient's term, the cap, the count in register `9E` — can be read
in the image with `m96dis.py`, at the desk, with no car.

### C4. A recipe that takes the altitude factor out of the idle air (was step A)

*The review of 16/12; not built.* The two curves on the factor in the idle
air's chain flat at 128 (`0xA267`, slot `0x024A`; `0xA41D`, slot
`0x0292`), eight cells, never with another change: whether the factor
reaches the idle in the car and not only in the code. Its question went
unanswered when the swing and the fit went into one image (17/12); taken
only if the fitted model does not hold the factor.

### C5. The two throttle bodies on the bench (was step 4)

Half an hour, no car: the labels; the bore at the plate and 20 mm either
side of it; the plate's diameter; the potentiometer's volts against the
plate's angle on both at 5 V. It tells the bore from the potentiometer's
curve — which of the two a remedy would have to mend. **Kept here** (*the
owner*, 16/12) unless the factor is shown to reach the idle.

### C6. The original throttle body back for one captured drive (was step 5)

About an hour and a drive (its idle stop is worn 1–2 mm and its idle
switch silent, so for the drive only): 098, the fault memory cleared, the
protocol with VCDS 014 006 003. **Behind the model's fit** (the new body
stays, *the owner*, 16/12): only if the fitted model does not hold the
factor — read on 006 at a session's start and end. Its `--expect`, written
into `plan.md` Part 2 if he takes it: the air over the model 0.95–1.0 at
20–35°, every pull high, the idle predicted unmoved.

### The ECU's images — done 12–17/12

Stage Z and the spark series, `ecu7` and `ecu8`, the fuel factor series,
the lambda loop's swing, the throttle model's fit, misfire detection's
load gate and the spark at the top all went through `plan.md` and are done
(`idle-log.md`, 12–17/12; `ecu/README.md`). What they said of 3 (`open.md`
S1, *The spark series, cylinder by cylinder*): 12–16 % more air left it
where it was — **an image tunes the idle around 3 and is no step towards
3's cause**. More spark images would be for the seat's comfort only.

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
  them); S12's rare reopenings with no "teď"; the drive at 20 °C with no
  laptop; no photographs of the display (`tools/displaylog.py`).
- **With a K-line transceiver, read-only**: 032, 014 and the fault memory
  after every drive. **The K-line was declined on 22/11** (the owner
  stayed with VCDS, for 014); it is raised again for the adaptation's
  daily swing, known since 28/11. His to decide. A tester and the logger
  cannot share the line: it stands back when VCDS is connected.
- *Not checked*: where it would sit and what powers it; its start-up time
  against the first frames of a cold start.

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

### E1. A PIC18F26K80 in the same socket

*New 18/12; the owner orders the part (18/12 evening), days off — the
port waits for it.* **64 K of program memory against 32 K**, the same 28
pins,
RAM and EEPROM (DS39977C Table 1-1, *Device Features for the PIC18F2XK80*;
the SPDIP part is in the same datasheet's packaging section). What
changes: `DEVICE` in canfuel's `mplab/Makefile`, `tools/flash.py`, the CI
and the README's generated block; **nothing on the board**. Without it
nothing below that needs code fits (174 bytes). *Not checked*: that the
family pack in use covers it; that nothing in `src/` assumes the part's
size.

### E2. `Misfires` by the ECU's own rule — a change

*New 18/12. **Held** (the owner, 18/12 evening): the ECU's own count on
the bus would take this figure's place (`plan.md` Part 1, *The ECU's
own figures on the bus*).* `Misfires`, `MisfAvg` and the drive's `Misf` count dips of
20 rpm and more. **Against 014 they no longer read its level**
(*measured* 18/12 from `engine-health/captures.csv`, `misf606` against
`misf014` on the 43 captures that have both with recognition on for 95 %
or more of the stop; the two are taken over windows that are not the
same, so a rough reading):

| captures | the estimate, median | 014, median | rank correlation |
|---|---|---|---|
| to 12/12 (28) | 6.7 a minute | 4.0 | 0.39 |
| the ECU's images, from 12/12 (15) | 7.0 | 1.5 | 0.38 |
| all (43) | 6.7 | 2.9 | 0.40 |

The count of weak strokes goes with 014 no better (0.39), so another
threshold would not mend it. **The ECU's rule is read** (`ecu/README.md`,
*Misfire detection*): each cylinder's roughness against a threshold of 4
to 5 at the idle with the wheel learnt, behind a load gate. **First a
tool** that replays it on a capture and is held against the 014 logs
capture by capture; **then, if it follows 014, the converter** — by
cylinder, since the mark names them. The load gate is not on the bus; at a
warm idle it would be taken as open (a decision). `IdleHealth` is not
touched (*Declined*). Needs E1 or E7.

### E3. The drive's cylinders, each by its own mean — a change

*New 18/12. Waits with E2: what the ECU sends decides the frames'
layout.* `Weak` on 0x606 sums **the weakest cylinder of each figure**
(canfuel's `src/compute.c`). The lowest of four noisy values is below the
mean even when the four are level (*general*): while 3 stood at −10 % that
was nothing; with the four inside ±3 % the figure leans low, most in a
queue's short idles. **Each cylinder's mean over the drive** — the table
the investigation reads (1, 3, 4, 2) — has no such lean. As 0x606 is laid
out it is one byte short by the review's count; the layout is a decision.
*Not measured*: how large the lean is — the oracle on the captures would
say.

### E4. The cylinders' names held through a drive — a change

*New 18/12. **Held** as E2 is: the ECU's cylinder counter on the bus
would name them outright.* After driving above 2,400 rpm the converter learns the name
again from nothing, about ten seconds of idle (canfuel's `frames.md`,
*0x605*). `tools/drivescan.py` carries the count through whole drives by
the wheel's own alternation — 124 standing idles in sixteen captures, none
slipped (`open.md`, *Off idle*). The same in the converter gives a figure
at once at every stop and crawl. Needs E1 or E7.

### E5. Figures for the open symptoms

*New 18/12.* 0x606 and 0x607 are full, so these are a frame of their own,
rows in the TRI file and a longer drive record (224 bytes of the EEPROM
are free). Need E1.

- **Slow reopenings a drive** (S12): `tipinscan.py`'s rule — a
  full-throttle reopening whose torque takes half a second or more to come
  back.
- **The share of the warm idle spent in a swell**: the weakest cylinder
  under about −15 %. It is what `plan.md` Step 3 is to move; a mean over
  the drive blurs floor and swell.
- **What the drive was before its stops**: the highest engine speed, the
  seconds above 3,000 rpm, the pulls — `calm1`'s question (whether a stop
  swells without pulls before it) from everyday drives.

### E6. Figures a car shows today

*New 18/12, the second aim.* With code (E1): the gear engaged (engine
speed over road speed), 0–100 and 80–120 km/h times, mean speed and the
drive's time, the fuel burnt standing, a warning on high revs with cold
oil, a reminder of the oil-level check every 500 km (`open.md`, *Routine*)
off the odometer, and a watch on tyre pressure from the four wheel speeds
of 0x4A0. Perhaps with no code at all, as rows of the TRI file on the
car's own frames: the A/C and its cut, the brake, lateral acceleration,
the steering angle, the injection time, the idle speed target (canfuel's
`can-decoding.md`, *The bus byte by byte*). *Not checked*: `mfd15` was not
read on 18/12.

### E7. Program memory freed by what no longer watches anything

*New 18/12, the other way to E1.* The start's figures on 0x604 (S7 closed
26/9; the cranking time is still read from captures), 0x603's diagnostics
and `FuelCntRaw` could give their bytes back. *Measured* 18/12 night
on canfuel `02e5e1a` with XC8 v4.00 (the map's function sizes; E9 has
the table): the start's watch about 1.1 KB, 0x603 about 0.5 KB, the
fast arithmetic of canfuel's `optimisation.md` §4 and §5 1,230 bytes
(a build with plain `/` and `*`: 32,594 → 31,364). **`FuelCntRaw` gives
none**: it is a row of the TRI reading 0x480 itself, no byte of the
firmware (canfuel's `install.md`, its check of `FuelNow`).

### E8. Sensors on the display's own inputs — no change to the converter

*From canfuel's ideas, 22/11.* The MFD15 has six analog inputs, 0–5 V, ten
bits, and supplies the sensors from pin C6; each idea is a sensor and rows
in the TRI file.

- **A wideband lambda controller with an analog output.** Lambda is not on
  the bus, so this would be the first live view of the mixture (S19). It
  needs a sensor boss in the exhaust.
- **A fuel pressure sender, 0–5 V, on the rail** (H7; 8u would gauge it
  once): live, whether it moves when the idle stumbles.

Written as worth doing only if those questions were still open after the
timing belt; the belt is done (8/12), S19 is watched, H7 stands low in the
ranking.

### E9. Version 3.0 re-cut: the converter reads the ECU's frame — specified 18/12 night

*New 18/12 night, at the owner's request: a proposal, built only at his
word once the frame is confirmed on the car with the engine running
(C1: `…-wot3-tel` sends it with the ignition on alone, `89`;
`…-wot3-tel2` is the fix).* Where 0x6B0 holds
a figure the converter now estimates, it reads it instead, and what
nothing watches any more leaves the frames. **Sizes are the build's
own** (canfuel `02e5e1a`, XC8 v4.00, 32,594 of 32,768 bytes; each
function's size from the map, so a removal is an estimate within a
few tens of bytes; *measured* where it says so).

| out | what replaces it | about |
|---|---|---|
| the start: StartCrank, StartDip, StartClt (0x604 b4–b6, `start_watch`) | nothing (S7 closed 26/9; the owner, 18/12) | −1.1 KB |
| the camshaft's mark (`cyl_mark_round`, `cyl_mark_add`) | the ECU's cylinder counter, page 0 status bits 1–0, set on the stroke count by the one fixed step `ecuframe.py --bus` finds | −0.9 KB, +0.2 KB |
| the dips as misfires: Misfires, MisfAvg, the drive's Misf (`idle_grade`'s window, `compute_misf_avg`) | the ECU's own counts by cylinder, page 3, their rises (in E2's place) | −1.0 KB |
| the retard from b4 − b1 (`knock_frame`, `knock_step`) | the four retards of page 2, by cylinder | −0.4 KB |
| `FuelCntRaw`, a row of the TRI reading 0x480 itself | nothing (the owner, 18/12 night) | 0 B: the TRI only |

**In**: 0x6B0 accepted by a seventh hardware filter and decoded (its
counter, the pages, a lost frame seen); misfires a minute by cylinder at
idle and their drive's sum; the largest retard of a pull and of the
drive, by cylinder; 032.1 and 032.2 live and at the drive's end in the
drive record — the reading `lambda-adaptation.md` now has only from VCDS
(*reasoned*: about 2–2.5 KB with the frames' assembly). **IdleHealth
stays as it is** (E2's *Declined*). The frames' layouts, the TRI and the
EEPROM record change together: **still version 3.0** (the owner, 18/12 night: the 3.0 cut that day went neither into the car nor into the MFD), and the first power-up finds
no previous drive, as at 3.0. **The TRI's sensors are laid out anew,
in a logical order** (the owner, 18/12 night: he redraws the display's
pages himself in any case); the frames' layouts are free to follow.
**0x603 and VddConv stay** (the owner, 18/12 night: he still reads
them).

**Was open for the owner**: 0x605's Cyl1–Cyl4 kept as the stroke share
(the investigation's figure, continuous with 88 captures) named by the
ECU, or replaced by the ECU's roughness 202 by cylinder (about −4 KB
more and the dearest work off every 0x280 frame, but another quantity).
**Decided: the ECU's roughness 202 by cylinder** (*the owner*, 18/12 night: the comparison with the drives before is given up on the display, new correlations are built from this change on); the stroke share's code (`cyl_track` and all it calls) leaves the converter. **The owner's answers of the
same night**: the roughness is read at every engine speed, standing or
driving, so it can be watched at any time; 0x605 as today, each
cylinder the mean of its 202 over the last second, sent every second
with no longer window and no delay; the summaries (CylWeak, the drive's
Weak and WeakCyl) at idle only, **each cylinder by its own mean** (E3,
which this settles); **the ECU's scale** — the word / 256, units of the
misfire threshold (4–5 at a warm idle), shown with two decimals
(whether VCDS's steps of 1.8 are that scale times 1.8 is read off the
first capture by `ecuframe.py --vcds`); misfires by cylinder a minute
at idle and the drive's sum whenever detection counts; the retard's
largest of a pull and of the drive with its cylinder, and the drive's
knocks; **the lambda figures at 10 a second like 0x600** — a frame of
their own every 100 ms: the controller (033.1) as a mean of its 100 ms,
the two probes, 032.1 and 032.2 — 032's two also at the drive's end in
the drive record. *Reasoned*: a second holds about six evaluations at
800 rpm, and a single one scatters about 0.9 of a unit (half VCDS's
1.7 if its 1.8 is the factor), so a one-second figure wanders by about
±0.4 while the four stood within about 1 of each other at `86` and
`87`; the drive's means sort them. *Measured* the same night, the
mean of each field of the three 202 logs against the stroke share of
the same stop (`85`'s `image-wheel`, `86`'s first stop, `87`'s
five-minute stop; a higher roughness a weaker cylinder): r −0.99 on
`85`, where cylinder 2 stood at −12 %, the four in the same order;
−0.26 and −0.71 on `86` and `87`, the four within ±2 %; −0.93 pooled.
VCDS shows only the word's high byte (steps of 1.8 in its scale, a
spread of about 1.7 a sample), so two minutes cannot sort four
cylinders that close; the frame carries the whole word and nearly every
evaluation (*reasoned*). The first capture with 0x6B0 sets the frame's
means against `cylscan.py` stop by stop before the layout is fixed.
The investigation keeps its stroke share from the captures either way.
**The specification is canfuel's [`docs/firmware/spec-3.0.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/spec-3.0.md)** (18/12 night): the frames, the rules, the questions still open and the captured drive that answers them; nothing built before his word.

**The fast arithmetic as a reserve** (canfuel's `optimisation.md` §4,
§5): plain `/` and `*` free 1,230 bytes (*measured*: 830 the division,
400 the multiplication) and change no figure — the divisors are exact.
What it costs is time: a division about 1,030 cycles against 300, a
multiplication 850 against 140; by §4 and §5's own figures the 0x600
gather goes from about 3 to about 6.5 ms of its 25 ms slot and the worst
pass from about 8 to about 12 ms, against a receive FIFO of 22 ms at
today's traffic and about 17.5 ms with 0x6B0's hundred frames a second
added (*reasoned*); taking `cyl_track`'s work off 0x280 would give some
of it back. Not needed by the tally above; E1's 64 KB part makes it moot.
Needs: C1 confirmed, and a capture with 0x6B0 under load in canfuel's
fixtures for the oracle.

---

## F. The tools

### F1. One command reads a capture

*New 18/12.* `CLAUDE.md` asks for about ten steps after every captured
drive — the fixture and its summary, the lamp, `cylscan`, `cylshare`,
`changecheck`, `knockbus`, `tipinscan`, the display's drives. One
`tools/readdrive.py` that runs them in order and writes one report makes a
cloud session shorter and leaves no step out; each tool stays as it is.

*A1's `toothscan.py`, A2's `pulsescan.py` and E2's replay of the ECU's
misfire rule are tools too, each with its item.*

### F2. The ECU's burst in canfuel's bus document, and what the adapter loses

*New 18/12, from the desk's reading of the ECU's send routine
(`ecu/README.md`, *The ECU's own figures on the bus*).* **The ECU sends
0x280, 0x288, 0x480 and 0x488 one after another in every 10 ms pass**
(*the code*), and **the USBtin catches 0x280 always, 0x288 in 84 % of
the passes, 0x488 in 73 % and 0x480 in 23 %** (*measured* on
`2026-12-16_alt2_unfiltered`); of the brake unit's 0x1A0, 46 % of the
frames due in the millisecond of a burst are missing, under 1 % from
3 ms after it. canfuel's
[`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md)
has 0x480 at 26 frames a second at an idle and 18 at 2,586 rpm, on a
10 ms grid "but there is no single multiple of it", and rules dropped
frames out. Proposed, in canfuel, by its rules:

- **the document corrected**: 0x480's period is 10 ms, and what a
  capture shows of it is what the adapter took in — more of 0x480 when
  another unit's frame stands just before the burst (26 % against 6.5 %);
- **what the converter's own receiver takes of the burst — read from
  the firmware's source and documents, 18/12 night** (*the owner's*
  question at the write of `…-wot3-tel2`: "the converter really loses
  none?"): **none of a burst; some at each EEPROM write; and the
  margin its document counts is the adapter's, not the bus's.**
  - **A burst costs it nothing** (canfuel's
    [`timing.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/timing.md),
    *What is actually lost, and when*; `src/hal_can.c`): the PIC's CAN
    module takes frames off the wire in hardware into a FIFO of eight
    (Mode 2), whatever the program is doing, so the ECU's three
    accepted frames back to back — four with 0x6B0 — are four of
    eight. The adapter's loss of "the third of a burst" (canfuel's
    [`frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md),
    *The frames are spaced out*: the summer's bench, both USBtins) is
    the adapter's. **Never counted on the car**: nothing on the bus let
    a lost frame be counted until 0x6B0's own counter; an overflow
    outside a write latches `UNHEALTHY` in 0x603 (JP1), which is
    clear on a drive but for the display's set-up — and once on
    18/12 morning, its moment not known (`idle-log.md`).
  - **It loses frames while it writes its EEPROM, by design**: the
    loop stands 40–48 ms, the FIFO fills and the rest is dropped —
    about three of 0x280 a write, and of 0x6B0 about three or four,
    one of each page; the trip record at most three times a minute,
    the drive record every five minutes, **neither in a full-throttle
    pull** (version 3.0). The frame's counter shows each.
  - **The margin is thinner than `timing.md` has it** (*measured*,
    `88`, the accepted traffic rebuilt with 0x288 and 0x480 behind
    every 0x280): the document counts 357 frames a second — the
    captures', where the adapter has dropped three quarters of 0x480
    and a fifth of 0x288 — and has the FIFO's eight buffers at 22.4 ms
    of traffic. **On the bus it is about 445 to 470 a second, 17 to
    18 ms; with 0x6B0 about 540 to 570, 14 to 15 ms** (canfuel's
    `spec-3.0.md` has 457 and 17.5 ms). What decides is nine frames
    inside one pass of the loop: they arrive within 6.5 ms at the
    least and within 8.5 ms in one moment in a thousand now, within
    6.2 and 7.5 ms with 0x6B0. **The worst ordinary pass, 7.7 ms,
    still fits** (a frame lost from one such pass in a thousand with
    0x6B0, none now); **the pass "at the limit", 11.7 ms, would lose a
    frame from 4 % of the moments it could start at now and from 16 to
    27 % with 0x6B0.** Proposed, in canfuel: `timing.md`'s rates and
    the FIFO's row recounted on the bus's own traffic, with the
    re-cut's shorter pass (E9: 0x280 no longer drives the stroke
    tracker) — before version 3.0 takes a seventh identifier in;
- ***not checked*: the adapter with a filter set** (its acceptance
  mask), so that only the identifiers a capture keeps fill its two
  buffers — whether it then loses less of the burst. One capture of a
  few minutes at an idle, beside one without.

The tools here read the fuel by 0x480's counter and every stroke from
0x280, which is always caught; *not checked* tool by tool: that none
reads a rate off 0x480's or 0x288's frames.

---

## G. A new board — closed 18/12/2026

**No revision B** (*the owner*, 18/12/2026, with the review): the board
stays as it was made, and kicad's `revision-b.md` is closed into this
section. E1 is not a board change. What a new board would carry **if one
is ever made for another reason**, by what it would give:

1. **The crank and cam sensors (G28, G40) read directly** (*from canfuel's
   ideas*): every tooth timed and the cam naming the cylinders, where
   0x605 has one speed per 180°. An input for an inductive sensor and one
   for a Hall sensor, a capture timer, and a tap that cannot load the
   signal the engine runs on. **Only after A1** has shown what such an
   input must take and whether the reading is worth having on every drive.
2. **A K-line transceiver** — D2's, if it is not in a logger.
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

- **The engine lamp on 0x604** — declined by the owner, 22/11: the cluster
  shows the lamp, and it stays lit until the memory is cleared.
- **`IdleHealth` on another scale** — it stays (*the owner*, 8/11,
  canfuel's `can-decoding.md`, question 11; again 18/12, with the review).
  It mixes 3's part, the crank wheel's alternation (about an eighth, not
  combustion) and the common part, and a steady pattern between the
  cylinders lifts it; but every capture since 24/9 is read on it.
- **A revision B of the board** — closed 18/12 (*G*).
- **014 over CAN from the ECU as it stands** — settled as not possible
  (canfuel's `refuted.md` B13); C1 is another road.
- **0x605 by pair** (`Cyl14`, `Cyl23`, `PairNamed`; 15/12) — superseded by
  the camshaft's mark (18/12).
- **The cranking speed by cylinder from the bus** — tried, not readable:
  3's slot −3 ± 7 rpm over 44 starts (`open.md` S1).
- **A richer idle bias** (`refuted.md` C39) and **a higher idle**
  (`refuted.md` D9).
- **For S1 and S3 the reviews would not spend on** (*the owner decides;
  `plan.md` is unchanged*): 6n as a reading for the idle (A7 is its
  reshaped form), 8u the rail's gauge, 8af the supply's cables, 8ag the
  breather, 8e's checks, H2's leak, H8's throttle — none can pick a
  cylinder; more cleaner in the tank or another hydrogen clean — five
  tries, nothing kept (`open.md` H13).

**Built, for the record** (canfuel's
[`changelog.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/changelog.md)
and
[`frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md)
describe them): each cylinder's share of the idle on 0x605 (22/11), named
by the camshaft's mark at every idling stroke (18/12); the drive's summary
on 0x606 and 0x607 (22/11); Torque, Power and the pedal as a driver reads
them (2/12); the knock control's retard through a pull (18/12, version
3.0).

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
| injector 3's wire or driver (H4) | 2 % at most (*disputed*, item 2) | A3, A7 |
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
  and a mask cannot feed all four — C2.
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
session's start and end. C4, C5 and C6 are what is left of it.
