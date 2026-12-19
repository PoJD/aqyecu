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
to `…-wot3-tel2` — the spark series, `ecu7`–`ecu9`, the fuel factor
series (`fuel3` to `fuel34b`), the lambda loop's swing, the throttle
model's fit, misfire detection's load gate, the spark at the top —
and the captured drives with nothing changed (`first1`–`first3`). Their
reasons, predictions and readings stand in this file as it was at
[`27bb6c3`](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/plan.md);
what they did is in `idle-log.md` and `ecu/README.md`, what they said
of the cylinders in `open.md`.

---

# Part 1 — what to do

## Next — one write, `…-wot4-tel3`: the row at 5,000 rpm back at the original's cells and the ECU's second frame, 0x6B1; a fault made on purpose and cleared over CAN; a drive with holds in 5th and a standing with VCDS

*The owner*, 19/12/2026: `wot4` after `91`, `tel3` the same day (were
`../proposals.md` C7 and C8), **the two in one write** (his word once
the image was built, the same day).
`fuel34b-adv8-swing6-throttle-gate-wot4-tel3`: the image in the ECU
with two cells of the main spark map moved — the row at 5,000 rpm on
load 130 and 140, 62 / 60 → 60 / 58 — the code of a second frame,
0x6B1, behind 0x6B0's, and behind that the code that clears the fault
memory on a frame from the bus. One laptop session. **Neither can move the
idle** (*the owner*, 19/12: the protocol, below): the holds
and the pulls, **no 25-minute stop** — the standing of a quarter of an
hour at its end is VCDS's, for the three sets that hold the new frame.
**Before the drive, a fault made on purpose** (*the owner*, 19/12
evening: the new code around the fault memory tested for real, not on
an empty memory): injector 4's connector off with the engine idling,
the fault read off the frame and by VCDS, then cleared over CAN on his
word — steps 4 and 5.
1. **In the garage, the ignition on, the engine off, the MFD still
   in**: he reads Adapt1 and Adapt2 off the display's page 6 and says
   them, or photographs the page. Then the converter out, and **the
   fault memory read by VCDS before the black cable goes in**.
2. **The image built on the laptop** (`m59img.py shaped ORIGINAL OUT
   --recipe fuel34b-adv8-swing6-throttle-gate-wot4-tel3`), its SHA-256
   **`ae64df76f575711fd676dac9b7ede602897e146417da8852d4a3d728ce0e5789`**,
   `m59img.py verify` OK; **written** with `flash_m59.py write … --recipe
   fuel34b-adv8-swing6-throttle-gate-wot4-tel3 --slow`; the cable out,
   the ignition off a minute. Then he clears the "no communication"
   codes and runs 098 by hand, the ignition off and on, as after
   every write.
