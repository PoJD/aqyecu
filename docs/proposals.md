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

## Where the work stands, and what holds it up — 19/12/2026

*From the review of 18/12/2026* (*the owner's request*: the three
repositories read for what would move the car's open symptoms on —
software first, hardware where it helps — and for figures the converter
could show as cars do today; *agreed with the owner* as a review). What
it proposed first is done: the ECU's own frame 0x6B0 (was C1) is in the
ECU since 19/12 (`…-wot3-tel2`, `90`, `91`; `ecu/README.md`, *The ECU's
own figures on the bus*), read after every capture by
`tools/aftercapture.py` (was F1), and **the converter's version 3.0,
which reads it** (was E9, with E2, E3 and E4), **is in the car since
19/12** (canfuel's
[`changelog.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/changelog.md)).

**The image in the ECU holds the symptom, not the cause** (*measured*,
`88`, `91`): the four cylinders within about 3.6 % of a stroke of their
mean, 014 about one a minute, the grade 40. What makes cylinder 3 short
is not named — H13, H1, H0, H20, H4 in the ranking's order (H4 to fifth 21/12) — and the
confirmed steps are the
spring's session (`plan.md` Step 3) and, first, **the owner's word on
the trim** (`plan.md` *Next*). **`…-wot4-air-tel7`'s drive** — **written 21/12** and driven on
`102` and `103` and closed there (*the owner*, 21/12: the knock watched
on the MFD; its warm stop and the pulls over 30 °C dropped): the front probe at every conversion on a third frame (was C15
here; `ecu/README.md`, *The front probe at every conversion*; **read by
the tools since 21/12**, was F7 here — the same ripple at half the
error, the second harmonic the first one's distortion, the lambda
controller's hold to a pass: `engine-health/open.md` S1, *The probe at
every conversion*) and the
spark taken off by the intake air from 5,000 rpm (`engine-health/open.md`
S4, *The knock by the intake air*, *Release 3 read*). **C14's evening —
the idle's bytes in four sets, one standing evening on release 3, no
write** (was C14 here) — and **the idle's four bytes trimmed
by the ECU itself** (was C18 here: each cylinder's roughness levelled
as the engine runs) — **both done in one evening, 21–22/12**
(`engine-health/open.md` S1, *The trim on the car*, *One contrast at a
time*): the trim built 21/12 as `…-air-tel8`, **release 6 since the audit's A016 held
release 4 and its A017 release 5**, written the same night (`ecu/README.md`,
*The idle's bytes trimmed by the ECU*, *What the audit changed*, *What
the audit changed again*;
`ecu/cylfuel.py trim` replays its
rule), **with the SET taken with the engine running in it** (was C16
here: the sets alternated inside one stop — from release 5 standing at
the idle only; *The requests with the
engine running*), which C14's sets were sent by.
**`wot4` and `tel3`** (were C7 and C8 here, with C9 and C10) **were
written in one image 19/12 evening** and read on `92`–`94`
(`engine-health/idle-log.md`): the knock held in 5th as predicted, the
second frame VCDS's field by field but for the idle's spark, the
fault memory cleared over CAN. **That spark** (was F5 here: 0x6B1 to
carry the idle's spark as VCDS shows it) **was read in the code and
built the same night as `…-wot4-tel4`, and written** the same night
(`96`: 003.4 agrees at the idle; its reasons in
[`plan.md` at ae227e4](https://github.com/PoJD/aqyecu/blob/ae227e4/docs/engine-health/plan.md),
*`tel4` — why*).

**Three things hold the work up:**

1. **Nothing reads cylinder 3 with the intake on.** The bus carries one
   engine speed for every 180° of crank (canfuel's
   [`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
   Trap 6), and the ECU's frame carries its roughness, not each tooth,
   so a stroke's compression and its burn cannot be told apart, nor the
   inlet valve from the exhaust valve; every reading that could name the
   cause sits behind the upper intake (*The review of 10/12*, below) —
   or is A1 and A2.
2. **Data come only when the laptop rides along**: 91 captures. An
   everyday drive leaves the display's photographs, since 19/12 with the
   ECU's own figures on them — **032 among them** (Adapt1, Adapt2; a
   need that moves up to thirteen points from day to day,
   [`lambda-adaptation.md`](engine-health/lambda-adaptation.md)), the
   knock control's retard, the misfires by cylinder. What a drive still
   wants VCDS for: the fault memory, 003 and 055
   ([`vcds.md`](engine-health/vcds.md), *What VCDS is still needed for*)
   — what `tel3` is for ([`plan.md`](engine-health/plan.md)).
