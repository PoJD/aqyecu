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
*`cyl2860` — why*.

---

# Part 1 — what to do

## Next — C18: the idle's four bytes trimmed by the ECU itself — release 6 built after the audit's second review, the write his

**The next step** (*the owner*, 21/12: `../proposals.md`'s C18 taken
into the plan before C17, C14's evening postponed for it). Release 3
stays in the ECU, set B saved; **nothing is written and nothing is
sent until he says so**. **Releases 4 and 5 are never written** (the
audit's A016, 21/12 night: no-go; its A017 on release 5 the same
night: the write held again); **release 6 answers both and goes to
the auditor first** — the write waits for his word after that review.
1. **The write, on his word** (standing alone, as built: *the owner*,
   21/12 evening — the first image learns at a standstill only, not in
   the crawl of a queue) — `cylb-adv8-swing6-throttle-gate-wot4-air-tel8`,
   **release 6**, SHA-256 `5a8fdb09…30f8`: Adapt1 and Adapt2 off the MFD's
   page 6 and the fault memory before the black cable; `python
   ecu/flash_m59.py write … --recipe
   cylb-adv8-swing6-throttle-gate-wot4-air-tel8 --slow`, its progress
   by `ecu/writewatch.py`; the cable out, the ignition off a minute,
   on; the other units' "no communication" and 098 optional, asked.
2. **The requests checked, the ignition on, the engine stopped**
   (*the owner*, 21/12 evening: the interface checked first, with the
   ignition alone; **each request on his word at the car**; no capture
   running — the adapter's port is one program's — every run with
   `--out` into its own file):
   1. `python tools/ecufuel.py --release 6 --expect image 1=128 2=128
      3=138 4=134 --listen 5` — nothing sent: IMAGE, B's four,
      release 6; **another release: nothing more is sent**;
   2. `python tools/ecufuel.py --release 6 --set 1=130 3=136 4=134
      2=128 --confirm` — accepted, TEMP with those four (the sum 528);
   3. `python tools/ecufuel.py --release 6 --fix --confirm
      --persistent` — accepted, SAVED with B's four;
   4. `python tools/ecufuel.py --release 6 --restore --confirm
      --persistent` — accepted, IMAGE with B's four, the trim on again.
3. **The engine started, at once** (the same key cycle or the next),
   **the car standing, the idle come down under 1,200 rpm**:
   1. `python tools/ecufuel.py --release 6 --expect image 1=128 2=128
      3=138 4=134 --listen 5` — nothing sent: IMAGE and B with the
      engine running, 0x6B2 as the converter will read it;
   2. `python tools/ecufuel.py --release 6 --set 1=128 3=138 4=134
      2=128 --confirm --running` — accepted, TEMP with B's four: the
      SET a running engine takes standing at the idle, and **the
      evening's stop held on B** for this key cycle (below). Then the
      capture, from this key cycle on.
4. **The evening it ends in — the idle alone, no pulls**: a drive to
   oil 90 °C (the crank wheel's band learnt on it), **a standing stop
   of 10 minutes held on B** (step 3's SET: the trim off for that
   key cycle), the engine off, then **a standing stop of 25 minutes
   with the trim running**, the everyday state, the A/C off, the
   parking brake on; each a capture of its own with 0x6B0–0x6B3, no
   VCDS log. **The session says when 0x6B2's four first move** — a
   step seen — **and at once if the status turns FALLBACK with the
   engine running**: then the stop ends there.

## Between the sessions — the image in the ECU

`cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7`, **release 3**
(written 21/12, about 11:00–11:30, SHA-256 `d4e431f1…85d9`, over
release 2): `cyl2860-…-tel4` — the fuel factor a map for each cylinder,
`wot4`'s maps, the ECU's own frames 0x6B0 and 0x6B1, the clearing of the
fault memory over CAN — with `…-tel6`'s code for the idle's four bytes
and its status 0x6B2, the intake-air spark map's row at 5,000 rpm
lowered and the front probe at every conversion on 0x6B3. **Set B
saved in it** (21/12, before `102`: the write emptied the kept RAM,
saved again on his word) **and kept: no RESTORE** (*the owner*,
21/12, after the night's session, on the base's and B's stops side by
side): every start runs on B's four; 0x6B2 says which before each
captured start. **A RESTORE only when he asks**, on his word, the
ignition on and the engine stopped: `python tools/ecufuel.py --restore
--confirm --persistent --listen 5 --out <downloads>/ecufuel-restore.txt`
— accepted, IMAGE, the next key-on `--expect image`; refused, not taken
in or no answer: nothing more sent that day. Its lines into the
session's commit.
1. **The MFD back in**; after each drive its pages photographed into
   the display's album, as before — **Knocks (page 5) and DrvRetard
   (page 7) read with each drive** (`displaylog.py add`): cylinder 2's
   knock at part throttle, new on `103`, watched there (*the owner*,
   21/12: release 3's drive closed, the knock watched on the MFD).
2. The fault memory read at each session — on a capture its fault
   page (0x6B1), else by VCDS; **any P0301–P0304 said to him at once,
   the lamp lit or not**; on a capture the
   cylinders are the ECU's own (0x6B0), on the display the converter's.
3. **Every captured drive keeps 0x6B0 and 0x6B1** (`grep -E
   '^t(1A0|280|288|320|420|480|520|6B0|6B1)'`), **0x6B2 from
   `…-tel6`'s write on and 0x6B3 from `…-tel7`'s**, and is read by
   `tools/aftercapture.py`.

## Later, a few months off — 020 with the pulls at about 20 °C

The image then in the ECU stays — `wot4`'s main map, and from its
write `wot4-air`'s row by the intake air.
1. **020 with the pulls once more on the first captured drive at about
   20 °C outside or over** — a few months off — by the protocol
   (below) as a drive read on the pulls: the pulls, no warm stop, **no
   VCDS log** (020 and 003 are the frames'). **If it shows more
   knock, a new image then** (*the owner*, 18/12 night).

## Later, no date — `calm1`, a gentle drive and a long stop

The laptop session — a drive read on the idle alone (the protocol,
below):
1. Cold, before the start: Adapt1 and Adapt2 off the MFD's page 6,
   said by him; then the converter out.
2. The USBtin capture from before the ignition, **no VCDS log**.
3. **A gentle drive, never above 3,000 rpm, no pulls**, until the oil
   reads 85 °C.
4. **A warm stop of at least 25 minutes** in the everyday state, the
   A/C off, the parking brake on, nothing touched.

## Later, no date — C14: the idle's bytes in four sets, one standing evening (no write)

**Postponed** (*the owner*, 21/12, the day it was taken into the plan:
C18 first — what it would sharpen, 3's mixture against its burn, waits).
Release 3 and set B as they are, **nothing written**. One laptop
session of about two hours: a drive to warm the engine, then six
standing stops one after another, the engine off between two for one
request. The MFD out and the USBtin in all evening. **On an image that
trims** (*Next*) every set is a SET, which holds the trim off for its
key cycle, and both stops on B are SETs of B's four.
1. Cold, before the start: Adapt1 and Adapt2 off the MFD's page 6,
   said by him; then the converter out, the USBtin in.
2. The capture from before the ignition, keeping 0x6B3 (`grep -E
   '^(#|t(1A0|280|288|320|420|480|520|6B0|6B1|6B2|6B3))'`), **no VCDS
   log**; nothing sent — its 0x6B2 must say SAVED with B's four,
   1=128 3=138 4=134 2=128.
3. **Stop 0, B cold** (*the owner*, 21/12): straight after the cold
   start, **6–7 minutes standing**, the parking brake on, nothing
   touched; then away, the same capture.
4. **A drive of at least 20 minutes to oil 90 °C, no pulls.**
5. **Stop 1, B** (nothing sent): **10 minutes standing** in the
   everyday state, the A/C off, the parking brake on, nothing touched.
   Then the engine off and the capture stopped (`C\r`).
6. **Stop 2, 2 less 3 — `1=128 3=134 4=134 2=132`**: the ignition on,
   the engine not started; **on his word** `python tools/ecufuel.py
   --set 1=128 3=134 4=134 2=132 --confirm --listen 5 --out
   <downloads>/ecufuel-c14-23.txt` — it must say **accepted**, TEMP
   with them; then a new capture (a file of its own, the same filter),
   the engine started **without the ignition going off**, 10 minutes
   standing as stop 1; the engine off, the capture stopped.
7. **Stop 3, 1 less 4 — `1=132 3=138 4=130 2=128`**: as stop 2,
   `ecufuel-c14-14.txt`.
8. **Stop 4, pair against pair — `1=132 3=134 4=138 2=124`**: as stop
   2 with `--unshown` (the display has no number for 124; it is out
   that evening), `ecufuel-c14-pairs.txt`.
9. **Stop 5, F — `1=130 3=128 4=130 2=128`**: as stop 2,
   `ecufuel-c14-F.txt`, **20 minutes standing**.
10. **Stop 6, B again**: the ignition on and nothing sent — the new
   capture's 0x6B2 must say SAVED with B's four — then 10 minutes
   standing as stop 1. The evening ends there; B stays saved.
11. **Stops 4 and 5 are a rougher idle on purpose: a stop ends at once
    at a flashing engine lamp, a new misfire fault or a shaking he
    dislikes**; the ignition off gives B back. If `ecufuel.py` says
    refused, not taken in or no answer, nothing more is sent for that
    set: the ignition off a minute and once more on his word, else the
    set is left out and the next one taken.
12. **A request only on his word, each time**, the ignition on and the
    engine stopped, its lines into the session's commit; no SAVE and
    no RESTORE that evening. The fault memory: each capture's last
    fault page. The session says when the oil reaches 90 °C and when
    each stop has run its minutes; nothing else is read at the car but
    the check below.
13. **The check at the car** (*the owner*, 21/12: the stops one after
    another only while the probe's contrasts hold): at the 6th and the
    10th minute of every warm stop the session runs `python
    tools/probecyl.py CAPTURE --windows 2` on the file being written
    and tells him one line. **Holds**: every piece from the 2nd minute
    within 1.5 steps of the pieces' mean on both contrasts (1 less 4,
    2 less 3), and on stop 6 the whole stop within 2 of stop 1's.
    **Does not hold on stop 1**: from then on, between two stops, a
    calm drive until the intake air is back within 3 °C of stop 1's
    start (`minutetable.py --intake-goal`), then the next stop; the
    evening about an hour longer. **Does not hold on a later stop**:
    that stop is held 4 minutes longer, and the calm drive comes
    before the next.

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
   image with both frames (`…-tel3` to `…-tel7`; the image in the ECU)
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

## C18 — the idle's four bytes trimmed by the ECU: why, and how it is read

**Asked by the owner** (21/12: `../proposals.md`'s C18 into the plan
before C17, and C14's evening postponed for it). **His reasons, held to
the data**: the spark was tried on 3 and did nothing — the series of
13–14/12 on the factory's fuel, the idle's spark from −4.4° to +9.8°,
left 3's floor at −7.1, −8.5 and −7.0 % and its weak strokes where
they were (`open.md` S1, *The spark series read*; `refuted.md` C37) —
and the fuel moves it: F against B, 3 from −8.5 to +1.0 %, its weak
strokes from 14.4 to 2.0 a thousand, the ECU's misfires on it from 81
to none (`100`, `101`). C17 as it was first written stood on the slow
burn C37 settled against (`../proposals.md`, C17, corrected). **C14 is
not needed first** (*reasoned*): C14 calibrates the front probe's
reading; the trim reads the ECU's own roughness, and how far a step of
a byte moves a cylinder's level is known from 37 stops to about a
seventh (`cylfuel.py model`: 2.1 to 2.9 points a per cent). What the
postponement costs is 3's mixture against its burn, which stays where
the probe's first reading left it — 3 not leaner than 2 at the
factory's split — and nothing for the trim.

**What the desk found** (21/12; `ecu/README.md`, *The idle's bytes
trimmed by the ECU*; `python ecu/cylfuel.py trim`):
- **the ECU's roughness is each cylinder's level** — level by the mark
  = −9.9 × its mean roughness, an offset of 0.6 to 1.8 points a
  cylinder, a piece of five minutes ±1.0 point off the line (26 pieces
  of the six warm stops of `97`–`101` and `103`);
- **the rule replayed** — every 256 evaluations one step from the
  smoothest to the roughest when they stand 0.3 units apart, within 4
  steps of B — on those stops read as if on B, **on the fit's line and
  not the engine: the four's spread 8.5 points held on B, 4.0
  trimmed; the weak strokes 2.8 and 2.6 a thousand**, 89 steps in 142
  minutes;
- **what B bought is not bought again**: the trim adds the last few
  points of level on a long stop, and follows what moves — 2's fall,
  the day's drift; the weak strokes follow each cylinder's own fuel,
  which the trim barely changes.

**The owner's shape for it** (21/12, while it was designed): the ECU
learns by itself and all the time, keeps what it learnt in its
retained RAM, and reports the four in force on 0x6B2 as today. **His
first thought beside it — the requests over CAN taken out, the
factory's fuel left as it is, memory left for later — he dropped the
same day** (the design's *The states*): program memory is not short
(some 4,080 erased bytes in bank 8), the records' code is needed by a
trim that keeps its bytes, a SAVE is the only way to take the trim out
without a write and a SET the only way to run a fixed set beside it.
**His condition: the learning can be switched off over CAN** — it can,
by a SAVE, from the laptop as today; a gesture of the converter's for
it, and the four live on the display, are his for later
(`../proposals.md`, E10, E11). **B is baked into the image as its own
four**, not the factory's split: an emptied RAM — every write, every
battery off — would otherwise start each time at 3's −8.5 % until some
six minutes of warm standing idle had been gathered. **The converter's
number**: CylConfig has no digit for an odd byte or one under 128,
which a trim stands on most of the time — it reads "not known" there
until the converter is taught (E11).

**The requests checked first** (*the owner*, 21/12 evening: the
interface verified with the ignition alone, then at once with the
engine running): every request this release takes is sent once before
anything rests on it — a SET, a FIX and a RESTORE with the engine
stopped, then with it running the status read and the one request it
takes, a SET. **Predicted**: each accepted (`ecufuel.py` says
accepted: the last two statuses alike and carrying the four), the
status TEMP, SAVED, IMAGE, IMAGE and TEMP in turn with the four named
in step 2 and 3, the request numbers one past the last accepted,
nothing refused and no FALLBACK; the RESTORE leaves B, since nothing
has been learnt. **A miss** — a request not taken in, refused or a
status not the one named — stops the evening before the drive, and a
SAVE of B (or the write of release 3) is the way back. A refusal by a
running engine is not sent: `ecufuel.py` refuses every other request
with `--running` itself (`ecu/README.md`, *The requests with the
engine running*, holds the ECU's own at the desk). **From release 5
the ECU takes a running SET only with the car standing and the engine
at 1,200 rpm at most** (the audit's A016.4; the owner's to overturn):
step 3's SET is sent once the idle has come down after the start — a
cold idle stands under it (950 rpm at 0 °C) — and one refused for it
is sent again under the next number. **Every line carries `--release
6`**: the tool sends nothing to an image that says another.

**After the audit — release 5** (A016, 21/12 night;
`audit-responses.md`, A016; `ecu/README.md`, *What the audit
changed*). The review of release 4 said no-go on four findings, each
reproduced here and accepted: words at odd addresses in the trim's
sums, a changed byte of the live status stepped on and kept as a
record, counters in bytes of the CAN controller nobody has read back,
and requests taken at any length and a SET at any speed. Release 5
keeps the trim's cells in the kept RAM, holds the status to its CRC
before every step, seal and send, holds all four bytes to the trim's
limits at a step and at the boot, and takes a request only as eight
received bytes. **What that changes at the car**:
- **the trim is shown to run only by a step seen** — a status that
  stays on B says the image boots. The stop held on B (TEMP) proves
  nothing of the trim; the trimmed stop does, by 0x6B2's four moving
  one up and one down, IMAGE. The prediction's first line (the bytes:
  5 to 10 steps in the first eight minutes) is that test; **no step
  in 25 minutes of a warm standing idle with the band learnt is a
  miss of its own** — the trim not running — and a SAVE of B then.
- **FALLBACK, locked, with the engine running** is the image's own
  word that it found its status broken: the image's four (B) from
  that second, the trim off for the key cycle, the record untouched.
  It is *not predicted*; seen once, the capture is kept, the evening
  ends, and nothing more is built on the image until it is read.
- **the way back**: a SAVE of B takes the trim out without a write.
  **Release 3 written again starts on its own four, (130, 136, 134,
  128), not on B** (the review's note: the write empties the kept
  RAM, where B was saved by a request) — 0x6B2 read, then B saved
  again on his word.

**After the second review — release 6** (A017, 21/12 late night;
`audit-responses.md`, A017; `ecu/README.md`, *What the audit changed
again*). The review of release 5 found A016's four answered and held
the write on one path, reproduced here and accepted: with the engine
running, an object the ECU's own set-up clears after a bus-off was
set up again only when its status was whole — together with one
changed bit the status was left alone, the wrapper went on feeding by
the changed byte, and 0x6B2 was never sent again. Release 6 takes the
object back in that pass whatever its data: whole as it stood, else
FALLBACK with the image's four, said on the next burst. **What that
changes at the car**: the lines' release, 6; nothing of the evening's
order or of what is predicted. A bus-off is *not predicted* on a
sound bus, and what it would now show is the FALLBACK above — the same
word, the same way back.

**The evening, and why its two stops** (*reasoned*): the change
reaches the idle's fuel by cylinder and nothing else — no pulls. A
stop held on B by a SET, then a stop with the trim running, the same
evening: two stops on one set differ by ±3 points of level a cylinder,
so the trimmed stop is read against that evening's held one first and
against `101` and `103` beside it.

**Built** (21/12 evening, on his word: the gesture's request saves
the image's four, the reach 4 steps, a SET with the engine running in
the same image, the auditor after; `ecu/README.md`, *Built*, *When it
learns*, *What a pass costs*): **standing, to 1,200 rpm, at any
coolant** — no warm-engine condition (*his*: the lambda loop running
is enough) — and with the lambda loop closed, the crank wheel's band
learnt and the ECU's misfire detection counting. **The crawl he asked
for is left out of this build on data, and he agreed** (21/12
evening: the first image standing alone) (`open.md` S1, *By the car's
state*): it reads cylinder 2 0.43 units smoother than standing, more
than the dead band, whatever the bytes; a queue's standing stretches
add up all the same. **The hardware** (*his* question): 26
instructions more in a pass, about 23 µs of 10 ms; **from release 5**
the status's CRC held to it every 160 ms, 0.26 ms in that pass, and a
step with its record 1.7–2.6 ms once in 39 s at the most (release 4:
1.4–2.3); the factory's own loop
already leaves one burst in ten 13 ms and more late, the same on every
image since (`tools/bursttime.py`).

**Predicted** (the trimmed stop; `changecheck.py check NN --before`
the held stop's capture `--expect rpm= fuel_lh= air= weak3= misf_ecu=
--record trim`, and beside it what no key of `changecheck.py` holds):
- **the bytes**: 5 to 10 steps in the first eight minutes and about 20
  in 25 (`103`: 8, `101`: 21 by the replay), every byte within 3 steps
  of B as on the two stops that ran on B, **none at its reach for ten
  minutes together** (the replay has that once: 1 on `100`, a stop of
  F's read as if on B), the four's sum 528 at every status;
- **the ECU's roughness**: from the stop's tenth minute every
  cylinder's mean over five minutes within 0.3 units of the four's —
  the rule's dead band (held on B: to 0.6);
- **the levels by the mark**: the four's spread in pieces of five
  minutes 5 points or under from the fifth minute (held: 4 to 11 on
  `101` and `103`), 3 and 2 inside ±3 %;
- **`rpm= fuel_lh= air=`**: the sum is kept, so the loop, 032's idle
  cell and the fuel see nothing; **`weak3= misf_ecu=`**: within what
  two stops on B differ by — the replay moves the weak strokes by a
  tenth;
- **not predicted, watched**: the grade (`IdleHealth`) — the four
  levelled take a steady once-a-cycle pattern out of the mean step,
  how much is not reckoned; the stops before the crank wheel's band is
  learnt (after the write) and each stop's first 32 batches, where
  nothing is summed; a cold stop's steps, which this image makes;
- **the burst's period** (`bursttime.py`, `--steps`): at every engine
  speed as on `101` and `103` (the idle's mean 10.6 ms, 13 ms and more
  about 100 a thousand); round each step the longest burst within 50
  ms a pass late at most — 20 ms or under, its median — where half way
  between two steps it is the same less 2 ms (*reasoned*: a step adds
  2 to 2½ ms to one pass; the status's quarter of a millisecond every
  160 ms is not expected to show).
**A miss**: the spread no smaller than the held stop's by more than
two B stops differ, or a byte at its reach for ten minutes together —
then the fit's line does not carry to a trim that runs (2's fall did not answer two steps on
`99`), and a SAVE of B takes it out.

## C14's evening — why, and how it is read

**Asked by the owner** (21/12: `../proposals.md`'s C14 into the plan,
after the front probe's first reading at every conversion; `open.md`
S1, *The mixture by cylinder, from the front probe*, *The probe at
every conversion*) **and postponed by him the same day** (C18 first,
above; Part 1, *Later*). **What it is for**: the probe's reading by
cylinder (`probecyl.py`) rests on one gain, 4.5 mV a step of the fuel
factor at 66°, fitted on seven stops whose bytes lie within two steps
of each other but for F's — so F alone gives the fit its leverage (the
audit's A015.2) and a contrast is good to a step and a half to two.
Four sets, each moving one thing against the same evening's B (1 / 3 /
4 / 2 at 128 / 138 / 134 / 128: 1 less 4 at −6 steps, 2 less 3 at −10,
(1 + 4) less (2 + 3) at −4):
- **2 less 3 alone — 128 / 134 / 134 / 132**: that contrast at −2, 8
  steps up; the gain along one axis;
- **1 less 4 alone — 132 / 138 / 130 / 128**: that contrast at +2, 8
  up; the gain along the other — a quarter of a cycle from the first,
  if the reading is what `probecyl.py` takes it for;
- **pair against pair alone — 132 / 134 / 138 / 124**: both contrasts
  B's, (1 + 4) less (2 + 3) at +12, 16 steps up — what A015.1 left
  unknown: the cycle's second harmonic, which on B is the first one's
  distortion (2.2 mV over the whole swing on `103`). 124 is the lowest
  byte a request may carry and one the display cannot show
  (`ecufuel.py --unshown`);
- **F — 130 / 128 / 130 / 128**: the factory's split at the idle, the
  bytes' contrasts nought — the engine's own part alone, on the ring
  where `100` had page 2 — and **3's lean dip at 10 ms**: `probecyl.py
  --dips` reads a hundred weak strokes or none, and `100` gave 145 of
  3's in 25 minutes, so F stands 20.
The three moved sets keep B's sum, 528 — the loop and 032 see B's mean
fuel; F's is 2.3 % short, which 032's idle cell took back on `100`.

**Why one standing evening, the stops one after another** (*reasoned*,
on the data): the probe's contrasts hold through a long stop from its
fifth minute to about ±1.5 steps (`probecyl.py --windows 5`: on `98`
1 less 4 −7.9 to −8.9 and 2 less 3 −10.0 to −13.2, on `99` −9.9 to
−10.4 and −5.4 to −6.1, on `101` −8.3 to −9.9 and −9.8 to −13.1), and
2's fall with the intake air through a stop is not in them (`open.md`
S1: 2 less 3 holds to a step or two while 2 falls); what parts two
stops is the probe's time in its turn and the day's drift — `97` and
`98`, one set, 1.7 steps apart. So **no drive between the stops** to
bring the intake back, which the `…-tel6` night had for the strokes'
work by the mark (*the owner*, 20/12, on A014.3), and **B first and
last**: each set read against the two B's mean, the drift between
them its error. Ten minutes a stop: a minute on the ring is good to
1.0–1.4 mV, and a stop's first two minutes are not read (`103`: half
the ripple). The strokes' work by the mark is read as well (*After a
change*), with the intake's rise through the evening in it: its
verdicts are watched, the probe's are the step's. The reading rules of
the `…-tel6` night stand (*`…-tel6` — why*: a settled status labels a
capture; the same counts on every stop).

**The check at the car, and why ±1.5** (*the owner*, 21/12): the
stops follow each other only on the ground that the contrasts hold
through a stop to about 1.5 steps (`98`, `99`, `101` from their fifth
minute; `103` in pieces of 2 minutes from its second, −10.4 / −14.5
and −10.0 / −13.6, read on the capture cut at the stop's seventh
minute as the laptop would read it). The session reads it on each
stop as it runs; where it fails, the `…-tel6` night's calm drive
between stops comes back. A check of the ground, not a reading: the
figures are read in the cloud as every capture's.

**Stop 0, B cold** (*the owner*, 21/12): `102`'s cold standing idle
read the bytes' own contrasts, −6.1 and −9.5 steps for −6 and −10,
nothing of the 3–4 and 1–2.5 the warm stops add (`open.md` S1, *The
probe at every conversion*). One stop; a second on the same bytes
says whether it repeats. **Predicted** (`probecyl.py --cold`): if the
engine's own part comes with the heat, both contrasts within 1.5 of
the bytes' again; within 1.5 of the warm stop 1's, `102` was chance.
The gain is the warm stops' and the cold probe's turn smaller, so it
is read on the contrasts' sizes beside each other, nothing calibrated
on it.

**Predicted, the probe** (`probecyl.py` on each capture,
`aftercapture.py` running it with `--windows 5`; the contrasts "by the
probe" from the second minute to the end, each set's against the two
B's mean):
- **2 less 3**: 2 less 3 up 8 steps (±2), 1 less 4 within 2 of B's;
  the ripple's move 36 mV at about 156° (the gain times 8 on the
  imaginary axis);
- **1 less 4**: 1 less 4 up 8 (±2), 2 less 3 within 2; the move 36 mV
  at about 66°;
- **the two together**: each move's size within a fifth of 36 mV and
  the two angles 90° ± 15° apart — then the reading is straight in the
  bytes along both axes, and `probecyl.py --fit`, the evening's stops
  written (`--write`), gives a gain that no longer rests on F alone
  (printed with each stop left out). **A miss**: a move under 5 steps
  or over 11, or the angles under 70° or over 110° apart — then the
  reading is not straight in the bytes or not along the axes taken,
  and every figure in steps so far is read again;
- **pair against pair**: both contrasts within 2 steps of B's; **the
  second harmonic not predicted in size** (*reasoned*: the gas's
  mixing and the probe's own time damp it more than the first; it may
  not show). It **shows** if, over the whole swing, it moves from the
  B's by more than three times what parts the two B's, and by the
  probe's level stands at one angle on both sides of the threshold
  (`probecyl.py`'s levels, `bend()`) — then this stop calibrates the
  third contrast and every stop on the ring gives the four against
  their mean; otherwise it is not read on this probe, and that is the
  answer;
- **F**: 1 less 4 and 2 less 3 by the probe at the engine's own part
  alone — `100` on page 2 −4.1 and −1.4, B's less its bytes on `101`
  and `103` −2.7 to −4.0 and −1.2 to −2.5 — within 2 steps; **3's
  lean dip at 10 ms** deepest 0.33–0.45 s after its 0x280 frame (page
  2: 0.36–0.44; `GAIN`'s angle puts a cylinder's gas 0.42 s after),
  read to a hundredth;
- **B again**: within 2 steps of the first B on both contrasts; more
  is the evening's drift, carried into every set's error.

**What it does not decide**: whether the engine's own part (4 the
richer of 1 and 4, 3 of 2 and 3, on the warm stops) is the mixture or
the reading — a burn short at one mixture reads the same; and anything
off the idle.

## 020 with the pulls at about 20 °C — why, and how it is read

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
(`87`, `88`) the same way — **a proxy, never pooled with the frame's
classified knocks** (the audit's A012.4); `97` held no second in 5th
at 4,800–5,300 rpm, so `94`'s 0.15 stands alone. **A row's stretch of 40 s or more over 0.3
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
pulls on a winter night, small samples; the drive at 20 °C outside
(*Later*, Part 1) stays the reading of July.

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
**`1=130 3=128 4=130 2=128`, the factory's split at the warm idle** —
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
130 / 136 / 134 / 128; A's and B's SAVED, F's TEMP, each its own four**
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
the other way round is `docs/proposals.md` C11, the owner's to take.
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
`cyl2860-adv8-swing6-throttle-gate-wot4-tel4`, from its first captured
drive), or on the original written back before it.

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
  **`tel6`** (`98`, nothing sent, IMAGE 130 / 136 / 134 / 128 on 0x6B2;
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
- **C18, the idle's four trimmed by the ECU** (release 6 built 21/12
  late night after the audit's A016 and A017, not written; the idle alone, a stop held on B and a stop trimmed; *C18
  — why*, above):
  `--before` the held stop's capture `--expect rpm= fuel_lh= air=
  weak3= misf_ecu= --record trim` — the sum of the four kept, so
  nothing common moves; the levels, the bytes and the ECU's roughness
  as written there.
- **C14's evening, postponed** (four sets of the idle's bytes over CAN, each a
  SET for its key cycle, between two stops on the saved B; a standing
  evening, no pulls; *C14's evening — why*, above). Each set's capture
  `--before` the first B's, the levels from `cylfuel.py predict` on
  the set against B (a ten-minute stop is noisier than the 25 minutes
  its spread was read on, and the intake rises through the evening:
  "not shown" possible on every level, as *What one evening can show*
  had it):
  - **2 less 3**: `--expect d3- d2+ d1= d4= weak3+ rpm= fuel_lh= air=
    --record c14-23` — 3 −6.6 and 2 +7.5 points, 1 and 4 unmoved, 3's
    weak strokes 2.0 → 5.9 a thousand;
  - **1 less 4**: `--expect d1+ d4- d3= d2= rpm= fuel_lh= air= --record
    c14-14` — 1 +7.5 and 4 −8.3, 3 and 2 unmoved; 1's weak strokes
    down and 4's up, the pair by name about level;
  - **pair against pair**: `--expect d1+ d4+ d3- d2- weak3+ weak23n+
    weak14n- rpm= fuel_lh= air= --record c14-pairs` — 1 +6.6, 4 +8.3, 3
    −6.6, 2 −8.2 points (4's and 2's past what the stops hold: the
    fit's line drawn on), pair 2/3's weak strokes up, 1/4's down;
  - **F**: `--expect d1+ d3- d2+ d4= weak3+ deepest- misf_ecu+ rpm=
    fuel_lh= air= --record c14-F` — 1 +8.4, 3 −11.3, 2 +5.5 points, 4
    −2.5 (inside its spread; on `100` it rose against the prediction),
    3's weak strokes 2.0 → 13.4, the ECU's misfires up (`100`: 81 on 3
    in 25 minutes, `101` none); the loop takes the −2.3 % out of the
    fuel;
  - **B again**: `--expect d1= d3= d4= d2= weak3= rpm= fuel_lh= air=
    --record c14-B` — nothing changed but the evening.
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
