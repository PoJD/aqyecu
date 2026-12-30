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
- **A new number follows the highest ever used**: A8, C85, D3, E15, F31.
- **No history here**: what each release and drive brought is in
  [`plan.md`](engine-health/plan.md), [`evidence.md`](engine-health/evidence.md) and
  [`ecu/changelog.md`](../ecu/changelog.md); this file in full, as it stood before it was
  condensed, is [at 5945b0a](https://github.com/PoJD/aqyecu/blob/5945b0a/docs/proposals.md).

---

# Part 1 — the open proposals

## A. Tests on the car, the intake on

| | what | needs |
|---|---|---|
| A1 | the crank wheel's teeth recorded on a sound card | 300–500 Kč, an evening, a session; *not now* (*the owner*, 18/12) |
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
| C75 | room in a pass: the tuning's part out of the passes that need none of it | the desk; for the next thing that runs with every pass |
| C79 | the cylinders' spark on a fall of the engine speed: a check in the gate | with the next image |
| C82 | the crank wheel's teeth round each dead centre on the overrun's fuel cut, on a frame | room in a pass and in bank 8 (C75); after A1, or in its place |
| C83 | the knock control's own decisions counted in the ECU, by cylinder: new, put back, the firings it could have judged | bank 3 has the room; a page for it wants bank 8's (C75); joins release 19 while it is not written |
| C84 | the camshaft edge's place on the crank wheel, the ECU's own cell, on a page | a byte of a page (C75) |
| C85 | a fault filed by our own code where the camshaft's edge has moved against the crank wheel | C84's cell on a page first; a reference of our own in the kept RAM; with release 19 if the desk bears it out |

## D. A record of every drive

| | what | needs |
|---|---|---|
| D1 | a stub in the loom for the USBtin, so the display stays in on a capture | two wires and a plug |
| D2 | a logger that stays in the car | about 90 USD or 480 EUR |

## E. The converter and the display

| | what | needs |
|---|---|---|
| E6 | the drive's own trip set, timed accelerations, mean speed, tyre pressure by the wheels, the oil-check reminder | program memory (E7), rows and tiles |
| E7 | program memory freed: 0x603's diagnostics, the fast arithmetic | about 1.7 KB to gain |
| E8 | sensors on the display's analog inputs: wideband, fuel pressure, oil pressure | a sensor each, no converter change |
| E12 | the display off the idle: roughness less the wheel's part, misfires standing and moving, knocks outside a pull | program memory (E7) |
| E13 | the four's status judged stale at once | with the next converter |
| E14 | Learn's idle digit told the reset word by the release | with the next converter |

## F. The tools

| | what | needs |
|---|---|---|
| F15 | the learnt engine: a whole drive at the desk; the kept models scored on new captures | a day or two, `lab/` |
| F29 | the ECU's count of its flash writes: the patched `ecuflash` tried, then made the default | the laptop, the black cable, the owner's word |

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
3. **The converter's program memory is full** — E7.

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

### C75. Room in a pass — the tuning's part out of the passes that need none of it

The processor is the budget at its limit: release 17's pass stood 0.02 ms under the gate's
at 6,150 rpm and full throttle and 0.01 at 4,500 rpm at a light load; release 18 gave some
back (0.79 ms at the most over the original's pass for release 17's 1.00, 0.80 allowed) and
has 9 bytes left in bank 8. The limit is the gate's own margin, and no fault has been
traced to a long pass, but nothing more that runs with every pass fits under it.

- **Cheapest first**: the way into bank 9 left out where the cylinders' bytes are nought
  (under 3,000 rpm or a load of 110; bank 8 laid out anew for it); the tuning's CRC spread over two passes; the
  trim's part left out while the car moves.
- **First**: `preflash.py IMAGE ORIG --only "a pass in time" --only "speeds"` on a build
  with it. A gain under 0.1 ms is none: the measurement moves by 0.05 from build to build.

### C79. The cylinders' spark followed down the engine speed as well

The audit's A029.3. Release 18 makes the four bytes anew at once on a fall of the load; on
a fall of the engine speed at a standing load they wait for the pass of four. In the
speed's fade (some 3,300 and 3,800 rpm) that is **one step, 0.75°, too early for one or two
of the ignition's reads**, never two steps, some 24 to 26 ms behind the lower speed by the
clock taken — what was found, no bound (`audit-responses.md` A030.2, A031.3). Nothing on
file knocks for it. **Enough**: it written down as it is and a check of the gate that
measures from the write of `A4`. The speed in `LIVE`'s comparison instead wants room in
bank 8 and the pass weighed again. No reason for an image.

### C82. The teeth round a dead centre on the overrun — a relative compression

The audit's A034 study, tried in simulation first (`lab/README.md`, *A relative compression
on the overrun*): on the fuel cut a cylinder that loses charge leaves the crank slower
behind its dead centre than its partner on the same teeth does, and a synthetic crank
names it — a cylinder at 11 bar for 13 in a minute or two of overruns at 1,500 to 2,000
rpm with the ECU's 1 µs tooth times, nothing else naming one. The 180° segments on file
cannot (the weak cylinder's own segment cancels). **What it needs is the teeth**: A1's
sound card through an overrun, with nothing built, or the thirty tooth times round a dead
centre kept by the ECU on the cut and sent a page at a time. The second wants bytes bank 8
does not have and a pass with room (C75). *Not checked*: the model's sizes against the car.

### C83. The knock control's decisions counted where they are made

The audit's A034.1, its optional part; *the owner*, 30/12/2026: yes. The frames carry each
cylinder's retard, and a rise of it is a knock or a stored value put back — told apart
afterwards by size and by what follows (`ecuframe.knocks()`, and the live page since A034.1).
**The ECU knows which**: the decision is one instruction, `0x0F823`, reached by the threshold
on the slot's reference or by the level at 179 outright (`ecu/README.md`, *Knock control*).
- **Tried at the desk** (release 18 on the emulator, 5,000 rpm at full load, slot 1's
  integrator held at 200 for 60 ms): three passes through `0x0F823`, one an ignition of that
  cylinder, and three rises of its retard, 0 → 6 → 12 → 13 steps; none with the integrator
  left alone. *Not reproduced there*: a stored value put back — the desk's load does not
  come back behind a lift as the car's does.
- **What it would be**: at that instruction a count for the slot, by which of the two
  thresholds; at the region's recall (`0x217EC`–`0x21961`) a count of values put back; a
  count of the ignitions judged at all, so a rate has its denominator; a few bytes a cylinder
  in RAM. The routine is bank 3's, which has 652 bytes left; a hook there costs a call an
  ignition and nothing in a pass.
- **What it needs**: a page of 0x6B6 to send them, and the pages' code is bank 8's with 9
  bytes left (C75's layout first), a reader in the tools, the gate's checks — the spark and
  the retard at every coil the same with the counts as without. **Counts of the ECU's
  decisions, not of knocks**: what the engine did is still the sensors' to say.

### C84. Where the camshaft's edge stands on the crank wheel

The audit's A034 study of the crank and camshaft phase; *the owner*, 30/12/2026: yes.
**There is a real edge, and the ECU already times it**: the camshaft sender's falling edge
is captured on EPA5 against TIMER2, which counts the crank wheel's half teeth, and the
program keeps its place less the gap's as a byte, `D3EB` (`0x024E6`–`0x024F0`; 177 at the
desk, and one more for every half tooth the edge is put later, at 800 and at 3,000 rpm
alike) — and its half turn, `D3EC`, which it holds to its own plausibility.
- **What that reads**: 3° of crank a count. A timing belt a tooth out is some 15° (*general*;
  this engine's sprockets not counted) — five counts, unmistakable; a belt's stretch or a tensioner's drift, a degree or two, is under
  one count and is not read. No trend finer than 3° can be had from this cell.
- **Finer** would want the edge timed in microseconds by code of our own (TIMER1 read at
  the capture, set against the teeth either side: 0.005° at the idle), and then the
  sender's own delay, which goes with the engine speed, to be fitted out — a study on
  `lab/compress.py`'s wheel before any image.
- **What it needs**: one byte of a page. Nothing on any frame carries it today, so no
  capture on file says where this car's edge stands.

### C85. A fault where the camshaft has moved against the crank

*The owner*, 30/12/2026, on what the code and the desk said the same day: **the factory's
program files nothing for a camshaft that has moved.** P0341 (entry `0x58`, `0x1C389`) is
filed only where the sender's level stops turning over from one revolution to the next
(register `A9` not `55` or `AA` for twelve revolutions; at the desk within a second of a
sender with no signal). The edge's place is measured at every edge (`D3EB`, 3° a count;
`C4F2` in degrees) and set against a reference the ECU itself learns (`C4EC`, 108° at a
reset, held to 78–138°, a 51st of the difference an edge under 2,800 rpm) — a belt a tooth
out is learnt away. The one diagnosis that reads the difference is the camshaft adjuster's
(`0x1CC5A`, entries `0x56`, `0x57`, no code of their own in the table), and this calibration
leaves it out (`055D[24]` is nought). At the desk the edge put 15° to 174° either way, from
the start or at a jump with the engine running, at 820 and 3,000 rpm: no fault, the sparks
and injections as before. **VCDS shows the difference today**: group 212, field 1 (`C4EF`,
108° less the edge's place, °CA, under 2,800 rpm).
- **What it would be**: a reference of our own, the edge's place taken once at a warm idle
  behind a write and kept (the kept RAM, with its complement), which nothing learns again;
  the edge 4 counts (12°) and more from it for some two seconds files entry `0x58` by the
  factory's own routine (`0x033A0`), once a key. A tooth of the belt is 15 to 18° (*general*;
  this engine's sprockets not counted); a belt's stretch and the sender's delay are under a
  count.
- **What is not known**: where this car's edge stands and how far it moves with the engine
  speed — no capture carries it (C84 first); what the ECU does with a record of `0x58` it
  has not filed itself — its own check heals that entry while the level turns over, and a
  filed one may stop the phase's synchronisation (`C0F8` bit 1) until then. The desk says
  both before an image has it.
- **The risk** is a fault that is none: the lamp, and a start without the camshaft's phase.
  Hence the reference learnt on the car, the 12°, and the check left out where the desk
  shows the record doing more than standing in the memory.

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

## E. The converter and the display — why

### E6. Figures a car shows today

What nearly every trip computer has and this one has not: **the drive's own trip set** —
distance, consumption, time, the fuel burnt standing — beside the tank's (0x600 and 0x602
count from the fill). Then 0–100 and 80–120 km/h (perhaps the display's own Performance
Meter; *not checked* on firmware 4.112), mean speed, a reminder of the oil check every
500 km, a watch on tyre pressure from 0x4A0's wheel speeds. With no code, as rows on the
car's own frames: the A/C, the brake, lateral acceleration, the steering angle, the
injection time, the idle's target. The display's 63 rows and eight pages are full, so each
costs one.

### E7. Program memory freed by what no longer watches anything

0x603's diagnostics, about 0.5 KB (the owner still reads them); the fast arithmetic
(canfuel's `optimisation.md` §4 and §5), 1,230 bytes with no figure changed, but the worst
pass up by about 4 ms (*reasoned*) against a receive FIFO of 11.7 ms. `FuelCntRaw` gives
none: it is a row of the display's file.

### E8. Sensors on the display's own inputs

Six analog inputs, 0–5 V, ten bits, 5 V supplied on pin C6; each a sensor and rows in the TRI file.

- **A wideband controller**: the air-fuel ratio itself, which no frame carries. A boss in the exhaust.
- **Fuel pressure on the rail** (H7): whether it moves when the idle stumbles.
- **Oil pressure at the switch**, 0–10 bar: the bus has the switch's state alone. A health
  figure that bears on no open symptom. *Not checked*: the thread, the room, VW's figures.

### E12. The display off the idle — what the pages cannot say today

- **Rough 1–4 carry the crank wheel's pair** once the car moves, some 4 units at
  5,000 rpm, so in a pull they say nothing of a cylinder (`refuted.md` D21, *The roughness
  by cylinder in a pull is the crank wheel's*). In their place 1 less 4 and 3 less 2, or
  the rows held at a standing idle. Whether the wheel's correction is learnt above its
  first band is not read in the code yet.
- **DrvMisf by where it fell**: half done in 7.0 (DrvMisfIdle); the counts moving are left.
- **Knocks outside a pull** are counted with no engine speed, load or cylinder: the largest
  retard there with its cylinder and engine speed, on page 5.

### E13. The four's status judged stale at once, not within the second

The audit's R6 X01.1, X02.1. The converter looks at 0x6B2's age once a second, so with it
gone Learn can say "trims" on a status 0.9 s old and a gesture's condition hold on one
1.5 s old. No harm found: the ECU judges every request itself. The same call moved to the
100 ms slot, no byte more, and a test in canfuel. **Known and left** (X01.2): 0x6B6's pages
have no age of their own.

### E14. The idle's digit of Learn told the reset word by the release

The converter takes the learnt word on `8000` for "not learnt"; release 18 leaves `7800`
behind a write, so Learn calls the air learnt from the first idle (`159`; the audit's
A029.4). The tools are mended (29/12); the converter's Learn is left. It shows only behind
a write or a battery off, for a stand's first minutes, and the live page says it right.

## F. The tools — why

### F15. A learnt engine beside the fitted one — neural networks on the recordings

*The owner*, 25/12: for the learning of it more than for what it gives. Steps 1 to 7 are
done and scored: [`lab/README.md`](../lab/README.md). **What is left**:

- **A whole drive at the desk**, the learnt engine under the image's program with the
  driver's foot alone given: *the mixture off the idle*, and the front probe with it (the
  desk's manifold holds twice what one can; the work by the mixture is the idle's law); *a
  gear and a road* (the clutch is on no frame); then a recorded drive beside the car's own
  frames, some four seconds of the machine for one of the car's.
- **The two other ways of teaching**, as rivals: on `m59loop.py`'s sparks and plates that
  nothing answers, and on the car's own orders of two settings.
- **The kept models scored** by the rules already written (`lab/README.md`, *The next
  round*, *Step 7*, *A small language model*) on captures after `146`: the lively cells
  until three captures have a voice, `154`'s touches, the transformer; the knock on
  `148`–`154`, then the gaps between its cylinders taught anew — **and with the heat**: the
  evening's full throttle, the oil and the load each foretell evenings left out where the kept
  line's three do not (`refuted.md` D21, *The heat of a long drive*). A model taught again (on
  `136`–`138`, or `pull.py` with the road's slope) wants new captures of its own.
- **Before a larger network**, what it has to beat is written first.
- **Wanting**: a motorway drive captured, twenty minutes of full throttle on one setting (the heat apart from the settings: every step of 1 and 4 on file is one night's); seconds over 6,000 rpm; the scatter of one burn and the next off the idle; the desk's engine cold.

It would not answer a rule never run better than the twin. It could give the engine off
the idle without each mechanism reasoned, the falls' tail, and a second opinion. Nothing
waits for it.

### F29. The ECU's count of its flash writes — the build on the laptop

The patched `ecuflash`, which logs `1A 95`, `1A 9B` and `1A 9C`, is built beside the one in
use, and `flash_m59.py` reads the counts (`ecu/README.md`, *The count of writes*). Left on
the laptop: it shown by `check` and a `probe`, then the default moved to it, on the owner's
word. Until then every write says that no answer was logged.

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
  and a fixed later four knocks least; no room in bank 8 or in a pass either (C75)
  (`refuted.md` D21, *The heat of a long drive*). C38's kin. Back if a captured motorway drive
  shows a fixed four that is clean cold and over the limit hot.
- **C52** the air let go more slowly at a release (27/12) — its model failed its one test; S31 is accepted.
- **C57** time back in a pass at speed (27/12) — not needed then; C75 has it now.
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
- **E1** the PIC18F26K80, 64 K (21/12) — not ordered; memory comes from E7.
- **E5** the slow reopenings counted (25/12) — `tipinscan.py` reads them off a capture.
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