3. **The converter's program memory is full**: 126 bytes free of 32,768
   at version 3.0, about 1.1 KB at 5.0 after canfuel's `optimisation.md`
   §13 (canfuel's `README.md`, its generated block) — E7; the larger PIC
   (was E1) is closed.

**What the owner took from it, 18/12 evening, still open**: **A1 and
A2 — not now**, they do not
draw him for the moment. The rest stands as proposed; the spring's
session (*B*) and `plan.md`'s other steps stand as they were.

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
with an output is about 1,500–2,500 Kč; after A1 and A2. **21/12: the
front probe read by cylinder answered it for the floor** (`open.md` S1,
*The mixture by cylinder, from the front probe*) — fed alike, 3's gas is
not lean of 2's, so its fuel arrives; what the clamp would still read is
a pulse dropping out in a swell, and no swell has come since `75`.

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
(*The review of 10/12*, item 2). **21/12**: the front probe read by
cylinder has 3's fuel arriving at the floor (`open.md` S1, *The mixture
by cylinder, from the front probe*); a raised resistance in 3's branch
is no longer asked for by any reading.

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

### C11. The sets of the idle's bytes again, in the other order, and once on unchanged bytes

*New 20/12, from the audit's A013.3.* The sets `plan.md` names read
the base after a drive with pulls, A, F and B each after a calm drive
that brings the intake air back to the stop before's start (*the
owner*, 20/12, on A014.3), always in that order, so each set's stop
starts from another history. **In part done 22/12**: C14's stops one
after another, B first and last — the probe's contrasts held within two
steps, **the strokes' work did not** (1 +6.5, 2 −6.4 points between the
two B's), so the order and the time do move the levels. A second
evening — **B before A**, and **one stop on the image's own four after a
stop** (the restart and the calm drive alone, nothing changed) — would measure what the
order and the restart move by themselves, beside what the bytes move. Its
cost: another two hours at the car, no write. **The first evening
(20–21/12, `98`–`101`) showed 0x6B2 settled on the base, A and F and
every stop held whole** (B's across two starts, labelled on the
owner's word).

### C12. Which change of 14–17/12 took the swell

*New 21/12, from set F (`100`).* The factory's split at the idle on
today's calibration gave 3 its old floor and no swell (`open.md` S1,
*No swell of 3 since the fuel images*). **One such stop proves
little** (*the owner*, 21/12): the original map had stops on the floor
without a swell too (`67`, `72`), so first a second and a third F
stop — **the second done, `113` (22/12, 20 minutes), again without a
swell**; if the swell stays away on them, something else the images
of 14–17/12 changed took it: the spark 8 steps earlier at the idle
(`81`), the lambda controller's smaller swing and the throttle model's
fit (`85`, together), the misfire gate (`86`, counts and does not act).
A `-tel6` image with **one of them taken back at a time**, set F's four
written over CAN for its stop, would say which — the spark first (one
recipe step, `ecu/sparkmap.py`), then the swing, then the fit. What it
gives: the swell's own cause apart from 3's floor — for H23 and H8 if it
is the fit, for a lean margin's kernel if it is the spark (`open.md`,
*Re-read 21/12, set F*). Its cost: a write and a captured evening for
each, every one on a long warm stop (a swell's first minute has ranged
0–17); risk none beyond F's own misfires on that stop.

### C17. A spark of each cylinder's own at the idle — 3 fired earlier alone

*New 21/12, the owner's question: what else in software could mask or
remove 3's fault, the mixture's or the burn's.* **Behind C18** (*the
owner*, 21/12: the spark was seen to do nothing for 3; C18, the trim, was the
better chance and is read: it levels the mean, `open.md` S1). **Its ground as
first written here — "a slow burn wants its spark earlier" — was
measured against on 13–14/12 and should not have been given**: the
spark series (`70`–`73`, the factory's fuel, the idle's spark from
−4.4° to +9.8°) left 3's floor at −7.1, −8.5 and −7.0 %, **−0.13 ± 0.09
points a degree where a slow burn gives +0.4**, and its weak strokes,
its swells and 014 flat (`engine-health/open.md` S1, *The spark series
read*; `engine-health/refuted.md` C37). **What is left of it**
(*reasoned*): 3 answered the spark as the other three did — the
engine's work for its charge rose 1.7 % a degree on all four — so a
spark of 3's own would lift **3's mean** by about that, and three to
five degrees would stand in for some of B's fuel; **its weak strokes
and the misfires counted on it, which the fuel took down sevenfold
(`100` against `101`) and the spark left where they were, would come
back with the fuel taken off.** A lever on the level alone, traded
against the one that also takes the weak strokes. *Not read*: the
idle's spark is fired at a time, not at an angle (`ecu/README.md`, *The
idle's spark is fired by time*), and where a cylinder's own offset
would enter that. It hides; a seat that leaks goes on leaking.

