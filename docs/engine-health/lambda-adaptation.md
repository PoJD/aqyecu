# The idle's negative lambda adaptation — what is seen, and its causes ranked

**One working document for one question**: why VCDS block 032's idle
cell (the additive lambda adaptation) has read negative at every reading
since August — the ECU taking fuel away at idle — and what makes it.
The part-load cell is kept beside it where it helps.

*Started 28/11/2026 at the owner's request*: the readings, **what the
data show** and **a clean ranking of the possible causes**, kept current
like `open.md` (`CLAUDE.md`, *Engine health*). `refuted.md` D24 (S19) (P0172 and
032's split) points here; the hypotheses that also bear on the idle's
roughness (H7; H22 until 27/12) stay in `open.md` with a pointer back. Settled forms
keep their `refuted.md` entries (C20, C21, C22, C27, C30, C31, C32);
this file names them and says what of each is left.

**Rules for this file.** Every 032 reading of a session goes into
*The readings*; every reading, repair or test that bears on a cause
goes into that cause's evidence and, if it moves anything, into *Where
it stands* — in the same commit, unasked. A ranking change is agreed
with the owner. A cause settled against moves to `refuted.md` and its
row here says where it went. Marks as in `open.md`: *owner*, *general*
(engine knowledge or a source), *reasoned* (inference), *measured*.

---

## Where it stands — 2 January 2027

*Each reading is in *The readings*, its drive in `idle-log.md`. (The
full text before 18/12: [lambda-adaptation.md at b511687](https://github.com/PoJD/aqyecu/blob/b511687/docs/engine-health/lambda-adaptation.md).)*

**Reset on 20/12 at 23:22** (the write of `…-tel6` release 2, no map
touched) **and learnt through the night's four drives on the frame**
(`98`–`101`): on the image's own four as after every write since `90`
— **0 → −4.69 % at the first standing, −6.25 in the warm stop's
second minute, −4.69 / +4.69 % at the end** (`98`); unmoved on set A,
whose four's sum is the image's (`99`, −4.69 / +5.47 at its end).
**Set F gave the idle 2.3 % less fuel and the idle cell took it back**:
−4.69 → −2.34 % over its 25-minute stop, step by step (`100`); **B, the
sum back at 528, brought it to −6.25 within six minutes of its stop and
−5.47 at the end** (`101`). *Measured*: the cell follows the idle's fuel
to its step within one stop, both ways. It changes no cause's weight —
each cause in *The causes, ranked* makes the idle need less fuel than
the ECU gives, and F only gave less. The part-load cell +4.7 to +8.6,
**+7.03 at the end** — the top of its range as on `86`. **Set B is saved
in the ECU and kept** (*the owner*, 21/12): the readings since are on
B's four — **−7.03 / +8.59 on the display at the end of both drives of
21/12** (04:11 and 09:33, the engine running; `display.csv`): the idle
cell a step below `101`'s end, the part-load cell at the top of its
range. **Reset again on 21/12 about 11:30** (the write of
`…-wot4-air-tel7` release 3, the idle's fuel untouched, B saved again)
**and learnt as after every write**: 0 / 0 → −3.12 / +3.12 by `102`'s
end (15 minutes, no stop), **−4.69 to −5.47 within two minutes of
`103`'s warm stop, −4.69 / +4.69 at its end**. **Reset once more on 21/12
late evening** (the write of `…-air-tel8` release 6, B its own four) **and
learnt the same: −5.47 / +4.69 after the first drive and stop, −4.69 /
+7.03 at the evening's end** (`114`). The cell followed F's 2.3 % again
(−4.69 → −3.12, and back on B) and stood on the sets that keep the four's
sum; **over the trimmed stop it rose −5.47 → −3.12 with the sum kept** —
41 minutes standing with the intake at 30 → 64 °C, one stop, not told
apart from the trim (O3: towards zero after long hot running). **A second
trimmed stop the same night ended at −6.25 / +7.03** (the display, 03:43:
27 minutes of warm idle, the intake at 38 °C): no rise there, so `108`'s
was more likely the heat's than the trim's (*reasoned*; the cell at that
stop's start was not photographed). **Two daylight drives on 22/12, the
trim running** (the display): −6.25 / +7.81 a minute into the first
one's warm idle, **−7.81 / +7.81 at its end** (12:16), **−7.81 / +8.59
at the second's** (14:00, 54.7 km on the trip) — the idle cell at the
low end of what the fuel images have read (−8.6 on `loop1`), the
part-load cell at the top of its range again (+8.59 on 21/12, +8.6 on
`86`), **1.4 from VW's +10** (the workshop's reading; the ECU's own
fault for it is at +22.7, *What 032 is, and how it learns*). No cause's
rank moved.
**Reset again on 22/12, 22:35** (the write of release 7, no fuel
map touched) **and learnt as after every write**: 0 / 0 → **−6.25 /
+7.81** by the end of one drive of 20 minutes and a stop of 26½ (`115`;
−7.81 and +8.59 the furthest each went). −7.03 / +7.03 stood before the
write, so both cells are back within a step or two in under an hour. No
cause's rank moved.
**And on 23/12, 01:49** (the write of release 9, no fuel map touched): 0 / 0
→ **−5.47 / +4.69** after 21 minutes of driving and no long stop (`116`),
**−4.69 / +7.81** at the end of the night's second drive (03:32, the
display, 20 minutes of warm idle in it).
**And on 23/12, 22:12** (the write of release 10, no fuel map touched): 0 / 0
→ **−5.47 / +5.47** by the end of its first drive and ten-minute stop (`120`),
then through the night's search **−5.47 to −7.03 / +7.81 to +8.59**, −6.25 /
+8.59 at the end (`130`). **The four cylinders fed alike at part throttle moved
neither cell** (*measured*: the kept fuel's four steps sum to nought, and the
part-load cell read +8.59 before it and after): how the fuel is shared between
the cylinders is not what the part-load cell answers to. It touched **+10.16 in
`130`**, after the pulls in warm air — the highest read here (+9.4 on 10/12),
for one drive, back to +8.59 within it. No cause's rank moved.
**And on 24/12, 03:38** (the write of release 11, the same fuel shares now in
the maps): 0 / 0 → **−6.25 / +7.03** after 26 minutes of driving and a
ten-minute stop (`132`), −6.25 and +7.81 the furthest. As after every write; no
cause's rank moved.
**And on 25/12, about 03:14** (the write of release 12, no fuel map touched): 0 / 0
→ **−4.69 / +3.91** after 14 minutes of driving and the stand (`134`), then **−2.34
/ +3.91** at the end of 44 minutes standing (`135`): the idle cell went to −4.69 in
the stand and came back three steps in the long stop, with the four's sum at 528
throughout and the intake air rising from 24 to 60 °C (*not explained*; `100` saw
it follow the idle's fuel so, there with a set 2.3 % leaner); the part-load cell
had only 14 minutes of driving to learn in. As after every write; no cause's rank
moved.
**And on 26/12, 20:35** (the write of release 13: the four's shares moved at a light
load and at the idle with their sums kept, the lambda loop's jump at 8, the idle's
injection ended thirty teeth earlier): 0 / 0 → **−6.25 / +7.03** after 26 minutes of
driving, the stand and a warm stop of 25 minutes (`140`; −7.81 and +7.81 the
furthest), then **−4.69 / +7.03** through 50 minutes more of standing (`141`, `142`),
the intake air to 66 °C — the idle cell two steps up in a long hot stop, as on `135`.
**The front probe taken for rich from 550 mV in half of `142`'s blocks left the cell
where it was**: the controller's mean 0.08 ± 0.13 % richer under it, a twentieth of a
step of the cell. As after every write; no cause's rank moved. **The night after, on
the display: −6.25 / +7.81** (27/12, 01:45, an hour's drive with many pulls, the trim
begun from the image's own four) — the idle cell back at `140`'s end, the part-load
cell a step up at the top of its range; nothing written, nothing new.
**Release 14, written 27/12, 21:28, moves the idle's fuel by two things**
(`plan.md`, *Release 14*): the trim's centre 129 / 127 / 138 / 130, the four together
524 for the 528 every image since set B has kept — 0.8 % less fuel at the idle by the
bytes — and the idle's spark given back in intake air over 40 °C, 3 to 6 % less fuel a
stroke there for the same work. **Expected of the idle cell: 0.8 % less negative by the
first** (as it followed set F's 2.3 %, `100`), under what a drive shows; the second is
less air and less fuel together and asks nothing of the cell (*reasoned*). **Read**:
−6.25 / +7.81 off the display before the write; 0 / 0 → **−3.91 / +6.25** after an
hour's drive with the stand and a warm stop of 25 minutes (`144`), **−4.69 / +6.25**
after 24 minutes more of standing (`145`). The idle cell a step or two less negative
than release 13's −6.25 and −4.69 at the like points: the way the 0.8 % points, and
inside what a drive shows. As after every write; no cause's rank moved. **Release 15,
written 28/12 about 01:10**, moves fuel between the cylinders at the trim's rest and
keeps the four's sum: nothing was expected of either cell but the write's reset.
**Read**: 0 / 0 → **−3.12 / +4.69** at the end of 79 minutes with two warm stops of 25
minutes and fifteen minutes of driving (`146`; −4.69 / +6.25 stood before the write):
both cells on their way back, the part-load cell with little driving to learn in. As
after every write; no cause's rank moved. **Reset once more the same night by the
owner's clearing of P0422** (after 02:50, the converter's gesture), **and read on the
display through the day's two drives: −3.91 / +6.25 at 12:05, −4.69 / +7.03 at 13:13.**
**Release 16, written 28/12, 20:53**, touches no fuel the cells learn in; its write's
reset again: 0 / 0 → **−2.34 / +2.34** at the end of its first drive (`147`, 62 minutes,
the warm stop of 26 minutes in it) and **−5.47 / +4.69** at the night's end, 00:05
(`154`), the idle cell −1.56 to −6.25 and the part-load cell +1.56 to +8.59 on
the way. As after every write; no cause's rank moved. **Release 17, written 29/12, 02:29**, the
same: 0 / 0 → **−4.69 / +4.69** at the end of its first drive (`156`) and −4.69 / +3.91
after the next (`157`); no cause's rank moved. **Release 18, written 29/12, 04:45**: 0 / 0 → **−2.34 /
+3.12** at the end of its first drive (`159`), −3.12 / +3.12 by the night's end (`161`); no cause's rank moved, and
the cells unlearnt behind a write make no knock at full throttle (`refuted.md` D21). **On the display behind the day's two motorway drives**: −3.91 / +3.13 and −2.34 / +2.34, **and −4.69 / +6.25 at the end of the night's pulls behind them** (`164`); no cause's rank moved. **Release 19, written 30/12, 21:04**: 0 / 0 → **−3.91 / +3.12** at the end of its first drive of 85 minutes (`166`); no cause's rank moved. **Release 20, written 31/12, 00:41**: 0 / 0 → **−4.69 / +7.03** at the end of its first drive of 89 minutes (`167`), −4.69 / +3.12 half an hour later (`168`); the engine's need of fuel +0.5 % at the idle and +4.8 % at part load, both inside; no cause's rank moved. **Release 21, written 1/1/2027, 22:01**: 0 / 0 → **−5.47 / +6.25** at the end of its first drive of 58 minutes (`169`), −5.47 / +7.03 an hour later (`171`); no cause's rank moved. **Release 22, written 2/1/2027, 01:31**: reset again, no fuel touched: **−3.91 / +3.91** on the display at the end of its first drive; no cause's rank moved. **The rear probe follows the front from some six to
thirteen minutes into every long idle on file** (`evidence.md`, *Other*, 28/12): the
converter is out there, and what the rear loop steers by in a long stop is the raw
exhaust's mean, not a converter's. No reading here is changed by it and no cause's
weight; it is noted for the rear loop's term at the idle.

**Read at the desk, 28/12 — the two cells against the closed throttle's flag**
(*the owner's question*: is the idle cell negative, and are the two cells
scattered, because the flag's many turns in ordinary driving spoil what the idle
cell learns; the cells and the controller on the frames of `90`–`146`, 57
captures, 23 hours of running; *What 032 is, and how it learns*, *Where each cell
learns*; scratch scripts, not kept). **No — the flag teaches neither cell.** *In
the code* the range a cell learns in is set by engine speed, air and load and by
nothing of the throttle: the idle cell under 1,200 rpm and 5.5 g/s, the part-load
cell from 6.9 g/s with the load `A6` at 32 and over, both only warm, with the loop
closed 1.3 s, not at full load. *On the car* the flag stood set through 38 % of
the driving (186 of 496 minutes, 26 turns a minute), and with it set over 1,200
rpm the idle cell cannot learn and the part-load cell could in 13 minutes of 152;
**of the idle cell's 215 steps 188 were made standing and 27 rolling to a stop
under 1,160 rpm, none above**; and the part-load cell is taught the same need
within 5 s of a turn (+4.3 %) as away from one (+4.9). **What scatters the two is
their own arithmetic**: the part-load cell starts at nought after every write and
clearing, and is then taught up under 19 g/s of air and down from there (once
learnt 110 steps up and 40 down, against 8 and 26) — a drive at 11–14 g/s ends
near +8.2, one at 18 and over near +4.7; **the idle cell answers it at the next
stop** (r −0.80 over 45 warm stops' ends, 0.57 of a point for a point); and **a
point of each is the other's echo** — the idle cell's term still takes a fifth to
six tenths of its per cent at 4.7 to 14 g/s, the loop gives that back and the
part-load cell learns it: by the needs measured −3.7 / +4.7 would do where −4.6 /
+5.6 stand. **The engine's own need is +3.4 to +5.7 % at every flow from 4.7 g/s
up and +1.0 at the standing idle alone** — no mass a second that fades with the
flow; 2.3 of those points are the image's own idle fuel (528 for the factory's
516; 1.5 on releases 14 and 15). Of O2's and O3's examples two are the part-load
cell's doing by the two cells' sum (25–26/11, 12/11's evening) and three the
idle's own (12/11's morning, 15/11, 11/11). No cause's rank moved by it; **O3 and
M1 were weighed again the same day at the owner's word** (the next paragraph).
The figures here pool the venting valve's two states and every minute of a drive,
which that reading took apart.

**Re-read 28/12 at the owner's word — O3's weight and M1's rank** (*the owner*: yes
to weighing both again; the frames of `92`–`146`, the need now beside the tank's
venting valve and the minutes the oil has been hot; *Where each cell learns*, O2,
O3, O11, *The causes, ranked*; scratch scripts, not kept). Three things *measured*:
- **Both cells learn only with the venting valve shut** — all 252 steps of the
  part-load cell and all 205 of the idle's, where the valve is shut for a quarter
  of the standing idle and a third of the light cruise. What the canister gives
  — **1.6 to 2.8 % of the fuel at the light cruise through the oil's first hot
  hour, 0.5 to 1.4 after** — is the controller's to take, never the cells'.
- **The base fuel is leanest where the part-load cell is taught.** With the valve
  shut, early in a drive, the engine needs **+5.0 to +6.0 % at 2,000–2,500 rpm
  and 10–19 g/s, +3.3 to +3.9 at 2,500–3,000 rpm from 19 g/s, +1.5 to +1.7 from
  3,000 rpm and 19 g/s — and +1.5 at the idle on the factory's idle fuel** (−0.8
  on the image's). The idle is no richer than the map from 3,000 rpm; the light cruise
  is 3.5 to 4.5 points leaner than both, the part-load cell learns it there and
  the idle cell takes it back.
- **Everything needs more fuel the longer the engine has run hot, the idle and
  the light cruise alike** (O11): the idle **−0.8 → +1.9 %** from the oil's
  first hot quarter of an hour to past an hour and a half (169 minutes with the
  valve shut), the light cruise **+2.3 points** in the same cells of engine
  speed and air (+5.0 → +7.5 at 2,000–2,500 rpm and 10–14 g/s; the late side
  four nights, seven tenths of it 23–24/12's search), **the difference between
  the two flat**, 5.7 to 6.5 points on the image's fuel from the first quarter
  of an hour to past two and a half.

**So O3's "hot running takes the idle cell towards zero" is that rise**: in a long
hot stop the part-load cell cannot learn and the idle cell takes all of it (`108`,
`135`, `141`–`142`); on the next drive the part-load cell takes it over and the
idle cell goes back. **It is not the idle's own, and so not M1's as M1 is claimed**
— fuel from the oil as a mass a time would lift the idle four to five times as much
as the light cruise and close the gap between them as the oil empties. What makes the
rise is *not known* (O11: the petrol warming in the tank through the return, the
oil's fuel coming in proportion to the engine's flow, the meter's own heat —
*reasoned*, none measured). **The ranking as re-read** (*Ranked*, below): the
standing negative needs none of the six; **M1 stays first of them, for the one
thing only it explains — the rich days of October and November** (12/11's −12.5 %
for the two cells together, 24/10's P0172), none of which the frames since 19/12
hold and which December's nightly hours of hot running would not let it make; O3
counts for it no longer but for those days; M2 loses 25/11.

**Read at the desk, 24/12 — the need by the air's flow, and the loop itself**
(the captures `91`–`132`; *measured*, scratch scripts). **What the part-load cell
holds is one error of gain off the idle**, +4.5 to +6.5 % alike from 4 to 50 g/s
of air, and it is not shown to have grown since November; **most of it is the
idle's too**, and the idle stands apart from it by 4 % (*What 032 is, and how it
learns*, *The need by the air's flow*). **The loop is sound**: 1.32 to 1.64 s a
turn, its mean within ±0.25 % at every warm stop, never open in 22 of them; the
tank's ordinary venting moves it by +0.2 ± 0.08 %, the rear loop and the probes'
heaters stand still. The one thing that throws it is the venting valve's own
test, ten seconds once a drive (`../../ecu/README.md`, *The venting valve's own
test*). No cause's rank moved.

**Read at the desk, 22/12 — the loop by engine speed and load** (*What
032 is, and how it learns*, the bullet of that name): with the two cells
learnt the live controller stands within 2 % of nought in every cell the
loop is closed in, so **nothing in the fuel's shape asks for a map —
what is off is the two constants the cells hold**; and full throttle,
open loop, is corrected by the part-load cell alone, so the first pulls
after every write run leaner than the learnt engine's. Moving the
constants in the image to meet the cells was proposed (C28),
declined by the owner on 22/12, taken up again by him the same
night — the record's tie to its past readings is the tools' to keep —
with the question what it would really do, **and closed by him again
on the answer: the gain is small**; the code was read for it
(*What 032 is, and how it learns*, *In the code* and the two bullets
after it): **the idle cell's negative is the part-load cell's positive
taken back at the idle — the idle itself needs +1.0 % of the fuel the
image gives it** — the ECU's own fault limits are ±22.7 % for the
part-load cell and ±17.2 % for the idle's, not VW's ±10, and nothing
but that diagnosis reads the cells. So moving the constants changes no
fuel once the cells are learnt: it changes the first drive after a
reset, and — in the form that moves the cells' zero — where the faults
are filed (`../proposals.md`, *Declined*: neither form is built). **What it changes in this
file's question**: since 19/12 no rich idle is left to explain — what
is to be explained is an engine that off the idle needs 5 to 8.6 % more
fuel than the base. No rank was moved by it then; **the ranking was
re-read on it, and on 28/12's readings, at the owner's word on 28/12**
(above).

**Read at the desk, 21/12 — the front probe by cylinder** (`evidence.md` S1, *The mixture by cylinder, from the front probe*;
`tools/probecyl.py`): the probe's ripple once an engine cycle gives the
mixture inside each pair of cylinders, calibrated on the idle's own
bytes. **It bears on M4 alone, and against it** (*M4*, below): a weak
stroke reads *lean* at the probe 0.4 s later, not rich; at equal bytes
3 reads 1 % richer than 2 and 4 3 % richer than 1, so were all of that
a false reading of the two weak cylinders it is about a point on the
four's mean; and **the idle cell, its sum's arithmetic taken off, is
within a point on F** (the burn most unequal, the mixture most level)
**and on the fed sets** (the burn level, the mixture 7–9 % apart in
each pair) — it follows neither imbalance. No cause's rank moved.

**Read at the desk, 21/12 — the probe at every conversion** (`102`,
`103` on 0x6B3; `evidence.md` S1, *The probe at every conversion*; *21/12,
the hold read at every conversion*, below): the lambda controller's
hold on the lean side is the rear loop's — none with the rear probe at
0.535 V, nine to twelve updates at 0.59–0.65 V, under 0.1 % of mixture
— and the controller turns on single cylinders' gas, the front probe
switching once a cycle about the threshold. Neither is the idle cell's
size, and neither moved it. No cause's rank moved.

**Before that, reset on 20/12 evening, 21:37** (the write of
`cyl2860-…-tel6`, release 1 — no map touched, the code that chooses the
idle's four fuel bytes over CAN): **−5.47 / +6.25 % before it** (the
frame of a check capture at 21:18, the ignition on; some 12 km on the
MFD since `97`), the idle cell inside its range and the part-load cell
where `97` left it; **0.0 / 0.0 after it and still so** — the engine
had not been started on release 1 when release 2 was written over it
(`idle-log.md`).

**Before it, reset on 20/12, 04:14** (the write of `cyl2860`, the fuel factor
a map for each cylinder; no reading straight before it, the last −4.69 /
+3.91 at 02:08, below), and **learnt on its first drive as after every
write since `90`** (`97`, the frame): the part-load cell 0 → +5.47 % in
15 s at 387–402 s, +3.9 to +6.25 through the pulls; the idle cell 0 →
−1.56 % in the drive's stops, then **−1.56 → −6.25 % in the stop's
first minute** (1,530–1,596 s), −5.47 to −6.25 through it; **−4.69 /
+6.25 % at the end**. The four's mean factor is 0.8 % higher on the
idle's two rows; *reasoned*: the idle cell would take back about as
much, and it stands within the −3.9 to −6.25 of the writes since `90`
— one reading cannot show a 0.8 % step.

**Reset once more on 19/12 late night** (the write of `…-wot4-tel4`,
one byte of the second frame, `96`): 0.0 / 0.0 and still so after the
start and five minutes of idling, not warm; **and again on 20/12 night**
by the converter's pedal clearing, after a fault made on purpose, and
relearnt on the drive after it: **−4.69 / +3.91 at its end** (the
display, 02:08; about 20 minutes, a stop of about three, oil 97 °C) —
the idle cell within its range, the part-load cell at its foot, lower
than the +4.7 to +8.6 of the drives since `86` — again a reset's
first, short drive, as `85`'s +3.9 was (*What the data say*).

**The cells were reset again on 19/12 evening** (the write of
`…-wot4-tel3`, after −6.25 / +7.81 off the display; `92`–`94`) and
learnt as after the write before it: the part-load cell to +4.7 % in
the drive, down to +1.6 at high load and back; **the idle cell −0.8 →
−5.5 → −3.9 % over the 21-minute standing; −3.9 / +4.7 % at the end**
(the frame; *The readings*). **The write before it, 19/12 night**
(`…-wot3-tel2`, no reading before it), **was the first read as they
learnt on the ECU's own frame** (`90`, `91`; 0x6B0's page 1 every
40 ms): **the part-load cell 0 → +4.7 % in 12 s of driving at about
2,000 rpm** (379–391 s of `90`), +5.5 by 437 s; **the idle cell 0 →
−3.9 % over the first stop's three minutes** (488–656 s), one step of
0.78 % at a time. Through `91`'s motorway and pulls at 4,000 rpm and
over the part-load cell **fell to +1.6–3.1 %** and came back to +4.7–5.5
at part load; the idle cell −3.9 → −5.5 → −4.7 % at the warm stop.
**−4.7 / +5.5 % at the end** (VCDS, 01:01:50). From now on every
capture carries both cells as they move, and the display from the
converter's 3.0 too: on its first drive, the same night, **−6.25 /
+7.81 at the warm stop, −5.47 / +7.81 at the end** (photographs).
**Where a reading comes from since 19/12** (*the owner*): the display
after a drive, where he photographed its page 6 (**before a write or a
clearing it is not asked for any more**, *the owner*, 30/12: it no longer
moves); the frame on a capture
(`changecheck.py`: the capture's first and last frame); **VCDS 032
only with neither** (`vcds.md`, *What VCDS is still needed for*).

**What is seen** (*The readings*, *What the data say*): the idle cell
**−0.8 to −14.8 %, median −6.3 % (to 7/12), at every end-of-drive
reading** (39 since 21/10; −5.5 and −4.7 on the old parts in August
and September), **positive once: +0.8 on `75`** (14/12 evening, a
reset's first drive, at 860 rpm); the part-load cell +2.3 to +8.6 %,
median +6.3 %. **The idle cell alone is not the idle's need** (22/12,
28/12): the part-load cell is applied at the idle too, and the idle's
need is the two together — **at a drive's end, on the factory's idle
fuel, −0.8 % to 30/11 (the median of 17; −12.5 on 12/11, else −3.9 to
+3.1), +2.3 on 1–11/12, +4.0 and +3.8 since 12/12 and 19/12** (61
readings, +0.8 to +8.6; O2). **What moves the idle cell from day to
day** is, in the order of its size on the frames: the part-load cell
under it, which ends a drive where the drive's air left it (O4); a rise
of the whole engine's need with hot running, 2.7 points at the idle
over two hours (O11, O3); **and in October and November days on which
the idle itself was rich** (O2) — the one of the three a fault in a
part, the same every day, does not make, and something the drive fills
and hot running empties can (M1).

**Since 12/12 every image written is a reset** (`ecu2` to `wot3`,
`67`–`87`; each in *The readings*): the first drives after a reset end
at −8.6 to +0.8, one drive from zero tells no cause apart, and **none
moved the ranking**. What stands from them:
- **The spark series** (`70`–`73`): **the idle's charge moved 25 %**
  (0.99 to 1.31 l/h) **with λ = 1 held and the cell no different** — a
  fixed error would weigh by the charge; one drive from zero cannot
  read it.
- **`ecu8`** (`75`, 860 rpm, a seventh more charge than `73`): **+0.8 —
  the first positive idle cell** (*the owner* pointed it out), after an
  hour of hot queue. *Reasoned*: every cause below is a fixed-size
  error and weighs less on a larger charge, but `73`'s −0.8 would read
  about −0.7 on it, not +0.8: the charge alone does not make the step.
- **The fuel factor's extra fuel is taken back in full** — **the factor
  runs at idle** (`plan.md` at 27bb6c3, *`fuel3`*'s question): `76`–`78` (the sum
  532 against 516, about 3 % more) −4.7, −5.5, −3.9, the loop's total
  with 033 −5.1, −6.2, −4.3 against about −2 on `70`–`75`; **`fuel134`**
  (`79`, 542, about 5 %) −7.0, about −2 without it — the image's, not
  the day's (the owner's question against O10: O10); **`fuel134b`**
  (`80`, 530) −4.7, inside the −4 to −5 predicted (`plan.md` Part 2 at 27bb6c3,
  *The choice after `fuel134`*). **`fuel134-adv8`** (`81`, the spark 8
  steps earlier) −4.7, no figure written before it; *reasoned*: the
  spark took about 10 % off air and fuel together (2.84 g/s, 0.95 l/h
  against 3.16 and 1.07), so not its arithmetic. On it **`loop1`**
  (16/12) −8.6 after about 49 minutes of idle, the last 27 hot — about
  −3.6 without the image's 5 %; hot idle's (M1) or the day's is T2's to
  read; **`alt1` read** −7.0 / +8.6 after a 57-minute stop; `alt2`,
  `alt3` −4.7, then −7.8.
- **For M4**: on `76`–`78` 3's imbalance mended but the weak stroke
  moved to pair 1/4 (S1) — nothing for or against. **The `…-tel6`
  night's four sets read by the probe's ripple** (21/12; `evidence.md` S1, *The mixture by cylinder, from the front probe*):
  F's stop ended at −2.34 % on a sum 2.3 % short, −4.6 as the others
  count, with 3 at −8.5 % of a stroke and 81 misfires; the image's own,
  A and B, 3 level, ended at −4.69, −4.69 and −5.47. **The cell is no
  more negative with 3's burn at its worst** — against M4 — and 0.1 to
  0.9 points more negative on the fed sets, where 3 and 4 run some 4 %
  rich of the four's mean: at most that much for a rich cylinder's
  hydrogen, and the fuel maps' own doing.
- **`85`** (the throttle model fitted, 17/12): −4.7, then −5.5; the
  smaller swing was not meant to move the mean and did not. Its
  part-load +3.9, read as the cap's clipping gone, is **weakened by
  `gate`**.
- **`gate`** (`86`, the factor on 3 and 4 alone, the sum 524, 3.4 % less
  fuel at idle): **−5.5 / +8.6** — not "a point or two less negative"
  as `plan.md` reckoned: **that prediction missed**, the loop took the
  sum out without the cell moving; the part-load cell back at +8.6 with
  no cap, so `85`'s +3.9 was more a reset's short first reading
  (*reasoned*: mask `06` accounts for at most about 0.8 of the 4.7
  points). Watched.
- **`wot3`** (`87`): **−4.7 / +6.3** after about 70 minutes, a
  five-minute stop. 032 read **0.0 / 0.0 before the write**: the ECU's
  boot-mode start on the black cable cleared it (*reasoned*, not
  proven); **the read before a write now comes before the cable goes
  in**.
- **`wot3b`** (`88`, the same image a drive on, about 1 °C outside):
  **−4.7 / +6.3 cold, the ignition on → −3.1 / +5.5** at the end of a
  38-minute warm stop — the idle cell 1.6 points nearer zero after the
  hot idle (O3's direction), within its range. **The rear loop read
  at the stop** (033 036 037): the rear probe median 0.535 V, over 0.63 V
  39 % of the time, 037.3 0.0 — the loop's proportional part asks a
  little richer, as at every warm idle logged, the integrator not near
  a limit (`refuted.md` C39: the richer bias dropped by the owner the
  same night). No cause moved.

**16/12, the lambda loop in the ECU's code** (A006.2; *What 032 is*):
the front controller's mean is also shifted by a bias map and the rear
loop's `C874`, neither read by any 032 field. No cause moved.

**18/12, the rear loop and the bias read on** (`ecu/README.md`, *The
rear loop and the bias*): the bias map's idle cells sit five updates
on the lean side (about −0.05 to −0.08 % of mixture), and the rear
loop — a PI controller on the rear probe against 0.63 V, its
integrator 037.3 — adds to the same count, the integrator learned on
the road and applied at the idle doubled. A hold moves the
controller's mean off the switching point by what it moves the
mixture, so a cell learned from that mean would carry it (*reasoned*;
how 032 forms its mean was not read): under 0.1 % for the map's five
updates, some tenths at the most the rear loop can add — within one
step of 032's display. No reading, no cause moved.

**21/12, the hold read at every conversion** (`103`'s warm stop of
eight minutes on `…-tel7`, the front probe every 10 ms on 0x6B3;
`tools/ecuframe.py --lambda`; `ecu/README.md`, *The rear loop and the
bias*; `refuted.md` D26 (S29)): the 18/12 arithmetic seen on the car. **The
controller jumps down a pass after the probe reads rich (11 ms) and up
101 ms after it reads lean** — nine or ten updates held at the bottom —
and the hold follows the rear probe: **none with the rear at 0.535 V,
2 updates at 0.555, 7 at 0.575, 9 to 12 at 0.59–0.65 V**, 037.3 at −1
throughout. The map's five updates and the integrator's two are seven;
the rest, +7 to −2, is the rear loop's proportional part about its
0.63 V — *not read* in the code at a warm idle until now. **Under
0.1 % of mixture at 6 / 20**, within a step of 032's display; the idle
cell learnt −4.69 to −5.47 on that stop as on every stop since `90`.
*Measured* beside it: **the controller turns on single cylinders'
gas** — the front probe switches once an engine cycle while the mean
passes the threshold, rich for 3's and 4's gas and lean for 1's and
2's (`evidence.md` S1, *The probe at every conversion*), and in a third of
the jumps up the probe stood rich again when the jump came. What that
does to the mean the cell learns from is *not read*: the loop's two
turns sit on the richest and the leanest gas, alike in size, and the
cell stood within a point with the mixture level in the pairs (F) and
7–9 % apart (the fed sets) — so no more than that point (M4). No
cause moved.

**16/12, the meter's two states are the ECU's cap on the load**
(`refuted.md` C46 (H23), *The low state is the load's cap*; `refuted.md` C38):
nothing for M2; **the meter reads the throttle model's air to 3 % at
full throttle whenever the cap is clear** (A008.4). **The idle cell
against the altitude factor** (0.60–0.86 at 38 captures' warm stops):
**ρ −0.39 to −0.42 over 16–17 captures**, the lower the factor the
less negative the cell — but **none of the factor's readers touches the
fuel at a warm idle** (`refuted.md` C46 (H23), *What the factor reaches*): its
one path into the idle is the idle air (128 / factor), which the cell
does not see; two mixture checks at a standing idle do not run under
0.72, so most warm stops since October ran without them (near 0.97
since `85` they run again; nothing stored). The −0.4 has no path in the
code. No cause moved.

**Ranked** (*The causes, ranked*; agreed with the owner 28/11, **re-read
28/12 at his word**: the order of the six kept, what each is ranked for
narrowed).

**The standing negative needs none of the six.** It is, by size: **the
part-load cell applied at the idle** — taught at the light cruise, where
the base fuel is leanest (+5.0 to +7.8 % wanted there with the venting
valve shut, +1.5 to +4.2 at the idle on the factory's idle fuel, about
what the map wants from 3,000 rpm); **the image's own idle fuel** (2.3
points with the four at 528, 1.5 at 524); **and about a point of the two
cells' echo**. Why the light cruise wants 5 to 8 % over the base is the
open question of the two cells, and no rich idle (O4, O11).

**The six are ranked for a rich idle** — which the record holds on days
of October and November (O2) and the frames since 19/12 do not:
1. **M1 fuel from the oil through the crankcase ventilation** — fuel
   that cold starts wash into the oil, boiled off once the oil is hot
   and drawn in with the breather's gas; VW's own first cause for this
   engine's pattern. **First for the rich days alone**: the only cause
   here that makes a day's swing (12/11's −12.5 % for the two cells
   together, gone after one brisk drive; 24/10's P0172). **No longer for
   the standing negative, and O3 no longer for it but for those days**:
   since 19/12 the need rises with hot running as much at the light
   cruise as at the idle (O11), where a mass a time would show at the
   idle alone — no more than half a point of it on these captures; and
   December's use, an hour or two of hot oil on every night of captures,
   is the use that would empty the oil whatever November's did.
2. **M2 an electrical offset on the air mass meter's signal** that
   varies (a contact, an earth, moisture) — C27 against its steady
   form; 8ae (the plug, 2/12), the earth point C (4/12) and Step 2's
   earth by the ECU (10/12) moved neither the cell nor the meter's idle
   reading. The meter's two states bear on it neither way: **not the
   meter at all** but the ECU's cap on the load (16/12, `refuted.md`
   C38); the cells alike in both. **25/11's −1.6, "the earth helped for
   a day", is the part-load cell's** (28/12, O2): M2 has no reading for
   it left.
3. **M3 the ECU's supply below the injectors' — settled against 27/12**, *the
   owner* (`refuted.md` C45, H22); the others keep their names and order — 1–3 %
   by its mechanism; the lowest reading came at night with the lights
   on, against it; 004's gap to the battery the same after the earth
   point C (5/12, 7/12). The bus cannot show the ECU's dead-time
   allowance (`refuted.md` C45 (H22), 9/12).
4. **M4 the front probe read rich by cylinder 3's imbalance**
   (hydrogen; H11's form that `refuted.md` C32 does not refute) — a
   point or two, steady; the new rear probe (1/12) moved neither cell.
   **21/12, the probe read by cylinder**: a weak stroke of 3 reads
   lean, the cell does not follow 3's burn from F to the fed sets, and
   a false rich reading of 3 and 4 is about a point at most — weaker
   (*M4*, below).
5. **M5 the fuel side: base pressure high, an injector leaking, the
   return restricted** (`evidence.md` H7) — steady, and a high pressure
   would pull the part-load cell negative too.
6. **M6 the air mass meter's own curve reading high at the idle's
   small flow** — steady; both meters negative.

**Water in the ECU's bay** (9–10/12 night, *owner*; `refuted.md` C45 (H22)):
standing water round the ECU and its looms after the car stood
outdoors; the connectors clean and dry inside (10/12). **It touches M2
and M3 alike** — a damp contact on the ECU's earth or connectors would
come and go with the rain, **a cause that can swing from day to day**,
which the steady forms of M2–M6 cannot (*reasoned*). Not set against
the readings yet: that needs the rain beside T2 (`weather.csv` holds
temperatures only). The ranking stands until it is read with the owner.

**Not the idle's own misfires feeding the oil** (O8). **A clear does
not touch what makes it** (1/12): from 0.0 / −0.8 back to −4.7 / +5.5
within fifteen minutes of brisk driving, as after every reset.
**Since the garage** (8/12, a probable reset): −0.8 to −2.3 on `63`–`65`,
as a reset's first drives read. **Step 2** (10/12, the ECU unplugged;
`66`): 0.0 / 0.0 → −3.1 / +7.0, H22's `a032_idle_after+` not shown;
**then −6.3 / +8.6 and −5.5 / +9.4, back in C27's band — Step 2 did not
move the idle cell**, as neither earth point nor the meter's plug did
(`refuted.md` C27).

**Next**: 032 at the end of every drive — the display's photographs
since 19/12, no VCDS session for it — **each reading set beside the
drive before it** (cold starts that day, minutes of oil above 90 °C,
the last warm idle's length; T2) **and read as the two cells together,
the oil's hot minutes beside them** (28/12: the idle's own need, which
rises 2.7 points over two hot hours, O11) — the one record that would
show a rich day of M1's kind with nothing new to do; the image in the ECU and its next
drive are `plan.md` Part 1, *Next*. `first3` left the plan 17/12. Then
**the breather test** (`open.md`, *Kept for later*, 8ag; *Tests*, T1)
and 8u's gauge for M5 by opportunity; Step 3's soak of 3's and 4's
chambers and ports (repair A) and EPR flush in the spring. Step 4, the
meter's plug measured from behind, was dropped 16/12 (*the owner*: the
two states are the ECU's cap), and M2's one planned test with it.
**Release 13, in the ECU since 26/12** (`plan.md`, *Release 13*), **touches the
idle's mixture in two places**: the lambda loop's jump at the idle 8 for 20,
which moves the swing and not the mean; and a setting, off by itself, that
takes the front probe for rich from 500 or 550 mV at a standing idle. **On the
car 550 mV made the idle 0.08 ± 0.13 % richer** (`142`; 0.4 % on the desk's
engine): a setting like that, once kept, would hardly show in the idle cell,
and a 032 read with one kept says so beside the figure all the same. Nothing
is kept.

**29/11**: an oil leak at the oil cooler's line by the sump (`open.md`
S28, *owner*) — not the breather's path; nothing here.

---

## What 032 is, and how it learns

**VW's specification** (`vcds.md`): field 1 the idle cell, **additive**,
field 2 the part-load cell, **multiplicative**, each −10.0 to +10.0 %;
negative means the engine ran rich and the ECU takes fuel away. **VW's
evaluation for low values, for this engine, in its order**: *low at idle
with part load normal — possible oil dilution*, gone after a motorway
drive or an oil change; a leaking injector; fuel pressure too high; N80
permanently open; the air mass meter; the probe's heating or a soiled
probe. *High*: unmetered air, a blocked injector, low pressure.

**What additive and multiplicative mean** (*general*, *Sources*): the
multiplicative cell corrects an error **in proportion to the fuel** —
an air mass meter's gain, the fuel pressure, an injector's flow; the
additive cell corrects a **fixed amount** — an injector's opening delay
per pulse, or a mass per unit of time such as unmetered air or fuel
vapour drawn in, a large share of the idle's small fuel and a small one
at part load. **An additive *negative* is therefore fuel the engine gets
that the ECU did not meter, or air it metered that the engine did not
get** (*reasoned*).

**Measured on this car** (the relearns from zero: `vcds-mafswap-002-032.csv`
24/9, `vcds-step8d-drive-014-032-036-2.csv` 10/11,
`vcds-step8k-drive-032-055-014.csv` 11/11, `vcds-step8n-drive-032-036-001.csv`
12/11, `vcds-step8z-cold-001-032-070-2.csv` 17/11; *an ad-hoc script, not
kept*):
- **The resolution is 0.78 % a step** (1/128): a change of one step
  between readings is nothing.
- **The part-load cell learns first**, to +3.9 to +4.7 within the first
  minutes of part load, **before the idle cell has moved at all** — its
  positive is its own, not a reflex of the idle cell's negative (**28/12**:
  all but about a point of it — what the idle cell's term takes at a light
  load the part-load cell gives back, *Where each cell learns*).
- **The idle cell learns only at a warm idle**: its first step on 17/11
  at a coolant of 81 °C; then a step every 8–16 s while the live
  regulation stands rich, three to four steps in under a minute (8k, 8n).
  **By the code** (28/12): under 1,200 rpm and 5.5 g/s of air with the
  coolant over 69 °C — standing or rolling to a stop alike, 27 of 215
  steps rolling (*Where each cell learns*).
- **Once learnt, the live regulation is flat**: 001's lambda at warm
  idle −0.3 to −0.7 % in 25 logs, 0 ± 0.5 off idle at every speed band
  to 3,000 rpm; the first minute of a stop often −1 to −2.3 %.
- **The loop by engine speed and load, on the frame** (22/12, *the
  owner's request*: the whole range read, not the idle; `97`–`103`,
  `107`, `109`, the controller on every page 2 of 0x6B0, warm, by engine
  speed and `A6`, the loop's state from 0x6B1, a scratch script, not
  kept): the controller's mean **within 1.3 % of nought in every cell
  from 3,000 rpm and from `A6` 55** but one thin one (−2.2 at 2,500–3,000
  rpm and `A6` 110–130, 131 frames), **+1.0 to +2.2 % at 1,200–3,000 rpm
  and `A6` 30–55** — the light cruise — on the five drives that began
  learnt (0 to +2.1 on the four that began at 0 / 0: the cells learn
  inside the drive), and 0 to −1.6 standing. **Full throttle is open
  loop** (the loop closed in under a fifth of the frames at `A6` 130 and
  over from 2,500 rpm, in none from 5,000), so there the part-load cell
  is all that corrects:
  **the front probe at full throttle and 3,000–5,600 rpm reads 0.76–0.85
  V on the three drives that began at 0** (`97`, `98`, `107`), 0.77–0.85
  from +3.1 (`103`), **0.79–0.87 from +4.7 to +5.5** (`99`–`101`,
  `109`) — richer the more is learnt (a narrow-band probe: an order, not
  a lambda). **At those pulls the part-load cell stood at +2.3 to +6.3**
  (`97`, `98`, `107`: 215 s at `A6` 130 and over from 3,000 rpm, the
  cell learning within the drive) of the +7.0 to +8.6 it reaches in a
  day: after every write or clearing the first drive's pulls run on 2
  to 5 % less fuel than the learnt engine's (*measured*; "up to 5–8 %"
  here until 22/12 night, reckoned from 0), and the knock at the top
  has been read on such drives.
- **The cell moves both ways within a drive**: −14.8 → −7.0 on 12/11's
  brisk drive, −6.3 → −3.9 → −4.7 at 10/11's stops, −5.5 → −7.0 at
  17/11's stop. **So a reading at the end of a drive is the need of its
  last warm idles.**
- **In the code** (16/12 and 22/12, `ecu/README.md`, *The lambda
  controller*, *The adaptations — learnt, applied, limited, reset*):
  032.2 reads `C825`, the high byte of the multiplicative word `C824`
  that multiplies the live controller `C802` (033.1) into the fuel at
  `0x29636` **on every pass — at the idle too, and with the loop open**;
  032.1 reads `C829`, signed about nought, the high byte of `C828`, which
  enters as **a time added to every injection that falls as the engine
  speed rises** (`C828` × 640 / the engine speed, `0x2A022`; added at
  `0x0E47E`) — a mass of fuel a second: the cell's whole per cent at the
  idle (*measured*: set F's 2.3 % less fuel took the cell 2.34 up), about
  a fifth of it at a light cruise and a fortieth at full throttle, by the
  fuel's flow. The live controller's 0.78 % steps are its own high byte.
- **The ECU's own limits are wider than VW's ±10** (22/12, the same
  section): the part-load cell is held to ±25 % and files **P1128 at
  +22.7 %, P1127 at −22.7 %**; the idle cell is held to ±18 % and files
  **P0171 at +17.2 %, P0172 at −17.2 %** — O6's P0172 of 24/10 was the
  idle cell there. VW's ±10 is what a workshop is told to read into
  032; nothing in the code acts at it. **Nothing but that diagnosis
  reads the two cells** — no other function is steered by them.
- **At the warm idle the two cells cancel** (22/12, *measured*; the
  ECU's frames, every warm standing idle of 30 s and more with the two
  cells unchanged, `90`, `97`–`99`, `101`–`103`, `107`–`114`; a scratch
  script, not kept): the controller × the part-load cell + the idle cell
  — **what the idle needs of the fuel the image gives it with both cells
  at nought — is +1.0 %** by time (44 spans, the median +0.8, half of
  them −0.4 to +2.4), **whatever the two cells stood at**: −0.8 / +5.5
  with the controller at −2.8 minutes after a reset (`90`), −5.5 / +6.3
  with it at nought (`97`), −4.7 / +7.0 (`114`); on set F, which gives
  the idle 2.3 % less, +0.6 to +2.5 (`100`). **So since 19/12 the idle
  cell's negative is the part-load cell's positive taken back at the
  idle** (*reasoned* from the code: the factor is applied there too, and
  the idle's term is whatever then brings the controller to nought) —
  22/12's −7.81 / +8.59 is an idle that needs +0.8 % and an engine off
  the idle that needs 8.6 % more than the image's fuel. **The image's
  idle fuel is 2.3 % over the factory's** (the idle's four bytes sum to
  528 on the sets these stops ran, 524 on `90`, for the factory's 516),
  so in the factory's terms the idle needs about +3 %. **Before that it was otherwise**: on the
  factory's fuel the two read −5.5 to −7.0 / +3.9 to +4.7 in November —
  the idle 1 to 3 % rich of its base — and −14.8 on 12/11, an idle ten
  per cent rich that day.
- **The need by the air's flow** (24/12, *measured* on `97`–`132`, warm, the loop
  closed, the pedal steady; scratch scripts). Off the idle the controller times
  the part-load cell is +5.6 / 5.6 / 5.9 / 6.4 / 6.5 / 5.1 / 4.5 / 4.6 % in eight
  bands from 4 to 50 g/s: **one error of gain, no curve** (**28/12**: that
  product leaves out the idle cell's own term, which still takes a tenth to six
  tenths of its per cent off the idle; with it the engine's need is +3.8 to +5.7
  under 19 g/s and +3.4 to +3.8 above — the next bullet). Without the cells,
  **the ECU's own air over its own fuel count at λ 1** (petrol at 0.745 kg/l):

  | | drives | air to fuel | more fuel than 14.7 asks for |
  |---|---|---|---|
  | the warm idle, 2.8 g/s | 29 | 13.93 ± 0.05 | 5.6 % |
  | the pedal down, 4 to 27 g/s | up to 17 | 13.43 to 13.56 | 8 to 9½ % |
  | the same, 27 to 36 g/s | 4 | 13.62 ± 0.08 | 8 % |

  Inside one drive the idle stands **4.2 ± 0.6 %** over the pedal down from 8 g/s
  (19 drives): what the idle cell takes back, seen without it. *Reasoned*: of the
  part common to both, 3 to 4 % is petrol with its oxygen in it, the rest the
  meter's and the injectors' tolerance; **why the idle asks for some 4 % less
  than the rest stays this file's question**, and every cause below would read so.
  **Not shown to have grown** (*this said from +4 since November*): the part-load
  cell read +2.3 to +8.6 through November too.
- **Where each cell learns, and the closed throttle's flag** (28/12, *the owner's
  question*: is the idle cell negative, and are both cells scattered, because the
  flag's turns in ordinary driving — the "idle states" at a light or released pedal
  — spoil what the idle cell learns; *measured* on the frames of `90`–`146`, 57
  captures, 1,365 minutes of running, 496 of them driving; scratch scripts, not
  kept; the code in `ecu/README.md`, *The lambda controller*, *Where each cell
  learns*).
  - **The ranges are the code's, and the flag is in neither.** The idle cell
    learns **under 1,200 rpm with the air under 5.54 g/s**; the part-load cell
    **from 6.93 g/s with the load `A6` at 32 and over**; between them nothing
    learns. Both only with the coolant over 69 °C, the loop closed for 1.3 s
    running, the intake air at 65 °C or under, not at full load and not in the
    venting valve's test — **and, *measured*, only while the venting valve is
    shut** (the re-reading, below). The idle switch (`88` bit 1) is asked
    nowhere in it.
    **Held on the car**: 202 of the idle cell's 205 steps with the air on the
    frames and 247 of the part-load cell's 252 lie inside those ranges, the rest
    at an edge a frame apart.
  - **The flag's states teach next to nothing.** The flag stood set through 186
    of the 496 minutes of driving, 12,344 turns, 26 a minute. With it set at 1,200
    rpm and over (152 minutes) the idle cell cannot learn; the part-load cell
    could in 13 of them (a pedal held at the switch with the air over 6.9 g/s) and
    was taught +4.5 % there, as everywhere; in 24 the loop was closed in neither
    range, and in 116 the gate was shut — the overrun's cut and the second after
    it.
  - **The idle cell's steps**: 215 in all, net −68 points (the learning
    back after fourteen resets among them). **188 standing** (130 down, 58 up, −56 points);
    **27 with the car rolling** (21 down, 6 up, −12 points), every one at 740 to
    1,160 rpm and 1 to 32 km/h, the pedal released — the last metres to a stop.
    Rolling in its range the engine needs +0.6 % against the standing idle's
    +1.0 (27 minutes against 793): nothing. **The first quarter of a minute after
    the pedal's release reads 1.0 to 1.4 points richer**, rolling or standing
    (O5): at stops of half a minute that is half a point of the cell, under one
    step of the display.
  - **The part-load cell's steps**: 275. **A turn of the flag does not inflate
    it**: in its range the need within 5 s of a turn is +4.3 % (74 minutes), away
    from one +4.9 (137); the controller does stand +0.5 to +1.0 % there after a
    turn, but that is the light load, not the turn (below) — at the same air the
    steps near a turn go up no more often than the others.
  - **The need by the air, with the idle cell's own term counted** — the
    controller times the factor, plus the term at its share of the fuel there (the
    idle's air over the air: a mass a second), steady, the flag clear and 5 s from
    a turn; the last two rows the released pedal over 1,200 rpm with the loop
    closed; **the venting valve's two states and every minute of a drive pooled**
    (taken apart in the re-reading, below):

    | the air | minutes | the term's share | the controller | the need |
    |---|---|---|---|---|
    | 2.8 g/s, the standing idle | 783 | 1.00 | 0.0 % | **+1.0 %** |
    | 8.7–10.4 | 6 | 0.30 | +0.1 | +3.8 |
    | 10.4–13.9 | 52 | 0.23 | 0.0 | +5.3 |
    | 13.9–19 | 39 | 0.18 | +0.3 | +5.7 |
    | 19–26 | 21 | 0.13 | −0.1 | +3.8 |
    | 26–36 | 14 | 0.09 | −0.4 | +3.4 |
    | 36 and over | 5 | 0.07 | −0.5 | +3.6 |
    | 4.7, the pedal released, driving | 6 | 0.61 | +1.9 | +4.6 |
    | 6.2, the same | 11 | 0.46 | +1.8 | +4.9 |

    **Everything off the idle needs +3.4 to +5.7 % of the image's fuel, down to
    4.7 g/s; the standing idle alone +1.0.** A mass a second that makes the idle
    3.7 points richer would leave +2.4 to +3.0 at 4.7 to 6.2 g/s; +4.6 and +4.9
    stand there (*measured* at a released pedal, the closing's own fuel in it, so
    to a point). The low need is the idle's own — and **2.3 of its 3.7 points are
    the image's idle fuel**, the four's sum 528 for the factory's 516 (above).
  - **So the two cells cannot both rest, and each carries about a point of the
    other** (*reasoned* on those figures). The term that makes the idle right
    takes 0.2 to 0.6 of its per cent at 4.7 to 14 g/s, where nothing asks for it;
    the loop gives it back (the +1.9 and +1.8 above; +1.0 to +2.2 at the light
    cruise, 22/12) and the part-load cell, learning from 6.9 g/s, takes a share of
    it up — which the idle cell then takes back at the idle. With the need off the
    idle at +4.7 in the part-load cell's range, the idle's at +1.0 and the term's
    mean share there 0.20, the two settle at **−4.6 / +5.6; −3.7 / +4.7 would do
    without the echo** — the first is what the stops read.
  - **What scatters the part-load cell is where the drive was driven, and the
    reset** — not the flag. Once learnt it stepped **up 110 times and down 40
    under 19 g/s, up 8 and down 26 from there**: a light pedal lifts it, the
    motorway and the pulls bring it down (`91`: +1.6 to +3.1 at 4,000 rpm, back at
    +4.7 to +5.5 at part load). Over the 19 drives that began learnt it ended at
    **+8.2 after 11–14 g/s, +7.0 after 14–18, +4.7 after 18 and over** (medians;
    r −0.64 against the mean air in its range), and **lower, not higher, the more
    the flag turned** (rank −0.64; the calm cruises of the 23/12 search, 3 to 10
    turns a minute, hold the highest). And every write and clearing puts it at
    nought: fourteen times in these 57 captures.
  - **What scatters the idle cell is mostly the part-load cell**: at the ends of
    45 warm stops of three minutes and more **r −0.80, 0.57 of a point for a
    point**; the three together — the idle's own need — +1.3 % (the middle half
    +0.2 to +2.4). In *The readings* the same sum tells two kinds of swing apart
    (O2, O3).
  - **The re-reading, 28/12: only with the venting valve shut** (*the owner's*
    yes to weighing O3 and M1 again; `92`–`146`, the valve's duty on the frames,
    070.1). **All 252 steps of the part-load cell and all 205 of the idle's
    came with the valve at nought**, where it is shut for 26 % of the standing
    idle and 36 % of the steady light cruise: one of the gate's three bits *not
    read* is the venting's phase (`../../ecu/README.md`, *Where each cell
    learns*). **What the canister gives is therefore the controller's and never
    the cells'**: at 10–19 g/s the need with the valve wide open is **1.6 to
    2.8 points under the need with it shut through the oil's first hot hour, 0.5
    to 1.4 after** (35 minutes open against 27 shut); at the idle the need
    with the valve open reads half a point *over* the need with it shut (+1.1
    against +0.65, every minute pooled), its air (24/12: +0.2).
  - **The need with the valve shut — by the map, and by how long the oil has
    been hot** (the pedal steady; the hot minutes counted through a night's
    captures, a start under 70 °C of coolant or three quarters of an hour's
    stand beginning anew):

    | the oil hot for | the idle, the image's fuel (min) | 10–19 g/s (min) | the light cruise less the idle |
    |---|---|---|---|
    | 0–15 min | **−0.8 %** (37) | **+5.2 %** (11) | 6.0 |
    | 15–30 | 0.0 (25) | +5.7 (1.5) | 5.7 |
    | 30–45 | +0.5 (23) | +6.9 (2.3) | 6.4 |
    | 45–60 | +1.0 (18) | +7.5 (2.5) | 6.5 |
    | 60–90 | +1.4 (31) | +7.6 (2.6) | 6.2 |
    | 90–150 | **+1.9** (31) | **+7.8** (4.2) | 5.9 |
    | 150 and over | +1.6 (2.4) | +7.9 (2.3) | 6.2 |

    **In the same cells of engine speed and air** the light cruise wants +2.3
    points more after an hour of hot oil than in its first half hour (four
    cells, +1.8 to +3.1; +5.0 → +7.5 at 2,000–2,500 rpm and 10–14 g/s: `136`,
    `140`, `144` at +4.8 to +5.6 on a first drive, `121`–`130` at +7.1 to +7.7
    through the search's night; the late side four nights, seven tenths of it
    that one). **By the map, early in a drive**: +5.0 to +6.0 at 2,000–2,500
    rpm and 10–19 g/s, +3.3 to +3.9 at 2,500–3,000 rpm from 19 g/s, +1.5 to
    +1.7 from 3,000 rpm and 19 g/s; the idle's −0.8 is **+1.5 on the factory's
    idle fuel**. *Measured*: the idle is where the upper map is, the light cruise 3.5
    to 4.5 points leaner than both — and the part-load cell is taught there
    (up under 19 g/s, above). **And the idle and the light cruise rise
    together, 2.7 and 2.3 to 2.6 points, the gap between them flat** (O11). Within
    a stop the hotter intake air adds 0.2 to 0.3 of a point a 10 K at equal hot
    minutes (593 minutes of warm stops, the nights taken apart).

---

## The readings

**Before the repairs**: −5.5 (20/8), −4.7 (10/9), old injectors and the
old MAF (S9's rich trim of that MAF is `refuted.md` §D). **The old MAF's
−16.4 / −13.3 %** (`refuted.md` D4, C2) is not this file's swing
(*reasoned*, 28/11, *the owner's question*): **both cells** stood far
negative — a gain error over the whole map, the meter over-reading —
where M1 is a few per cent at most at part load; the new meter took the
part-load cell to +4.7 at once. The idle cell's −16.4 may have held
M1's few points on top. **The first drive on the new MAF**, from zero
(24/9): −2.3 / +3.9.

**Every reading since 21/10, end of a drive or cold before one**
(idle / part load, %; the circumstances in `idle-log.md` under the
date; the files `test/fixtures/vcds/vcds-*-032*.csv`):

| date | reading | what came before |
|---|---|---|
| 21/10 | −6.3 / +5.5 | warm idle, settled |
| 24/10 | P0172 stored, cleared before 032 was read (`refuted.md` D24, S19) | |
| 25/10 | −4.7 / +3.9 midday (from zero the night before); −7.8 / +6.3 evening | |
| 25/10 night | −7.8 → −8.6 / +7.8; **−12.5 for 40 s with the regulator's hose off** (C20) | |
| 27/10 | −6.3 / +8.6 cold; **−3.1 / +6.3 → −6.3 within 9 min** at the evening stop; −8.6 / +8.6 night | the day after the oil change |
| 31/10 | −7.8 / +7.0 | |
| 3/11 | 0 → −6.3 / +3.1 in one drive; −6.3 / +3.9 | the original map, reset |
| 9/11 | −7.8 / +6.3 all day | the hydrogen clean |
| 10/11 | −7.8 / +7.0 → −6.3 / +5.5; from zero −3.9 / +7.0 | both probes new; the relearn drive |
| 11/11 | −7.0 / +7.0 → from zero −5.5 → **−3.9 / +2.3 at the end of a long warm stop**, −3.1 after it | the canister plumbed back |
| 12/11 night | from zero **−5.5 / +2.3** | |
| 12/11 morning | from zero **−14.8 / +2.3** | **one 40-min morning drive** (MFD; how it was driven not recorded) |
| 12/11 | −14.8 → **−7.0 / +8.6** | the brisk drive with five pulls (`49`) |
| 12/11 evening | −7.0 → **−4.7 / +6.3** | 67 min of queues and a 15-min stop (`50`) |
| 14/11 | −8.6 / +7.8 | the new N80 |
| 15/11 | −8.6 → **−9.4 / +5.5** | a gentle drive |
| 15/11 | **−5.5 / +6.3** | 8h: a motorway drive with pulls (`53`), then a 39-min warm stop with the loads |
| 16/11 | from zero −5.5 / +5.5 | one gentle drive (C27) |
| 17/11 | from zero −4.7 (cold log) → −5.5 → −7.0 at the stop → −6.3 / +7.8 | `54`, the new gasket |
| 22/11 | −4.7 / +7.8 | five days on 6t's first can |
| 25/11 night | from zero **−2.3 / +3.9 → −1.6** | **a brisk drive, 30 min of warm idle, the blips** (8aa) |
| 26/11 | −6.3 / +7.8 cold; −3.9 / +4.7 after 32 min and 8 min of idle | after 25/11's three drives; the probes' sockets (C31) |
| 26/11 afternoon | −4.7 / +6.3 → **−5.5 / +7.0** | 53 km with pulls, 29 + 11 min of warm idle (`55`) |
| 1/12 night | −5.5 / +4.7 cold → **−4.7 / +7.0** warm, the same before the clear; after the owner's clear **0.0 / −0.8**, then **−4.7 / +5.5** at the end | **the new rear probe** (8e, the battery left in, so the cold reading the old probe's): 34 km with pulls and 27 min of warm idle (`56`); 8ah's minutes with the meter off, then the clear; the end after about 15 min of brisk driving home with two 4-min stops. 055 −1.21 → −1.33 → −1.43, −1.39 after the clear (not reset), −1.24 at the end |
| 1/12 evening | −4.7 / +5.5 cold → **−5.5 / +6.3** | the day's second cold start (`57`, about 18 h after `56`'s; −3.5 °C the day's mean), a 25-min town drive, oil 90 °C for the last 7 min, 2.5 min of warm idle; 8f's second drive since the clear. 055 −1.24 → −1.29 |
| 1/12 night | −6.3 / +6.3 cold → **−6.3 / +7.0** | the day's third cold start (`58`, after about 2 h parked, −3 °C), a short drive with five pulls, **43 min of warm idle at oil 97–99 °C**, read about 1½ min into the drive home; 8f's third drive since the clear. 055 −1.32 → −1.23 |
| 2/12 | −6.3 / +7.8 cold → **−4.7 / +7.0** | **8ae, the meter's plug renewed** the night before (nothing reset; `60`): a cold drive, fourteen pulls in 3rd–5th, **25 min of warm idle at oil 94–100 °C**, a drive with a 1½-min key-off at a petrol station, 4.5 min of idle at the house, read there. 055 −1.19 → −1.38 |
| 2/12 morning | **−5.5 / +7.8** (at the end only) | 8ae's second drive (`61`): one cold start, a town drive, three pulls, **short warm stops only** (1–1½ min, oil 90–94 °C), read while driving home (1,400 rpm) at "konec". 055 −1.32 |
| 2/12 late morning | −6.3 / +7.8 warm start → **−3.9 / +7.0** | 8ae's third drive (`62`), about 40 min after `61`'s end, the engine still warm (oil 58 °C): a town drive, **eight pulls**, two sweeps in neutral to about 3,500 rpm, **an 11-min warm stop at oil 102–105 °C**, read as he drove off. 055 −1.31 → −1.05 |
| 2/12 evening | **−5.5 / +7.8** (read at home that night, the ignition on, the engine off) | the drive home from work on the MFD, no capture: a cold start after the day parked (*reasoned*), about a minute of warm idle on the way, **12–13 min of warm idle at the end** at oil 99 °C (`idle-log.md`, *2 December 2026 evening*). Photographed 23:44 (the album). 055 −1.09; the fault memory empty (*owner*) |
| 4/12 evening | **−5.5 / +8.6** (ignition on, engine off, photographed 20:56; then **reset**: the battery out) | the drives of 3/12 (*not reported*); then **the earth point C in the engine bay renewed** (`idle-log.md`, 4/12; M2, M3), its two crimps corroded through; 098 run after it. 055 −1.35 before the reset |
| 5/12 just after midnight | from zero **−3.1 / +2.3** (warm idle, at the end) | "plan C", the first drive after the earth point C: a cold start in the frost, a gentle drive round the house, a warm stop in the everyday state with two restarts and full pulls in 2nd, **about 30 min of warm idle at oil 93–100 °C** in all. 055 −1.18 |
| 6/12 evening | **−3.1 / +2.3 → −2.3 / +1.6** (the ignition on, the engine off, photographed 20:58) | the second drive after the earth point C: **one cold start after about 44 h parked in the frost, about ten minutes round the house** (*owner*), no capture, the MFD not photographed, so the warm idle's minutes not known. 055 −1.19 |
| 7/12 morning | **−2.3 / +1.6 → −4.7 / +3.9** (at the garage, the engine running at 780 rpm, photographed 09:02) | the third drive after the earth point C, **to the garage**: a cold start (*reasoned*: the morning), town traffic and a rough surface, **two full pulls in 3rd to about 6,000 rpm and two in 2nd, no long motorway pulls** (*owner*), **4.4 min of warm idle** (the display), oil 95–96 °C at the end; no capture. 055 −1.33 |
| 8/12 afternoon | **−1.6 / +1.6** (cold, before the start, 16:05) **→ −0.8 / +4.7** (warm, the engine running at the end of the stop, 17:30) **→ −1.6 / +6.3** (home, 17:47) | **Step 1's captured drive** (`63`–`64`), the first after the garage (the belt, the pump, the ribbed belt, **a new alternator**): the cold reading already nearer zero than 7/12's −4.7 / +3.9, 055 −0.83 against −1.33 — *reasoned*: the battery off for the alternator, so a reset, and some minutes learnt at the garage (not reported); then 18 full pulls and a motorway stretch, **a 25-minute warm stop**, blips, **13 minutes of idle under the charging's loads** (every consumer, the A/C included) before the second reading; the drive home with a pull and a 4-minute stop before the third. 055 −1.20, −1.30 |
| 8/12 late evening | **−1.6 / +6.3** (before the start, 23:02, oil 30 °C) **→ −2.3 / +4.7** (about a minute into the drive home, 00:01) | **`first1`** (`65`), the first of the three captured drives with nothing changed, about five hours after `63`–`64`: a start at oil 30 °C, a minute's cold idle, 17 full pulls and a motorway stretch, **a 28.7-minute warm stop at oil 97–102 °C** (about 43 minutes of oil above 90 °C in all), the tank about 15 l. 055 −1.30 → −1.28 |
| 10/12 night | **0.0 / 0.0** (cold, before the start, 02:37, ignition on, engine off: the reset) **→ −3.1 / +7.0** (warm, at the end, the engine at 800 rpm, 04:09) | **Step 2's captured drive** (`step2`, `66`): the earth point by the ECU renewed that night, **the ECU unplugged, so 032 and 055 from zero**; a cold start (oil 21 °C), oil 90 °C 16 minutes after it, **20 full-throttle pulls** and a motorway stretch, **a 26.5-minute warm stop** at oil 98–102 °C, a restart, a calm drive, a six-minute stop, a drive with pulls (about 34 minutes of warm idle in all); the tank about 11 l; the meter low for the first nine pulls, high from the tenth (03:15) and at the last five. 055 0.00 → −0.80 learnt, the regulator −0.43 |
| 10/12 afternoon | **−3.1 / +7.0 → −6.3 / +8.6** (the ignition on, the engine off, 15:58, after the morning's drives) **→ −5.5 / +9.4** (warm, the engine running at 810–910 rpm, at the end, 17:09) | **the four drives after `step2`** on the MFD, read together (*owner*: to the doctor, to the kindergarten, towards work with 9.6 min of warm idle, on to work with 2.4; `display.csv`), the car parked through the day; then **the drive home**, VCDS 014 003 020 only, no capture (16:00–17:08): a cold start after the day parked (*reasoned*), **thirteen full-throttle pulls, every one in the meter's high state** (003), **a 13-minute warm stop** (16:41–16:54) and a short idle at the end. **The part-load cell +9.4, the highest since 21/10.** 055 −1.33 → −1.20 |
| 12/12 night | **−3.9 / +7.0** (before `ecu2`, about 00:0x, the ignition on; after the two short drives of 11/12 on the MFD) → 0.0 / 0.0 (the original written back: the reset) → **−1.6 / +4.7** (warm, at the start of the drive home, 1,660 rpm, 02:49) **→ −2.3 / +4.7** (the garage, a warm idle, 03:11) | **`ecu2`: the original written back, then Stage Z at 4 steps** (the idle's spark 3° later; `67`–`68`): a cold drive to oil 90 °C, four pulls, **a 26.5-minute warm stop** at oil 94–98 °C, the drive home; then ten minutes off and a warm idle in the garage with three blips. The idle's air 2–4 % up with Stage Z, the fuel with it at λ = 1. 055 −1.04 before; −0.76 / −0.28 at 02:49; **−0.65 → −0.98 learnt** on `68` |
| 13/12 afternoon | **−2.3 / +4.7** (warm, the engine at 790 rpm, at the end of the warm stop, 15:07) | **`ecu2b`, Stage Z's second captured drive** (`69`), the car not driven since `68`: a cold start (oil 80 °C 14 minutes in), ten full-throttle pulls, **a 27.5-minute warm stop** at oil 97–99 °C, a swell of 3 in its first ten minutes; the tank about 47 l; the A/C switched on while driving but never on the bus. 055 −0.01 / −1.06 g/s; no reading before the start |
| 13/12 evening | **−1.6 / +5.5** (Stage Z 4's, before `ecu3`'s write, 21:41, the ignition on) → reset (*reasoned*: every flash resets it) **→ −3.1 / +4.7** (warm, at the stop, the owner blipping, 23:10–23:15) | **`ecu3`** (`70`): the idle's spark 8 steps later in the idle rows only, which **left the warm idle on the original's spark and air** (2.8°, 3.07 g/s); a cold start, 17 pulls, a 20-minute warm stop broken by blips; the meter low. 055 −1.04 before; −1.29 learnt with the blips |
| 13–14/12 night | **0.0 / 0.0** (after the write, 23:53) **→ −1.6 / +4.7** (warm, at the end of a 31-minute stop, 00:33); reset **→ −3.9 / +4.7** (01:59, at the stop); reset **→ −0.8 / +4.7** (03:46, the engine at 800–810 rpm, after the capture) | **the spark series in every row**, each flash a reset: **8 later** (`71`, the air +12 %, 1.26 l/h), **8 earlier** (`72`, the air −10 %, 0.99 l/h), **10 later** (`73`, +16 %, 1.31 l/h), λ = 1 held at each (the lambda controller's mean −0.44, −0.35, −0.31 %); warm starts, warm stops of 31 + 17, 29.6 and 33 minutes. 055 −0.11 / −0.60, −0.02 / −1.44, +0.22..+0.30 / −0.71 g/s |
| 14/12 midday | reset (`ecu7`'s write, no reading before it, *the owner*) **→ −1.6 / +6.3** (warm, 13:32:45, read while driving off at 2,130 rpm) | **`ecu7`, `steep.bin`** (`74`): the idle's base spark tilted about the idle at the original's level, the air and fuel the original's (3.16 g/s, 1.13 l/h), λ = 1 held (the lambda controller's mean −0.26 %); a cold start (22 °C), four pulls, **a 28.5-minute warm stop**, the A/C's two minutes at its end; the meter high. 055 −0.76 / −0.86 g/s |
| 14/12 evening | reset (`ecu8`'s write) **→ +0.8 / +3.9** (warm, 18:07, at the stop, 055 relearnt) **→ +0.8 / +5.5** (18:43, the end of the warm stop, 860–870 rpm) — **the first positive idle cell** | **`ecu8`, `idle860-z10.bin`** (`75`): `stagez-10.bin`'s spark, the warm idle at 860 rpm, the air 4.02 g/s and the fuel 1.50 l/h (a seventh over `73`), λ = 1 held (the lambda controller's mean −0.42 %); a part-warm start (42 °C), **about an hour of stop-and-go queue**, a restart, eight pulls, **a 31-minute warm stop**, the A/C's two minutes at its end; the meter low; the oil 104 °C at the stop. 055 −0.09 / −0.58 g/s at the stop, 0.00 / −0.35 at the end |
| 15/12 night | reset (`fuel3`'s write) **→ −1.6 / +5.5** (02:19 and 02:23, at the stop) **→ −4.7 / +5.5** (02:47, the end of the warm stop, 810 rpm) | **`fuel3`, `fuel3.bin`** (`76`): the original with the per-cylinder fuel factor on 3 alone (+15.6 % at 800–1,000 rpm), the factors' sum 532 against the original's 516 — about 3 % more fuel at idle for the loop to take back; a cold start, eight pulls, a 31-minute warm stop; the meter low; 033 −0.38 % at the stop. 055 −0.08 / −1.18 g/s at the end |
| 15/12 night | reset (`fuel13`'s write) **→ −7.0 / +7.0** (04:01–04:05, the stop's start) **→ −5.5 / +7.0** (04:29, its end, 780–790 rpm) | **`fuel13`, `fuel13.bin`** (`77`): the factor on 1 and 3 at 138, the sum 532; warm from the write session, no motorway, pulls, a 30-minute warm stop; the meter high; 033 −0.67 %. 055 −0.04 / −1.02 g/s |
| 15/12 early morning | reset (`fuel34`'s write) **→ −3.9 / +4.7** (05:53, on the way home, after the capture, 810–820 rpm) | **`fuel34`, `fuel34.bin`** (`78`): the factor on 3 and 4 at 138, the sum 532; pulls, a 26-minute warm stop; the meter high; 033 −0.36 %. 055 −0.58 to −0.68 / −0.26 g/s, fresh after the clearing |
| 15/12 midday | reset (`fuel134`'s write) **→ −7.0 / +7.0** (12:32:45, the engine idling after the cut of 4, 770–790 rpm) | **`fuel134`, `fuel134.bin`** (`79`): the factor on 1, 3 and 4 at 138, **the sum 542 — about 5 % more fuel at idle** than the original's 516; a cold start (oil 30 °C), a 4½-minute cold idle, much queue, few pulls, **a 29-minute warm stop**, then injector 4 cut for about 40 s; the meter high; 033 −0.35 %, the front probe's mean 0.467 V (the highest of 14). 055 0.03–0.06 / −1.17 g/s |
| 15/12 evening | reset (`fuel134b`'s write) **→ −4.7 / +7.0** (18:18:23, the engine idling after the cut of 4, 780–790 rpm) | **`fuel134b`, `fuel134b.bin`** (`80`): the factor on 1, 3 and 4 at 134, **the sum 530 — about 2.7 % more fuel at idle** than the original's; a part-warm start (42 °C), an hour of queue with a restart, six pulls, **a 26-minute warm stop**, then injector 4 cut for about 54 s; the meter high; 033 −0.44 %, its swing 2.02 % sd (the fourth highest of 37), the front probe's mean 0.441 V. 055 0.00 / −1.04 g/s |
| 15/12 night | reset (`fuel134-adv8`'s write) **→ −4.7 / +3.9** (23:42:04, the engine idling after the cut of 4) | **`fuel134-adv8`, `fuel134-adv8.bin`** (`81`): `fuel134`'s factor (1, 3 and 4 at 138, the sum 542) with the idle's spark 8 steps earlier; a cold start (coolant 37 °C), sixteen pulls by the bus' count, **the meter low** (b7 160), **a 26-minute warm stop**, then injector 4 cut for about 47 s; 033 −0.10 %, its plain sd 2.22 % (detrended 1.16), the front probe's mean 0.406 V. 055 −0.70 / −0.56 g/s |
| 16/12 | reset (the owner's clear of the fault memory after `81`, 15/12 night) **→ −8.6 / +7.0** (about 10:57:40, the engine idling after `loop1`'s stop) | **`fuel134-adv8.bin`, nothing changed**: the morning's drives from cold with queues, **about 49 minutes of idle in the drive** (DrvIdleMin 48.6), the last 27 a warm stop with VCDS 006 003, oil 100–103 °C; refuelled (*owner*). 055 −0.10 / −1.51 g/s learnt |
| 16/12 midday → evening | reset (the owner's clear of the fault memory on arriving, after `loop1`'s reading; reported in the afternoon) **→ 0.0 / 0.0** (16:30:08, before `alt1`'s start, the engine off: the reset read) **→ −7.0 / +8.6** (18:18:10, driving home after the stop and the cut of 4, 2,550 rpm) | **`alt1`, `fuel134-adv8.bin`, nothing changed** (`82`): a part-warm start (coolant 34.5 °C), queues and town, fifteen pulls by the bus' count, **the meter high** (b7 182, at the cap's edge), **a 57-minute warm stop** (oil 101 °C, the intake air to 67 °C), then injector 4 cut for about 48 s; no 033; the tank full. 055 −1.53 g/s learnt before the start (kept through the clear), −0.76 / −1.32 g/s at the end. **006.4 −34.4 % before the start and −22.7 % at the end** — the altitude factor moved 12 points through the drive and the idle cell learnt its usual figure beside it |
| 16/12 night | **0.0 / 0.0** (21:03, before `alt2`'s start, the engine off; the owner's clear after `alt1`) **→ −4.7 / +7.0** (21:27, at the end of `alt2`, 2,160–2,360 rpm) **→ −7.0 / +7.0** (23:03, before `alt3`'s start, the engine off) **→ −7.8 / +7.0** (23:34:51, driving, 2,550 rpm) | **`alt2` and `alt3`, `fuel134-adv8.bin`, nothing changed** (`83`, `84`): there and back, about half an hour each, no warm stop and no cut; `alt3` opened with a 10-minute standing idle on part-warm oil (to 69 °C, coolant 92 °C); seven pulls by the bus' count in each, **the meter high** (b7 186). 055's learnt air −1.26 g/s through `alt2`, −1.26 → −1.49 g/s through `alt3`. **006.4 −23.4 → −26.6 % (`alt2`), −26.6 → −18.8 % (`alt3`)**. The cell's step from −4.7 to −7.0 lies between `alt2`'s last reading and `alt3`'s first; no sample between them dates it (A010.5) |
| 17/12 night | reset (the write of `fuel134-adv8-swing6-throttle.bin`, 16/12 before midnight) **0.0 / 0.0** (00:07, before the start) **→ −4.7 / +3.9** (01:13:30, the warm idle after the stop and the cut of 4, intake air 51 °C) **→ −5.5 / +3.9** (01:56:43, driving, at "konec") | **`image`, `fuel134-adv8-swing6-throttle.bin`** (`85`): the lambda gains at 6 / 20 and the throttle model fitted to the body; the pulls (the meter high on all, b7 192), a 47-minute warm stop, the cut of 4, a last stop with every load on for five minutes. 055's learnt air −1.14 g/s at the stop's end, −0.88 at the end. **006.4 −10.2 → −1.6 %**. **The part-load cell at +3.9 where `alt1`–`alt3` ended at +7.0 to +8.6**: before the fit the load stood on the ECU's cap at 35–50° of throttle with the loop closed (37 % of such samples on `alt2`, the controller adding 1.9 % there) and the cell learnt the controller's make-up; on `85` no such sample stands on the cap and the controller's mean is within ±1.2 % in every band of throttle (`ecu/README.md`, *Full throttle on the fitted model*). `81`'s +3.9 was a reset's first drive with few capped samples (9 %) |
| 17/12 | reset (the write of `fuel34b-adv8-swing6-throttle-gate-wot.bin`, 11:01) **0.0 / 0.0** (11:20, the engine running before the drive) **→ −5.5 / +8.6** (13:29:56, the stop at work, the engine idling, intake air 54 °C) | **`gate`, `fuel34b-adv8-swing6-throttle-gate-wot.bin`** (`86`): the factor on 3 and 4 alone at 134 (the sum 524), the gate at 26, the spark's corner; the crank wheel relearnt, sixteen pulls (all high), a 32-minute warm stop, the drive to work and a 32-minute stop there; the engine cover refitted with the dipstick out for a minute or so about 22 minutes before the reading. 055 −0.02 / −1.31 g/s. **006.4 −1.6 %** at the end. The idle cell as `85`'s; the part-load cell at the top of its range |
| 17/12 evening | **−5.5 / +8.6** (`86`'s end, 13:29:56) → **0.0 / 0.0** (16:22, before the write of `fuel34b-adv8-swing6-throttle-gate-wot3.bin` — **after the black cable had been in with the ignition on, the ECU in boot mode**; no write had been made yet) → reset (the write, about 16:30–16:40) **→ −4.7 / +6.3** (17:51:55–17:52:16, the end of a five-minute stop, the engine idling) | **`wot3`, `fuel34b-adv8-swing6-throttle-gate-wot3.bin`** (`87`): `gate`'s fuel and gate, the spark's top capped at 29° and its row at 5,000 rpm two steps back; the crank wheel relearnt, nineteen pulls by the bus' count (all high, b7 193), **a five-minute stop only** (*the owner*: no time), oil 98 °C. 055 −0.15 / −1.14 g/s. **006.4 −10.2 % before, −1.6 % at the end**, as on `85`. **The zero before the write is not a reset by the write**: *reasoned*, the boot-mode start on the black cable cleared it (not proven); from now on the reading before a write comes before the cable goes in. The idle cell within its range, the part-load cell high again (+6.3) |
| 18/12 night | **−4.7 / +6.3** (01:16:26, cold, the ignition on) **→ −3.1 / +5.5** (02:25:50, the end of the warm stop, the engine idling) | **`wot3b`, the same image** (`88`): the second drive on it, nothing changed; twelve pulls (all high), **the warm stop of 38 minutes**, oil 98–99 °C, about 1 °C outside. 055 −1.07 / −1.17 g/s. 033 036 037 at the stop: 033.1 mean −0.3 %, the rear probe median 0.535 V (over 0.63 V 39 %), 037.3 0.0. The idle cell within its range, nearer zero after the hot idle |
| 18/12 late night | *no reading before the write* (left out at the owner's word; the last is `88`'s −3.1 / +5.5, and two drives on the MFD since) → reset (the write of `fuel34b-adv8-swing6-throttle-gate-wot3-tel.bin`, done by 22:51) **→ 0.0 / 0.0** (22:58:04, the ignition on, the engine off, after 129 s of a cold idle) | **`…-wot3-tel`, the write** (`89`): `wot3`'s maps and the ECU's own frame; not driven, no warm idle, so the cells had nothing to learn from. 055 0.00 g/s. **The frame carries both cells** (0x6B0's page 1: 0 and 0 in every frame, as VCDS) — 032.1 as a signed byte about nought. Not a reading of the mixture. |
| 19/12 night | reset (the write of `fuel34b-adv8-swing6-throttle-gate-wot3-tel2.bin`, 23:5x–00:09; no reading before it) **0.0 / 0.0** (the frame at the start of `90`) **→ 0.0 / +4.7** (12 s at about 2,000 rpm, 379–391 s) **→ −3.9 / +5.5** (the first standing idle, by 656 s; VCDS 032 at 00:19–00:20, 0.0 / +4.7 → +5.5, agrees with the frame sample by sample) **→ +1.6 to +3.1 at 4,000 rpm and over** (`91`'s motorway and pulls) **→ −4.7 / +5.5** (01:01:50, the end, the engine running) | **`…-tel2`, the write** (`90`, `91`): `wot3`'s maps and the ECU's own frame with the engine running — **the first readings of both cells as they learn**, page 1 of 0x6B0 every 40 ms. A short drive and a 78-s stop, then twelve pulls and a nine-minute warm stop at oil 100 °C. 055 −0.79 g/s at the end. 006.4 −9.4 % at 00:19 (VCDS), the frame's altitude factor 0.90 → 0.98 through `91`. The idle cell within its range; **the part-load cell's need smaller at high load than at part load** (*measured*; what it says of the causes is not weighed here — a ranking change is the owner's) |
| 19/12 night, later | **−6.25 / +7.81** (03:37–03:43, the display, the warm stop) **→ −5.47 / +7.81** (03:53:39, the display at the garage, the engine running) | **The first drive on the converter's 3.0** (no capture, no VCDS; the display's page 6 shows both cells as the ECU's frame carries them): the same image, from cold (oil 48 °C at 03:16), twelve minutes of warm idle (`display.csv`). Read off photographs, to the display's 0.78 % step. The idle cell within its range; the part-load cell at the top of it, as on `86` |
| 19/12 evening | **−6.25 / +7.81** (the display's page 6, before the write, *the owner*) → reset (the write of `fuel34b-adv8-swing6-throttle-gate-wot4-tel3.bin`, about 20:29) **0.0 / 0.0** (`92`, the frame; the clearing over CAN at 20:58 found them so, `93`) **→ 0.0 / +2.3** (the first idle and the moving off, `94` to 483 s) **→ +4.7 and back to +1.6** (717–802 s, 2,000–3,000 rpm and the motorway) **→ +4.7** (by 1,594 s, after the pulls) **→ −0.8 → −5.5 → −3.9 / +4.7** (the idle cell over the 21-minute standing: −0.8 at 1,793 s, −5.5 by 2,268 s, back to −3.9 by 3,021 s; the end, the frame) | **`…-wot4-tel3`, the write** (`92`–`94`): `wot4`'s row at 5,000 rpm, the second frame 0x6B1, the clearing over CAN — no idle or part-load cell of a map touched; **the fault made on purpose** (injector 4 off 38 s) and **its clearing over CAN**, which resets 032 as VCDS's does, both before the drive. Fifteen pulls and a warm standing of 21 minutes at oil 98 °C. 055.3, the learnt idle air, −0.28 g/s through the standing, 055.2 −0.81 to −1.23 g/s (VCDS). **The same path as after `…-tel2`'s write** (`90`, `91`): the idle cell to −4 to −5.5 % within minutes of a warm standing, the part-load cell to about +5 and down at high load |
| 19/12 night, late | *no reading before the write* (the MFD out, left out at the owner's word; `94` had ended at −3.9 / +4.7) → reset (the write of `fuel34b-adv8-swing6-throttle-gate-wot4-tel4.bin`, 23:30–23:46) **0.0 / 0.0** at the capture's first frame (`96`) **→ 0.0 / 0.0** at its end (the idle cell touched −0.78 once) | **`…-wot4-tel4`, the write** (`96`): one byte of the second frame, no map touched; the start and five minutes of idling, not warm (oil 56 → 70 °C, coolant to 92 °C), no drive — too short a standing for the idle cell to learn |
| 20/12 night | *not known before the clearing* → reset (the fault memory cleared by the converter's pedal gesture, after a fault made on purpose: injector 4's connector off briefly) **→ −4.69 / +3.91** (02:08:27, the display at the end of the drive after it, the engine running) | **The clearing**, which resets 032 as VCDS's does; no capture. **Then the first drive on the converter's 4.0** with a warm idle on `…-wot4-tel4`: about 20 minutes, a stop of about three at the end (*the owner*), DrvIdleMin 5, oil 97 °C (`display.csv`). Read off a photograph, to the display's 0.78 % step. The idle cell within its range; the part-load cell the lowest end-of-drive figure since `85`'s +3.9 |
| 20/12, 04:14 | *no reading before the write* (left out at the owner's word; the display had −4.69 / +3.91 at 02:08) → reset (the write of `cyl2860-adv8-swing6-throttle-gate-wot4-tel4`, 03:57–04:14) | **`cyl2860`, the write**: a map of the fuel factor for each cylinder, 1 and 3 two steps more at the idle; the mean of the four +0.8 % on those rows |
| 20/12, 04:34–05:29 | **0.0 / 0.0** (the frame at the start of `97`) **→ 0.0 / +5.47** (387–402 s, driving) **→ −1.56 / +5.47** (660 s) **→ −6.25 / +6.25** (1,596 s, the stop's first minute) **→ −4.69 / +6.25** (the frame at the end, 05:29, the engine idling) | **`cyl2860`'s first drive** (`97`, the capture alone): sixteen pulls, a warm stop of 29½ minutes, oil 98 °C. The idle cell within its range and with the writes since `90`; the part-load cell as after them |
| 20/12 evening | **−5.47 / +6.25** (21:18, the frame of a check capture on `cyl2860-…-tel4`, the ignition on, the engine stopped; about 12 km on the MFD since `97`) → reset (the write of `cyl2860-adv8-swing6-throttle-gate-wot4-tel6`, release 1, 21:37) **→ 0.0 / 0.0** (about 22:05, the frame, the ignition on, the engine not started) | **`…-tel6` release 1, the write**: no map touched; its status frame 0x6B2 did not come before the start, the engine not started on it (`idle-log.md`). The idle cell within its range of the writes since `90` (−3.9 to −6.25), the part-load cell as `97` left it |
| 20/12, 23:06–23:22 | *not read before the write* (release 1's write had reset both and the engine had not run since: 0.0 / 0.0 expected) → reset (the write of `cyl2860-adv8-swing6-throttle-gate-wot4-tel6`, release 2) | **`…-tel6` release 2, the write**: no map touched; 0x6B2 came before the start (`idle-log.md`) |
| 20/12, 23:38 – 21/12, 00:28 | **0.0 / 0.0** (the frame at the start of `98`) **→ 0.0 / +3.12** (370–619 s, driving) **→ −4.69 / +3.12** (by 818 s, a first standing) **→ −4.69 / +4.69** (1,316 s) **→ −6.25 / +4.69** (1,604 s, the stop's second minute) **→ −4.69 / +4.69** (the frame at the end) | **The image's own four** (`98`, nothing sent): ten pulls, the warm stop of 25.5 minutes, oil 97 °C. **The same path as after `cyl2860`'s write** (`97`): the idle cell to −4.7 to −6.25 within minutes of the first standing |
| 21/12, 00:31–01:11 | **−4.69 / +4.69** (`99`'s first frame) **→ −5.47 / +5.47** (1,123 s) **→ −4.69 / +5.47** (the end) | **Set A saved** (`99`): the four's sum kept (528), so the mean fuel unmoved — and the cells with it |
| 21/12, 01:14–01:51 | **−4.69 / +5.47** (`100`'s first frame) **→ −4.69 / +7.81 → +4.69** (347–516 s, the pulls) **→ −3.91** (715 s, the stop's first second) **→ −3.12** (1,134 s) **→ −2.34 / +4.69** (1,871 s to the end) | **Set F for its key cycle** (`100`): the four's sum 516, **2.3 % less fuel at the idle than the base's** — **the idle cell rose 2.35 points over the stop**, taking it back step by step (*measured*; the loop's mean +0.04 to +0.14 % in the stop's pieces). The cell answers the idle's fuel to its step, as an additive cell should (*general*); it says nothing yet of which cause makes it negative |
| 21/12, 01:53–02:46 | **−2.34 / +4.69** (`101`'s first frame) **→ −2.34 / +8.59** (449 s, driving) **→ −3.12** (539 s) **→ −3.91 / +7.03** (1,316 s, the stop's start) **→ −6.25** (1,653 s) **→ −5.47 / +7.03** (2,428 s to the end) | **Set B saved** (`101`, across two starts): the sum back at 528, **the idle cell back to −5.5 to −6.25 within six minutes of the stop** — F's 2.3 % given back. The part-load cell up to +8.6 at about 2,000–3,000 rpm, +7.0 at the end, the top of its range as on `86` |
| 21/12, 04:11 and 09:33 | **−7.03 / +8.59** (the display's page 6 at the end of each drive, the engine running; the same on both) | **The first two drives on set B saved** with the display in (the converter's 5.0, CylConfig 1164; `display.csv`), no capture. Read off photographs, to the display's 0.78 % step. The idle cell a step below `101`'s end (−5.47) and a step below the range of the writes since `90` (−3.9 to −6.25); the part-load cell +8.59, the top of its range as on `86` and `101` |
| 21/12, 11:42–12:38 | **0 / 0** (`102`'s first frame, release 3's write) **→ −0.78** (357 s) **→ −0.78 / +3.12** (820 s, driving) **→ −3.12 / +3.12** (1,145 s, `102`'s end) **→ −3.12 / +4.69** (`103`, 343 s, the pulls) **→ −4.69 to −5.47** (1,118–1,237 s, the 8-minute stop) **→ −4.69 / +4.69** (to the end) | **Release 3 written, set B saved again** (`102`, `103`, the captures alone): the write's reset, then the idle cell to −3.1 in `102`'s 15-minute drive with no stop and to −4.7 to −5.5 within two minutes of `103`'s stop — as after every write since `90` (−3.9 to −6.25), on B's sum (528) as `101`. The part-load cell +4.69, below `101`'s +7.03, after 45 minutes from the reset |
| 21/12, 23:16 – 22/12, 00:02 | **0 / 0** (`104`–`106` and `107`'s first frame, release 6's write) **→ −5.47 / +4.69** (`107`'s end) | **Release 6 written** (`…-air-tel8`), B held by a SET: a cold stop, a drive with eight pulls, a warm stop of 10½ minutes. As after every write since `90` |
| 22/12, 00:02–00:44 | **−5.47 / +4.69 → −3.12 / +4.69** (`108`) | **The ECU trimming the four, 41 minutes standing**, the intake 30 → 64 °C, the four's sum kept at 528 at every step. The cell rose 2.35 points with the four's mean fuel unmoved: the stop's own drift with the heat, or the trim — *not told apart* on one stop |
| 22/12, 00:45–01:10 | **−3.12 / +4.69 → −5.47 / +7.03** (`109`; −6.25 at the lowest) | B by a SET, a drive with eleven pulls in warm intake air, a stop of 12 minutes: back down in one stop; the part-load cell a step up in the drive, the top of its range again |
| 22/12, 01:10–01:45 | **−5.47 → −4.69 / +7.03** (`110`–`112`) | C14's three moved sets, the sum 528 on each: **the cell within a step, as predicted** |
| 22/12, 01:45–02:06 | **−4.69 → −3.12 / +7.03** (`113`) | **Set F, 20 minutes, 2.3 % less fuel: taken back by 1.6 points**, as on `100` (2.35 in 25 minutes) |
| 22/12, 02:06–02:17 | **−3.12 → −4.69 / +7.03** (`114`) | B again: given back within the ten minutes |
| 22/12, 03:43 | **−6.25 / +7.03** (the display's page 6, the engine running) | **The trim running, a second long stop**: a short drive and 27 minutes of warm idle (the MFD in, no capture), the four's sum kept, the intake at 38 °C (54 at most). The idle cell a step or two under `114`'s end — **it did not rise over this trimmed stop**, where it rose 2.35 points over `108`'s with the intake at 64 °C; its value at the stop's start not photographed |
| 22/12, 11:54 | **−6.25 / +7.81** (the display's page 6, the engine running) | A minute into the warm idle of the first daylight drive with the trim running (no capture); the four at 132 / 126 / 134 / 136 on 1 / 2 / 3 / 4, the sum 528 |
| 22/12, 12:16 | **−7.81 / +7.81** (the display) | The end of that drive: seven minutes of warm idle in all, one full-throttle pull (*the owner*; Air 91.65 g/s at most), the intake at 21 °C — **the idle cell two steps down within the drive** |
| 22/12, 14:00 | **−7.81 / +8.59** (the display) | The end of the second drive: 54.7 km on the trip, no pull, two minutes of warm idle, the intake at 26 °C (48 at most) — **the part-load cell a step up, at the top of its range** |
| 22/12, 19:16 | **−7.03 / +7.03** (the display's page 6) | The last drive before release 7's write, a short one (oil 77–79 °C, no warm stop, no pull): both cells a step under 14:00's size; the last 032 before the write resets it |
| 22/12, 22:57–23:54 | **0 / 0 → −6.25 / +7.81** (`115`, the frame; −7.81 and +8.59 at the furthest) | **Release 7 written** (the released pedal's spark, the trim's target; the four's sum kept): a drive of 20 minutes at a light pedal, a warm stop of 26½ minutes with the trim running, the intake 15 → 51 °C. As after every write since `90`; the learnt idle air −0.94 g/s at the end |
| 23/12, 02:10–02:39 | **0 / 0 → −5.47 / +4.69** (`116`, the frame; +5.47 at the furthest) | **Release 9 written** (the overrun's fuel cut alone, no fuel map; the cells before the write not read): 21 minutes at a light pedal, two minutes of warm idle, the intake at 12–17 °C on the road. As after every write since `90` |
| 23/12, 03:32 | **−4.69 / +7.81** (the display's page 6, the engine running) | The night's second drive on release 9, the MFD in, no capture: at least one full-throttle pull, 20 minutes of warm idle with the trim running, about half a minute of it with every electrical load on; the intake at 33 °C (38 at most). The idle cell a step up, the part-load cell four steps — back inside the range it holds once it has been driven at load |
| 23/12, 22:51–23:39 | **0 / 0 → −5.47 / +5.47** (`120`, the frame; −6.25 at the lowest; −4.69 / +7.81 on the display before the write) | **Release 10 written** (the load's cap, the frames, the tuning at nought; no fuel map): a first drive from cold with nineteen pulls, a warm stop of ten minutes. As after every write since `90`; the learnt idle air −0.84 g/s |
| 23–24/12, 23:41–01:20 | **−5.47 / +5.47 → −6.25 / +8.59** (`121`–`127`) | The fuel at part throttle moved between the cylinders over CAN, the steps' sum nought or −1: the part-load cell two steps up over `121`'s calm drive, then level on whichever set stood; the idle cell between −5.47 and −7.03 |
| 24/12, 01:06–01:34 | **−6.25 / +8.59 → −7.03 / +7.81** (`128`, `129`) | The kept fuel, nineteen pulls with the spark moved |
| 24/12, 01:34–01:59 | **−7.03 / +7.81 → −6.25 / +8.59** (`130`; **+10.16 at the furthest**) | Sixteen minutes at the warm idle, the intake to 42 °C, pulls in warm air, a calm drive home; the learnt idle air −1.30 g/s |
| 24/12, 03:44–04:27 | **0 / 0 → −6.25 / +7.03** (`132`, the frame; +7.81 at the furthest) | **Release 11 written** (the four's fuel shares off the idle in the maps, the steps' sum nought): 26 minutes of driving, 21 of the drive with the A/C on, a warm stop of ten minutes, the intake to 27 °C; the learnt idle air −0.28 g/s |
| 25/12, 03:28–04:39 | **0 / 0 → −4.69 / +3.91** (`134`) **→ −2.34 / +3.91** (`135`, the frame) | **Release 12 written** (no fuel map touched; the idle's spark law): a cold start, 14 minutes of driving with five pulls, the stand after the write, then 44 minutes standing, the intake to 60 °C; the learnt idle air 0 → −1.06 → −1.30 g/s |
| 25–26/12, 21:34–00:17 | **−1.56 / +4.69 → −3.12 / +3.91** (`136`) **→ −2.34 / +8.59** (`137`; +9.38 at the furthest) **→ −5.47 / +8.59** (`138`) | Nothing written or changed since `135`: 43 minutes of driving with eighteen pulls, two warm stops, then the injection's end tried at the idle and ten minutes of calm driving; the learnt idle air −1.12 → −1.05 → −1.09 g/s |
| 26/12, 20:57–23:07 | **0 / 0 → −6.25 / +7.03** (`140`, the frame; −7.81 and +7.81 at the furthest) **→ −4.69 / +7.03** (`141`, `142`; −4.7 / +7.0 at "konec") | **Release 13 written** (the four's shares at a light load and the idle's own four moved, their sums kept; the lambda loop's jump at 8; the idle's injection ended thirty teeth earlier): 26 minutes of driving with six pulls, the stand after the write, a warm stop of 25 minutes, then 50 minutes more standing in two orders of the idle, the intake to 66 °C; the learnt idle air 0 → −1.13 g/s. **The front probe's threshold at 550 mV in half of `142`'s blocks did not move the idle cell** (−4.69 throughout, −5.47 at the lowest): the controller's mean 0.08 ± 0.13 % richer under it. As after every write since `90` |
| 27/12, 01:45 | **−6.25 / +7.81** (the display's page 6, the engine running) | The first drive with the MFD in on release 13, the converter's 9.1, no capture: about an hour, 46 km, many full-throttle pulls, 19 minutes of warm idle; the trim begun from the image's own four after the brake pedal's gesture, at 131 / 125 / 137 / 135 at the end (the four's sum 528, the image's); the intake at 33 °C (56 at most). The idle cell where `140`'s warm stop left it, the part-load cell a step over the evening's |
| 27/12, 21:41–23:20 | **0 / 0 → −3.91 / +6.25** (`144`, the frame) **→ −4.69 / +6.25** (`145`) | **Release 14 written** 21:11–21:28 (the trim's centre 129 / 127 / 138 / 130, the four's sum 524 for 528; the idle's spark given back in warm intake air; the spark at a light load), −6.25 / +7.81 off the display before it; a freeze frame filed on purpose and the memory cleared over CAN before the drive, the cells still at the write's nought. `144`: 71 minutes, the stand after the write, a warm stop of 25.7 minutes (intake 12 to 33 °C), five pulls. `145`: 24 minutes standing, an order of the idle's settings, the four held at 128 / 128 / 137 / 131, the intake 13.5 to 46.5 °C. As after every write. |
| 28/12, 01:14–02:33, then cleared | **0 / 0 → −3.12 / +4.69** (`146`, the frame) **→ 0 / 0** (the owner's clearing, after 02:50) | **Release 15 written** 00:55–01:11 (the trim's target by the ECU's counts; the four's sum kept, no fuel map touched), −4.69 / +6.25 at `145`'s end before it. `146`: 79 minutes, fifteen of them moving — the stand after the write, a warm stop of 27 minutes (intake 30 to 40.5 °C), seven pulls, a second warm stop of 26 minutes (16.5 to 37.5 °C). As after every write. **P0422 on the display at 02:50 and the memory cleared by the pedal's gesture**: both cells at nought again, the readiness open |
| 28/12, 12:05 and 13:13 | **−3.91 / +6.25, −4.69 / +7.03** (the MFD's page 6, photographed) | Two daylight drives of release 15 after the clearing, 65 and 20 km, no capture |
| 28/12, 21:02 – 29/12, 00:05 | **0 / 0 → −2.34 / +2.34** (`147`) **→ −5.47 / +4.69** (`154`'s end; the frame) | **Release 16 written** 20:36–20:53 (no fuel the cells learn in touched). `147`: the stand after the write, nine pulls, a warm stop of 26 minutes (intake 12 to 39 °C); `148`–`154` pulls in 4th and 5th for the spark, short stands, a fill between `152` and `153`. By capture's end: −1.56 / +4.69, −1.56 / +3.12, −3.91 / +3.12, −3.91 / +7.03, −5.47 / +7.81, −5.47 / +5.47, −5.47 / +4.69 |
| 29/12, 02:36–03:39 | **0 / 0 → −4.69 / +4.69** (`156`) **→ −4.69 / +3.91** (`157`; the frame) | **Release 17 written** 02:12–02:29 (the spark at full load; no fuel the cells learn in touched), −5.47 / +4.69 at `154`'s end before it. `156`: 41 minutes, the stand after the write, eight pulls; `157`: 21 minutes, seven pulls. The tank 50 l. As after every write. |
| 29/12, 04:50–05:58 | **0 / 0 → −2.34 / +3.12** (`159`, `160`) **→ −3.12 / +3.12** (`161`; the frame) | **Release 18 written** 04:28–04:45 (no fuel the cells learn in touched), −4.69 / +3.91 at `157`'s end before it. `159`: 28 minutes, the stand after the write, eight pulls, the part-load cell to +7.03 on the way; `160`: 18 minutes, the pulls and 6.6 minutes of idle; `161`: 20 minutes, an idle and the way home. The tank 45 to 38 l. As after every write. |
| 29/12, 14:57 and 20:03 | **−3.91 / +3.13, −2.34 / +2.34** (the MFD's page 6, photographed) | Two motorway drives of release 18, some 60 km and about ten minutes of full throttle each, no capture |
| 29/12, 22:30–23:48 | **−3.12 / +2.34 → −3.12 / +3.91** (`162`) **→ −3.91 / +3.91** (`163`) **→ −4.69 / +6.25** (`164`; the frame) | Nothing written; the spark at full throttle moved over CAN, no fuel. `162`: 37 minutes, a cool start, 24 pulls, the part-load cell to +8.59 on the way; `163`: 6.4 minutes standing; `164`: 26 minutes, 15 pulls. The tank 23 to 10 l. |
| 30/12, 21:09–22:36 | **0 / 0 → −3.91 / +3.12** (`166`; the frame) | **Release 19 written** 20:47–21:04 (no fuel the cells learn in touched). A stand of 9.9 minutes, 37 pulls, some ten minutes of overrun. The tank 51 to 45 l. As after every write. |
| 31/12, 00:47–02:46 | **0 / 0 → −4.69 / +7.03** (`167`) **→ −4.69 / +3.12** (`168`; the frame) | **Release 20 written** 00:24–00:41 (no fuel the cells learn in touched), −3.91 / +3.12 at `166`'s end before it. `167`: 89 minutes, the stand after the write, 24 pulls, the overrun, four coast-downs; `168`: 30 minutes of road and motorway for the tyres, two short pulls. The tank 41 to 31 l. As after every write. |
| 1/1/2027, 22:07–23:50 | **0 / 0 → −5.47 / +6.25** (`169`) **→ −5.47 / +7.03** (`171`; the frame) | **Release 21 written** 21:44–22:01 (4 three steps richer at a light pedal, nothing else the cells learn in); the last before it `168`'s −4.69 / +3.12. `169`: 58 minutes, the stand after the write, two pulls; `170` and `171` the same road again, eleven minutes at the idle at the end. 3 °C, rain. The tank 22 to 15 l |
| 2/1/2027, 11:06 | **−3.91 / +3.91** (the display's page 6, the engine running) | **Release 22 written** 01:14–01:31 (no fuel touched), the reset, then its first drive, no capture: full throttle in it, five minutes of warm idle at the end, the intake at 18 °C. As after every write |

## What the data say

**O1 — always negative.** Every end-of-drive reading since 21/10 (39
to 8/12), −0.8 to −14.8, median −6.3 (to 7/12); on two MAFs, two sets
of injectors and of probes, both maps, three fuels, two alternators,
before and after every repair (*Settled*); `75`'s +0.8 (14/12) the one
positive.

**O2 — it swings by day, by up to thirteen points.** −14.8 and −5.5 on
the same day from zero (12/11); −1.6 one night and −6.3 the next
morning (25–26/11). The live regulation sits within a point of zero
once the cell has learnt (*How it learns*), so the swing is in what the
engine needs, not in the learning (*measured*; 25/11: the cell −2.3 and
the live −0.4 over 28 minutes, the need about −2.7). **Read 28/12 with the
part-load cell beside it** (*Where each cell learns*: the idle's own need is
the two cells together): 12/11's morning is the idle's — −14.8 / +2.3, the
two together −12.5, +1.6 after the brisk drive; **25–26/11's five points
are not** — −1.6 / +3.9 the night after a reset and −6.3 / +7.8 the next
morning, the two together +2.3 and +1.5: the part-load cell learnt back
over the three drives between and the idle cell answered it. **The two
together at every captured drive's end, on the factory's idle fuel**
(28/12, the re-reading; `captures.csv`, the images' own idle fuel taken
off): **to 30/11 a median of −0.8 %** (17 readings: −12.5 on 12/11's
morning, −3.9 on 15/11, −3.2 and −2.4 on 3/11, the rest −1.5 to +3.1);
**+2.3 on 1–11/12** (10: +0.7 to +4.7); **+4.0 on 12–18/12** (22) **and
+3.8 since 19/12** (39; the middle half +3.1 to +4.6). So the swing that
is the idle's own is October's and November's — eight readings two to
five points under the rest, and one fourteen under — and **the idle has
wanted three to five points more since December than it did then**; how
much of that is the reading's hour (December's come at the end of an
hour or two of hot running, O11, November's often after a commute) the
drives without frames cannot say.

**O3 — hot running takes it towards zero, cold short gentle driving
away from it.** For: 25/11 (−1.6 after the longest warm idle and a
brisk drive), 11/11 (−5.5 → −3.9 at the long warm stop), 12/11 (−14.8 →
−7.0 on the brisk drive; −7.0 → −4.7 over the long queue drive), 15/11
(−9.4 → −5.5, a motorway drive and a 39-minute warm stop; −8.6 → −9.4,
gentle), 12/11 morning (−14.8 from zero after one morning drive); since
28/11 `60`, `61`, `62` and 2/12 evening (−4.7, −5.5, −3.9, −5.5, in the
order of their hot idle), `57` −5.5 after 2.5 minutes. Against or
neither: 26/11 afternoon (−4.7 → −5.5 after 53 km with pulls and 40
minutes of warm idle); 27/10 (−3.1 → −6.3 within nine minutes of a
stop); `58` −6.3 → −6.3 over 43 minutes of hot idle on the day of three
frosty cold starts; `first1` −1.6 → −2.3 over 28.7 minutes after the
garage's reset. *Reasoned*: a pattern in about a dozen drives, not
measured against a logged history of each day's driving — which the MFD
drives lack. **28/12, the same direction by arithmetic** (*Where each cell
learns*): the part-load cell is taught down from 19 g/s of air and up
under it and the idle cell answers it at the next stop, so a motorway or
brisk drive takes the idle cell towards zero and gentle driving away from
it with nothing changed in the engine — by 2 to 3 points at most. By the
two cells together, the idle's own need: **the idle's** on 12/11 (−12.5 →
+1.6), 15/11 (−3.9 after the gentle drive, +0.8 after the motorway and the
stop) and 11/11 (two steps); **the part-load cell's** on 12/11's evening
(−7.0 / +8.6 → −4.7 / +6.3, +1.6 before and after), 26/11 (+1.5, +0.8) and
`60`–`62` (+2.3, +2.3, +3.1, +2.3). Since 19/12 every long hot stop's rise
(`108`, `135`, `141`–`142`) came with the part-load cell unmoved — **and is
O11's**: the need rises as much at the light cruise through those hours, so
it is the whole engine's, shown by the idle cell alone because the
part-load cell cannot learn standing. **O3 as re-read, 28/12, at the
owner's word — three things under one name**: the two cells' arithmetic,
where the part-load cell moved (no engine in it); O11's common rise, where
the stop was long and hot (a gain, not the idle's own); **and the rich
days of November, 12/11 and 15/11, which a brisk or a motorway drive
ended** — the only part that is the idle's own, and the only part that
counts for M1.

**O4 — the split.** The part-load cell is positive on every reading
(+2.3 to +8.6) and learns first. Across the readings the two go weakly
together, the idle more negative where part load is more positive
(r −0.45 without 12/11's −14.8, −0.08 with it). VW's *low at idle with
part load normal* is this engine's case with the part-load cell on the
high side of normal. **In the code the part-load cell is applied at the
idle too** (22/12, *What 032 is, and how it learns*): a positive
part-load cell makes the idle cell negative by itself, and on the
frames since 19/12 that is the whole of it — the two together at the
warm idle +1.0 %. **And the other way round** (28/12, *Where each cell
learns*): the idle cell's term takes fuel at a light load too, the
part-load cell learns that back, and about a point of each cell is the
other's echo; at 45 warm stops' ends on the frames the two go together at
r −0.80.

**O5 — the stop's first minute is richer** (−1 to −2.3 % live, then
−0.3 to −0.7), fading in a minute or two (*measured*, 25 logs; small).
On the frames (28/12): 1.0 to 1.4 points for the first quarter of a minute
after the pedal's release, the car still rolling or stopped.

**O6 — P0172 once** (24/10, `refuted.md` D24 (S19)), never since; the idle cell
reached −14.8 on 12/11 with no code (VW's −10 is the specification, not
the code's threshold, which is not known).

**O7 — the tank's level: not shown** (28/11, *the owner's question*;
0x320 b2, *an ad-hoc script, not kept*; the gauge reads low, 51 is a
full tank). Eleven end-of-drive readings with a capture: **r −0.61**,
the fuller tank the more negative (14/11 −8.6 and 15/11 −9.4 straight
after a fill, the three on the lowest tank −4.7 to −7.0). **But** with
12/11 morning's −14.8 (a tank of about 20) r falls to −0.08, and the
full-tank readings are confounded with the drive (15/11's −9.4 a gentle
drive, −5.5 on the same tank after the motorway). *Reasoned*: the tank
could reach the idle only through its vapour — the canister and N80,
settled for the learning by 070's valve shut on 17/11 (C30). T2 writes
the tank's level beside each reading.

**O8 — the drive's misfires: no link shown** (28/11, *the owner's
question*: could the bad idle's unburnt fuel reach the oil and make M1,
so that mending the idle brings the cell to zero?). Thirteen captures
(`40`, `42`–`44`, `46`, `47`, `49`–`55`, `idledips.misfires()`, *an
ad-hoc script, not kept*): **the cell at the end against the drive's
misfires r −0.15, per minute of idle +0.16, the minutes of idle −0.24**,
the share of oil above 90 °C +0.22; the change over the drive on the
nine from a learnt cell (its pull back from the start taken out) against
the misfires −0.21. **22 sessions of VCDS 014** (6b to 8ad, 6d left out;
`tools/misfshare.py`'s weight, cut windows out): **the cell against the
misfires r +0.07, per minute of idle +0.10, the minutes of idle −0.02**;
on the eight from a learnt cell more misfires go *towards* zero (+0.58),
the opposite of the reversed causation. **Nothing there.** **And the
size argues against it** (*reasoned*): a misfire at idle wastes one
charge of about 8 mg (0.22 g/s over some 27 injections a second), so
350 of them are under 3 g a drive, nearly all out of the exhaust and
only the blow-by's few per cent past the rings — **a fraction of a gram
against the 35–100 g M1 needs**; the fuel in the oil is the cold start's
and the warm-up's. A misfire's unburnt oxygen reads lean and would push
the cell positive. **So mending the idle should not bring the cell to
zero through the oil**; through M4 it could take a point or two.

**O9 — the meter's own reading at a warm idle, before and after every
time it or its plug was touched** (28/11, *the owner's question*; VCDS
003 field 2, or 002 field 4, at 700–900 rpm, warm, the median of each
log; the display steps by about 0.07 g/s; *an ad-hoc script, not
kept*):

| when | the touch | before (g/s) | after (g/s) |
|---|---|---|---|
| 7/2026 | the plug cleaned (`idle-log.md`, *Before September*) | — | — |
| 24/9 | **the meter renewed** | 3.68 (11/8), 4.51 (24/9 morning) | 3.12–3.26 (24/9), 3.19–3.33 (25/9) |
| 1–2/10 | the throttle and breather job, the battery off | 3.19–3.33 | 3.19–3.26 (3–4/10) |
| 4/10 | **the wiggle test** (the plug and loom moved at idle) | — | nothing: 3.06–3.54 against 2.92–4.03 unmoved (`idle-log.md`, 4/10) |
| 9/10 | the meter-to-hose clamp; the smoke test | 3.19–3.26 (4/10) | 3.12–3.26 |
| 12/10 | the airbox's crack sealed, a new filter | 3.12–3.26 (10/10) | 3.26–3.33 (15/10), 3.19 (18/10) |
| 9/11 | the hydrogen clean's hose into the intake behind the meter | 3.33–3.54 | 3.26 |
| **15–16/11** | **8y: the plug off, the lock's pieces out; the ECU unplugged and its earth cleaned** | **3.19–3.47 on 3/11 to 15/11** (3.26 at 14/11's and 15/11's stops) | **3.06 on all three since** (17/11, 24–25/11, 26/11) |
| 24/11 | the earth's crimps brushed, the ECU unplugged an hour | 3.06 | 3.06 |
| **2/12** | **8ae: the plug renewed, five new terminals and leads** | 3.06 (17/11–1/12, four logs) | **3.07 (the median 3.06), 3.02 without the radiator fan and 3.10 with it** (`60`'s 25-min stop); **3.19 (`61`) and 3.16–3.26 (`62`) the same day** |
| 4/12 | the earth point C in the engine bay renewed, the battery out (the meter's earth if it runs here) | 3.19–3.26 (`61`, `62`) | **3.19–3.26** (5/12, "plan C", three logs; 3.19 over the 13.6-minute stop) |

**The two levels are the drives' state, not the touches** (9/12,
`refuted.md` C46 (H23), *The idle in the two states*): 3.05–3.10 g/s at a warm
idle on all six drives with 003 that read low at full throttle,
3.16–3.38 on the five that read high, switching within a day as the
full-throttle state does — the state the ECU's cap on the load
(16/12, C38) — **while the fuel off the counter at idle is the same,
11.4 µl a stroke** (1.09 l/h at 797 rpm in both; `43` alone 10.4), the
loop's mean (001) the same, and the idle cell before the garage too
(−4.7 to −7.0 low, −3.9 to −8.6 high). So the lower idle reading does
not reach the injected fuel, and the cell has nothing of it to learn
(*measured*); where the idle's fuel is reckoned from, if not that
reading alone, is not known here (*reasoned*). 055 did not move (−1.0 to
−1.4) through 8y. The meter's spread at the stop did not change at 8ae
either (sd 0.11 g/s, `55`'s 0.12, `54`'s 0.08), so the owner's "wavers
less" is not in the log; its full-throttle dip of 24–25/11 and `60` was
back at 508–525 mg a stroke on `61` (`refuted.md` C46 (H23), *8ae read*).

**O10 — the common part is calmer when the idle cell is more negative**
(1/12, *the owner's question*: is the mixture reckoned wrong in general,
and is that the common part? `changecheck.py`'s `common` against
`a032_idle_after`). **Re-read 15/12 midday** (*the owner's question*,
after `79`'s −7.0 and the calmest idle on record): over **38 captures**
(`19`–`79`) the sign holds but **weakly — r +0.36 with the common part,
+0.39 with the grade, +0.48 with the grade over minutes 2–10** (+0.72
on the 16 of 1/12); the images' extra fuel taken out changes none by
more than 0.15. **Within the fuel series the cell does not order the
idle**: `76` −4.7 graded 88, `77` −5.5 graded 83, `78` −3.9 graded 61,
`79` −7.0 graded 43 — `79`'s calm comes with 1 and 4 fed together and 3
fed (`evidence.md` S1). **So O10 is a weak correlation, not a lever: how the
fuel is shared between the cylinders moved the idle where the cell's
own figure did not** (*reasoned*: an idle near its lean limit on one or
two cylinders, H13 and H1, reads both only through what each drive does
to both, M1's oil for one).
**The owner's reading, 6/12**: the earth, the meter's plug or the
probes' sockets made the engine run richer, covering a poor burn, and
the repairs brought it nearer the right mixture, which it lights less
well. **Not excluded** (*the owner*, 6/12: without an independent
measurement of the real lambda it is all reasoning). Against it,
*reasoned*: the loop aims the mean at the probe's switching point — but
the probe sees the four mixed, the loop swings about ±1.5 % (`evidence.md`
S1, *The swing measured*), and where the switching point lies against
true λ 1 is not measured here. For it: the idle near its lean limit, 3
nearest (8ah). **What would measure it** — a four-gas analyser or a
wideband probe — **declined** (*the owner*, 6/12).
**And a wrong reckoning cannot reach the idle's mean mixture** while the
loop is closed (*general*): the front probe swings fully, 0.06–0.73 V,
its step within about a per cent of λ; the controller's swing at idle is
1.3–2.6 % sd (033) with nothing in it ahead of a weak stroke (`evidence.md`
S1, *Around a weak stroke*). **The direct test — the front probe
unplugged at a captured warm stop — was declined** (*the owner*, 1/12).
**The swing about the mean does matter** (`evidence.md` S1, *The lambda
controller's swing and the weak strokes*): the weak strokes fall twice
as often in the loop's lean half as in its rich half.

**O11 — everything needs more fuel the longer the engine has run hot, the
idle and the light cruise alike** (28/12, the re-reading at the owner's
word; *What 032 is, and how it learns*, *Where each cell learns*, the table
by the oil's hot minutes; *measured* with the venting valve shut, so not
the canister). The idle −0.8 → +1.9 % from the oil's first hot quarter of
an hour to past an hour and a half; the light cruise +5.2 → +7.8, +2.3
points in the same cells of engine speed and air; **the gap between the
two flat at 5.7 to 6.5 points** from the first quarter of an hour to past
two and a half. It begins anew after a night: every first drive from a
cold start reads low again (+4.8 to +5.6 at the light cruise on `136`,
`140`, `144`); after an hour and three quarters of standing, the oil down
to 55 °C, `132` read +6.2 to +6.5 for `130`'s +7.9 before it — part of
the way back (one drive, 99 s).
**What it does to the two cells**: on a drive the part-load cell learns
it (the +7.8 to +8.6 late in a long night, the +4.7 of a first drive); in
a long hot stop, where that cell cannot learn, the idle cell takes it —
two to three steps towards zero, which is what O3 saw.
**What makes it is not known**; *reasoned*, none measured:
- **the petrol warming in the tank through the return** — a tenth of a per
  cent less fuel a pulse for every kelvin, so 2.5 points is some 20 to 25
  K, and it would act alike at every flow, as seen; no sensor reads it;
- **fuel from the oil coming in proportion to the engine's flow** — M1 in
  another shape than its claim: 2.5 % of the fuel is some 75 g an hour at
  the light cruise against 18 at the idle, and a session would take 20 to
  30 g out of the oil, more than a start from 16–20 °C is likely to leave
  in it; against it too, `132`'s way back after a stand with no start
  from cold between;
- **the air mass meter reading lower as its housing warms** — a gain, as
  seen; it would follow the intake air, which adds only 0.2 to 0.3 of a
  point a 10 K within a stop.
What would tell them apart is on file or free: the rise against the tank's
level and the outside air night by night (a full, cold tank warms more
slowly), and the need straight after a stand of an hour or two with the
engine still warm. **Both are read with every capture since 28/12**
(`tools/enginemap.py`: the need by the oil's hot minutes, every warm
stop's last minute, the tank's litres; the outside air is on no frame of
the bus, `weather.csv` has it).

## The causes, ranked

✔ fits, ~ fits weakly, ✘ does not fit, — says nothing.

**Re-read 28/12 at the owner's word** (agreed 28/11; 22/12's *At the warm
idle the two cells cancel* and 28/12's *Where each cell learns* since).
Every cause below makes the idle richer than the ECU reckons, and each was
ranked on readings in which the idle was — by the two cells together some
two to five points on days of October and November, fourteen on 12/11
(O2). **What the re-reading changes:**
- **O1 and O4 need no cause of the six** — the first row of the table. The
  part-load cell is taught at the light cruise, where the base fuel is
  leanest, and is applied at the idle; the idle cell takes it back, with
  the image's own idle fuel and a point of echo. On the frames since 19/12
  the idle wants +1.5 to +4.2 % on the factory's idle fuel, about what the
  map wants from 3,000 rpm. **What none of the six explains is the light
  cruise's own +5 to +8** (24/12: some of it petrol's own oxygen,
  *reasoned*) **and its rise with hot running** (O11).
- **O3 is three things** (O3): the cells' arithmetic, O11's common rise,
  and the rich days a brisk drive ended. Only the last is a rich idle; M1's
  mark under O3 goes from ✔ to ~.
- **The order of the six is kept; what each is ranked for is narrowed**: a
  rich idle on a day, as October and November had — not the standing
  negative. Since 19/12 the frames hold no such day, so none of the six has
  a reading for it since.

| | O1 always | O2 the swing | O3 hot → 0 | O4 the split | O5 first minute | O6 P0172 once |
|---|---|---|---|---|---|---|
| *no fault at the idle*: the cells' arithmetic, the light cruise's lean base, O11 | ✔ | ✘ | ~ two of its three | ✔ | — | ✘ |
| **M1** fuel from the oil | ✔ | ✔ | ~ | ~ | ~ | ✔ |
| **M2** the meter's signal, varying | ✔ | ~ | — | ✔ | — | ~ |
| **M3** the supply (H22; settled 27/12) | ✔ | ✘ | ✘ | ~ | — | — |
| **M4** the probe and 3's imbalance (H11) | ✔ | ✘ | — | — | — | — |
| **M5** pressure, a leaking injector, the return (H7) | ✔ | ✘ | ~ | ✘ | — | ✔ |
| **M6** the meter's own curve | ✔ | ✘ | — | ✔ | — | — |

### M1. Fuel from the oil, drawn in through the crankcase ventilation

**The claim** (*general*: VW's evaluation for this engine names it
first; GM's bulletins on 2.0 l engines tie P0172 to short trips; a Kia
case cured by restricting the PCV hose, *Sources*): every cold start
and warm-up washes some fuel past the rings into the oil; once the oil
is hot it boils off and leaves with the crankcase gas through the
breather into the intake — **fuel the ECU did not meter, a mass per
unit of time: an additive error, largest against the idle's small
fuel**. Short cold trips fill the oil, a long hot drive empties it.

**For:**
- **O2's rich days, and that a hot drive ends them** — 12/11 (the two
  cells together −12.5 % from a reset after one cold morning's drive, +1.6
  after the brisk drive), 15/11 (−3.9 after a gentle drive, +0.8 after the
  motorway and a 39-minute stop), 3/11 (−3.2, −2.4): the only cause here
  that predicts a day's swing or its end (*reasoned*). **This is what is
  left of O3 for it** (28/12): O3's other examples are the two cells'
  arithmetic or O11's rise.
- **The size is in reach** (*reasoned*): the warm idle burns about
  0.22 g/s of fuel (3.2 g/s of air, 002 on 24/9), about 0.8 kg an hour,
  so −7 % is some 55 g an hour; the sump holds about 3.5 kg of oil, and
  1–3 % of fuel in it is 35–100 g, enough for an hour of that. At part
  load the same grams are a few per cent at most of five to ten times
  the fuel.
- November: cold mornings, the drives often short (*owner*), the
  coolant 2 °C at the start on 27/11.
- O5: gas the drive's load carried, not yet thinned (*reasoned*, weak).
- O6: one P0172 in a window that held a stand of hours and short drives
  (`refuted.md` D24, S19).
- **Not fed by the idle's misfires** (O8).

**Against, and what is not known:**
- **C21** (`refuted.md`): after the oil change of 26/10 the cell was
  back at −8.6 the next evening. **It refutes old, accumulated dilution,
  not this form**: fresh oil takes up its day's fuel within the first
  cold starts, and the light ends are refilled every morning and boiled
  off every hot drive, so a steady state comes back within a day
  (*reasoned*).
- **The dipstick has not risen** (`open.md`, *Routine*; 26/11 about 1 mm
  under the top mark): 35–100 g is a millimetre or two at most, inside
  its reading (*reasoned*).
- **The path at idle is not known** for this car: the breather hose
  (`06A 103 493 N`, new 12/10) runs to the intake hose behind the meter
  (`refuted.md` A15), where the pressure at idle is near the air's; the
  gas is pushed by blow-by and the boiling, not drawn — whether there is
  also a path to the intake manifold is not in this repository.
- Against O3 on 26/11 afternoon, `58` and `first1` (O3).
- O4: M1 makes the idle cell, not the part-load cell's positive.
- **28/12, the frames since 19/12 hold none of it** (*Where each cell
  learns*, O11; *measured*). Fuel from the oil as claimed is a mass a time:
  it would make the idle richer than the rest and fade as the oil empties,
  so the idle's need would rise with hot running and the gap to the light
  cruise close. **The idle's need does rise, −0.8 → +1.9 % over an hour and
  a half of hot oil — and the light cruise's rises as much**, the gap flat
  at 5.7 to 6.5 points from the first quarter of an hour to past two and a
  half; and on the factory's idle fuel the idle wants what the map wants
  from 3,000 rpm. **No more than half a point of M1 as claimed** (*reasoned*
  on the gap's spread; M2's and M6's offset of the air is the same shape,
  and the same holds). In the shape that would fit — the oil's fuel coming
  in proportion to the engine's flow — it is one of O11's three candidates,
  and the least likely by its size.
- **And that is what December's use would leave of it** (*reasoned*): an
  hour or two of hot oil on every night of captures since 19/12, the
  coldest start of them at 16–20 °C of coolant. The frames say nothing of
  November's short cold drives, when the idle was rich on days; **M1 is
  ranked for those, and would show again only in such use** (T1, T3).
- **The standing negative is not its evidence any more** (28/12, *Ranked*):
  O1 and O4 are the two cells' arithmetic.

**Where the fuel comes from, and whether it is a fault** (28/11, *the
owner's question*; *general*): a cold engine is run rich, and fuel
condensed on cold walls is scraped by the rings into the sump with the
warm-up's blow-by — more with more cold starts, shorter drives, colder
weather. The ventilation carries it out once the oil is hot, and the
loop and 032's additive cell take it back off the injection. **VW's
text reads it as an operating condition, not a part's fault**: the only
item in its list that names no part, gone after a motorway drive or an
oil change (`vcds.md`). So, if T1 shows it, there is nothing to repair
while the cell stays inside VW's ±10 % with no code. **It becomes a
fault** when something makes more of it or keeps it in: much blow-by
(rings, H13's ring lands — a leak-down reads it, item 9), a breather
that does not carry it out, a cold start richer than it should be (S24
closed), an injector leaking (M5) — or **when the oil holds enough fuel
to thin it**, which an oil analysis reads (T4). What mends it in use: a
drive that holds the oil hot for twenty minutes or more now and then,
and on winter short trips a shorter oil interval (*general*).

**29/11, an oil leak at the sump** (`evidence.md` S28): the oil cooler's
line (*owner*), not the crankcase ventilation — not M1's path or 8ag.

**Tests:** T1 the breather test (8ag); T2 032 read beside each day's driving
(nothing new to do); T3 a long motorway drive's reading against a week
of short trips; T4 an oil analysis with fuel dilution, optional.

### M2. An electrical offset on the air mass meter's signal that varies

*`refuted.md` C46 (H23) was its idle side from 28/11; reworded 16/12 (*the
owner*) to the ECU's throttle model, once the two states proved the
ECU's cap; the connector's form is what its record keeps.*

**The claim** (*reasoned*; `refuted.md` C27): a contact resistance in
the meter's plug or an earth the ECU's reference moves with makes the
ECU read more air than the engine takes — a fixed amount, largest
against the idle's small flow; a contact that moisture and heat change
would change it by the day. **The likeliest form**: contact 3, the
meter's earth to the ECU, carries its heater current as well as the
signal's reference, so a contact resistance there offsets the signal by
that current times the resistance.
**For:** **O9**: the meter's warm-idle reading about −0.13 to −0.2 g/s (4–6 %) lower on every log from 8y to `60`, back from `61` on — since read as the drives' state, which does not reach the fuel (O9); O1, O4 (an offset over-reads small flows most, the split's
shape); the plug's lock found broken and the earth by the ECU corroded
(C27); the old plug taken apart at 8ae (2/12, *the owner*): housing
brittle, the lock in pieces, the terminals loose though not corroded —
felt, not measured; 25/11's −1.6 came the night the earth's crimps were
brushed and was gone by the next morning — *the owner's* "the earth
helped for a day" (**28/12: not a reading for M2** — that night the
part-load cell stood at +3.9 after a reset and next morning at +7.8, the
two together +2.3 and +1.5: the idle's need had not moved, O2). **8ah, 1/12** (`refuted.md` C46 (H23), *8ah, the meter
unplugged*): **the injection byte b6 is reckoned from the meter's
reading** (b6 ÷ g/s the same throughout), the fuel counter's slower 8 %
the loop on top — so an offset on the meter goes straight into the fuel
and only the loop and the idle cell take it out: M2's path, measured;
and **a contact's offset is the rich side** (a poor earth reads high).
**Not a flicker** (28/11, `refuted.md` C2): the injection time scatters
alike on both meters and before and after 8y, **nor one cylinder's**
(b6 by cylinder the same to under 0.2 %).
**Against:** one gentle drive after the plug and earth
were cleaned put the cell back at −5.5 (C27, 16/11); nothing ties its
swing to weather or wet (not looked for); O3's direction is not what a
contact predicts.
**Tests:** **8ae** — the plug renewed 1–2/12: neither the cell nor the
meter's idle reading moved over `60`–`62` (−4.7, −5.5, −3.9). **The
earth point C** (4/12): −3.1, −2.3, −4.7 over three drives from the
reset (7/12), back in its band — not the meter's earth if it runs
there. **8af** — the earths. The cell beside the drive (T2): one that
stays near −2 % whatever the driving says M2, one that swings with the
drive says M1.
**Off idle — the meter's two states** (3/12 to 16/12; `refuted.md` C46 (H23),
*Not one night*, *What the maxima follow*, *The low state is the load's
cap*; `refuted.md` C35, C36, C38): eight of sixteen drives on the
original map 13–17 % low at full throttle and about 4 % low at idle,
the remap's nine all high; **only with the throttle open** — part
throttle alike, so no offset on the signal (C36). **The cells were the
same in both states** (the part-load cell +3.9 to +8.6 low, +3.1 to
+7.8 high; the idle cell before the garage alike); the earth form of M2
would read high, not low. **Ross-Tech's signature of an under-reading
meter** (part-load cell positive out of spec; `refuted.md` C46 (H23), *What the
literature says*) is not met: inside VW's ±10 %. **At full throttle the
low state keeps the loop closed** (10/12, `refuted.md` C46 (H23), *the ECU's own
lambda loop*; *measured*): +6 to +22 % with the probe switching, where
the high state enriches open-loop; the cells alike all the same
(*reasoned*: too few seconds, or outside the cells' window). **Not the
pedal** (`refuted.md` C46 (H23), *Not the pedal*) and **not a wet loom**
(`refuted.md` C46 (H23), *A wet loom*). **16/12 — what the two states are**: the
ECU's cap on the load, moved by an altitude factor it learns from the
meter against a throttle model; the remap's drives high because the
factor, reset to 0.90 by October's battery disconnections, had not yet
fallen under about 0.75 (*reasoned*). The cap cuts only at full
throttle, so the cells alike are no surprise. Neither for nor against
M2's idle form; no ranking change.

### M3. The ECU's supply below the injectors' (`refuted.md` C45, H22)

**Settled against 27/12 with H22, at the owner's word**: two renewed earths moved
neither 004 nor the cell, the cell read least negative with the lights on, and the
frames since 19/12 find the warm idle wanting fuel, not over-fed. Below, as it stood.

**The claim**: the ECU allows each injector's opening delay from the
voltage on its own pins; read lower than the injectors get, it allows
too long and over-fuels every pulse by a fixed time — additive.
**For:** O1; 004 sits under the battery and loses most of a load's
step (S25, closed 8/12 in `refuted.md` D16; `refuted.md` C45 (H22)).
**Against:** the mechanism's size is 1–3 % of an idle pulse (H22);
**O2 and O3**: the gap is largest with the lights on, and 25/11's −1.6
was learnt at night with the lights on, the least negative reading of
all.
**Water in the ECU's bay** (9–10/12, *Where it stands*): the earth
point by the ECU and both its connectors stood in it; **the loom by the
ECU for a long time, not this once only** (*owner*, 10/12), the small
connector's earth wire black inside beyond where it could be cut back
(Step 2) — so the ECU's earth may still carry a drop under current.
**Tests:** 8af (kept with `refuted.md` C45), and the cell after the
fuse holder and cables are renewed (H22's own tests). Done: **the earth
point C** (4/12) — 004 as far under the battery on 5/12 as on 27/11,
the cell −3.1, −2.3, −4.7 (7/12), back in its band; **7/12** — 004
12.18 V beside the MFD's 12.5 with every load on, 13.65 beside 13.9
with everything off, as on 27/11; **8/12, the new alternator** (S25,
D16) — 004 11.83–12.39 V under every load at idle, as before, the
battery 13.56 V with the lights and heaters (26/9: 12.72): **the ECU's
supply under full load unchanged**, so M3's gap is not the old
machine's; it can be at most a part of the floor. **10/12, Step 2's
earth by the ECU** (`66`, *measured*): 004 13.3–13.7 V at the warm
idle, 13.37–13.86 at the pulls against 13.79 at part load; the cell
then −6.3 and −5.5, back in the band — the renewed earth did not move
it (`refuted.md` C27).

### M4. The front probe read rich by cylinder 3's imbalance (H11's hydrogen form, not refuted by `refuted.md` C32)

**The claim** (*general*: the cylinder-imbalance patents — one
cylinder's unequal burn sends hydrogen, which diffuses through the
probe's protective layer faster than the other gases and makes it read
richer than the true mean, and the ECU then leans the mixture,
*Sources*): 3 is a fifth of a stroke short at idle and 1–3 % at full
load (`evidence.md` S1, *Off idle*), so the bias would be at idle.
**For:** O1, a steady idle-only bias.
**Against:** **the swell moves neither the regulation nor the
injection time** (`evidence.md` S1), though it trebles 3's deficit — a
hydrogen bias would follow it; the probes renewed 10/11 and the cell
unchanged (weak: a new probe reads hydrogen too); **the new rear probe
of 30/11 and the cell as before** (−4.7 warm, `56`); on `76`–`78` 3's
imbalance mended but moved to pair 1/4 (*Where it stands*). Its size
*a point or two* (`refuted.md` D24, S19). **21/12, the front probe read
against the engine's cycle** (`evidence.md` S1, *The mixture by cylinder, from the front probe*), three things, *measured*:
**a weak stroke reads lean** — the front probe dips 93 to 170 mV
0.36–0.40 s after a weak stroke's frame on four stops (3's own on F
−80 mV), the sign against a burn that sends hydrogen and reads rich;
**the steady part is small** — fed byte for byte, 3's gas reads 1.4
steps of the fuel factor (1 %; 3.6 at most on seven stops) richer than
2's and 4's 4.1 (3 %; 2.7–6.3) richer than 1's, so if the true
mixtures are level there and the whole of it a false reading of the
two weak cylinders, the four's mean is read about a point rich (two
at the outside) — the size the claim gave itself, and no more than a
quarter of the cell; a bias common to both cylinders of a pair is not
in the reading; **and the cell follows neither imbalance** — with its
sum's arithmetic taken off it stood at −4.6 % on F, 3 at −8.5 % of a
stroke and the mixture level inside the pairs, and at −4.7 to −5.5 on
the three fed sets of the same night, 3 level and the mixture 7–9 %
apart in each pair. **Weaker**: a point at the outside, and not what
moves the cell.
**Tests:** none of its own; what removes 3's deficit (`evidence.md`'s list
B) reads it.

### M5. The fuel side: pressure high, an injector leaking, the return restricted (`evidence.md` H7)

**The claim**: VW's second and third causes. More pressure than the
ECU assumes over-fuels in proportion (multiplicative); a leaking
injector or a regulator that does not hold adds fuel by the second
(additive), worst hot; a return restricted backs up the rail.
**For:** O1; O6's P0172 with the start that died at once (S19: a
flooded start); VW's list.
**Against:** **O2** — a part does not swing thirteen points by the day;
**O4** — a high base pressure pulls the part-load cell negative too, and
it is positive; the pump delivers an order more than the engine burns,
so a return restriction raises the rail alike at idle and part load
(`evidence.md`, *S19's return, re-reckoned*); the regulator answers its
reference (C20); four new injectors (9/2026) and 2 and 3 swapped with
the cell as before.
**Tests:** **8u**, the gauge on the rail — 2.5 bar at idle with the
reference, 3.0 without, at least 2.0 bar ten minutes after switching
off (`vcds.md`).

### M6. The air mass meter's own curve, high at the idle's small flow

**The claim** (*general*: a hot-film meter's errors act as a gain,
except at the smallest flows, where the idle's pulsing and backflow
make it read off): the genuine meter of 24/9 reading a little high at
idle.
**For:** O1, O4.
**Against:** O2; the old meter (rich everywhere, S9) and the new both
negative at idle; 002's idle air 3.0–3.2 g/s inside VW's 2.0–5.0. **24/12**:
from 4 g/s up the meter shows no curve (*What 032 is, and how it learns*, *The
need by the air's flow*); the idle's flow, where this claim has its error, stands
4 % apart, as any of the causes would have it.
**Tests:** none cheap; a borrowed meter.

---

## Settled — what is not the cause

- **The purge and N80** — learnt with the valve shut (070, 17/11), the
  same before and after the new N80 and the canister plumbed back
  (`refuted.md` C30). **28/12, on the frames**: every one of the 457
  steps of the two cells since `92` came with the valve shut; the
  canister's 1.6 to 2.8 % at the light cruise in a drive's first hour is
  the controller's alone (*Where each cell learns*).
- **The regulator's vacuum reference** (C20).
- **Accumulated fuel in old oil** (C21; its daily form is M1).
- **The remap's MAF scaling**, and the map at idle (C22, C23).
- **The meter's plug and the ECU's earth as a steady offset** (C27; its
  varying form is M2).
- **The probes' wiring and sockets** (C31; **asked again 26/12 and read on
  `136`**: the front probe 0 mV in the overrun's fuel cuts and 880 mV at
  full throttle, the rear 10 and 820 — no offset and no squeezed range;
  **and that night on the front probe at 100 a second**, `140`–`142`: it
  turns in 40 and 60 ms, no stretch at the ECU's 0.435 V with the loop
  closed, no spike — no contact that drops out and no slow turn,
  `refuted.md` C31), **the old probes** (renewed
  10/11; **both probes alike off true**, H11, settled 1/12 after the new
  rear probe of 30/11, C32), **the old injectors and the old MAF** (both
  renewed in September and the cell as before), **the fuel itself**
  (three fuels, `refuted.md` D2), **a large intake leak** (it would push
  the cell positive, A7).
- **Oil burnt past the valve stems** (`evidence.md` H18) as fuel: about a
  millimetre a week on the stick, a thousandth of the fuel (*reasoned*)
  — too small to show.
- **The closed throttle's flag in ordinary driving** (28/12, *the owner's
  question*: the idle cell spoilt by the "idle states" at a light or
  released pedal) — the flag is in neither cell's range in the code, the
  idle cell never stepped over 1,160 rpm in 215 steps, and the part-load
  cell is taught the same need near a turn as away from one (*What 032
  is, and how it learns*, *Where each cell learns*). What the question
  did find is the two cells' own arithmetic, in the same place.

---

## Tests

- **T1 — the breather test** (`open.md`, *Kept for later*, **8ag**, *the owner*,
  28/11): warm, at idle, VCDS 001 and 032 logging (or the capture
  alone on an image with the ECU's frame, which carries both); the
  breather hose's cuff off the intake hose behind the meter, **the
  intake's port closed** (a stopper or tape, so that no air enters
  there) and the hose's end left open in the engine bay, for about a
  minute, then back; twice. **Read**: 001's lambda stepping towards
  plus by several per cent (the ECU having to add back fuel the vapour
  was giving) says M1 through this path; no step says not through this
  path. Best after a short cold drive, when M1 would be largest — **and
  only then** (28/12): in use like December's, an hour or two of hot oil
  every night, the frames leave it half a point at most and the test
  would show nothing either way; it wants a morning after days of short
  cold drives, Adapt1 plus Adapt2 well under the 0 to +2.7 % that
  release 15's idle reads by its hour (O11; +1.5 to +4.2 on the factory's
  idle fuel).
  *What it costs*: the crankcase vents into the engine bay for a minute;
  a smell of fuel at the hose's end is a reading too.
- **T2 — 032 beside the drive** (also `plan.md`'s captured drives,
  *Next*; otherwise no new step: `open.md`, *Routine*, 8f's readings,
  with that day's cold starts, the minutes of oil above 90 °C, the
  last warm idle's length and **the tank's level** (O7) written beside
  each). **Read as the two cells together** (28/12, *Where each cell
  learns*): Adapt1 plus Adapt2 at the end of a warm idle is the idle's
  own need; either alone moves with where the drive was driven. **With
  how long the engine had run hot beside it** (O11: 2.7 points over two
  hours); a rich day of M1's kind is the two together two points and
  more under what that hour usually reads. **Kept drive by drive since
  28/12**: `tools/enginemap.py` with every capture, its two figures in
  `captures.csv` (`map_need_idle`, `map_need_part`: the venting valve
  shut, the oil's first hot half hour), and Adapt1 + Adapt2 off the
  display in `displaylog.py compare`.
  *Measured* back over `90`–`146`, the drives that began cold and had
  the minutes: **the idle −0.96 to +0.90 %, the median −0.67 (eleven
  drives); at 10–19 g/s +4.4 to +6.3 %, the median +5.0 (seven)** — `132`
  the highest of both; the idle's on images that feed the idle 516 to 528
  for the four, 2.3 points between them at the most.
- **T3 — the extremes on purpose**, when the drives allow: 032 after a
  long motorway drive with a warm idle at the end, and after a week of
  short trips.
- **T4 — an oil analysis with fuel dilution** (a laboratory, at the
  next oil change), optional.
- **Done 22/12, beside C18 and C14** (`108`–`114`): F's 20 minutes and B
  after it — the cell follows the idle's fuel both ways again; the three
  sets on B's sum leave it within a step; **the trimmed stop walked 2.35
  points with the sum kept** — the loop may not see the four's sum as its
  fuel, or the stop's heat did it; a second long stop on B held would
  tell, no step.
- **8u** (M5) — `open.md`, *Kept for later*; 8af (M2, M3) is kept with
  `refuted.md` C45 since 27/12.
- Done or dropped: **the earth point C** (M2, M3; 4/12, read 7/12: back
  in the band, not the cell's earth, C27); **the earth point by the ECU**
  (M2, M3; `plan.md` Step 2, 10/12: back in the band, C27); **the air
  mass meter's plug measured from behind** (M2; `plan.md` Step 4,
  **dropped 16/12**, *the owner*) — M2 keeps no planned test.

---

## Sources

- VW's repair manual, Golf Mk4, Motronic (2.0 ltr. engine), display
  groups 30…49 *Lambda regulation*, as transcribed on
  workshop-manuals.com, read 25/10/2026 (`vcds.md`).
- The additive and multiplicative adaptation and what each corrects:
  Bosch's patents on mixture adaptation, e.g. [EP1382822A2](https://patents.google.com/patent/EP1382822A2/en)
  and [US 8,903,629](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8903629)
  (a hot-film meter's error multiplicative, leakage additive per unit of
  time); the trade's summary, [W220 wiki, *Mixture formation*](https://w220.wiki/Mixture_formation);
  read 28/11/2026.
- Hydrogen and a probe read rich by one cylinder's imbalance: Toyota's
  imbalance patents, e.g. [US 8,650,943](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8650943),
  [US 8,600,647](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8600647);
  read 28/11/2026.
- Fuel in the oil and the crankcase ventilation as a rich trim:
  [GM's bulletin on fuel in the oil, 2.0 l](https://www.vehicleservicepros.com/tsbs/article/53092623/fuel-in-oil-2019-04-03);
  [a PCV case on a 2.4 l, diag.net](https://diag.net/discussion/sbtnvzihqakeywpsuroloh2jeh);
  read 28/11/2026. None is for this engine; the mechanism is general.
