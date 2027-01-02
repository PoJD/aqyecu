# Engine health — what is still wrong, and how to find out why

**The working summary of one open investigation into the engine itself**: the state
today, the symptoms still present, the hypotheses still standing, their one ranking,
and what would settle each. **Only what holds now; what it rests on is
[`evidence.md`](evidence.md)**, under the same numbers and headings (split 27/12/2026,
*the owner's* wish as the audit's A021.3 records it; until then one file, whole at
[`079ae5c`](https://github.com/PoJD/aqyecu/blob/079ae5c/docs/engine-health/open.md)).
It has an end date: when every symptom below is fixed or shown to be normal for this
engine, both files are deleted.

| file | what is in it |
|---|---|
| **this one** | the state, the symptoms, the hypotheses, the ranking, the routine |
| [`evidence.md`](evidence.md) | **every reading and argument behind it**, by symptom and hypothesis, with its date, and the state drive by drive to 27/12 |
| [`refuted.md`](refuted.md) | every hypothesis **settled against** and every symptom closed, with what settled it and what would reopen it. Read it before proposing something |
| [`plan.md`](plan.md) | **the planned steps, in order**, and how each is read. Emptied as the work is done |
| [`idle-log.md`](idle-log.md) | **the diary**: what was done and measured, day by day. **Stays** |
| [`vehicle-history.md`](vehicle-history.md) | the service record: parts, dates, distances. **Stays** |
| [`vcds.md`](vcds.md) | the VCDS blocks read on this car and how to record them |
| [`lambda-adaptation.md`](lambda-adaptation.md) | **032's negative idle cell**: every reading, its causes ranked |
| [`../proposals.md`](../proposals.md) | **what could be done next, in one list**; a proposal, not the plan |
| [`audit-responses.md`](audit-responses.md) | the response to every finding of the independent audit, by its ID |

**Rules for this file.** A line here is what stands **today**: a new reading goes into
`evidence.md` under every symptom and hypothesis it touches, and here the line it
changes is **rewritten, not added to**. No dated re-reading, no superseded figure, no
older rank. A hypothesis refuted or a symptom closed moves to `refuted.md` in the same
commit and leaves both files. *Owner*: he reports or decided it; *general*: engine
knowledge; *reasoned*: an inference; the rest is measured. **Every new observation of
the owner's is checked against the symptom list, and the owner decides** whether it is
a symptom. When the list changes, *What explains what*, below, gains or loses the
column in the same commit and the ranking is re-read; a change of the ranking is agreed
with him. **A title in italics beside a symptom's or a hypothesis's number is a heading or
a bold line of `evidence.md`'s** (S1, *The electrical load*).

⚠ **Nothing here changes a constant in `src/`** (canfuel's).

---

## Where it stands — 2 January 2027

**The project rests** (*the owner*, 2/1/2027: closed for now). The idle is held by the ECU,
cylinder 3's cause is not found, and **nothing below is closed by it**: the symptoms and the hypotheses stay as they
stand for the day he takes it up again. No step has a day.

**The car.** **Release 22 is in the ECU since 2/1, 01:31**,
`cyli-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each6-idleair-belt-pace1-knock6-tel9`
(`90c96af8…45ea`; what is in it and in those before it: `../../ecu/changelog.md`), nothing kept over CAN
beside it. It is release 21 with **the dashpot's pace of 1 its own**: the air is let go one and a half times as slowly at a release of the pedal (S33, closed: `refuted.md` D30). The
full-throttle spark is release 15's with 2 and 3 later, **cylinders 1 / 2 / 3 / 4
at 0 / −2 / −2 / 0 steps of 0.75°**, cylinder 3 two more from 5,880 rpm; 4 has three steps of fuel more at a light pedal; cylinder 2's
sound at 2,000 to 3,000 rpm is no knock to it; it files a fault of our own, P0016, where
the camshaft stands out of step with the crank (a jumped belt first of all), and sends how loud each decided knock was, the camshaft's edge and the crank's
teeth on the fuel cut. The idle is release 15's: its own four 129 / 127 / 138 / 130 on
cylinders 1 / 2 / 3 / 4, **the ECU's trim running** from them, six steps either way,
its target −0.4 / −0.2 / −0.1 / 0 of a unit, the idle's setting `tooth48+early30`.
**Its first drive is done, on the display** (2/1, no capture): DrvHealth 35, 1.0 of the ECU's misfires a minute over five minutes of warm idle, seven in the whole drive, no knock, Fault 0, everything learnt (`plan.md`, *Release 22*). **Release 21's evening found no fault, no P0016, and the idle as release 20's** (`169`, `171`: the grade 24 and 26, every
predicted figure inside).
The converter is on **10.0** since 31/12 (the knocks by cylinder, a soft tyre), the display in order and the tyres
taught, Tire 0 (`plan.md`, *The converter's 10.0*). The write reset every adaptation.
**The images of releases 15 to 18
hold what their recipes say and nothing else, and the car fires what their maps say**
(29/12, at *the owner's* order; `refuted.md` D21, *What the spark of each cylinder's own bought*).

**The idle.**
- **Release 15's idle has its three warm stops, and reads 23 and 24**: the third, on
  release 16's first drive, had every predicted figure inside. Level with release
  13's evening of 23, 21 and 21, the calmest on file.
- **The target of release 15 is met and is not shown to bring fewer misfire counts**:
  the four rest at −0.2 / 0 / +0.1 / +0.15 of a unit in all three stops, and cylinder
  2 is off the range's floor. **The counts: 1.22 a minute over 90 minutes for 1.24 on
  releases 13 and 14** — 2's down by more than half, 1's by a third, **3's and 4's
  up**, 4 the most counted now. The replay has release 14's target 6 % under it on
  these stops, as it had release 15's 15 % under release 14's on those: each time the
  target not driven reads better, so neither is shown the better one. **Nothing is
  lost by it that a stop shows, and it stays, in releases 17 and 18 too** (*the owner*, 29/12) (S3, *The trim's
  target by the counts*).
- **The display's two daylight drives on release 15 read worse than the captured
  stops**: DrvMisfIdle 4.9 over a warm idle of five minutes and 2.4 over two, DrvHealth
  38 and 36, the weakest cylinder 4 by 0.22 and 0.28 — short idles straight off the
  road, where the trim has not come to rest. *The owner* noticed no worse idle on them
  (29/12), and **release 22's first drive reads 1.0 over five minutes, DrvHealth 35** (S3).
- **In cool air the trim's rest is not the image's centre**: cylinder 4 reads close
  to a unit rougher against 2 under 22 °C of intake than over 40 °C at the same
  bytes, on three images. The trim follows it: as the car stops in cool air its first
  windows take up to seven steps at once (S1, *Release 14's stops*, *Release 15's
  stops*).
- **The cool minutes' gain of releases 13 and 14 is not the earlier injection**:
  tried against `tooth48` in a stop begun at 13.5 °C it read alike (+2.1 ± 2.9 under
  30 °C). With the four held three steps off the trim's cool rest that stop read
  release 12's line, 37 to 39; an hour earlier with the trim free 27 to 29. The trim
  following the four is the reading left, on one evening (*reasoned*).
- **What any one change is shown to give within a stop**: the crank's last tooth in the
  idle's spark, the steps from stroke to stroke −15.2 ± 2.5 % (release 12). The earlier
  injection gives nothing, hot (−0.6 ± 4.6 %) or cool (−1.2 ± 3.0 %).
- **The hot minutes of a stop are not its rougher ones**, the ECU's 1.5 to 3.75° of
  spark off in warm intake air notwithstanding (S1, *The warm idle by the intake air*);
  release 14 gives that spark back, and no stop since has passed 42 °C.
- **The largest thing left is not the ECU's**: with any electrical load on, the strokes'
  scatter falls to 0.86 of itself, `IdleHealth` from 23.6 to 15.4 and the ECU's misfires
  from 1.04 to 0.22 a minute. The ribbed belt's drive is the first suspect, by
  elimination and not by proof.
- **Cylinder 3 is held, not mended**: at three to five per cent more fuel than the
  others' mean (seven on release 14) it is among the calmest of the four; release 15
  took some three steps of its fuel, for cylinder 2. Its cause is not found.

**Off the idle.**
- **The hesitation after an upshift at full throttle is gone** (S32, closed 29/12 at
  *the owner's* word, `refuted.md` D29): release 16 holds the lambda controller at nought
  there, and none of 54 reopenings in 3rd and up was carried lean.
- **The spark at full throttle, 0 / −2 / −2 / 0 on 1 / 2 / 3 / 4, holds on a fourth drive**
  (`167`, `refuted.md` D21, *Release 20's drive*): **no knock in 192 s at 3,800 to 5,900 rpm**; with `162`,
  `164`, `166` and `168` 15 in 1,736 s, 0.09 a 10 s, none of them 1's or 4's; none in the 70 s of `169`. **Cylinder 3's two more steps
  from 5,880 rpm clear 5,900 to 6,300 rpm** — none in 60 s for four in 38 —; what is left of its knocks, five
  in 29 s, lies over 6,300, four of the five as the rev limiter cuts in and the mixture goes lean. Nothing more to be
  done in the ECU; the top is not a place to stay. *Not known*: warm intake air on it.
- **The camshaft stands where it should against the crank**: its edge at 105 to 108 °CA at every engine speed
  through three hours of driving, the factory's own figure 108. No tooth of the belt is out, as H24 was settled (`refuted.md` C34).
- **A relative compression, read on the fuel cut on six captures alike, band for band: 3 is not weaker than 2** — +0.010 ± 0.004 rpm
  over the six —, **and 4 gives back a little less than 1**, −0.128 ± 0.005, the same way on each
  drive, but nothing under 1,600 rpm, where a leak would be plainest: a standing
  trait of the wheel or the charge and no seal (*reasoned*). **Neither comes and goes from one overrun to the next**, and with nothing
  burning 4 and 3 lack a twentieth of what they lack under a light load: the compression is not what makes 3 weak or 4 misfire (H1).
- **Cylinder 4 at a light pedal misfires by its fuel, and the lambda did not move when it got some back**: 2.0 counts a
  minute on releases 11 and 12, 0.46 since release 13, 0.27 on the fuel of releases 1 to 10 (`refuted.md` D21, *Cylinder 4 at
  a light pedal*). **With three steps more to it alone, release 21, none in 3.9 minutes, for some two at the old rate**, its roughness 0.71 for 0.85; what 4 still misfires lies
  within a second of the pedal's release. The price, as foretold: 1 and 4 stand as far apart there as before the tuning (4 some 4 % the richer); from a middling load up they stay level. No symptom.
- **One stroke is lost behind two in three quick releases** on release 21's evening, for one in three before; not the pace's and not the image's
  (S3, *A stroke lost at a quick closing*). Its cause is not known. Watched.
- **The engine's air holds to what was learnt of it**, the last ten captures −1.3 to −1.8 % against a limit of 2; **`169` alone read −4.3 % in every region alike**, `170` −2 to −3.6: the meter or the evening's weather, not told apart. The next ten are due with `180`.
- **What the car takes to roll is measured**: four coast-downs, both ways over one stretch, 474 ± 5 N at 90
  km/h for the published shape's 471, and within some 15 N of it from 50 to 130. **The engine weighed by the road on the same
  stretch gives 148 to 150 Nm at 2,700 to 4,650 rpm in 3rd**, the learnt curve's 147 to 148 (`../../lab/README.md`, *The drag*).
- **The converter's test passed on the first drive after each of the last six writes**
  (9 to 16 minutes in, 149 to 187 s in its window), **its own figure 0.00 to 0.02 at
  that report, 0.10 at a second one on `169`, 0.00 to 0.14 at the trip's end against the limit's 0.45.** **P0422 has
  not come back**: Fault 0 after both drives of 28/12 on the display and through twenty-five
  captures. So
  the P0422 of 28/12 night stands as read — a test met on a converter not yet lit
  again behind half an hour of idling (*reasoned*; *Other* in `evidence.md`) —, **not
  a symptom** (*the owner*, 28/12). A drive's first stand waits for the oil's 90 °C,
  band 1 and the test (`plan.md`, *The first stand of a drive*). In a long idle the
  rear probe still begins to follow the front six to eight minutes in, seven on the last.

The knock is accepted as it is and watched on the display (*the owner*, 27/12;
`refuted.md` D21). **Cylinder 2's retard at a light to middling pull away in 2nd, 1,400 to 4,000 rpm, on every
image since release 10, reached 12.75° on `166` and 10.5° on `167`: most likely a sound the sensor hears there and no knock** (*reasoned*) —
in the one run of four decisions whose times are known its level stays within a tenth while the spark goes 9° later (`167`, release 20's
page 13, as foretold); *the owner*: the exhaust's resonance lies in that range (S17). It costs the spark in a pull
away, and more than the moment: the ECU keeps the value and puts it back at later presses, over 6° for 7.3 s of
`166` and 2.4 s of `167`, on none of twelve drives beside them. No symptom (*the owner*, 29/12). **The
resonance's source is not found, so release 21 leaves it out of the knocks** (*the owner*, 1/1): at 2,000 to 3,000 rpm, cylinder 2
alone and not at full throttle, a knock has to be a quarter louder, and one cylinder alone is held back 6° at the most (`plan.md`, *Release 21*).
**It has booked none to 2 there since** (`169` to `171`); two of 2's lay under it, at 1,588 and 1,714 rpm. **Cylinder 1 had one event at part throttle, 2,616 rpm in 1st** (`171`): three decisions in half a second, as loud as
the spark went later, 4.5°, put back at later presses for half a minute. Most likely a sound too (*reasoned*), 1's first of its kind: again and again it would be told him and the quarter asked of 1 as well.

**Ranked** (*The idle's candidates, ranked*, below): 1 H13 deposits, 2 H1 a valve of 3,
3 H0 this engine's own margin, 4 H4 the injector's drive at 3, 5 H7 the rail's pressure,
6 H2 a leak ahead of the converter, 7 H18 the stem seals.

**D21 (the knock) stays closed**: 1 and 4, whose knocks would have reopened it, had none at full throttle on
`162`, `164`, `166`, `167` and `168`; 1 had one on the display's drive of 31/12, 04:56, at 4.5° (six in all, 1 / 4 / 1 / 0, in some ten minutes of full throttle by his estimate: 0.10 a 10 s). The unease felt at the idle behind pulls stays S1's: the first
minutes of a stop in cool air (S1, *The idle behind the pulls*).

**Next: nothing** (*the owner*, 2/1). What he had agreed to stands in `plan.md` Part 1 for
when the project is taken up again:
1. **The tyres' check**, once, when he chooses: Tire has to name the one wheel let down.
2. **At the desk, what the three captures with the teeth have left to give** (`plan.md`): what a null of the
   compression rules out in bar, and release 20 beside 19 and 18 on the road.
3. **At any warm standing idle, the ribbed belt's tensioner filmed** while the lights
   and the rear window's heating are switched (*the owner*, 24/12; the phone alone).
4. **In the spring, Step 3**: the cleaner soaked in 3's and 4's chambers and inlet
   ports, with an oil flush.

The MFD is in; pages he photographs are read as before (*Routine*,
below); **any P0301–P0304 is said to the owner at once**, the lamp lit or not.

**Symptoms closed** (`refuted.md` §D): S4 (D21), S5 (D22), S6 (D1), S7 (D2), S8 (D3), S9
(D4), S10 (D5), S11 (D23), S12 (D6, D18, D19), S13 (D7), S15 (D8), S16 (D15), S18 (D10),
S19 (D24), S21 (D14), S23 (D13), S24 (D12), S25 (D16), S29 (D26), S30
(D27), S31 (D28), S33 (D30). S32 (D20 for the load's cap, D29 for the lambda controller).

**Hypotheses settled** (`refuted.md` §C, H9 §A): H3 (C28), H5 (C42), H6 (C41), H8 (C43),
H9 (A15), H10 (C19), H11 (C32), H14 (C23, C33), H15 (C24), H16 (C25, C30), H17 (C21), H19
(C22), H20 (C44), H21 (C26, C31), H22 (C45), H23 (C46), H24 (C34); H12 became S30. What was
settled at the owner's word and not by a measurement says so there.

---

## The symptoms

Eight are open. S1, S2, S3 and S14 are one cluster, the idle, with S17 beside it on the
exhaust (`evidence.md`, *How the symptoms relate*); S26 is a sound that bears on none.

### S1. Unsettled idle — engine speed fluctuates

**What is seen.** The warm idle dips every few seconds and recovers within about a
quarter of a second; the larger dips are felt and heard (*owner*). It is graded by
`IdleHealth`, the mean step from firing to firing in rpm × 50, over the settled idle
alone; lower is calmer; `tools/idledips.py --roughness` reads it from a capture.

**Now.** Grades of 21 to 23 at warm stops on release 13's one captured evening, 35 on
the drive after it by the display, 27 on release 14's first, 23 and 24 on release 15's
three (36 and 38 by the display on its two daylight drives), 24 and 26 on release 21's two,
35 by the display on release 22's first drive;
about 61 through the autumn's repairs on the factory's fuel. Two things lie on top of each other:
- **the part common to all four**, moved by no repair, a little by the spark, and by a
  third of its variance by any electrical load, within two seconds;
- **each cylinder's own margin**, 3's the smallest: on the factory's split 3 gives 10 to
  12 points of a stroke less than 2, **at a mixture no leaner**. Fuel makes up for it.
  Its swells have not come back on any warm stop since the fuel maps.

**The first minute behind hard pulls is rougher** (2.9 of the ECU's counts for 1.7), **and
cool intake air more than doubles them** (2.5 a minute under 15 °C, 0.9 over 30); both pass, and no
stop shows anything that stays (*The idle behind the pulls*).

What is left on releases 13 to 20 falls at random and goes with nothing the ECU does.

**Closes** with S3, the same day (*the owner*, 26/11); short of that he may close it as
acceptable, cause known.

**Evidence**: [S1](evidence.md#s1-unsettled-idle--engine-speed-fluctuates) — above all
*The idle behind the pulls*, *Release 16's stop*, *Release 15's stops*, *Release 14's stops*, *What made release 13's
stops calmer*, *The electrical load*,
*The last tooth read on the car*, *The mixture by cylinder, from the front probe*, *From the beginning*.

### S2. An occasional puff from the exhaust

*Owner*, at the idle, long-standing: a misfire's unburnt charge going off in the
exhaust. **It follows cylinder 3's fuel**: all but gone since the fuel maps, back on the
one stop with 3 on the factory's share (21/12). Stays open at his word (27/12).
**Evidence**: [S2](evidence.md#s2-an-occasional-puff-from-the-exhaust).

### S3. Misfires counted by the ECU at idle

**What is seen.** VCDS group 014 above VW's 0–5 at the warm idle; the ECU's own count
by cylinder is on the bus since 19/12.

**Now**, release 13, 81 minutes of warm standing idle: **1.04 a minute with the
radiator fan off, 0.22 with it on**; cylinders 1 / 2 / 3 / 4 counted 30 / 24 / 5 / 12. So
what is counted is 1's and 2's, a note and no symptom of its own (*the owner*, 27/12).
Release 14's first warm stop: 1.58 a minute, 9 / 21 / 3 / 8, cylinder 2 at the least fuel
the trim may give it. **Over releases 13 and 14, 148 minutes, 59 / 64 / 10 / 51**:
cylinder 3 carried a fifth of any other's, 2 the most, and release 15's target moves
fuel from 3 to 2 for it. **Release 15's three warm stops, 90 minutes: 1.22 a minute, 24
/ 16 / 27 / 44** — 2's down by more than half, 3's and 4's up, the sum where it was: the
target is met and brings no fewer counts (*The trim's target by the counts*). The
display's two daylight drives on it read 4.9 and 2.4 a minute over warm idles of five
and two minutes, the highest since the count is the ECU's; release 22's first drive 1.0 over five.
Under the last tooth's law a deep stroke is read over the ECU's line about twice as
readily, so **the counts on either side of release 12 are not one yardstick**. Nothing
found in the ECU would take what is left without touching the detection, which is no
cure (*the owner*). While driving three counts of four follow a turn of
the closed throttle's flag within a second, most of them the pedal let go.

**When S3 closes** (*the owner's decision*, 12/11; **S1 closes with it**
since 26/11 night): **014 at 0 at a warm idle in the everyday state, on
three drives on different days, after the adaptations have settled**,
oil 95–100 °C, the whole idle long; not one rise on any cylinder. The
counter steps in twelves, so zero is the only reading inside VW's
specification. **Each of the three with the air mass meter's state
written beside it** (*the owner*, 9/12: `changecheck.py`'s `wot_b7`,
b7 at full throttle brought to 4,500 rpm — high from 180, low under
174): 014 counts a weak stroke of 3's about twice as readily in the low
state (S3, *Against the air mass meter's state*), so a zero counts
only on a drive whose state is known, which takes a few pulls in 3rd or
4th, and the state is said with it. **Only the minutes after the first
count are 014's reading**, and a drive that never counts is no zero
(S3, *When it starts counting*).

**Evidence**: [S3](evidence.md#s3-misfires-counted-by-the-ecu-at-idle) — above all *The
trim's target by the counts*, *What is left at the idle on release 13*, *The roughness under the last tooth's law*, *The
misfires counted while driving*, *What it costs the converter*.

### S14. Bangs from the exhaust on a downshift without a blip

*Owner*: small bangs a second or two after the clutch comes up, almost never with a
blip; on engine braking too, loudest downhill in 2nd, at a slow steady rhythm. The fuel
is cut nearly throughout, so past the first second it is hardly fuel burning; a part
with a period of its own, S17's, fits better (*reasoned*). The garage found nothing
(8/12). **What would tell**: a phone in the cabin through a downhill in 2nd — whether
the rhythm follows the engine's speed. His to watch.
**Evidence**: [S14](evidence.md#s14-bangs-from-the-exhaust-on-a-downshift-without-a-blip).

### S17. A new exhaust sound, from a new place

*Owner*: a resonance over a wide band of engine speeds, and metal knocking on metal when
the exhaust is moved by hand; the flex behind the manifold suspected. The garage found
nothing (8/12). **The knocks the ECU decides for cylinder 2 at 2,000 to 2,650 rpm lie in its band**, most likely a sound and perhaps this one
(*reasoned*, no recording names it: `167`, four decisions as loud while the spark went 9° later; *the owner*, 30/12: "it may be only the exhaust's resonance"). A flex broken inside would rattle so, and one cracked through would leak
between the probes (H2; *reasoned*). **To be put right** (*the owner*, 30/12: the cause, not the
knock control); how and when is his, no step in `plan.md` yet.
**Evidence**: [S17](evidence.md#s17-a-new-exhaust-sound-from-a-new-place).

### S22. A tick once per engine cycle — reopened 11/11 night

Heard warm, and in waves at about 2,400 rpm in neutral (*owner*). The recordings carry a
once-per-cycle part at its usual size; no one cylinder is named and nothing was heard on
the cam cover above 3 at the idle. It fits a lifter or valve (H1), an injector or one
cylinder's burn alike. **What would tell**: the stethoscope above each cylinder, hot, at
the idle and at 2,400 rpm, and VW's tappet check (*Kept for later*, 9). Stays open at
his word (27/12).
**Evidence**: [S22](evidence.md#s22-a-tick-once-per-engine-cycle--reopened-1111-night).

### S26. A loud squeal from the engine bay now and then — reopened 27/12

Rare, at a warm standing idle (*owner*). **The radiator fan's motor is the first
suspect**: the pitch was heard to fall while the engine held its idle, as nothing on the
ribbed belt can (*reasoned*), and the last one, 27/12, came at about the end of the fan's
run. The belt's drive is not excluded, the fan loading the alternator too. It bears on
the idle not at all (*reasoned*). **What would tell**: his "teď" at the next one, against
the fan's cycle; **the fan's blade turned by hand, the engine off and cold** — it starts
by itself while the engine is hot. He looks at it himself.
**Evidence**: [S26](evidence.md#s26-a-loud-squeal-from-the-engine-bay-now-and-then--reopened-2712).

### S28. Oil leaking from a hose at the sump, under an old makeshift repair

*Owner*: at the oil cooler's line; the garage takes it for a shaft seal. It admits no air
and bears on neither the idle nor the mixture (*reasoned*); **it does make the dipstick
useless as a measure of oil burnt** (H18). Not to be done for now (*the owner*, 14/12);
watched by the dipstick (*Routine*).
**Evidence**: [S28](evidence.md#s28-oil-leaking-from-a-hose-at-the-sump-under-an-old-makeshift-repair).

---

## The idle's candidates, ranked

**A judgement, not a measurement**, for S1, S2, S3 and S14, *agreed with the owner*
(27/12/2026), **and the only place the ranking is kept.** What is ranked is **each
cylinder's margin of stable combustion at the factory's idle**, read cylinder by
cylinder. How the order came about, re-reading by re-reading:
[`evidence.md`](evidence.md#how-the-ranking-came-about--the-idles-candidates-ranked-to-27-december-2026).

| rank | hypothesis | why here | what would settle it |
|---|---|---|---|
| 1 | **H13** deposits, each cylinder in its own measure | 3 and 4 carry the most and need the most fuel to stand level, at a mixture no leaner | Step 3's soak, read by a captured drive |
| 2 | **H1** a valve of 3 that does not seat cleanly | 3's floor and swells as one moving fault; fits the front probe in either form | the warm leak-down with 3 twice |
| 3 | **H0** this engine's own margin at the factory's idle | every cylinder's margin is a few per cent of fuel; the common part no repair has moved | 014 on a healthy AQY |
| 4 | **H4** the injector's drive at 3 | kept for the swell alone: at the floor 3's fuel is not short | the injectors' current, 3 against the rest, through a swell |
| 5 | **H7** the rail's pressure | all four alike; never gauged | a rail gauge |
| 6 | **H2** a leak ahead of the converter | all four alike; fits S2, S14 and S17 better than the idle | none planned |
| 7 | **H18** oil past the stem seals | all four alike; no blue smoke, the plugs dry | the oil's level once S28 is mended, the plugs at Step 3 |

### What explains what

✔ fits, ~ fits weakly, ✘ does not fit, — says nothing. S1s is S1's rough start of a warm
stop after a hot drive, no symptom of its own; S28 is left out, since nothing here makes
an outside leak, and S26, a sound of an accessory and not of the burn.

| | S1 | S1s | S2 | S3 | S14 | S17 | S22 |
|---|---|---|---|---|---|---|---|
| **H13** | ✔ | ✔ | ~ | ✔ | ~ | — | ~ |
| **H1** | ✔ | ✔ | ✔ | ✔ | ~ | — | ✔ |
| **H0** | ~ | ~ | ~ | ✘ | ✘ | — | ~ |
| **H4** | ~ | ~ | ~ | ~ | ~ | — | — |
| **H7** | ~ | ~ | ~ | ~ | ~ | — | ~ |
| **H2** | ~ | ~ | ✔ | ~ | ✔ | ~ | ~ |
| **H18** | ~ | ✘ | — | ~ | — | — | — |

**Beside the list, no hypothesis of its own**: the torque that goes with the
alternator's load (S1, *The electrical load*; `../proposals.md` A8), four fifths of what
the ECU still counts. The tensioner's film is its next observation.

---

## The open hypotheses

In the ranking's order. Each: what speaks for it, what against, and the next observation
that would tell.

### H13. Deposits after years of gentle driving — inlet valves, chambers, ring lands

- **For**: by the borescope 3 > 4 > 2 > 1, and 3 and 4 are the two fed most to stand
  level; by the front probe both read level with or richer than their pair at equal
  bytes, so they burn short at an unchanged mixture; nine years seldom over 3,000 rpm
  (*owner*).
- **Against**: no cleaner and not the hydrogen moved it for more than a day; the inlet
  valves' backs carry only lacquer; 3 ran level for 32 minutes with its crust as it was.
  A slow burn on 3 is refuted (`refuted.md` C37). H1's valve reads the same.
- **Next**: Step 3's soak of 3 and 4 in the spring, 3's floor and swells before and after.
- **Evidence**: [H13](evidence.md#h13-deposits-after-years-of-gentle-driving--inlet-valves-chambers-ring-lands).

### H1. A lifter or valve on one cylinder (valvetrain)

- **The form ranked**: a valve of 3 that seats late or not cleanly — deposit at the
  seat's edge or a stem dragging in its guide; a tappet last.
- **For**: the weak cylinder is 3 by every measure; its deficit fades with load and
  comes and goes in minutes, as a part that moves would have it; crust seen at 3's
  inlet seat ring and up to its exhaust seat's edge; the mixture's reading fits a
  diluted charge and a lost one alike.
- **Against**: compression 12 bar even on all four; **on the overrun's fuel cut 3 gives back no less than 2**
  (`166` to `168`; a seal of 3's that leaks all the time and as much as the idle asks would have shown, nor does it
  come and go over 125 overruns; under 1,280 rpm it is not read); the vacuum gauge steady; no tick at
  3's place at the idle. A burnt or worn seat face is unlikely: such a fault stands
  still.
- **Next**: the warm leak-down with 3 twice, at the tester's lowest pressure first, the
  engine switched off in a swell (*Kept for later*, 9). Not in the plan.
- **Evidence**: [H1](evidence.md#h1-a-lifter-or-valve-on-one-cylinder-valvetrain).

### H0. The idle is normal for this engine — and there is no fault to find

- **For**: the common part has stood through every repair; every cylinder's margin is a
  few per cent of fuel; an eighth of the autumn's grade was the crank wheel's own.
- **Against**: 014 far above VW's 0–5 on the original; 2 and 3, fed alike by the
  factory, stand 10 to 12 points apart at one mixture; and a third of the common part's
  variance goes with an electrical load, which may be no burn's at all.
- **Next**: 014 at a warm idle on a healthy AQY, by VCDS; none found so far. The
  tensioner's film bears on it too.
- **Evidence**: [H0](evidence.md#h0-the-idle-is-normal-for-this-engine--and-there-is-no-fault-to-find).

### H4. Weak spark from what feeds the parts (earth, wiring, coil feed)

- **The form ranked**: the injector's drive at 3 — its control wire, the ECU's output,
  the mixture at the nozzle. The spark's side is as good as cleared: 3 is level at full
  load, and its coil output fires 2 as well.
- **For**: 3 answers fuel; a drive that drops out now and then would come and go as the
  swells did.
- **Against**: 3's gas is not lean of 2's on the factory's split, on any of seven stops;
  the injectors and their supply measured alike, cold; no swell since the fuel maps to
  read it on, nor on the one stop with the factory's fuel.
- **Next**: nothing planned; the injectors' current at the fuse, 3 against the others, if
  a swell comes back (`../proposals.md` A3).
- **Evidence**: [H4](evidence.md#h4-weak-spark-from-what-feeds-the-parts-earth-wiring-coil-feed).

### H7. Fuel delivery at idle: rail pressure, one injector

- **What is left** is the rail's pressure; injector 3 is refuted (`refuted.md` C29).
- **For**: never gauged; a hot rail fits the rough start after a hot drive in time,
  though not its one cylinder.
- **Against**: the regulator answers its reference; new injectors and filter changed
  nothing; full-load pulls are not short of fuel. **Injector 4 flowing some 3 % over 1
  is possible** — 4 reads richer than 1 at and off the idle — with less air into 4 the
  likelier (*reasoned*); the factor levels it either way.
- **Next**: a gauge at the rail (*Kept for later*, 8u). Not in the plan.
- **Evidence**: [H7](evidence.md#h7-fuel-delivery-at-idle-rail-pressure-one-injector).

### H2. A leak ahead of the converter — ahead of the front probe (manifold, its joint to the head, the probe boss), or between the probes

- **For**: S2's puff and air for S14's bangs; a 26-year-old manifold; the flex suspected
  (S17); 1 reads lean of 4 at equal bytes, which air at 1's branch would give too.
- **Against**: it cannot pick a cylinder's work; the cold smoke and tailpipe tests found
  nothing; 032's idle cell takes fuel away where such air would add it; 3 is not lean of
  2, so nothing at 3's branch.
- **Next**: none planned (*the owner*, 15/11). A crack that opens only hot is untested.
- **Evidence**: [H2](evidence.md#h2-a-leak-ahead-of-the-converter--ahead-of-the-front-probe-manifold-its-joint-to-the-head-the-probe-boss-or-between-the-probes).

### H18. Oil past the valve-stem seals, drawn in at idle

- **For**: brown liquid round the backs of inlet valves 2, 3 and 4 with the manifold off
  (17/11, *owner*); a small oil consumption.
- **Against**: no blue smoke ever, the plugs dry; the common part does not grow with the
  time into a stop; 3 no worse after an overrun, the deepest vacuum; and S28's leak takes
  the dipstick away as evidence.
- **Next**: the old plugs' firing ends at Step 3 (*Kept for later*, 8v).
- **Evidence**: [H18](evidence.md#h18-oil-past-the-valve-stem-seals-drawn-in-at-idle).

---

## The plan, the routine, and what is kept for later

**The order of work is `plan.md`**, and it holds only confirmed steps (*the owner*);
**every proposal is in `../proposals.md`**, beside it and no part of it. What follows is
the routine, and what is kept for later: none of it is a step until the owner puts it into
the plan. The full steps of each item, as they stood on 2/12, are in canfuel's
[`fc201d5:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/fc201d5/docs/engine-health/plan.md),
under its number.

### Routine — every drive and every session

- **The display after every drive with the MFD in**: its pages
  photographed into their own album (*the owner*, 25/11 and 29/11),
  from the converter's version 3.0 the drive's page above all, with
  the knock's and the lambda's (*the owner*, 18/12 and 19/12); read in
  every cloud session (`tools/displaylog.py`). **032 comes with it
  since 19/12** — Adapt1 and Adapt2, the ECU's own cells — after every
  drive, with no VCDS.
- **`IdleHealth` and `Misfires` only in the everyday state** (blower 1,
  one seat heater on 2, the lights on; *the owner*, 8/11), at warm stops
  that come anyway (oil 95–100 °C, neutral, no throttle), with the oil
  temperature; any other state is named, and no stop is made or
  lengthened to read it; MisfAvg too whenever StartCrank shows a value.
  `Misfires` is an estimate of 014 off the bus
  ([`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
  question 11); **on the ECU's images since 12/12 it reads several times
  014** (medians 7.0 against 1.5 a minute over fifteen captures, 6.7
  against 4.0 before; `captures.csv`, 18/12), so its level is not 014's
  (the converter's 3.0 shows the ECU's own count in its place, since
  19/12).
- **The engine lamp**: **flashing** — ease off at once, stop where safe,
  engine off, into the chat (the one real converter risk); **steady** —
  drive on, the memory read when VCDS is next connected or on the next
  capture's fault page (0x6B6). At any lamp the
  odometer, the tank's needle and the outside temperature into the chat
  (8a: VCDS shows no freeze frame; the ECU keeps the first
  confirmed fault's for a generic reader, and from release 14 sends it on the fault
  page: `ecuframe.py --faults`, `../../ecu/README.md`, *The conditions at a fault*).
- **The engine's air with every tenth capture** (*the owner*, 30/12): what it
  drew in the last ten against the air learnt from it, at the idle, a light
  plate and an open one (`tools/aftercapture.py`'s step `air`, `air-trend.csv`;
  `../../lab/README.md`, *The engine's air*). `161` to `170`: −1.8, −1.3 and
  −1.4 %, held within 2 (`151` to `160`: +0.0, −0.2, −1.4). The next with `180`. Air let in behind the throttle
  does not show in it.
- **Idle as the day brings it**: minutes are fine, hours are not — tens
  of kelvin on the converter at most (S3, *What it costs the
  converter*); hours cost wear and fuel.
- **What the ECU's frame or the display carries is not asked of VCDS**
  (*the owner*, 19/12; `vcds.md`, *What VCDS is still needed for*): 032,
  020, 014's state and the misfires by cylinder, 033, 036, 202 and
  006.4 come from the capture (0x6B4 to 0x6B6 since release 10, 0x6B0
  before) and stand on the MFD between
  captures; **003, 004, 055/056 and the fault memory from the second
  frame 0x6B1, now 0x6B4 and 0x6B6** (*the owner*, 20/12: a captured drive needs no VCDS
  log; `plan.md`, *The tools off VCDS's logs*). **The engine's fault
  memory goes either way** (*the owner*, 20/12): with the USBtin in,
  read off its fault page and cleared over CAN on his word; without it — a
  write alone, the MFD in — by VCDS. **VCDS alone is for the other
  units' memories; after a write their "no communication" codes
  are left, with no question about them, and 098 is no part of a
  write** (*the owner*, 26/12; `plan.md`, *After every write*).
- **With VCDS connected**: the fault memory read and saved after every
  session, cleared by the owner by hand, never after a plain drive; **a
  code in the memory before a logged drive pauses it** until cleared or
  repaired (*the owner*, 11/11). **032 is not asked for before a
  clearing or a write** (*the owner*, 30/12; both reset it): the frame
  has it on a capture, the album where page 6 is photographed. A near-stall, a rough run or the amber
  ASR lamp means a terminal not home — engine off, the plug checked, the
  memory read.
- **A captured drive**, whenever the laptop rides along: **the capture
  alone, no VCDS log** on the image in the ECU (`plan.md`, *The
  protocol after every change*); two
  or three full-throttle pulls once the oil is at 90 °C; no injector cut
  (`tools/cylscan.py` names the cylinders; *Naming the cylinder*); **"konec"** into
  the chat ends it; a stop of about five minutes when Claude asks for
  one; **"teď"** at once at a hard jerk at a crawl (S30, closed) or a hesitation
  after an upshift (S32, closed): only the time lets a capture be read at that moment.
  **No first stand of a drive before the oil is at 90 °C, band 1 learnt and the
  converter's test reported** — the live page's header says when (`tools/standready.py`
  with no page; `plan.md`, *The first stand of a drive*); without a capture twenty
  minutes of driving first.
- **Every captured drive read from the bus for the pulls and the
  reopenings**, unasked (*the owner*, 18/12): `tools/knockbus.py` (the
  knock control's retard; `refuted.md` D21, S4 closed 27/12) and `tools/tipinscan.py` (the torque after
  the pedal is floored again, and the lambda controller carried into the pull; S32, closed 29/12: `refuted.md` D29).
- **The oil level about every 500 km** (6i; H18, S28): level ground, at
  least 5 minutes standing, the dipstick photographed with the odometer;
  any top-up in litres. A falling level reads oil burnt (H18) only once
  S28's leak is mended; a rising one is fuel in the oil (`refuted.md`
  C21). The readings: the top mark at 155,024 km (27/10), about 1 mm
  under on 26/11, about 2 mm under on 29/11 and 0.2 l added.

### Kept for later — by opportunity, or when a step asks for it

- **The catalyst's temperature** (*the owner*, 13/12): VCDS's reckoned
  catalyst temperature on one image of the spark series against another.
  **On this ECU only groups 034 and 046 carry it** (the label file,
  13/12), both basic settings (2,200–2,800 and 2,800–3,200 rpm), the
  ECU's modelled figure, no idle reading; so read by the owner in
  neutral at the test's speed, the same way on two images (Claude starts
  no basic setting). **The model is the maps'** (`../../ecu/README.md`,
  *The converter's diagnosis*: 046.2 is `D0AC`, 4 × raw − 48 °C), so it
  says nothing of the real converter, which is out some six to thirteen
  minutes into a long idle (`evidence.md`, *Other*, 28/12).
  *Reasoned*: 8 steps later the catalyst some 30–70 K warmer at idle.
- **9, by what the belt leaves** (H1, H13): a stethoscope on the cam cover above 3 and 4, hot, at idle
  and at about 2,400 rpm in neutral; **one garage session with the upper
  intake off, straight after a drive** — a leak-down on all four (3
  twice, two turns apart, at the tester's lowest pressure first, 14/12
  night; the engine switched off in a swell, *agreed with the owner*,
  12/11), a warm compression test, and VW's tappet check under the cam
  cover; a generic OBD-II read (modes 02 and 06) after a stored P030x.
  Further off: a running in-cylinder pressure trace on 3, and the
  secondary ignition lead by lead. **No head off** (*the owner*, 4/11,
  leaning): a seat named by the leak-down most likely closes S1 as
  acceptable, cause known.
- **8u, the fuel pressure** (H7; *the owner*, 15/11): a gauge with a
  shut-off tap at the rail's supply joint; from the cold start to the
  fan, three warm minutes untouched, the regulator's hose off and on, a
  blip, and engine off at once, after one minute and after ten. VW: 2.5
  bar at idle, 3.0 with the hose off, 2.0 or more ten minutes after
  switching off (`vcds.md`).
- **8v, the plugs at their next change** (H18): the four old ones
  photographed close on their firing ends in firing order, plug 3 beside
  the others — **rides with `plan.md` Step 3** (10/12 evening).
- **8ag, the breather test** (`lambda-adaptation.md` M1, T1; *the owner*,
  28/11; **worth its minute only after days of short cold drives** — in
  use like December's the frames leave M1 half a point, 28/12): after a
  short cold drive, warm, VCDS 001 and 032 logging, the
  breather hose's cuff off the intake hose behind the meter (the port
  closed, the hose's end open in the bay), a minute each way, twice;
  whether the hose's end smells of fuel. Never on the day of another
  change.
- **6n, the injector circuits to the ECU** (H4): the ECU's 80-pin plug
  off (032 and 055 read first), contact 2 of each injector's connector
  to pins 73 (1), 80 (2), 58 (3) and 65 (4) through one extension lead
  whose own resistance is taken off — three alike and one higher names
  the joint; the probes' wires to the ECU the same time. **10/12, the
  review**: the mixture does not move with 3's deficit, so for the idle
  this reads nothing that could explain 3 (`../proposals.md`, A7).
- **6r, the scope on G28 and G40** (H4; *the owner*, 17/11): the cam's
  phase against the crank's wheel, 30 s of warm idle — a reading of the
  belt renewed 8/12 only (`refuted.md` C34); the LHT00SU1 under sigrok
  through the breadboard divider (ratio 10.94), run by
  `tools/injscope.py`. Injector 3 against 4 on the scope dropped 26/11
  night (3's contact 2 not reached with the upper intake on). **Widened
  as a proposal, 18/12** (`../proposals.md`, A1): every tooth of G28
  timed through a warm stop on a sound card — 3's compression against
  its burn.
- **6s, the valves' carbon, GM's way** — moved into `plan.md` as Step 3
  (*the owner*, 8/12 evening), then **replaced there by repair A**, the
  soak through the plug holes and the runners with the upper intake off
  (*the owner*, 10/12 evening; `../proposals.md`); GM's drawing-in through a
  vacuum hose is no longer planned.
- **7, the high-voltage side in the dark** (H4; `refuted.md` C24), only
  if Claude asks: a damp evening, a warm idle, the lights off, the leads
  and the coil watched for a glow, then a fine mist one lead at a time.
- **8e's checks when the car is next up** (H2; `refuted.md` C26): both
  probes' harness followed towards the ECU and every earth point met on
  the way (tight, clean, photographed); whether either new probe turns
  further at its fitting effort; if P0137 returns, the signal wire for
  continuity and a leak to earth with the plug off. **Nothing sprayed or
  greased into either probe's connector, and the probe's own lead never
  sealed airtight**: the probe takes its reference air along it
  (`refuted.md` D13).