### C19. The coil's charge at the idle

*New 21/12, the same question.* A stronger spark lights a diluted or a
lean charge more surely (*general*). The ECU sets the coil's charging
time by engine speed and the supply; longer at the idle is a
calibration change, both pairs (the coil fires 1 with 4 and 2 with 3).
*Not read*: where that table is, and how near the coil's limit the
factory's charge stands. The coil, the leads and the plugs are new and
moved nothing, so the spark's energy is not short by a fault — **a low
chance**, and cheap only if the table is found while C17 is read.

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

### C22. A trim that reads the weak strokes, not the mean

*New 22/12, from `108`.* The trim levels the ECU's mean roughness and on
its first evening took 3 to 134, where its weak strokes were 4.2 a
thousand for 1.6 on B (`engine-health/open.md` S1, *The trim on the
car*, *Weak strokes by the cylinder's own byte*). A step on **the number
of weak evaluations by cylinder** in the window — the cylinder with most
gets one, the one with fewest gives one, the sum kept — would aim at
what is counted and felt. Cheaper and duller: the same trim with **a
reach of its own on 3** (none below 136), or the rule as it is about
another centre. *Reasoned*: weak strokes are few — some two a minute a
cylinder on B — so its window would be many minutes and its steps rarer.
A desk replay first (`cylfuel.py trim` has the captures), then a write,
the auditor's review and an evening. **It hides, as every fuel does.**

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
  them); S12's rare reopenings with no "teď"; a hot day's pulls with no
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

### E5. Figures for the open symptoms

*New 18/12.* 0x606 and 0x607 are full, so these are a frame of their own,
rows in the TRI file and a longer drive record (224 bytes of the EEPROM
are free). Need the program memory: E7, or what is left at 5.0.

- **Slow reopenings a drive** (S12): `tipinscan.py`'s rule — a
  full-throttle reopening whose torque takes half a second or more to come
  back.
- **The share of the warm idle spent in a swell**: the weakest cylinder
  under about −15 %. It is what `plan.md` Step 3 is to move; a mean over
  the drive blurs floor and swell.
- **What the drive was before its stops**: the highest engine speed, the
  seconds above 3,000 rpm, the pulls — the question of `calm1`, out of the plan since 21/12 (whether a stop
  swells without pulls before it) from everyday drives.

### E6. Figures a car shows today