3. **The capture started, then the ignition on for half a minute with
   the engine stopped, then the start**, VCDS **003 alone** — its
   fault reading before the log is the memory after the write, read
   both ways. **With
   the ignition on the ECU's two frames come** (the ECU's own rows in
   the minute table): **none — the ignition off and on once; still
   none, `…-wot4-tel2` written back before the engine is started.**
   The engine holds its idle for a minute, the engine lamp out. **It
   does not start, does not hold its idle or the lamp stays lit:
   switched off, `fuel34b-adv8-swing6-throttle-gate-wot4-tel2` written
   back** (SHA-256 `2bd6e13f7ac222273584a9689ba2111c7d27a5f1c0c1b3f1625c945aa4edfc8f`:
   the same maps, the frame's code as it has run since 19/12),
   **nothing else tried**.
4. **A fault made on purpose.** The engine idling, **he pulls injector
   4's connector** — the one of the five cuts on `79` to `85` — and
   says so. The session follows the fault page on the running capture
   (`python tools/ecuframe.py CAPTURE --faults`) and **says when the
   record stands on it** (17648, P1240, as VCDS worded it after each
   of those cuts; the misfire's 16684 and 16688 if they come). **The
   connector back on when the session says so, after a minute at the
   latest**, the engine still running, and he says that too. Then the
   session ends the 003 log (`<out>.stop`): **VCDS reads the fault
   memory** and closes; the codes to him. **The faults both ways, as
   the new fields are** (*the owner*, 19/12): `python
   tools/ecuframe.py CAPTURE --faults --vcds LOG` holds both readings
   of that log to the fault page at their time — the empty memory
   before the cut, the record after it — and the session says its
   lines, *agrees* or *DIFFERS*. **No record on the page within the minute: the connector
   back on all the same**; VCDS's reading says whether the ECU filed
   one, and step 5 follows either way.
5. **The fault cleared over CAN — only on his word there.** He
   switches the engine off, then the ignition on again, the engine
   stopped; the session stops the capture (the adapter's port is one
   program's). `python tools/ecuclear.py` listens and says what it
   heard: the two frames, the fault page — the record still on it
   after the key — and 032. **On his "ano" alone**: `python
   tools/ecuclear.py --confirm --out clear_z1.txt`. It says *cleared*,
   *not taken in* or *no answer*, and **nothing is tried twice**.
   *Cleared*: the session goes on. *Not taken in*, or *no answer*
   with the two frames still coming: **he clears the engine's memory
   by VCDS, by hand, as before**, and the session goes on. **No frame
   from the ECU with the ignition on once the tool has sent: the
   ignition off and on once; still none, `…-wot4-tel2` written
   back**, nothing else tried.
6. **The ignition off, a new capture and the 003 log started anew,
   the ignition on, the start** — the log's fault reading before it
   is **VCDS's word on the clearing**, held to the page by the same
   command once the log is a minute old, its line said to him on the
   way: no waiting for it. **The drive** to oil 90 °C,
   003 alone throughout; then **full
   throttle held in 5th through 4,800–5,300 rpm, as on `91`, where it
   is safe — two to four holds, about 90 s on that stretch in all,
   40 s at the least**, and **two or three full-throttle pulls in 3rd
   or 4th** to about 5,500 rpm. **The session counts the stretch's
   seconds from the capture and says when 40 and when 90 are in**
   (`python tools/ecuframe.py CAPTURE --knocks`, its line for
   4,800–5,300 rpm, 5th) — the seconds only.
7. **A warm standing of about a quarter of an hour** in the everyday
   state, nothing touched, VCDS logging three sets in turn, about four
   minutes each: **`055 004 056`**, then **`026 037 030`**, then
   **`070 041 100`**.
8. **"konec"**: the fault memory by VCDS, VCDS closed, the capture
   stopped — VCDS first, so that its last reading lies in the capture
   and is held to the page as well. **Three captures** — the start with the cut, the
   clearing's few seconds, the drive — each with its raw upload and
   its fixture at the next free number, in that order, filtered with
   **0x6B0 and 0x6B1** kept (`grep -E
   '^t(1A0|280|288|320|420|480|520|6B0|6B1)'`); the logs, one commit,
   one push — step 1's two figures, the times the connector came off
   and went back on, step 5's lines and every fault reading in its
   message.
9. **The MFD back in**: its pages 5 to 7 looked at once with the
   engine running — the ECU's rows live as before.

## After it — 020 with the pulls at about 20 °C

`wot4`'s maps stay in the ECU from that write, with the two frames'
code.
1. **020 with the pulls once more on the first captured drive at about
   20 °C outside or over** — a few months off — by the protocol
   (below) as a drive read on the pulls: the pulls, no warm stop, VCDS
   **003 alone** throughout (020 is the frame's). **If it shows more
   knock, a new image then** (*the owner*, 18/12 night).

## Between the sessions — the image in the ECU

`fuel34b-adv8-swing6-throttle-gate-wot3-tel2.bin` until the write above
(written 19/12 night: `wot3`'s maps, and the ECU's own frame 0x6B0 with
the ignition on and the engine running).
1. **The MFD back in**; after each drive its pages photographed into
   the display's album, as before.
2. The fault memory read at each session with VCDS; **any P0301–P0304
   said to him at once, the lamp lit or not**; on a capture the
   cylinders are the ECU's own (0x6B0), on the display the converter's.
3. **Every captured drive keeps 0x6B0** (`grep -E
   '^t(1A0|280|288|320|420|480|520|6B0)'`) and is read by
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

## `wot4` — why, and how it is read

**Asked by the owner** (19/12/2026, after `91` and that night's drive
on the display: cylinder 2's retard at 5,000–6,000 rpm, mostly in 4th
and 5th, where the engine stays, seldom in 3rd, never in 2nd — "not to
nought, a little"); **taken the same day** from `../proposals.md`,
where it was C7. **It replaces his word of 18/12 night**, the row at
5,000 rpm as it is until the 20 °C drive: that was given on pulls in
3rd and 4th (`87`, `88`: 0.21 a 10 s pooled), before `91`'s holds in
5th.

**Why this row, and these two cells** (*measured*; `open.md` S4, *The
row at 5,000 rpm by gear*): on `91` eleven of the drive's twelve
knocks stand at 4,851–5,380 rpm and `A6` 138–143, **nine of them in
87 s of full throttle held in 5th at 4,800–5,300 rpm — 1.03 a 10 s**,
cylinder 2 six and 3 three (`ecuframe.py --knocks`). By the bus, in
5th on that stretch (`knockbus.py --gears`): **0.32 a 10 s on the
original's row (`85`, 94 s), 1.15 on `wot3`'s +2 (`87`, `88`, `91`,
113 s)**, three in 8.5 s on `gate`'s +4 — about twice the knocks a
step of spark. The rows either side are quiet (none in 56 s at
4,300–4,800 rpm, 0.15 a 10 s at 5,300–5,900 over `wot3`'s three
drives), and a pull in 3rd crosses the stretch in two seconds where a
hold in 5th stays twenty. **No term of the spark goes by gear
steadily** (`ecu/README.md`, *Full throttle on the fitted model*), so
5th cannot have a row of its own: what comes out comes out in every
gear.

**What is written**: `wot4`'s maps (`ecu/m59img.py`, `WOT4_STEPS`) —
`…-wot3-tel2` with the row at 5,000 rpm on load 130 and 140 at **62 /
60 → 60 / 58**, the original's cells again, `wot3`'s last +2 out:
1.5° at 5,000 rpm, 0.75° at 4,800 and 5,300, nothing at 4,600 and
5,600 rpm, whose rows and the cap at the top stay under the rule —
**in one image with `tel3`'s code** (*the owner*, 19/12;
*`tel3` — why*, below): `fuel34b-adv8-swing6-throttle-gate-wot4-tel3`,
SHA-256 `ae64df76…5789`. The maps alone are `…-wot4-tel2`
(`2bd6e13f…fc8f`, three bytes apart from the image in the ECU — the
two cells and the balance — built and never written): what goes back
if the engine does not run (Part 1, step 3), for two cells at 5,000
rpm and full load stop no start. The row then stands a step under the
row at 4,600 on those two columns. Every adaptation is reset by the
write, as by each before it.

**What it costs** (*general*: about 1 % of torque a degree short of
the best spark): 1.5 % of torque at most, at 5,000 rpm, in a pull
that would not have knocked — the short ones in 2nd and 3rd; in a
hold in 5th about nothing, each knock now taking 3.0–4.5 °CA from its
cylinder for eight to twelve seconds. Under what the seat or the bus
can tell.

**Predicted, before the write** (*reasoned*):
- **The idle is not asked to move** (*the owner*, 19/12: only the
  map at the top moves): the two cells stand at 5,000 rpm and load
  130–140, where no idle goes. No 25-minute stop; the idle's figures
  are `tel3`'s `--expect`, every one unchanged, read on the session's
  standing (*`tel3` — why*, below).
- **The spark** (`ecu/sparkmap.py line`, the code's sum at the `A6` the
  pulls stand at): 003.4 at full throttle with no retard **21.75–22.5°
  at 4,950–5,050 rpm** (23.25–24.0 now: the line crosses the column at
  load 140 there, and the floor turns on it) and **23.25° at 5,200**
  (24.75); 21.75° at 4,600 and 27.0° at 5,600 as now.
- **The knock, by the frame** (`ecuframe.py --knocks`; knocks a 10 s
  of full throttle, a stored value put back not counted — and by
  `knockbus.py --gears` beside it, from 0x280 alone, which the new
  code does not touch): **in 5th at
  4,800–5,300 rpm 0.3–0.6** (`91` 1.03); in 3rd and 4th on that
  stretch 0.3 or under where 40 s are held; at 5,300–5,900 rpm 0.3 or
  under (`91` 0.24 in 5th); from 5,900 rpm as now, under 1.

**How it is read**, on the stretch in 5th, 40 s or more of it:
- **0.6 a 10 s or under** → as predicted: the row stays.
- **0.9 or over** → a miss: two steps did not do what two steps did
  between `85` and `wot3` — then the knock in the holds is not the
  row's spark alone (the hold's heat, the night's air; `85` was one
  drive, on `fuel134`'s mask), and nothing steps by itself.
- **Between** → one drive does not tell; read again on the next
  captured drive with holds.

**No further step either way without his word** ("not to nought"). A
shallower or deeper row is one command (`ecu/sparkmap.py recipe`; by
the same doubling, *reasoned*: one step back in, 61 / 59, about 0.6 a
10 s in 5th; a third out, 59 / 57, a step under the original, about
0.15).

**How much one drive tells** (*reasoned*, knocks as chance events):
on 87 s as `91` had, a row that had not changed (1.03) would still
show five knocks or fewer — read "as predicted" — about one time in
eight; on 40 s, two or fewer about one time in five. So Part 1 asks
for about 90 s, 40 s the least that is judged. **What it does not
read**: air of 20 °C (*After it*, below) — these are December's
drives, the kindest air for knock.

## `tel3` — why, and how it is read

**Asked by the owner** (19/12/2026): can the ECU itself carry
everything a recording has asked VCDS for — the fault memory read
among it — so that VCDS and the OBD socket are for changes alone
(clearing, basic settings, adaptation, the write)? **Read at the desk
the same day: by the image's code, yes** — every field is one cell,
and the fault memory a list in RAM (`ecu/README.md`, *The cells behind
VCDS's other blocks, and the fault memory*). Proposed as C8
([`proposals.md` at a2d1c7f](https://github.com/PoJD/aqyecu/blob/a2d1c7f/docs/proposals.md)),
**taken into the plan the same day** (*the owner*), built at the desk
then, **and written in one image with `wot4`** (his word once it was
built).

**What recordings have asked of VCDS** (the logs in
`test/fixtures/vcds/`, by group): 014 in 172, 055 in 144, 003 in 135,
032 in 122, 001 in 81, 033 in 57, 020 in 32, 036 in 25, 006 in 16, 004
in 14, 204 in 11, 056 and 026 in 6, 203, 202, 070 and 002 in 5, 060
and 041 in 4, 098 and 030 in 3, 022 / 023 in 2, 037 in 1 — and the
fault memory at every session. **0x6B0 carries** 014.4 and the counts
by cylinder, 020, 032, 033, 036.1, 202, 204.1, 006.4 and `A6`; the
ECU's own frames the engine speed, the coolant and the injection time.
**What is missing**: 003 (the air, the plate, the spark), 055 / 056
(the idle regulator, the learnt idle air, its states), 004 (the
supply, the intake air), the load field's D, 014.3's own sum, 026,
037.3, 030, 070, 041, 100 — and the fault memory.

**The design, built 19/12 at the desk** (`ecu/README.md`, *A second
frame, 0x6B1*, has every byte, the listing and the desk's checks).
0x6B0 is not touched: the converter's 3.0 reads it and drops every
other identifier in hardware (canfuel's `hal_can.c`), and `…-tel2`'s
code stays byte for byte but one jump in each of its two parts —
where 0x6B0 is asked for, the part goes on to 797 bytes in the erased
flash behind it. They fill **a second frame, 0x6B1, from message
object 11**, sent straight after 0x6B0; b0 the same burst counter, its
low three bits the page:

| page | every | what |
|---|---|---|
| 0 and 4 | 40 ms | the air (003.2) · the meter's own load before the cap · the plate (003.3) · the spark (003.4) · the spark before the cylinder's own retard |
| 1 | 80 ms | the cap (the load field's D) · the supply (004.2) · the intake air (004.4, 006.3) · the idle speed asked for (056.2) · the idle's states (055.4) |
| 2 | 80 ms | the idle regulator (055.2) · the learnt idle air (055.3) · 014.3's sum · the rear loop's integrator (037.3) |
| 3 | 80 ms | the knock sensors' four levels (026) · the lambda loops' states (030) · the ECU's own running time, its low byte |
| 5 | 80 ms | **one record of the fault memory, in three frames running**: how many are stored · which one this is, and which part · **the record** — its P-code, its states (present or sporadic, pending or confirmed), how often it was filed · **its first filing** — the ECU's running time then, the two cells its entry keeps (for most the engine speed and the load or the coolant), how long it has been present · **its last filing** after that — the time and the two cells again, and the entry's number |
| 6 | 80 ms | the tank's venting (070) · readiness (100.1, 100.4) |
| 7 | 80 ms | the probes' heaters (041) · 100.3 · the running time's high byte |

**The fault memory, read only.** VCDS's own fault reading was traced
the same day (bank B, `0x2C1AD`): it shows every record of the list
in RAM, takes the code from a table of the ECU's at `0x79EE` by the
record's kind, and calls a record sporadic while its "present at the
last test" bit is clear. The page walks that list by the same rule,
a record in three frames running — the whole list, 30 records at
most, in 7.2 s — and looks the code up in that table itself (it stands under `0xC000`,
readable from any bank), so the frame carries the code as VCDS words
it and no table of VW's goes into a tool. The page cannot clear
anything; its code writes no cell of the ECU's, only the CAN
controller's two message objects and one byte of a third the ECU
leaves free. **Clearing is a frame of its own, sent to the ECU** (*The
clearing over CAN*, below).

**What it gives beyond VCDS**: the meter's own load beside the cap
(`open.md` H23: 003's air is the load *after* the cap — a log cannot
say how much air the cap took away, the frame would); the spark and
the air 25 times a second through a pull where 003 alone gives three
or four; 055 through every stop, not 20 s at its end; **the fault
memory's time** (*read in the code*, 19/12, at the owner's question;
`ecu/README.md`, *What dates a fault*): the ECU files a record whole
in one call, pending or not, and the page shows the number of records
every 80 ms — so a fault filed during a capture is dated between two
fault pages the adapter caught, 80 ms to a few tenths of a second,
with everything else the bus said then (`ecuframe.py --faults`). **A
fault filed on a drive nobody captured is dated by the ECU's own
time** (*the owner*, 19/12: built into the image before its write; it
was `../proposals.md` C9): each record keeps the ECU's running time —
a count every six minutes — at its first filing and at its last, with
two cells its entry names, and the fault page sends them with the
running time as it stands now. `ecuframe.py --faults` then says of
any stored record "filed first at 123.4 h of the ECU's running, 2.1 h
before the capture's end; the engine speed 2,480 /min, the coolant
87 °C" (the cells named with `--image ORIGINAL`, raw without). **To
six minutes of running, not of the clock**: which drive it was is
read from the hours the engine has run since. A clearing of the
faults leaves the running time; the battery off puts it back to
nought (`ecu/README.md`, *How the fault memory is cleared*).

**What it costs, and what could stop it** (*reasoned* unless marked):
- **Time in the pass** (*counted* in `m59tel.py`'s simulator): 54 to
  66 instructions for the two frames where 0x6B0 alone takes 33 to
  38, up to 102 on the fault page with a record — of the order of
  0.1 ms in 10. The first has run since 19/12, its page 0 showing
  where in the pass; at 5,000–6,000 rpm a pass already runs over its
  10 ms by the ECU's own work (*measured*, `ecu/README.md`).
- **The bus**: 100 frames a second more, at the lowest priority of
  all — about 2.5 % of its time, delaying nobody.
- **The adapter**: of two frames back to back the USBtin catches the
  second about four times in five (*measured*: 0x288 behind 0x280,
  84 %), fewer at high engine speed, where it catches 40–67 % of
  0x6B0 today. The slow pages do not mind; the fast page comes twice a
  round for that. The converter loses none, and does not listen.
- **Flash and checksum**: 797 bytes behind each part and the
  clearing's 208 behind bank 5's, in erased flash that is there (355
  and 211 bytes stay erased); balanced like any recipe.
- **What the desk could not show** (`ecu/README.md`, *What it could
  not*): the processor itself; **the identifier's low bits** — every
  identifier the ECU sets up itself has them at 0, so that the second
  arbitration byte makes 0x6B1 is the CAN controller's datasheet, not
  the image; whether a fault is filed from an interrupt (a record
  changed while the page reads it is one odd frame: the reader takes a
  record two rounds agree on); which cylinder a sample of the spark is
  (the ECU's counter is in 0x6B0's page 0, one frame before); which
  cylinder a slot of 026 is.
- **A write**, with its check that the engine runs, and the
  adaptations reset by it as by every write.

**In one write with `wot4`** (*the owner*, 19/12; the desk had put it
after `wot4`'s drive, in a write of its own): one session at the car
and one reset of the adaptations where there were two, one drive that
holds 5th for `wot4` and stands for this. **What it costs**: the map
and the code change together, so a drive that reads oddly does not say
at once which it was. They act in different places — the two cells
only at full throttle about 5,000 rpm, the code in every pass — and
are read on different figures: `wot4` on the knocks in the holds
(`knockbus.py --gears` counts them from 0x280 alone, were 0x6B0's
share to fall), the code on 0x280's period at the idle, on 0x6B0's own
time in the pass and on the frames' share. **`…-wot4-tel2` tells the
two apart** if it comes to that: the same maps without the second
frame.

**Why the pulls and a standing, and no 25-minute stop** (as `…-tel`
and `…-tel2` before it, *the owner*, 18/12): the code changes no map,
so nothing of the idle is asked to move — nor by `wot4`'s two cells;
what the code could move is the pass's own time, which shows at
once — at the idle in 0x280's period, at 5,000 rpm and over in the
frames' share. The holds and the pulls put 003 beside the frame where
the air and the spark move fastest; the standing is as long as VCDS
needs for the three sets.

**How sure** (*reasoned*; `ecu/README.md`): that the engine starts and
runs as on `…-tel2`, about nineteen in twenty — the same two entries
and registers, loads and stores behind a frame that has run since
19/12; that 0x6B1 comes and every cell is the one VCDS shows, about
seventeen in twenty — twenty-odd cells read from the handlers in a
day. A wrong cell costs a field, not the engine.

**Predicted before the write** (*reasoned*): `changecheck.py check NN
--expect d2= d1=
cover014= fuel_lh= rpm= advance= air= --before 87-88,91 --record
wot4-tel3` — the idle as it was, by both changes — read on the
standing as far as it reaches. **The frames**, by
`tools/ecuframe.py`:
- **0x6B0 as on `90` and `91`**: its share of 0x280's frames, its 4 to
  5 ms after 0x280 at a warm idle, every field agreeing with VCDS —
  its code is not touched;
- **0x6B1 behind it**, about four in five of 0x6B0's frames in the
  capture at an idle (the adapter's share of a second frame), fewer in
  the pulls; none sent twice; its counter 0x6B0's own;
- **every new field VCDS's own cell, to the count** (`ecuframe.py
  --vcds`, every field "agrees"; `aftercapture.py` runs it with every
  log of the session): 003's three through the drive and the pulls;
  055, 004 and 056; 026, 037.3 and 030; 070, 041 and 100 — but
  070.4's text and 100.3, which the tool does not hold (`--dump
  --second` beside the log, by hand);
- **the fault page what VCDS's reading says, every time VCDS reads**
  (*the owner*, 19/12 evening: the faults both ways, before and after,
  as the new fields are — `ecuframe.py --faults --vcds` holds every
  reading `vcds_log.py` saves to the page at its time, *agrees* on
  each: after the write, with the cut's record, after the clearing,
  around each of the standing's sets and at "konec"; before the write
  VCDS alone, the image in the ECU has no fault page; `--faults`
  itself: every record with the second it appeared
  or changed, and VCDS's five-digit number beside the P-code): no
  record with an empty memory — and on that page the count of
  clearings run over CAN since the ignition came on, 0 through the
  drive — the same codes with a stored one (step 4's); **the ECU's running time one count more for every six minutes the
  engine ran in the capture** (to a count; *not read*: whether the
  ignition on with the engine stopped counts as well), and a stored
  record's first filing never later than it;
- **0x280 as before**: all of its frames caught, its pass 10.00 ms on
  the adapter's clock at the idle;
- **the display as before** (the converter drops 0x6B1 in hardware);
- **no code stored in any control unit.**

**Against it**: the engine not starting or not holding its idle
(`…-wot4-tel2` goes back); 0x280's pass off its 10 ms at the idle or
0x6B0 changed — the second frame costs the pass more than the desk
counted: `…-tel2`'s code goes back; **no 0x6B1 in the capture and
0x6B0's frames doubled or another identifier new on the bus** — the
identifier's low bits are not where the datasheet has them: `…-tel2`
goes back before the MFD goes in; a field of 0x6B1 that disagrees
with VCDS by more than a count — that field is wrong, nothing is
written back for it, and the desk finds out why; a fault VCDS shows
and the page does not, or the other way — the same; a figure of the
`--expect` out of its range on two drives.

**A stored code to read the page on — made on purpose** (*the owner*,
19/12 evening: the new code around the fault memory tested for real
before the drive; Part 1, steps 4 and 5; *it waited for the next real
code until then*). Injector 4's connector off with the engine idling
is the fault this car has filed five times on purpose: the cuts of
`79` to `85`, 43–54 s each at a warm idle, left **17648 (P1240,
injector 4, open circuit) in VCDS's reading after every one, and
16684 and 16688 (P0300, P0304, the misfire) with it after four**
(`test/fixtures/vcds/`, the fault readings of `fuel134` to `image`).
**Predicted** (*reasoned*): within the minute the page shows a record
for 17648 in its three frames, its first filing the count the ECU's
running time stands at on pages 3 and 7 then; the misfire's two may
follow; on 0x6B0 the ECU's misfire count rises on cylinder 4 alone
and its roughness is the largest there — the ECU's own name for the
plug he pulled, and a sixth cut to hold the camshaft's mark to
(`cammark.py`); with the connector back on the record stays; **VCDS's
reading at the end of the 003 log names the same codes, no more and
no fewer**; the record is still on the page after the key
(`ecuclear.py`, listening). *Not known*: how many seconds the ECU
takes to file it — VCDS never showed when, the page's second will —
whether the engine lamp lights with it, and whether it is filed at
all a few minutes after a cold start: every cut so far was warm.
**Against it**: VCDS has a code the page lacks, or the page one VCDS
lacks — page 5's reading of the memory is wrong, the desk finds out
why, nothing is written back for it, and the clearing is tried all
the same (its count and VCDS's next reading decide); neither has one
— the ECU files no open injector that soon after a cold start: the
clearing is then tried on the empty memory, its count alone the
witness, and the cut is made once more at the end of the warm
standing (Part 1, step 7), where five of five were filed — read both
ways and cleared on a new word of his (there a clearing costs the
drive's 032, which the frame holds to its last second, and whatever
else it forgets). **What it costs**: about five
minutes, and a minute on three cylinders — no fuel goes into the dead
one, so the catalyst gets air alone; whatever that minute teaches 032
and the misfire counters is reset by the clearing, and by VCDS's
where the frame is not taken in, so **the drive starts from 0 / 0
either way**, as after the write; the cut has a capture of its own,
so no figure of the drive holds it.

**The clearing over CAN** (*the owner*, 19/12: built into this image
before its write — a write fewer if it works; if it does not, the car
will not say why; `ecu/README.md`, *The fault memory cleared over
CAN*). The ECU waits for no diagnostic frame on CAN as the factory
left it; this image sets one message object up to receive identifier
0x6B8 and, **in the loop before the start alone — the ignition on, the
engine not turning** — runs the ECU's own clearing on eight bytes that
are the key: the six instructions the generic OBD reader's mode 04
runs in that same loop. **It clears what VCDS's 05 clears: the faults,
the freeze frames, the misfire counters, the readiness and the lambda
adaptations (032 to 0 / 0).** The empty fault page carries how often
it has run since the ignition came on, so a clearing of an empty
memory still shows. **Why step 5 stands where it does** (*the owner*,
19/12 evening; until then it stood before the first start, on an
empty memory): the image has started and held its idle by then (step
3), so what the clearing does and what the image does are still read
apart; the memory holds a real record, the case a clearing is for;
and 032 stands at 0 / 0 from the write with a few minutes of a cold
idle behind it — the one moment a clearing costs nothing. The same
holds for whatever else a clearing may forget: the crank wheel's
learning and the knock memory are *not read* there, and the write
has just forgotten both.
**Predicted** (*reasoned*): `ecuclear.py` hears both frames, step 4's
record on the page, the count 0; after the frame **"cleared": the
memory empty, the count 1**, 032 at 0 / 0, the readiness byte `6D`;
**VCDS's reading before the drive's log shows no code in the engine's
unit.** **About three in four** — the set-up is the ECU's own row for
0x440 and the routines are the ECU's own, but no receive of ours has
run on this controller. **Against it**: *not taken in* — the count
still 0 and the record still there: the object's set-up or the
controller's taking of the frame, to be read at the desk, and VCDS
clears as before; *the count 1 and VCDS still showing the code* — the
routines came back without clearing what VCDS reads: the same; *no
answer*, or the two frames gone with the ignition on where step 3 had
them — the look at the object stands in that loop behind the frames:
the ignition off and on once, and if they stay away `…-wot4-tel2`
goes back. **What the test does not show**: a clearing of more than
one cut leaves in the memory, a record whose last filing is later
than its first (six minutes of running between the two), and anything
with the engine running — the tool refuses to send then, and the
pass's code holds none of it. **Claude sends the
frame only on his word, each time** (`CLAUDE.md`).

**What VCDS keeps for good**: every other write — 098 and the other
basic settings, the idle's adaptation, coding, output tests — the
other units' memories (the "no communication" codes after a write are
the cluster's and the gateway's), the engine's own until step 5 has
shown the clearing over CAN to work, and the ECU's own write through
the black cable. **After it, proposals still** (`../proposals.md`
F4): the tools moved off VCDS's logs and this file's protocol without
them — a step once he names it, and only once this session has held
every field.

**For the display** (*the owner*: not needed, the converter is at its
ceiling; the air might be nice to see): the air and the plate are
0x6B1's page 0 — one more filter entry and a page's decode, with the
larger PIC (`../proposals.md` E1).

## After it — 020 with the pulls at about 20 °C: why, and how it is read

**The image stays from `wot4`'s write** (*the owner*, 18/12 night, of
`wot3`'s maps; the row at 5,000 rpm since changed at his word,
*`wot4` — why*, above): the spark at the top taken out (`87`, `88`:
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
`87`, `88`, `91` and `wot4`'s — **and by gear**: a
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
stay VCDS's until a second frame carries them (*`tel3`*, above); it carries each probe as the ECU reads it, so it cannot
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
`fuel34b-adv8-swing6-throttle-gate-wot3-tel2`, from `90`), or on the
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
  and `idle-log.md` — every change from Step 1 (8/12) to `…-wot3-tel2`
  (`91`, 19/12: all seven of its `--expect` met); the text of each as
  it stood: this file at
  [`27bb6c3`](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/plan.md).
- **`wot4` and `tel3` in one write — the row at 5,000 rpm back at the
  original's cells, and a second frame from the ECU, 0x6B1** (*`wot4`
  — why* and *`tel3` — why*, above): **the holds in 5th, the pulls
  and a standing of a quarter of an hour, no 25-minute stop**. The
  idle as it was — `--expect d2= d1= cover014= fuel_lh= rpm= advance=
  air= --before 87-88,91 --record wot4-tel3`, read on the standing as
  far as it reaches; the spark by 003.4 (21.75–22.5° at 4,950–5,050
  rpm); the knock by `ecuframe.py --knocks` — in 5th at 4,800–5,300
  rpm 0.3–0.6 a 10 s over 40 s or more (`91` 1.03), a miss at 0.9 or
  over; every field of 0x6B1 held to VCDS by `ecuframe.py --vcds`, the
  fault page to VCDS's reading at both ends; **a fault made on
  purpose after the first start — injector 4's connector off: 17648
  on the fault page and in VCDS's reading alike — and its clearing
  over CAN, on his word: "cleared", the page empty, its count 0 → 1,
  VCDS's next reading empty, every reading of VCDS's *agrees* with
  the page** (`ecuframe.py --faults --vcds`, `ecuclear.py`;
  *A stored code to read the page on*, *The clearing over CAN*,
  above).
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
