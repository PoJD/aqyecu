# Proposals — what could be done next

**Part 1 is every open proposal, a line each, with no explanation. Part 2 is why**,
item by item, under the same numbers. **Part 3 is what was closed**, so that it is not
proposed twice. Never mixed (*the owner*, 29/12/2026: the rule of
[`engine-health/plan.md`](engine-health/plan.md)).

- **One list for the three repositories** (*the owner*, 18/12/2026): the car, the engine
  ECU, the tools, the converter ([`canfuel`](https://github.com/PoJD/canfuel)) and its
  board ([`kicad`](https://github.com/PoJD/kicad)). A new idea is written here and
  nowhere else, in Part 1 and Part 2 in the same commit.
- **A proposal, never the plan.** Nothing here is a step until the owner names it.
- **An item leaves both parts** when it is done (for the document that describes it),
  taken into `plan.md`, or declined (to Part 3, with the reason in a line or two).
- **A new number follows the highest ever used**: A8, C91, D3, E16, F32.
- **No history here**: what each release and drive brought is in
  [`plan.md`](engine-health/plan.md), [`evidence.md`](engine-health/evidence.md) and
  [`ecu/changelog.md`](../ecu/changelog.md); this file in full, as it stood before it was
  condensed, is [at 5945b0a](https://github.com/PoJD/aqyecu/blob/5945b0a/docs/proposals.md).

---

# Part 1 — the open proposals

## A. Tests on the car, the intake on

| | what | needs |
|---|---|---|
| A1 | the crank wheel's teeth recorded on a sound card | the laptop's own input, or a card for 300–500 Kč; an evening, a session; *not now* (*the owner*, 18/12, again 30/12) |
| A2 | the manifold's pulses on the same recording's second channel | 200–500 Kč, an evening; *not now* |
| A3 | the injectors' current at the fuse, by a clamp | 1,500–2,500 Kč; after A1 and A2 |
| A5 | the plenum looked into through the throttle | nothing, 10 minutes, after a drive with pulls |
| A6 | the coolant tested for CO₂ | 500–900 Kč; only if the level falls |
| A8 | the idle without the ribbed belt; the steering held near its stop | a captured warm stop each; after the tensioner's film (`plan.md`) |

## B. Repairs and tests on the car, the intake off

| | what | needs |
|---|---|---|
| Stage 1 | plugs, leak-down and borescope on 3 in the soak's session | 1,500–3,000 Kč, half a day |
| Stage 2 | the camshaft out, the head on: 3's tappets, stem seals, stem and guide | 1,500–4,000 Kč, a day; only if Stage 1 names a valve and the soak does not hold |
| Further off | the head off; a running pressure trace in 3; the secondary ignition, 3 against 2 | after Stage 1 |

## C. The engine ECU

| | what | needs |
|---|---|---|
| C86 | the compression's strokes lost singly: a sum of squares by cylinder beside release 19's sums | `166` to `168` read further (`plan.md`, *What `166` to `168` have left to give*); an image |
| C89 | cylinder 3's two later steps at the top kept down to a load of 110, for warm air | a byte or two of the code; before the summer, with an image built for another reason |
| C87 | cylinder 2's knock threshold at 2,000–3,000 rpm where the exhaust's resonance is, and the knock control's limit there | an image; with release 21, if he confirms it (1/1/2027: the resonance's source is not found) |
| C90 | cylinder 4 three steps richer at a light load, from no other cylinder | an image; with the next one written for another reason |
| C91 | the air let go more slowly at a release, its pace a cell of the tuning over CAN: today's, 1.5 times and twice as slow | an image with some twenty bytes of code; F32 first; one drive of three rounds |

## D. A record of every drive

| | what | needs |
|---|---|---|
| D1 | a stub in the loom for the USBtin, so the display stays in on a capture | two wires and a plug |
| D2 | a logger that stays in the car | about 90 USD or 480 EUR |

## E. The converter and the display

None open: all closed 30/12/2026 (*the owner*). What was taken is
[`plan.md`](engine-health/plan.md), *The converter's 10.0*; what was not is in Part 3.

## F. The tools

| | what | needs |
|---|---|---|
| F15 | the learnt engine: the fourth round's verdicts on the captures behind `164`; the engine over 6,000 rpm and cold | an hour behind the drive, `lab/` |
| F32 | `tools/liftscan.py`: every release of the pedal, in gear and into the clutch — the torque's course, the kick, the engine's fall | half a day; before C91 is driven |

## G. A new board

None open: no revision B (*the owner*, 18/12). What one would carry is in Part 2.

---

# Part 2 — why

**Marks**: *measured* — on this car's recordings; *general* — engine or electronics
knowledge; *reasoned* — an inference; *not checked* — said so. Every price and
probability is an estimate, for parts and tools with the work done at home. S and H
numbers are [`engine-health/open.md`](engine-health/open.md)'s.

**In general.** The image in the ECU holds the symptom, not the cause. Three things
hold the work up:

1. **Nothing reads cylinder 3 with the intake on.** The bus has one engine speed for
   every 180° of crank and the ECU's frame a roughness, so a stroke's compression and its
   burn cannot be told apart, nor the inlet valve from the exhaust valve — A1, A2, or B.
2. **Data come only when the laptop rides along** — D.
3. **The converter's program memory is full**: a new figure costs an old one.

What the warm idle still counts comes at random, goes with nothing the ECU does, and
four fifths of it leaves with the electrical load on
(`evidence.md` S3, *What is left at the idle on release 13*): A8 alone bears on it.

## A. Tests on the car, the intake on — why

### A1. The crank wheel's teeth, recorded on a sound card

- **What**: G28's signal through 100 kΩ or more and a divider into one channel of a
  stereo line input, through a warm stop beside a capture; a new `tools/toothscan.py`
  times every tooth. The capture sets the time and names the cylinders.
- **Why a sound card**: the LHT00SU1 stops after half a second (*measured*); at the idle
  some 800 teeth a second (*general*) are inside any sound card's band.
- **What it settles**: some 58 speeds a revolution for the bus's two. The slowing before
  top dead centre is the compression, the gain after it the burn; 3 is read against 2,
  which shares its half of the wheel. **3 short in compression**: charge lost, a valve or
  the rings (H1). **Compression like 2's, the burn short**: dilution or deposit (H1, H13).
- **What it does not say**: which valve; that is A2's.
- **The same recording through an overrun reads the compression with nothing burning**
  (`lab/compress.py`, C82): 3 against 2 on the fuel cut at 1,500 to 2,000 rpm.
- 3 is put on its floor by a SET over CAN, no write. *Not checked*: G28's amplitude at
  the idle, where its wire is reached.
- **The laptop's own sound input may do for A1** (*the owner* asked, 30/12/2026; all of it
  *general*, not tried). A headset jack is one microphone channel: enough for A1, not for
  A2 beside it, and it wants a headset splitter. It takes tens of millivolts and feeds a
  microphone's supply out: a stronger divider than a line input's, and a capacitor in
  series. Windows' noise suppression and automatic gain off, or they spoil a steady tone.
  The laptop on its battery; its ground is the car's already through the USBtin, so the
  jack's ground goes to neither wire of G28. The 100 kΩ sits at the sensor's wire: a short
  there stops the engine. **Tried first at the desk**: a steady 800 Hz from a phone through
  the divider, the recording's periods even or not. A bought card needs a stereo line
  input; the cheapest USB ones have a microphone's alone.
- **Release 19 compares the compression on the fuel cut with nothing connected** (`166` to `168`: 3 no
  weaker than 2, `plan.md`, *Release 19*); A1 is then for the burn at the idle, or for a
  compression it leaves unclear.

### A2. The manifold's pulses, on the second channel

- **What**: a manifold-pressure sender or a piezo disc on the vacuum gauge's tee, into
  A1's second channel; `tools/pulsescan.py` folds it by cylinder.
- **How it is read** (*general*, *reasoned* here): 3's pull smaller than the others' — the
  **exhaust valve**; a pulse into the manifold at 3's compression or burn — the **inlet
  valve**; 3 like the others — rings, deposit, a liquid. On the dipstick tube the same
  pickup reads the rings.
- **Chance it tells**: about 1 in 2. The one reading of 3's valves with nothing taken off.

### A3. The injectors' current at the fuse

One clamp round S232's feed into the sound card: each injector's rise, needle bump,
length, or a missing pulse, 3 against 2 (H4). The front probe has since shown that 3's
fuel arrives (`evidence.md` S1, *The mixture by cylinder, from the front probe*); what is
left is a pulse dropping out in a swell, and no swell has come since `75`.

### A5. The plenum looked into through the throttle

A pool of oil or condensate that one runner could sip is the one thing outside the head
that could make a sawtooth with air and fuel right (*reasoned*; H18). The engine off.
Chance low: the lower manifold was washed and the swell came back at once.

### A6. The coolant's CO₂

H20, coolant into 3, is settled as very unlikely (`refuted.md` C44). Worth it only if the
level falls or the leak-down bubbles at the tank; a clear test does not clear a small weep.

### A8. The idle without the ribbed belt

The radiator fan coming on takes 13.7 ± 0.5 points off `IdleHealth` within two seconds,
all four cylinders alike, and four fifths of the ECU's misfires with it (1.04 → 0.22 a
minute). The first suspect is the belt's drive, loose while the alternator is lightly
loaded (*reasoned*; `evidence.md` S1, *The electrical load*). **Worth it if the
tensioner's film names the drive or leaves it open.** Three forms; which and when is the owner's:

- **The idle with the belt off**, captured, three minutes, the first left out, the lights
  and the blower off. **Only "calm" is decisive** — the scatter at about 0.86 of the
  everyday: the drive, or the alternator's output. "Rough" is not: the engine's load falls
  by a quarter to a third too. The battery alone feeds the car and the steering has no
  pump; that the water pump is the timing belt's is made sure of first. The alternator's
  pulley is felt by hand meanwhile: one with a freewheel turns one way only.
- **The steering held near its stop**, for ten seconds and no longer, five times a minute
  apart, in neutral, the parking brake on, the lights, blower and A/C off, begun when the
  fan has just gone off (one the fan runs into is not read). By `loadstep.py CAPTURE
  --cycles`: the scatter at about 0.85 — a load as such; about 1 — something of the
  alternator's own; between — nothing said. Free, and last in worth.
- **The alternator's small plug off** for three minutes. Not to be tried before it is
  known that it then stays without field, and what the ECU and the cluster file.

A cure is read by `loadstep.py`, the same loads on: the fan's step gone (the ratio 1 for
0.83) *and* the scatter with the fan off down to 2.0–2.4 rpm from 2.5–2.9.

## B. Repairs and tests on the car, the intake off — why

**The best return for cylinder 3 itself.** The soak is `plan.md` Step 3, with no reading
before it (*the owner*, 10/12); the readings are what the same session could add. *The
review of 10/12*, below, is what they rest on.

### Stage 1 — one session with the upper intake off, at home

The only way to the plugs, and through their holes to what names the cause. In order:

1. A drive with pulls, then a warm stop until 3 is in a swell, the engine off there, the
   intake off at once and 3 read first.
2. The plugs out in firing order, photographed: oily (H18), washed clean (H20), sooted, or alike.
3. The leak-down, 3 first and twice, then 1, 2, 4, **at the lowest pressure the tester
   holds first** — a valve late onto its seat is pressed shut by several bar.
4. The borescope in 3 with each valve open in turn; then 2 for a sound one.
5. The soak (`plan.md` Step 3), 3 and 4 first; then the leak-down on 3 again.

| 3's leak-down | reading | next |
|---|---|---|
| hisses at the **throttle** | the inlet valve | the port soak, read again; then Stage 2 |
| hisses at the **tailpipe** | the exhaust valve | the chamber soak, read again; then Stage 2, or S1 closed as *acceptable, cause known* (*the owner*, 4/11: no head off) |
| hisses at the **oil filler**, more than the others | the rings (H13) | the ring soak and the EPR flush |
| **bubbles** at the tank | the gasket or the head (H20 reopened) | the owner's decision |
| **like the others** | the fault is only running and hot, or the deposit's burn (H13) | the soak's capture; then the pressure trace |

### Stage 2 — only if Stage 1 names a valve and the soak does not hold

With the cam and tappets out and the cylinder held on air: 3's tappets and stem seals
renewed, the valve let down onto the piston to clean the stem and feel the guide, and
turned on its seat. It reaches all of H1 but a burnt or worn seat face.

### The repairs beyond it, with no reading first

| | repair | parts and tools | time | chance it mends 3 |
|---|---|---|---|---|
| A | the soak (`plan.md` Step 3) | 500–1,000 Kč | half a day a cylinder | 30–40 % |
| B | the camshaft out, the head on: all eight tappets, the stem seals, the stem and guide | 2,000–4,500 Kč | a day to a weekend | 15–20 % more than A |
| C | the head off: seats, seals, guides, chambers | 6,000–10,000 Kč at home, 15,000–25,000 at a garage | two weekends | 70–75 % |

B takes the timing belt off the camshaft's wheel; the belt of 8/12 can go back if marked.
C goes against the owner's leaning (no head off), and a burnt seat, which it alone
reaches, is a fixed fault that 3's level half hour on `58` weighs against. Between A and
B, a tester's hose with its valve core out and a compressor's air say where 3 hisses.

### Further off

- **A running pressure trace in cylinder 3** (1,500–6,000 Kč, the intake off and on
  twice): the best single reading there is, if Stage 1 leaves 3 like the others.
- **The secondary ignition, lead 3 against lead 2**: the spark's length says again that 3
  burns badly, not why.

### The review of 10/12 — cylinder 3 is inside the engine

- **Most likely at one of 3's two valves**: everything that can be moved off the cylinder
  was moved or renewed and 3 stayed 3 (plugs, leads, coil, injectors, gasket, meter, map,
  purge, belt, earths).
- **The odds** (*reasoned*, an order and no calibrated probability): a valve that does not
  close cleanly, by deposit or a dragging stem (H1 with H13) about 72 %; a tappet holding
  it off 8; deposit with the valves tight (H13) 6; oil down a stem or guide (H18) 3;
  coolant (H20) 2; injector 3's wire or driver (H4) 2 at most; not on the list 7.
- **The fault moves**: 3 runs level for minutes after a swell and once for 32 (`58`), so a
  deposit at a seat's edge or a sticking stem gain and a burnt seat, rings or a weep lose
  (`evidence.md` S1, *What the level states tell apart*).
- **What mending 3 would give** (*measured* on `58`): the grade from 61–67 to about 36–42,
  014 from 3–5 a minute to about 0.3 — not by itself the zero of *When S3 closes*.
- **The common part is this engine's own** (H0): no more money on it for S1 and S3.
- **Kept in mind of `refuted.md`**: A4 (12 bar on all four) excludes only a gross loss;
  D10 (3 out cold with a tick) is the strongest sign that a valve of 3 has hung before.

## C. The engine ECU — why

### What no image can do

For a seat, a guide or a ring the software only moves the margin: the fuel, the spark, the
swing and the detection gate already have. If the cause is an exhaust valve that does not
seat, a mask has a price: it stays hot where it leaks and can burn its seat (*general*).

### C86. The compression's strokes lost singly

*The owner*, 30/12/2026: a compression that is right most of the time and now and then not.
Release 19 sends sums, some 13 strokes a second; a stroke lost now and then is read from
their scatter, over some ten minutes of overrun (`plan.md`, *A compression that comes and
goes*). The sum of the squares by cylinder beside the sum would tell the same from every
stroke, several times sooner (*reasoned*), in bank 9 and on a page of its own, which makes
every other page slower. **Only where release 19's captures leave it open**, and never on a
compression already found even.

### C87. Cylinder 2 at 2,000 to 3,000 rpm: a knock, or the exhaust's resonance

On `166` cylinder 2's retard went to 12.75° twice, in 2nd gear at 2,540–2,640 rpm and a middling
to full load, the four decisions within a quarter of a second and the spark falling from some 24° to 12°
without ending them: a real knock ends long before (*reasoned*). *The owner*: the exhaust resonates
in that range (S17). Two ways, neither taken into release 20 at his word: the threshold of cylinder
2's own at 2,040 rpm raised to the highest the factory gives any cylinder there, and the limit of
the retard at 2,000 to 3,000 rpm lowered to 6°. **The first deafens it to a real knock by as much,
the second leaves one 6° to end in.** What it costs as it is: some 12° less spark in a
pull away, and the value put back at later presses (below). **The owner, 30/12: most likely never made, the
exhaust's resonance put right first; 1/1/2027: before him again** (below). **Release 20's page 13 speaks for a
sound, and does not name it** — four decisions as loud while the spark goes 9° later (`167`, `refuted.md` D21, *Release 20's drive*).

**Read again 1/1/2027** (*the owner*: the source of the resonance is still not found, so it may go into
release 21). Fourteen drives from `120` to `168`: **31 knocks at 2,000 to 3,000 rpm, every one cylinder 2's**,
23 of them on `166` and `167`; its retard over 6° for 7.3 s on `166`, 2.4 s on `167` and never on the other twelve (*measured*).
In the original's listing:
- **the threshold**: at 2,040 rpm cylinder 2 has the highest of the four already (`0xA0B5` + 15, 174 in the first column for 171 / 171 /
  169 on 1 / 3 / 4), so "the highest the factory gives any cylinder there" above is no step at all. The highest it gives
  anywhere is 179 (cylinder 4 from 5,880 rpm), 6 % more: 5 of the 13 decisions `167` has with their level at 2,000 to 3,000 rpm lie under it. All of them
  would want 188, a fifth more than today and over anything the factory has.
- **the limit**: how far a cylinder's retard may stand from the four's mean, by engine speed, slot `0x01EA`, `0xA1ED`:
  6 / 7 / 8 / 12 / 14 / 14 / 13 / 8 / 6 / 6 steps at 760 / 1,480 / 1,720 / 2,000 / 2,520 / 3,000 / 4,000 / 5,000 / 5,520 / 6,200 rpm. **12 and 14 at
  2,000 and 2,520 to 6 hold one cylinder alone at 6°**, two bytes, for whichever of the four it is; the value it
  remembers for the region is held with it, to 7.5°.

### C89. Cylinder 3's later spark at the top, in warm air

Release 20 gives cylinder 3 two steps more from 5,880 rpm **only where its own cell gives one
at all**, and that fades in from a load of 110: rounded, from 117 (`m59tune.cyl_step`; three steps
at 117, none at 116). In air at 10 °C the car stands over it: on `166` 121 in the middle over
6,240 rpm, under 117 in 3 to 7 % of the seconds there. The charge falls with the intake air's
warmth, some 4 to 7 % from 10 to 30 °C (*general*), so over some 6,200 rpm **a summer's day would
leave cylinder 3 without the three steps where it knocked** (*reasoned*; no pull over 5,900 rpm in
warm air is on file). Found by the first two images driven side by side (`lab/README.md`, *A new
image beside the one before it*), the desk's load standing 6 to 8 under the car's there. The two
steps given from a load of 110 whatever the cell rounds to would do. **Nothing asks for it in
winter**, and a warm pull with a knock of 3's over 6,200 rpm would.

### C90. Cylinder 4 richer at a light load

*The owner*, 31/12/2026: as few misfires while driving as can be, and the lambda by cylinder may stand uneven for it.
What it rests on is `engine-health/refuted.md` D21, *Cylinder 4 at a light pedal, by the fuel it is given*
(`lab/light.py`).

- **What**: in 4's fuel map the rows at 2,000, 3,000 and 4,000 rpm: **+3 at the loads 36 and 43, +1 at 50**, nothing from 60
  up; 1, 2 and 3 untouched. Nine bytes, no code. 4 then stands at +4 at 2,000 rpm, as its row at 1,480 rpm
  always has, at +3 at 3,000, and falls to today's at 60. 5th at 65–85 km/h (`A6` 40–75) loses a part of its level mixture under `A6` 60.
  4 burns 2.4 % richer than 1 at `A6` 30–48 today (0.1 % on releases 11 and 12): 3.2 with +1, 4.0 with +2, 4.7 with +3.
- **What to expect** (*modelled*): 4's misfires at a light pedal from 0.46 to 0.1–0.3 a minute, its weak strokes to a third, its
  roughness 0.85 → 0.6–0.7; those at the pedal's release fewer too, the same cells (*reasoned*). The lambda controller there
  −0.6 %. Not none: the car had 0.27 a minute on that fuel.
- **Why not more**: +4 and up was never driven there, and buys a twentieth of a count a minute.
- **How it would be read**: `light.py dose`, two or three drives; one drive's counts come in bunches.
- **Against**: a write for some three small misfires fewer in ten minutes at a light pedal, which nobody feels; the converter does not mind them.
  So with the next image, not for its own sake. It cannot be tried over CAN: since release 16 the tuning has no fuel cell
  for a light load alone, and `fuel 4 part` reaches 5th.

### C91. The air let go more slowly at a release

*The owner*, 1/1/2027, after a drive in a new Škoda Superb: the whole car jerks far less there
as the pedal is let go and in a change of gear; the engine's work should not fall away at once,
the engine braking and the fuel's cut kept; the cut's wait may grow from 1.2 s to 2 s at the
most if that were the only way. **His word takes C52 up again** (declined 27/12), and the
ECU's part of the jerk is a symptom of its own since, **S33** (`engine-health/open.md`; the
play, S31, stays closed). What it rests on: `engine-health/refuted.md` D28, *Read again
1/1/2027*, and `ecu/README.md`, *The dashpot*.

- **What the Superb has that no image gives** (*general*): a throttle the ECU moves itself,
  so the torque is led through nought by a rule; a flywheel of two masses; softer mounts.
  Here the plate is on a cable, the air behind it is let go by the idle positioner alone, and
  the drive has 27 to 36° of crank of play. **The play stays. What an image can move is how
  hard it is met.**
- **What is felt is not the fuel's cut** (*measured*): the kick is over by 0.6 s, the cut
  comes at 1.0 to 1.6 s and leaves nothing in the engine's speed against the road's. **The
  cut's wait is left as it is**: longer, it would take 5 to 9 % of the cuts away and nothing
  of the kick.
- **What sets the kick** (*measured*): the torque the engine takes in the quarter second
  behind its crossing of nought, to about the square root — and that is the dashpot's pace,
  a curve of six bytes on the engine speed (0.32 s at 2,000 rpm, 0.23 at 3,000).
- **What**: that curve slower from 1,000 to 3,000 rpm and as it is from 4,000, in both its
  copies, and the A/C's own where it would be the quicker: **12 / 14 / 16 / 22 / 28 / 34 today,
  8 / 9 / 11 / 15 / 28 / 34 for 1.5 times as slow, 6 / 7 / 8 / 11 / 28 / 34 for twice.** Not as
  three images: **one image whose pace is a cell of the tuning over CAN** (`ecutune.py`, step
  0 today's, 1 and 2 the slower two; 0 by itself and after a write; all 22 cells are taken, so one
  that is no longer used gives up its name from that release on, as the fuel's `low` ones did), some twenty bytes of code
  behind the curve's lookup at `0x206AB`, reached through the dispatch to bank 9 — bank 8 is
  full. The three are then driven one after another on one evening, and the way back is a
  request, not a write; a step between them, 1.25 times, costs nothing more. The target map, the spark, the cut and the idle are not touched.
- **What to expect** (*modelled* on 149 releases; a model of this kind failed once, D28): in
  gear the kick × 0.86–0.89 at 1.5 times and × 0.79–0.83 at twice, and the deceleration
  there as slowly again — half of it at 0.45 and 0.6 s for 0.3, all of it in the end. **In a
  change of gear more**: the clutch opens 0.53 s after the pedal at the median and the play
  is met at 0.47–0.6 s today, behind the clutch's opening in about half the changes; at 1.5
  times it would be met at some 0.65–0.7 s and at twice at 0.8 s, behind the opening in
  more than four changes of five and in nineteen of twenty — the kick before the clutch
  mostly not there. **Not the Superb's**: a tenth to a fifth in gear.
- **The price, and it is certain**: with the clutch open the engine falls as much later. It
  is 243 rpm down 0.8 s behind the pedal today and 503 at 1.0 s, and his upshifts already
  close the clutch with the engine 351 rpm over the new gear's speed (`166`); that would
  grow by some 340 rpm at 1.5 times and 670 at twice, 0.8 to 1.0 s behind the pedal (*modelled*, and poorly: D28), for the clutch to take up
  or the change to wait for — the Superb's own habit. The flare as the clutch opens (45 rpm
  today) grows with it. Over 4,000 rpm nothing changes: a change of gear out of a pull is
  as today. With the brake pedal down the dashpot runs as without (*measured*): 0.3 s more
  of some 10 Nm is under 0.1 m/s of the car's speed.
- **How it would be read**: F32, on one drive — three rounds of the same road, a round a
  step, each some thirty releases in 3rd and 4th from a light pedal at 2,000–2,800 rpm and
  ten upshifts: the kick in gear (63 ± 6 rpm in 3rd, 80 ± 6 in 4th today), the kick before
  the clutch, the engine over the new gear at the clutch's closing, the flare. **Kept**: the
  kick a tenth down or more and the hang one he does not mind; his word decides, and the
  kept step is then the next image's own curve.
- **A second form, only if the first gains and the hang is what stops it**: the slow curve
  only while the engine's speed stands on a gear's own at the road's speed, the factory's
  once the clutch has let it leave — code that asks for a gear, some thirty bytes more.
- **Looked at and not proposed**: *the released pedal's spark* — release 7 let it fall with
  the load, which put its fall of 20° into the crossing, and the kick grew (19 ± 3 % at the
  wheels, D28; 7 ± 4 % in the engine's speed in 5th); a table that lets it fall later still
  feeds the hang with the clutch open and was declined as C30. *A hold before the air is let
  go*: the engine flares under an open clutch. *A spark ramped late before the cut*: the cut
  is not felt. *The fuel's cut later*: above.
- **With it**, as the image is written anyway: C89 and C90.

## D. A record of every drive — why

### D1. A stub in the loom for the USBtin

The USBtin takes the display's connector, so a session has one or the other and a capture
never holds 0x600–0x607. A short two-wire stub off the CAN pair gives both, and the
converter's frames could be held against `idledips.py` in the car. Kept short at 500 kbps
(*general*); nothing on the board changes. *Not checked*: why it was never done.

### D2. A logger that stays in the car

A bought module that only listens, writing every frame for the tools to read. **It gives**
every drive as a capture: swells and slow or lean reopenings with no "teď", a hot day's
pulls, no photographs of the display. The ECU's own frames carry what the K-line was for.

- **[CANedge2](https://www.csselectronics.com/products/can-bus-data-logger-wifi-canedge2)**,
  about 480 EUR: the one found that does all of it as bought — listen-only, from about a
  second after power, files pushed over the garage's Wi-Fi; MF4, so a small converter.
- **[WiCAN Pro](https://www.meatpi.com/products/wican-pro)**, about 90 USD: open firmware,
  text files; an OBD-II plug (wired at D1's stub), wakes on the charging voltage unless fed
  switched, files fetched by hand.
- A Raspberry Pi starts too slowly for a cold start's first frames.

*Not checked*: where it sits, what powers it, what each loses of the ECU's burst.
*From the makers' pages, 22/12; none tried.*

## F. The tools — why

### F15. A learnt engine beside the fitted one — neural networks on the recordings

*The owner*, 25/12: for the learning of it more than for what it gives. Steps 1 to 7 are
done and scored, and on 30/12 so were a whole drive at the desk with its mixture, the two
other ways of teaching, the kept models on `147`–`164` and a larger network:
[`lab/README.md`](../lab/README.md). **What is left**:

- **The fourth round**, blind, by the rules already written (`lab/fourth.py`): the frozen
  models on the captures behind `164` — the knock's line fitted anew, 1 and 4 counted at
  last or not; the cell taught on over the orders against the kept one. `165` and
  `166` are read: the knock's count inside; one capture more for the other verdicts.
- **Wanting**: the air and the torque over 6,000 rpm (`166`'s 27 s from 6,200 rpm on are
  the first to hold there); the scatter of one burn and the next off the idle; the desk's
  engine cold; the clutch.

It would not answer a rule never run better than the twin. It could give the engine off
the idle without each mechanism reasoned, the falls' tail, and a second opinion. Nothing
waits for it.

### F32. `tools/liftscan.py` — every release of the pedal

S31 was read twice by scratch scripts (24/12/2026, 1/1/2027), and the second reading had to
be made anew. A tool from the ECU's frames and the bus alone: every turn of the closed
throttle's flag with the car moving, **in gear** — the plate, the load, the spark and the
ECU's net torque behind it, when the torque goes through nought, how far the engine falls
under the gear's speed and swings back, the car's deceleration and when half of it is there,
the cut — and **into the clutch** — when the clutch opens, the flare, the engine's fall, and
with `revmatch.py` the engine over the new gear at the clutch's closing; by gear, by engine
speed and by the tuning's step that stood (C91). `aftercapture.py` would run it. **Before
C91 is driven**, so that what is expected is written in its terms first.

## G. A new board — what one would carry, if ever made for another reason

1. **The crank and cam sensors read directly** (G28, G40): every tooth timed on every
   drive. Only after A1 has shown it worth having.
2. **A header for the USBtin** (D1). A K-line transceiver has little left to do.
3. **The transceiver's STBY on a pin and a hold-up supply**, so that the trip is saved as
   the ignition goes off: up to `PERSIST_INTERVAL_MS` is lost today, about 0.17 % on
   `FuelAvg`. About 1000 µF, or 470 with the transceiver in standby; first the display's
   5 V measured at ignition-off. The sizing: kicad's
   [`revision-b.md`](https://github.com/PoJD/kicad/blob/c54ff99/canfuel/docs/revision-b.md).

---

# Part 3 — closed

## Declined, settled or tried — not to be proposed again

Closed by the owner unless said; back only on his word or on the condition named. Numbers
that are not here were done or taken into the plan. The figures behind each:
[this file at 5945b0a](https://github.com/PoJD/aqyecu/blob/5945b0a/docs/proposals.md).

### The ECU — the idle and the trim

- **C4, C5, C6** the altitude factor out of the idle air, the throttle bodies on the bench,
  the old one back (22/12) — the model is fitted; nothing shows the factor at the idle (`refuted.md` C46).
- **C11** the idle's byte sets in the other order; **C12** which change took the swell
  (22/12) — the ECU trims the four itself; the swell is gone.
- **C13** an ECU-side gesture before a SAVE or RESTORE (20/12) — `--confirm`, `--persistent` and the ECU's checks do.
- **C17** a spark of each cylinder's own at the idle (22/12) — the trim does it by fuel (`refuted.md` C37).
- **C19** the coil's charge at the idle (24/12) — the coil, leads and plugs are new and moved nothing.
- **C20** the injection ended earlier (26–27/12) — nothing with the four level, hot
  (`141`) or cool (`145`); the image runs thirty teeth all the same (`evidence.md` S1, *The injection's end closed*).
- **C22** a trim that steps on weak strokes; **a target at the crank wheel's term** (22/12) — it settles within a step of the rule that runs.
- **C24** the trim's four kept through a cold start; **C39** each stop begun on the centre
  (24/12) — replayed on 241 minutes: 0.06 ± 0.09 of a point worse.
- **C25** the crank wheel's pair in the ECU's roughness, the misfire gate raised (24/12) — it
  would silence counts, not mend them (`ecu/README.md`, *Misfire detection*).
- **C28** the two adaptations given where 032 stands (22/12, twice; re-read 28/12) — once
  learnt it moves no fuel with the loop closed, and in the open seconds some 2 % (`lambda-adaptation.md`, *Where each cell learns*).
- **C45's byte**, the learnt idle air free to settle in one stop (24/12) — the stand after every write does it.
- **C46** the idle's spark three degrees earlier (24/12) — the slow swing up 15–20 % at the least for 4 points.
- **C50** the cold start's first half minute (26/12) — an ordinary cold start is no rough one (`136`).
- **C53** the stabiliser on from the moment it is armed (27/12) — the stand takes the hang
  away; in a slow roll in gear it would be on where it is not today.
- **C56** the front probe's threshold (26/12) — 550 mV made the idle 0.08 % richer and nothing else (`142`).
- **C58** the crank wheel's two constants without a write (27/12) — within 2 rpm of the
  image's on 36 stops. For the day the crank's sensor or wheel is worked on, a new image does as well.
- **C65** the conditions at each misfire kept by the ECU (28/12) — a capture has them.
- **C66** what held the idle's timed spark, counted (27/12) — `abtest.py` would show it.
- **C68** the trim waiting out an arrival (28/12) — replayed on six stands: worse either way, 5.62 and 6.79 steps off its rest for 4.34.
- **The trim's targets over CAN**; **an idle alternating between two targets** (27/12) —
  the target stays the recipe's; the difference is at the noise's limit.
- **The last tooth's law stronger or weaker** (`tooth64`, `tooth32`; asked of the twin 25 and 27/12) —
  a point or two, under what an order tells; weaker gives a twentieth of the counts for a fifth of the calm.
- **A richer idle bias** (`refuted.md` C39); **a higher idle** (`refuted.md` D9).
- **At the desk, 24/12**: the stabiliser in another shape; the air regulator's bytes at the
  warm stop — each a trade of the steps for the slow swing, or too late to matter.

### The ECU — driving

- **C82** the crank's teeth round each dead centre on the overrun's fuel cut (30/12) — done, in release 19:
  0x6B6's page 12, `tools/teethscan.py` (`ecu/README.md`, *The crank's teeth on the fuel cut*). Bank 8 is full with it.
- **C85** a fault of our own for a moved camshaft (30/12) — done, in release 20 (`ecu/README.md`, *A fault for a moved camshaft*).
- **C88** how loud each decided knock was (30/12) — done, in release 20, read on `167` (`ecu/README.md`, *How loud each decided knock was*).
- **C26** the knock at part throttle (24/12) — no cell of the map knocks.
- **C30** the closed-throttle spark's column at load 22, and a time on the switch (24/12) —
  release 7's raise did not soften the release, and the engine would hang in the changes (`refuted.md` D28).
- **C34** the fuel back at a pedal taken up again (24/12) — none of seven cuts was felt.
- **C35** a smaller lambda swing at a light load (24/12) — `116` weakened it; nothing felt.
- **C37** the full-throttle spark by cylinder, and **C38** the ECU stepping it by its own
  knocks with a set for 95 (24/12) — C37's question came back as C72 and is in the ECU since
  release 16; C38 is much code for a spark found by driving, and he drives on 100.
- **C80** the cylinders' added spark taken back by the ECU itself in a long, hot drive — by its
  knocks or its own count of full throttle, back with the cooling (29/12, *the owner's* idea, and
  his condition: only if it gains) — every way of setting the four lies within 0.4 % of torque
  and a fixed later four knocks least; no room in bank 8 or in a pass either
  (`refuted.md` D21, *The heat of a long drive*). C38's kin. Back if a captured motorway drive
  shows a fixed four that is clean cold and over the limit hot.
- **C52** the air let go more slowly at a release (27/12) — its model failed its one test; S31 is accepted.
  **Taken up again at his word, 1/1/2027: C91** — its pace over CAN, read on the car and not on a model.
- **C57** time back in a pass at speed (27/12) — not needed then; taken up as C75.
- **C75** room in a pass (30/12) — tried in release 19: the status's CRC a half byte at a time, the trim's
  part out of a pass with nothing for it. It paid for the knock's counts and gave 0.1 ms at a light load;
  **nothing to speak of at full throttle** (`ecu/README.md`, *Release 19*). Back when something has to run with every
  pass at speed: the frames are 1,100 of our 2,660 states there, and only fewer of them would give more.
- **C59** the spark at 5,600 rpm a step back in cold air (27/12) — the knock as it is is
  acceptable; back on a drive that reads like `136` (17 in 175 s).
- **C69** fuel for two cylinders at full throttle (28/12) — +3.1 % left cylinder 2's knocks
  where they were; the question became the spark's (`refuted.md` D21, *The knock as a rate, by cylinder*).
- **C73** the lambda loop barred through a lift by one byte (29/12) — it acts on every
  released pedal. Back if a reopening reads LEAN with release 16's hold (none of 41 did).
- **The last tooth's law off the idle** (25/12) — the misfires there follow the pedal, a
  knock wants spark taken (`evidence.md` S3, *The misfires counted while driving*).
- **At the desk, 24/12**: the fuel drawn back less as the pedal closes; the loop closed
  sooner after a cut; the driveline damping over 2,200 rpm — no gain shown.

### Over CAN and the other units

- **C61** 098 asked for over CAN (26/12) — a write does not need it: the adaptation is in the EEPROM.
- **F18** the instruments' "no communication" after a write (26/12) — left alone; it bears on no reading.
- **014 from the ECU as it stands** — not possible (canfuel's `refuted.md` B13); the ECU's own frame carries it.

### The converter, the display, the board

- **D3** a ring of the last drives in the EEPROM (25/12) — D2 would carry more.
- **E1** the PIC18F26K80, 64 K (21/12) — not ordered.
- **E5** the slow reopenings counted (25/12) — `tipinscan.py` reads them off a capture.
- **E6** the drive's own trip set, timed accelerations, mean speed, the oil-check reminder (30/12) — of it only the tyres were wanted.
- **E7** the fast arithmetic given up for memory (30/12) — the last resort, and not needed: 0x603 and figures with no tile pay.
- **E8** sensors on the display's analog inputs (30/12) — closed with the rest.
- **E12** the roughness less the wheel's part, misfires standing and moving apart, knocks outside a pull (30/12) — the roughness stays as it is, wheel and all.
- **E16, the compression by pair** on the display (30/12) — `166` found the differences small; the captures have it. **The camshaft's edge** — release 20's fault shows it.
- **The display's own warnings, lamp, pop-up and shift light** (22 and 25/12) — they disturb him; the figure's colour stays.
- **The engine lamp on 0x604** (22/11) — the cluster shows it.
- **`IdleHealth` on another scale** (8/11, 18/12) — every capture since 24/9 is read on it.
- **0x605 by pair** — superseded by the camshaft's mark (18/12).
- **A revision B of the board** (18/12) — Part 2, *G*.
- **Read against what is sold and not proposed** (22/12): launch control, a flat-shift
  limiter, anti-theft, the engine lamp as a knock lamp, an idle speed from the seat, a rev
  limit by the coolant, the other units' faults on the display, engine hours in the ECU,
  anything that takes an emissions monitor out.

### The tools

- **F5** VCDS's fault texts from its installation (19/12) — `faultwords.py` has its own.
- **F13** mfd15's `odss.py` checking values (25/12) — it sees the configuration alone; he looks at the pages.
- **F28** the twin's engine at a start and in the cold (28/12) — of use only when a change of the cold idle is taken up.

### The car

- **A4** the vacuum gauge filmed through a swell (22/12) — no swell has come since the fuel maps.
- **A7** the six resistances at the ECU's plug (22/12) — 3's fuel arrives.
- **The cranking speed by cylinder from the bus** — tried, not readable (−3 ± 7 rpm).
- **For S1 and S3 the reviews would not spend on**: 6n for the idle, 8u the rail's gauge,
  8af the supply's cables, 8ag the breather, 8e's checks, H2's leak, H8's throttle — none
  can pick a cylinder; more cleaner in the tank or another hydrogen clean — five tries,
  nothing kept (H13).