*New 18/12, the second aim.* With code (the memory: E7): the gear engaged (engine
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

*New 18/12, the other way to the larger PIC (closed 21/12).* What is left to give back (the
start's watch and the stroke tracker left with version 3.0): 0x603's diagnostics, about 0.5 KB (*measured* 18/12 night on
canfuel `02e5e1a`, the map's function sizes; the owner still reads them,
18/12 night), and the fast arithmetic of canfuel's `optimisation.md` §4
and §5, 1,230 bytes (a build with plain `/` and `*`: 32,594 → 31,364 on
`02e5e1a`), which changes no figure — the divisors are exact — but costs
time: a division about 1,030 cycles against 300, a multiplication 850
against 140, so the 0x600 gather from about 3 to about 6.5 ms of its
25 ms slot and the worst pass up by about 4 ms (*reasoned*), against a
receive FIFO of about 14–15 ms on the bus with 0x6B0 (F2). The larger
PIC that would have made it moot is closed (21/12). **`FuelCntRaw` gives none**: it is a row of the TRI reading
0x480 itself, no byte of the firmware (canfuel's `install.md`, its check
of `FuelNow`).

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

### E10. A gesture that switches the ECU's trim off

**Built: canfuel's 6.0, cut 21/12, not yet flashed** (canfuel's
`frames.md`, *0x6B8 … switched by the brake*): the brake three times
within seven seconds, FIX or RESTORE. **Its one open point is measured
since `114`**: the brake's bit (0x1A0 b1 bit 3) shows every press with
the ignition on and the engine stopped. Leaves this list when 6.0 is
in the car.

*The owner's, 21/12, with the trim's design* (`ecu/README.md`, *The idle's bytes trimmed by the ECU*, *The switch over
CAN*). **For canfuel, once an image that trims is in the ECU.** A pedal
gesture, as the fault memory's clearing has from version 4.0, the
ignition on and the engine stopped — the ECU judges this request only
before the start — on which the converter sends one request on 0x6B8
that takes the learning out, and another (or the same again) that puts
it back, a RESTORE. **What the first one is was decided by him and is
built in the ECU** (21/12 evening, `…-tel8`): **FIX**, operation `64`
with four noughts, on which the ECU saves the image's four — back to
set B, the trim off (`ecu/README.md`, *The switch over CAN*). The
request carries the number after the last one processed and the CRC-8;
0x6B2 gives the number; **it would be the second frame the converter
may send**, on his gesture alone, as the first. The trim has
run on the car (22/12); until 6.0 is in it `tools/ecufuel.py --fix` (or a SAVE)
from the laptop is the switch.

### E11. The idle's four bytes live on the display

**Built: canfuel's 6.0, cut 21/12, not yet flashed** — CylConfig's
digits the steps from B (5555 is B), Learn whether the trim runs.
Leaves this list when 6.0 is in the car.

*The owner's, 21/12* ("in the end the four corrections, as they
move"). CylConfig (version 5.0) is one number with a digit for an even
byte from 128 to 140; **a trim steps by one byte and takes from the
smoothest cylinder, so on an image that trims the number reads "not
known" most of the time** (the replay's sets: 129 / 136 / 132 / 131
and the like; odd bytes, and bytes under 128, have no digit). What
would show them: the four as steps from the image's own — −4 to +4, a
row a cylinder or two digits each — and whether the trim runs (0x6B2's
source: the ECU's own, or a request's). The frame needs nothing: 0x6B2
carries the four in force after every step. **Costs** program memory
(E7) and rows of the TRI; the image's own four are not in the frame
once the trim has moved them — a constant by the release, or the bytes
shown as they are. Its shape was his and is in 6.0.

---

## F. The tools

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
- **`timing.md`'s rate table** (357 frames a second, the captures',
  where the adapter has dropped three quarters of 0x480 and a fifth of
  0x288) **recounted on the bus's own traffic**: about 445 to 470 a
  second, with 0x6B0 about 540 to 570 (*measured*, `88`, the accepted
  traffic rebuilt with 0x288 and 0x480 behind every 0x280). Version 3.0
  carries the bus's figure in `timing.md`'s FIFO row already, and counts
  lost frames on 0x603 (b2 RxLost, with JP1); what the converter's
  receiver takes of the burst is canfuel's `spec-3.0.md`, *the
  receiver's losses*;
- ***not checked*: the adapter with a filter set** (its acceptance
  mask), so that only the identifiers a capture keeps fill its two
  buffers — whether it then loses less of the burst. One capture of a
  few minutes at an idle, beside one without.

The tools here read the fuel by 0x480's counter and every stroke from
0x280, which is always caught; *not checked* tool by tool: that none
reads a rate off 0x480's or 0x288's frames.

### F8. The ripple off the idle — the ring read through a drive

*New 21/12, from the ring's first reading (was F7; `engine-health/open.md`
S1, *The probe at every conversion*).* Every reading of the probe by
cylinder is a warm standing idle: `probecyl.py` takes the cycle's phase
from the mark's stroke count, which only a standing run has. **0x6B3
carries the ECU's own cylinder counter in every frame** (b7), and 0x280
the engine speed: a phase kept through a drive — the counter's turns
held to the speed's integral — would read the same ripple at a steady
2,000–3,500 rpm, 5 to 3 samples a cycle, each dated by the scan's place.
What it would say: **whether what the engine adds to the contrasts is
there off the idle** (4 the richer of 1 and 4, 3 level with 2 at equal
bytes), where the four maps feed other cells and the valves, the
branches and the injectors each stand differently — for H13, H1 and H4
by the load it lives at. *Not checked*: that the ripple survives the
faster gas (less mixing, less time at the probe) and the probe's own
lag at 20–30 Hz; the gain there is not the idle's and would be fitted
on the maps' own cells. At the desk, on `102` and `103` as they are.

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
- **For S1 and S3 the reviews would not spend on** (*the owner decides;
  `plan.md` is unchanged*): 6n as a reading for the idle (A7 is its
  reshaped form), 8u the rail's gauge, 8af the supply's cables, 8ag the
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
session's start and end. C4, C5 and C6 are what is left of it.
