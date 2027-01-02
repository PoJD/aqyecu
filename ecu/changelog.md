# Release notes — the engine ECU's images

What each image changed against the one before it, newest first; put
together on 23/12/2026 at the owner's word, the older sections from
`docs/engine-health/vehicle-history.md`, `idle-log.md`, `README.md` here
and the recipes themselves. The converter's own notes are canfuel's
[`changelog.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/changelog.md).

## Versions

**An image is the owner's original and a recipe** (`m59img.RECIPES`,
`spark_recipes.json`, `cyl_recipes.json`, `tune_recipes.json`), never a file here. **From
20/12/2026 each has a number, its release**, which the ECU itself sends on
0x6B2 and the tools at the car ask for (`--release N`);
`tel_releases.json` maps it to the recipe, the commit and the whole
SHA-256. The images before that go by the recipe's name. **What each
release costs the ECU beside the original** — flash, RAM, processor, bus
— is the table in the repository's [README](../README.md), written from
the gate's verdicts with every release (`budgets.py`).

***ECU's count*** (*the owner*, 30/12/2026): how many times this ECU's flash has been
written, attempts / successful, as it stood behind that write — what the ECU said at the
write's start and one more (`README.md`, *The count of writes*); the newest row is the
count today. Empty: not read.

| Release | Recipe | SHA-256 | In the car | First capture | ECU's count |
|---|---|---|---|---|---|
| **22** | `cyli-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each6-idleair-belt-pace1-knock6-tel9` | `90c96af8…45ea` | 2/1/2027, 01:31 (the write 01:14–01:31; built 2/1/2027), with the converter's 10.0 | none (first driven 2/1/2027 with the MFD in, `docs/engine-health/display.csv`; the look before the start is on `raw-captures` alone) | 44 / 41 |
| **21** | `cyli-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each6-idleair-belt-pace-knock6-tel9` | `44c4f586…99d0` | 1/1/2027, 22:01 (the write 21:44–22:01; built 1/1/2027), with the converter's 10.0 | `169` (its first idle and its first drive; the look before the start is on `raw-captures` alone) | 43 / 40 |
| **20** | `cylh-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each5-idleair-belt-tel9` | `816bfd38…8f62` | 31/12/2026, 00:41 (the write 00:24–00:41; built 30/12/2026), with the converter's 9.1 | `167` (its first idle and its first drive; the look before the start is on `raw-captures` alone) | 42 / 39 |
| **19** | `cylh-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each4-idleair-tel9` | `7396aec8…5987` | 30/12/2026, 21:04 (the write 20:47–21:04; built that day; a first write that evening stopped on purpose at 15 %), with the converter's 9.1 | `165` (its first idle; the look before the start is on `raw-captures` alone), `166` (its first drive; read 30/12) | 41 / 38 |
| **18** | `cylh-adv8-swing6-jump8-throttle-gate-wot8-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each3-idleair-tel9` | `b45f7c41…53c7` | 29/12/2026, 04:45 (the write 04:28–04:45; built that day), with the converter's 9.1 | `158` (the write's own look and its first idle), `159` (its first drive; read, with `160` and `161`, 29/12) | |
| **17** | `cylh-adv8-swing6-jump8-throttle-gate-wot8-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each2-tel9` | `0c3e0858…3b32` | 29/12/2026, 02:29 (the write 02:12–02:29; built that day), with the converter's 9.1 | `155` (the write's own look and its first idle), `156` (its first drive; read, with `157`, 29/12) | |
| **16** | `cylh-adv8-swing6-jump8-throttle-gate-wot7-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each-tel9` | `133934aa…4428` | 28/12/2026, 20:53 (the write 20:36–20:53; built that day, anew the same evening on the audit's A027.1), with the converter's 9.1 | `147` (its first drive; the write's own look is on `raw-captures` alone) | |
| **15** | `cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-tel9` | `14a6bda0…1395` | 28/12/2026, about 01:10 (the write 00:55–01:11), with the converter's 9.1 | `146` (the engine stopped, its first idle and its first drive) | |
| **14** | `cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target-closed-cut-cap-tooth-early-vent-warm-light-tel9` | `3c219aa2…7c3e` | 27/12/2026, 21:28 (the build anew, its write 21:11–21:28; the first build's write had stopped at 20 %), with the converter's 9.1 | `143` (the engine stopped, then its first idle) | |
| **13** | `cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target-closed-cut-cap-tooth-early-vent-tel9` | `19f75bf9…3ce9` | 26/12/2026, 20:35, with the converter's 9.0; until 27/12, 20:29, when release 14's first write erased it and stopped at 20 % | `139` (the engine stopped) | |
| **12** | `cylg-adv8-swing6-throttle-gate-wot5-air2-target-closed-cut-cap-tooth-vent-tel9` | `1adba47d…be3f` | 25/12/2026, about 03:14, with the converter's 8.0 | `133` (the engine stopped) | |
| **11** | `cylg-adv8-swing6-throttle-gate-wot5-air2-target-closed-cut-cap-tel9` | `829d277f…71b1` | 24/12/2026, 03:38, with the converter's 7.3 | `131` (the engine stopped) | |
| **10** | `cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-cap-tel9` | `3a341476…a590` | 23/12/2026, 22:12, with the converter's 7.1 | `117` (the engine stopped) | |
| 9 | `cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8` | `eff80e17…43ca` | 23/12/2026, 01:49 | `116` | |
| 8 | `cylb-adv8-swing6-throttle-gate-wot4-air-target-tel8` | `7afbdac2…` | never (the base of 7) | | |
| 7 | `cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-tel8` | `10fdeee6…b6cf` | 22/12/2026, 22:35 | `115` | |
| 6 | `cylb-adv8-swing6-throttle-gate-wot4-air-tel8` | `5a8fdb09…30f8` | 21/12/2026, late evening | `104` | |
| 5 | the same | `5c9daf89…` | never (held by the audit's A017) | | |
| 4 | the same | `7fff1d4a…` | never (held by the audit's A016) | | |
| 3 | `cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7` | `d4e431f1…85d9` | 21/12/2026, about 11:00 | `102` | |
| 2 | `cyl2860-adv8-swing6-throttle-gate-wot4-tel6` | `bc6e786f…09e2` | 20/12/2026, 23:06 | `98` | |
| 1 | the same | `8a09da68…` | 20/12/2026, 21:37 | none | |
| — | `cyl2860-adv8-swing6-throttle-gate-wot4-tel4` | `8f975bc1…4f33` | 20/12/2026, 03:57 | `97` | |
| — | `fuel34b-adv8-swing6-throttle-gate-wot4-tel4` | `12c9196b…f1a5` | 19/12/2026, 23:30 | `96` | |
| — | `fuel34b-adv8-swing6-throttle-gate-wot4-tel3` | `ae64df76…5789` | 19/12/2026, about 20:29 | `92` | |
| — | `fuel34b-adv8-swing6-throttle-gate-wot3-tel2` | `72119708…b460` | 18–19/12/2026, midnight | `90` | |
| — | `fuel34b-adv8-swing6-throttle-gate-wot3-tel` | `dd047d82…0274` | 18/12/2026, late evening | `89` | |
| — | `fuel34b-adv8-swing6-throttle-gate-wot3` | `69cc4028…8707` | 17/12/2026, about 16:30 | `87` | |
| — | `fuel34b-adv8-swing6-throttle-gate-wot` | `e16cf98e…3d82` | 17/12/2026, 11:01 | `86` | |
| — | `fuel134-adv8-swing6-throttle` | `34aa1829…f62b` | 16/12/2026, before midnight | `85` | |
| — | `fuel134-adv8` | `a8dbe515…4c92` | 15/12/2026, 22:20 | `81` | |
| — | `fuel134b` | `4946e33c…542f` | 15/12/2026, afternoon | `80` | |
| — | `fuel134` | `d7c98f6b…37dd` | 15/12/2026, about 11:00 | `79` | |
| — | `fuel34` | `35e59e47…e798` | 15/12/2026, 04:46 | `78` | |
| — | `fuel13` | `131d021d…66cf` | 15/12/2026, 03:13 | `77` | |
| — | `fuel3` | `992fcde1…46ee` | 15/12/2026, 01:20 | `76` | |
| — | `idle860-z10` (`ecu8`) | `fd6cbf0e…daae` | 14/12/2026, 16:35 | `75` | |
| — | `steep` (`ecu7`) | `7cee391c…450f` | 14/12/2026, 12:09 | `74` | |
| — | Stage Z 10 later (`ecu6`) | `87270dba…da77` | 14/12/2026, 02:31 | `73` | |
| — | 8 earlier (`ecu5c`) | `9bbf71e6…58b1` | 14/12/2026, 01:11 | `72` | |
| — | Stage Z 8 later (`ecu3c`) | `283b5f90…a0a2` | 13/12/2026, 23:33 | `71` | |
| — | Stage Z 8 later, the idle rows alone (`ecu3`) | `c88b5f82…969a` | 13/12/2026, 21:44 | `70` | |
| — | Stage Z 4 later (`ecu2`) | `709a9002…5bd5` | 12/12/2026, 01:06 | `67` | |
| — | the original | `4b7b4682…ca8f` | 3/11/2026 by the tuner; again 12/12/2026, 00:25 | | |

*The SHA-256 of the images before `fuel134` were not written down on the
day; they are what this tree builds from the original today (23/12/2026).
Every image from `fuel134` on that was built again gave the hash recorded
at its write.*

**The number goes up only when the last one is in the car** (*the owner*,
23/12/2026). Until then everything new joins that one image: it is built
anew under the same number, its row, its section and its SHA-256 written
over, and only the last build is ever written to the car. **A number that
has been in the car is never built anew**: a capture carries it. Its row and
its section are written in the commit that builds it, its entry in
`tel_releases.json` in the next, which knows the first one's hash. **When it
is written to the car**, its row gets the day and *in the ECU now* moves to
it. *Until that day each build had a number of its own: 4, 5 and 8 never
ran in the car and stay as they were.*

**Every write resets the ECU's adaptations** — 032, the learnt idle air,
the altitude factor, the crank wheel's bands, and the kept memory with a
saved or learnt set of the idle's four bytes (`README.md`, *The
procedure*). Below, cylinders are 1 / 2 / 3 / 4; **set B** is the idle's
fuel bytes 128 / 128 / 138 / 134, of which 128 is no change and a step
about 0.8 % of fuel.

---

## Next — not cut yet

**Release 22 is the image in the car** since 2/1/2027, 01:31, nothing kept over CAN beside it, and it stays: **the
project rests from that day** (*the owner*). Nothing is waiting for the next one.

---

## Release 22 — built 2/1/2027, written 2/1/2027, 01:31

SHA-256 `90c96af827740506cf385dac4c290ea988c71e491dcd6901c10c1714532545ea`; 11,176 bytes from the original, **three from release 21**; **through the gate at its
format 22**, 83 of 83, against release 21. *The owner*, the night of 1–2/1/2027, behind release 21's three rounds
(`docs/engine-health/plan.md`, *Release 22*). **The converter stays 10.0.**

- **The pace of 1 is the image's own**: at a release of the pedal the air is let go one and a half times as slowly as by the factory's rule, from the first start,
  behind a write and **behind a battery taken off**, where until now it was kept over CAN and went with either. In the numbered set 1, the default, beside cylinders 2
  and 3 at −2: byte `0x6C63`, 1 for 0, the set's check and the image's sum.
- **Nothing else**: every map, the code (version 11), the idle, the trim, the spark, the frames and the learnt idle air are release 21's.
- **Over CAN as before**: `ecutune.py --cell "pace=0"` is the factory's, 2 twice as slow; `--load 0`, the maps alone, takes the pace to 0 too, `--load 1` brings it back.
- **Driven beside release 21 at the desk** (`lab/README.md`, *Release 22 beside release 21*; a third of `169`): **passed**, no difference in any figure. It says that nothing else moved, and nothing of the pace.
- **The gate's format 22**: the dashpot's check runs an image's own pace with nothing asked besides the three asked for; to 21 it refused an image that began on one.

---

## Release 21 — built 1/1/2027, written 1/1/2027, 22:01

SHA-256 `44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0`; through the gate, 83 of 83, format 21 (1/1/2027 evening). **Built anew the same day under the
same number**, before any write, on the independent audit's A037.1: cylinder 2's quarter goes by the throttle plate itself and no more by the ECU's full-load
flag, which just after a start stays down for seconds at a floored pedal. And once more that evening, for the fuel's cut at the pace of 2, found by replaying the
car's own releases (earlier builds: `811ec009…d6a6`, `8a120ff9…cf5e`, never in the car).
*The owner*, 1/1/2027 (`docs/engine-health/plan.md`, *Release 21*): the car to jerk less at a release of the pedal
and in a change of gear (S33), and every open proposal for the ECU with it. The idle, the trim, the spark and what the
tuning begins on are release 20's. **The converter stays 10.0.** Cylinders 1 / 2 / 3 / 4, a step 0.75 °CA. **Read on `169` to `171`**: the pace of 1 takes a fifth off the kick, 2 no more; cylinder 2 booked no knock at 2,000 to 3,000 rpm; 4
did not misfire at a light pedal in four minutes.

- **How slowly the air is let go at a release, chosen over CAN** (was `docs/proposals.md` C91): a cell of the tuning,
  `pace` — **0 as ever, and by itself and after a write; 1 one and a half times as slow; 2 twice** — under 3,000 rpm,
  fading out to 4,000, where all three are the factory's. `tools/ecutune.py --cell "pace=1"`, a KEEP for every later
  start. With the A/C on the slower of its own curve and this one. **The fuel is still cut, and from 2,000 rpm up never later than 2 s**:
  the cut counts from the moment the load is down, which a slower pace puts off.
- **So the cut's wait is 0.8 s in 2nd, 3rd and 4th, as the factory has it in 5th** (1.2, 1.2 and 1.0 until now; warm). By the car's own load at the desk the fuel is cut
  1.3 / 1.5 / 1.6 s behind the pedal at 0 / 1 / 2 from 2,500 rpm in 4th, 1.4 / 1.6 / 1.7 from 2,050 in 3rd; with the old wait a pace of 2 would have cut at 2.1. **At the pace
  of 0 that is 0.4 s sooner than release 20 in 2nd and 3rd, 0.2 s in 4th.**
- **The pace's cell** was `fuel 1 high`, cylinder 1's fuel at full throttle from 4,000 rpm; the other three of those are spare and act
  on nothing: full throttle has the maps' fuel alone, as since release 11.
- **Cylinder 2's sound at 2,000 to 3,000 rpm no longer taken for a knock** (was C87; *the owner*: only there, and only at
  part throttle). Every knock the ECU decided there from `120` to `168` was cylinder 2's, at the most 18 % over
  the limit where the level is known, and not ended by a later spark — most likely the exhaust's resonance (*reasoned*). **There, for
  cylinder 2 alone and with the throttle plate less than 52° open, a knock now has to pass a quarter more.** One that does not is in no
  count, on no page and on no display, and the cylinder keeps its spark — unless its level is over the ECU's outright one, which
  counts as ever. **Which knocks count at full throttle is as it was**, from the first
  moment behind a start; so are the other three cylinders and every other engine speed.
- **And where one is decided there, one cylinder alone is held back 6° at the most** (12 and 14° until now): two
  bytes of the knock control's table, 2,000 and 2,520 rpm. **Of any cylinder, at any pedal, full throttle too**: the table has one
  row for all four and knows no throttle.
- **Cylinder 4 richer at a light steady pedal** (was C90): its fuel map at 2,000, 3,000 and 4,000 rpm three steps up at the
  loads 36 and 43, one at 50 — nine bytes, back to what releases 1 to 10 fed it there. It misfires at a light pedal by its fuel.
- **Cylinder 3's two later steps from 5,880 rpm given from a load of 110 on** (was C89): until now only where its own cell
  rounded to a step at all, from 117 — a summer's air would have taken them away.
- **The code is version 11** (`tel9_code.json`): the pace 24 bytes of the common area, which is full with it, and some
  hundred and ninety of bank 9; the knock's decision 51 bytes longer; the injection's wrapper shorter.
- **The gate's format 21, three checks more**: the dashpot's pace at a release, how far one cylinder alone is held back,
  cylinder 2's sound at 2,000 to 3,000 rpm; the tuning's and cylinder 3's checks go by the release.

**Driven beside release 20 at the desk** (`lab/README.md`, *Release 21 beside release 20*; a third of `166`): **passed**; cylinder 3 is 1.44° later over 5,880 rpm at a load of 110 to 116, 1.5° foretold,
and no other band named. The pace stood at 0 there.

## Release 20 — built 30/12/2026, written 31/12/2026, 00:41

SHA-256 `816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62`; 10,842 bytes from the
original; **through the gate at its format 19, 77 of 77**, against release 19 with `--changes maps`, and again
at format 20 on 31/12, 77 of 77 (what the bus says of P0016 read off it, the audit's A036.2).
*The owner*, 30/12/2026, behind release 19's first drive (`docs/engine-health/plan.md`, *Release 20*).
No map moves; the idle, the trim, the fuel, the frames and what the tuning begins on are release 19's.
**The converter stays 9.1.** Cylinders 1 / 2 / 3 / 4, a step 0.75 °CA.

- **P0016 where the camshaft stands out of step with the crank — a toothed belt that has jumped, first of
  all** (was `docs/proposals.md` C85): the factory's program files nothing for a camshaft out of its place — it learns the new place and goes on. `165` and `166` showed
  where this car's edge stands: **105 to 108 °CA behind the crank wheel's gap, at every engine speed and
  temperature, and nowhere else in 85 minutes**; the factory's own figure is 108. The ECU now files a
  fault where the edge stands at **93° and under or at 120° and over for two seconds** of the engine
  running at 520 to 3,000 rpm (some four seconds at 2,600: the ECU comes round to it more seldom there).
  A tooth of the belt is 15 to 18° (*general*; this engine's sprockets not counted), and the stretch of a
  belt or the sender's delay is under 3°. **The engine lamp comes on at once**; the record's kind says the
  side (2 early, 1 late); with the edge home again it turns sporadic by itself, and is cleared as any other.
  VCDS shows it as 16400 / P0016, the fault page and the live page in words. **Nothing else follows from
  it**: the spark, the injection and the ECU's own reading of the camshaft go on as before.
- **Cylinder 3 two steps, 1.5°, later from 5,880 rpm at full throttle.** On `166` it knocked five times in
  46 s over 5,900 rpm in 4th, the other three not once. Its two steps later were given there as one alone,
  the load being only 120 to 127 so high up and the correction fading in from 110 to 138; now three. At
  higher loads four. Of the engine's torque there it takes some 0.1 % (`sparkmap.py best`, *reasoned*).
  Under 5,880 rpm, and on the other three, nothing changes. **Set 0 is the maps alone, there too**, and a
  cell set to a step earlier over CAN has nothing taken off.
- **How loud each decided knock was, on 0x6B6's page 13** (was `docs/proposals.md` C88; built into it the same
  evening, *the owner*, before any write): for the last sixteen knocks the ECU decided its number, its cylinder,
  the level its window held and what it was held to, two a page. A knock ends with the later spark it brings; a
  sound that is none — cylinder 2's at 2,500 to 2,650 rpm is suspected of being the exhaust's resonance — stays
  as loud whatever the spark. `ecuframe.py --knocks` prints them. **A page of 0x6B6 comes every 520 ms for
  480** therewith. The decision itself, the retard and the spark are as they were.
- **The code is version 10** (`tel9_code.json`): some hundred and twenty bytes of bank 3 written anew, bank 9
  some two hundred and eighty longer; seven bytes of the ECU's own diagnosis of a camshaft adjuster, which this engine has not and
  the calibration leaves out (`0x1CF54`), call it; the fault table's empty entry `0x56` filled in (six places
  under `0x7BA0`). 51 bytes of RAM over the factory's own.
- **The gate's format 19, two checks more**: a camshaft out of its place filed — both sides, both ends of
  what is allowed, at the idle and 2,600 rpm, over the speeds, at a start, with the sender dead, the lamp —,
  and cylinder 3's spark at the top. The desk's camshaft pin stands where this car's does (105°; 171 to
  format 18, which would have been a fault).

**Read on `167` and `168`** (31/12/2026; `docs/engine-health/plan.md`, *Release 20*): no P0016 and no other fault, the edge at 105 or
108°; the idle as release 19's; no knock at full throttle from 3,800 to 6,300 rpm on `167`, five of cylinder 3's over it, four of them
as the rev limiter leaves injections out; page 13 shows cylinder 2's knocks pulling away as loud whatever the spark, most likely a sound and no knock (*reasoned*).

**Driven beside release 19 at the desk** (31/12/2026, `166` on the learnt engine; `../lab/README.md`, *Release 20
beside release 19*): **by the rule as it stands now all three thirds are told, 141 pieces of half a minute: two passed, one did not**, the one band named being cylinder 2's
spark with the driveline open, in a shift — asked again on sixteen draws −0.46 ± 0.21° for the −3.1° it was named by, which is told neither level nor standing: **by the rule the drive as a whole has not passed** (the audit's A036.8). It refuses no write; the image was in the car already, and nothing at the car asks for another. On all three: no reset, no
fault release 19 does not file as often, the load and the controller within the rule of release 19's — within it, not the same; the spark within it but for that band, not settled, a standing idle in one third 1.5 to 1.9° earlier
on all four, not named and not seen in the other two, and cylinder 3's at full throttle over 5,880 rpm, 1.3° later for the 1.5° foretold. The first image so tried; under a load of 117
cylinder 3 has no more than release 19 gave it (`docs/proposals.md` C89).

---

## Release 19 — built and written 30/12/2026, 21:04

SHA-256 `7396aec8c4ac9746b6887a511041fb5e298db0e9f843e34c4ccac6bbf7ef5987`; 10,620 bytes from the original; **through the gate at its format 18, 75 of
75, and again at format 19 on 31/12, 77 of 77**, against release 18 with `--changes maps`. *The owner*, 30/12/2026
(`docs/engine-health/plan.md`, *Release 19*): **the full-throttle spark that has stood in
release 18's kept RAM since 29/12, 23:16, made the image's own** (was `docs/proposals.md` C81)
**— and, built anew the same day under the same number, the knock control's own decisions
counted by cylinder and the camshaft's edge on the bus** (were C83, C84, with C75 and C79)
**— and, anew once more that evening, the crank's teeth on the overrun's fuel cut: a
relative compression** (was C82).
The first build, `2287b827…9905`, release 18's code byte for byte, and the second,
`9aff03cc…075f`, without the teeth, **and the third, `5588b504…a582`, held by the audit's A035
before its write**, were never written and are no images any more. The idle's setting, the trim, the fuel, the learnt idle air's beginning
and every other map are release 18's. **The converter stays 9.1** and the MFD's file as it
is: the converter reads none of the new page and takes the frames as before. Cylinders
1 / 2 / 3 / 4, a step 0.75 °CA.

- **A new page of 0x6B6, page 11** (`frames.md`): each time it comes, one cylinder's
  **knocks as the ECU decided them** — by the reference, by the level outright —, **the
  stored retards put back into it**, the ignitions judged, and **where the camshaft
  sender's edge stands on the crank wheel**, 3 °CA a count, with the place the ECU has
  learnt for it. `tools/ecuframe.py --knocks` prints the counts beside its own reading. A
  page now comes every 480 ms (400 ms).
- **A relative compression, read while driving: page 12.** On the overrun's fuel cut the
  ECU sums, cylinder by cylinder, how much longer the crank takes for the 54° behind a
  compression's dead centre than for the 54° before it — from its own tooth times, from
  0.3 s behind the cut to the fuel's return, at 1,280 to 2,559 rpm. **It names the weaker
  cylinder of a pair, 1 against 4 and 3 against 2**; one pair against the other, a valve,
  the rings or a figure in bar it cannot. `tools/teethscan.py` reads it, the live page
  has a view of it (KOMPRESE). What it wants on a drive: overrun in 3rd or 4th from
  2,500 rpm down, a minute or two of it in all (`README.md`, *The crank's teeth on the
  fuel cut*). Its sums stand in RAM over the factory's own (`D600`), which
  `tools/firstlook.py` holds at nought before the first start.
- **Mended in the fourth build** (the audit's A035.2): a cut that came back exactly 256 passes
  of the ECU's program (2.56 s) behind the last, or a multiple of it, was taken for the same
  cut going on — the 0.3 s of waiting left out and a half-read segment finished with stamps
  of another one, +276 µs on an even crank; 225 and 481 passes gave the second alone. Every
  pass that takes no stamps now drops what was kept, and with the cut away the wait begins
  anew, once in four passes, the bus alive or not.
- **The camshaft's edge: the first time it can be read off a drive.** The factory's program
  files nothing where the belt has jumped — it learns the edge's new place and goes on;
  P0341 is the sender's signal alone (`README.md`, *The camshaft's edge on the crank
  wheel*). The page shows the edge and what was learnt; no fault of ours is filed for it
  (the next image's, once this one's first drive has shown where this car's stands:
  `docs/engine-health/plan.md`, *Behind release 19's first drive*).
- **The knock's counts cost a pass nothing**: the status's CRC is made a half byte at a
  time, the trim's part leaves a pass at once where it has nothing to do, and the tuning's
  tests are in the order that ends them soonest (was C75). At the desk a pass is
  11.22 ms at 4,500 rpm and a light load (the original's 10.55, 11.35 allowed), 10.87
  at 5,250 and 11.96 at 6,150 rpm at full throttle (10.16 and 11.25), with a retard held
  0.68 to 0.74 ms over the original's (0.80 allowed); our share of the
  processor at the idle 2.8 % (release 18's 3.0). **All of them this build's own, those at full
  throttle and with a retard held the mean of four runs, which part by up to 0.15 ms** (the
  audit's A035.7): at full throttle no room was won, what was saved the counts took.
- **The code is version 9** (`tel9_code.json`): bank 3 holds 95 bytes more than release 18's, bank 9 644,
  bank 8 nine, and is full. **Fifteen bytes of the kept RAM under our window,
  `C6F1`–`C6FF`**, which no instruction of the ECU's names: counts that turn over, never
  set, read by no earlier release — a write back to release 18 finds everything of its own.
- **The gate's format 18** (the audit's A035): the knock's decisions held with the sensor's
  level raised at three moments, the retards wherever the ECU's own limits are alike; the fuel
  cut made again 30 to 768 passes behind the last; a pass weighed at four moments, by the mean.
- **The gate's format 17, a check more**: the crank's teeth on the fuel cut — every figure
  added the ECU's own four stamps' to the count, a planted difference found under the
  right cylinders' names, nothing added at the cut's two ends, at the idle or under load.
- **The gate's format 16, three checks more**: each cylinder's own spark behind a fall of
  the engine speed, measured from the write of the speed's byte (the audit's A029.3, was
  C79: a step earlier read 3 times of 615, 10.0 ms behind it at the latest of the 60 a pass
  of four may leave); the knock control's decisions with the counts and with the ECU's own
  bytes in their place (1,161 ignitions, the same decision at each); the camshaft's pin
  moved by half teeth and jumped at the idle (the byte follows, no fault, no reset).
- **Each cylinder's own spark at full load: 0 / −2 / −2 / 0 steps**, the image's set 1 and its
  default, for release 18's +2 / −2 / −1 / +2. A write or the battery off no longer brings 1
  and 4 their steps earlier back.
- **The common spark at full load a step or two later at 3,600 to 5,000 rpm**: `full 4000`
  −2, `full 4600` −1 and `full 5000` −1 folded into the main spark map, 27 cells from a load of
  120 to 130 up. **At each cell of the map the spark is what the car has run since 29/12
  evening** (`162` to `164`: 1 and 4 without a knock, 2 and 3 at 0.10 a 10 s).
- **Between the map's cells it is not quite that** (the audit's A034.3): the correction beside
  the map was rounded and added to the map's floored lookup, the fold rounds it into each cell
  and the lookup floors the two together. Over 3,000 to 6,200 rpm and loads of 110 to 150 the
  folded map stands **one step later at 6 % of the inputs and one step earlier at 7 %**, the
  same at 87 %, never two (`m59tune.fold_between()`; `README.md`, *Release 19*).
- **What it is not**: release 15's map. It is that at 4,600 and 5,000 rpm; at 3,600 rpm it
  stands a step later than release 15's at a load of 130 and a step earlier from 140, and at
  3,800 and 4,000 rpm a step later at 120 and a step earlier at 130 — what release 17's fold and the kept correction left
  together, and what was driven.

**Driven at the desk on its own drive** (31/12/2026, 141 pieces of half a minute of `166` on the learnt engine, as the older image beside
release 20; `../lab/README.md`, *Release 20 beside release 19*): no reset, no hole in the load at full throttle, the controller
never carried lean into a pull, and the road speed, the load, the spark and the controller within `drive.py`'s rules of the car's, but the
load at full throttle, 4.2 off the car's in the mean in two thirds of them and 3.6 in the third (the limit 4.0), the learnt engine's own.

---

## Release 18 — built and written 29/12/2026

**Written 29/12/2026, 04:28–04:45** (`--slow`, the checksum matched, the first try;
`firstlook.py --release 18` GO at 04:49 and on the first idle; `158`), **read on `159` to
`161`**: the learnt idle air right behind one touch of the accelerator, a pass no longer than
release 17's, the idle as it was; **at full throttle the image's four knocked 5 / 2 / 1 / 1, over
the 0.3 a 10 s foretold**. The images of releases 15 to 18 gone through byte by byte for it:
nothing in them but what their recipes say; 1 and 4 knock because they were given spark
(`docs/engine-health/refuted.md` D21, *What the spark of each cylinder's own bought*).

SHA-256 `b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7`; 1,300 bytes
from release 17 — our own code laid out anew (its version 8), 54 of the ECU's start-up,
the tuning's set and the release, the rest the checksum's balance —, 9,836 from the
original. *The owner*, 29/12/2026 (`docs/engine-health/plan.md`, *Release 18*): **what the audit's A028 found in release
17 mended, the learnt idle air begun where this engine wants it, cylinder 1 a step
back.** The idle's setting, the trim, the fuel and every map are release 17's. **The
converter stays 9.1** and the MFD's file as it is. Below, cylinders are 1 / 2 / 3 / 4
and a step 0.75 °CA.

- **Each cylinder's own spark at full load: +2 / −2 / −1 / +2 steps**, the image's set 1
  and its default as release 17's were — cylinder 1 at 1.5° earlier for 2.25°. On
  release 17's first pulls the four together knocked 5 / 1 / 3 / 1 (`156`); with
  cylinder 1 a step back over CAN 0 / 0 / 1 / 1 (`157`), and that was kept.
- **The cylinders' four bytes follow a fall of the load at once** (A028.1). Release 17
  makes them in one pass of four, and behind a lift from full throttle the ignition
  could read a step earlier for up to three passes more, some 30 ms. The code now keeps
  the load the bytes were made at while a step earlier stands in them, and makes them
  anew in the very pass that finds the load more than 4 under it. **What is left**: a
  spark computed between the ECU's new load and our code of that same pass still reads
  the old byte — one pass, 10.8 ms at the most at the desk.
- **The guard is sealed on a step earlier that stands, not only on one wanted**
  (A028.2): a retard at 6 °CA that rose in just those passes cleared the bytes in
  release 17 and left the guard standing.
- **No call of the cylinders' part at once where there is nothing to take away**
  (A028.3): with a retard held at 6 °CA a pass at 6,150 rpm took 1.00 ms over the
  original's in release 17, where the gate allows 0.80; now 0.76 on the image's own
  four and 0.75 on set 0, and 0.79 at the most with a retard of 15 °CA.
- **The learnt idle air begins at −1.1 g/s behind a write or the battery off**, not at
  nought (was `docs/proposals.md`'s C77): the word `7800` in the place of `8000`, four
  of the ECU's own steps of 0.28 g/s, for the A/C off alone — with the A/C on the ECU
  never lets it under `8000`. This engine settles at −1.0 to −1.6. The learning, its
  steps and its limits are the ECU's as ever. **Behind this image's write 055.3 reads
  −1.1 g/s from the first key**, and the converter's Learn, `idleair.py` and the live
  page, which know "not learnt" by a word on `8000`, call the air learnt from the first
  idle: right to within a step.
- **The tools know it**: `firstlook.py --release 18` is GO only on set 1 with
  +2 / −2 / −1 / +2, and reads "as a write or a battery off leaves it" with the learnt
  word at `7800`.
- **The gate** (format 14, six checks new): the load let fall from full throttle at
  4,600 and 5,600 rpm at sixteen moments through four passes, every read of the
  ignition held to the ECU's load at that read; a retard of 6 °CA for 40 ms about that
  fall, each slot, twelve moments; a pass with a retard held at 6 and 15 °CA, on the
  image's own four and on set 0, at 5,250 and 6,150 rpm; the learnt idle air as a start
  without kept memory leaves it. **Release 17 fails the first three** at the desk, which
  is what they were written on.
- **The ways back**: release 17 (`0c3e0858…3b32`), 16 and 15 — with any write what is
  kept over CAN is gone, and release 17 begins on its own +3 for cylinder 1.

---

## Release 17 — built and written 29/12/2026

**Written 29/12/2026, 02:12–02:29** (`--slow`, the checksum matched; `firstlook.py
--release 17` GO at 02:33, the tuning's record on the image's own set; `155`). Its first
drive is `156`; cylinder 1 went a step back over CAN behind its pulls and was kept at
03:39 (`157`). **On the car**: ten knocks in 222 s of full throttle at its own four, five
of them cylinder 1's, two in 181 s with 1 at +2; the guard never fallen, no reopening
carried lean, a pass at 5,200 to 7,000 rpm as long as release 16's with nothing asked for
(`docs/engine-health/refuted.md` D21, *The four driven together*).

SHA-256 `0c3e085885ab08f37901c7b56571900ec44a97bcc78959522d1f60112c2a3b32`; 1,679 bytes
from release 16 — 19 cells of the main spark map, the tuning's set and its default,
our own code laid out anew (its version 7) and 100 the checksum's balance —, 9,484 from
the original. *The owner*, 29/12/2026 (`docs/engine-health/plan.md`, *Release 17*):
**the spark found over CAN the night of 28–29/12 made the image's own.** The idle — its
setting, the trim, its target and centre —, the fuel and every other map are release
16's. **The converter stays 9.1** and the MFD's file as it is. Below, cylinders are
1 / 2 / 3 / 4 and a step 0.75 °CA.

- **The common spark one step earlier at full load at the rows of 4,000 and 5,000 rpm**
  (`full 4000 +1`, `full 5000 +1`, folded as release 16's first step was): the main
  spark map's columns from a load of 130 at 3,800, 4,000 and 5,000 rpm and from 140 at
  3,600 rpm, 19 cells; the row of 4,600 rpm as release 16 has it. With it the two cells
  over CAN stand at nought again, free for a next step.
- **Each cylinder's own spark at full load is the image's: +3 / −2 / −1 / +2 steps**
  (2.25° earlier, 1.5° later, 0.75° later, 1.5° earlier), whole from 4,000 rpm and a
  load of 138, nothing under 3,000 rpm or 110, as release 16's cells are. They are **a
  numbered set of the image's, set 1, and its default**: the tuning's record begins on
  it by itself — after a write, the battery off or a record spoilt —, where release 16
  began at nought and lost what was kept over CAN. **Set 0, the maps without the four,
  is one request away** (`ecutune.py --load 0`) and `--load 1` the way back; a cell over
  CAN moves from the image's own (cylinder 1 has four steps of room left, 4 five).
- **The guard is read before the common step is added** (was C74; the audit's A027.1
  was the cylinders' own step, mended in release 16). In every image since release 10
  the spark's sum added a step earlier by what the record said, and the pass read the
  four retards behind it: with a retard at 6 °CA from before the load one computation
  of the spark stood a step earlier. Now the sum itself reads the guard's bit and the
  four retards, adds nothing with one at 6 °CA and says so; the pass that follows seals
  the guard, to the key's end.
- **The cylinders' four bytes are written in one pass of four, and at once in any pass
  that reads a retard at 6 °CA.** Release 16 wrote them every pass once a cell stood
  off nought, and that cost a pass at full throttle more than the gate allows: at the
  desk 11.40 ms for 10.75 at 5,250 rpm and 12.87 for 11.99 at 6,150 rpm with the found
  four asked for, and **on the car the same — the ECU's burst every 11.88 ms on `147`
  (the four at nought) and every 12.28 ms on `154` (the four kept), 5,200 to 7,000 rpm**
  (`tools/bursttime.py`). The gate weighed release 16 as it was written, at nought. With
  the four its own release 17 is weighed with them: **10.79 ms at 5,250 rpm and 12.01 ms
  at 6,150 rpm, 10.96 and 12.03 the most** — the four retards are still read every pass,
  the two weights (the engine speed and the load, slow things) every fourth, and where
  both are whole a byte is its cell with nothing multiplied. A step earlier leaves the
  bytes in the very pass that reads the retard, as before.
- **The tools know the image's own four**: `firstlook.py --release 17` is GO only on
  set 1 with those four and nothing else (a record at nought, kept or temporary is NO
  GO); `tunestep.py --spark --release 17` reads a found image — nothing is searched,
  a cylinder with three knocks in 100 s goes one step back; `ecutune.py --expect own`;
  the live page shows no tuning standing while the record is the image's own.
- **What the converter (9.1) makes of it**: nothing new — the frames, their pages and
  their rates are release 16's. CylConfig and the Learn digits read what they read.
- **The gate** (format 13; the checks taught an image that begins on a set of its own):
  62 of 62 at the desk, release 16 as the image in the car — **by itself, nothing
  asked, each cylinder's coil within 0.12° of its step at 4,600 rpm and full throttle
  and nothing at half**; the maps read with the tuning at nought, 37 of the spark map's
  46 moved cells stood on and nine read only beside (the audit's A028.4: of this
  release's 19 the four at a load of 180, where the desk's full throttle does not go —
  those are held by their bytes alone); **the common step with a retard at 6 °CA from before the
  load, each slot, 20 runs: not once added by the spark's sum, the four coils within
  0.10° of where they stand with no step, the guard fallen in the record**, and one
  count under it the step whole; the cylinders' own as release 16's, 24 runs and 2,404
  of the ignition's reads; our frames 6.1 % of the bus's bits (8 the ceiling), our code
  3.1 % of the processor at the idle and 2.7 % at 6,150 rpm (4 the ceiling); bank 8 has
  30 bytes left under its bound, bank 7 19.
- **Found by the audit after the write** (A028, 29/12/2026;
  `docs/engine-health/audit-responses.md`): **a cylinder's step earlier outlives the
  load by up to three passes** — the four bytes are written in one pass of four, and
  after a fall from full load the ignition reads up to three stale ones under a load of
  110, some 30 ms: two sparks of cylinder 1 at 2.25° earlier and one or two of cylinder
  4 at 1.5°; a retard that reaches 6 °CA in just those passes clears the bytes without
  sealing the guard; and with a retard held at 6 °CA a pass at 6,150 rpm takes 12.20 ms,
  1.00 over the original's where the gate allows 0.80 (the gate did not try that
  state). The knock control reads every spark throughout. **Not mended in this image**,
  which was in the car before the review came; `ecutune.py --load 0` is the maps
  without the cylinders' four. Mended in release 18, above.
- **The ways back**: release 16 (`133934aa…4428`) — **with it the kept spark is gone**,
  a write empties the kept RAM and release 16 begins at nought —, 15 and 14; each has
  its verdict at format 13.

---

## Release 16 — built and written 28/12/2026

**Written 28/12/2026, 20:36–20:53** (`--slow`, the checksum matched; `firstlook.py --release 16` GO, and GO on the first idle), **read on `147` to `154`**: every predicted figure of the idle inside, no reopening carried lean in 41, the converter's page reading, and **the spark found over CAN and kept in the ECU the same night — `full 4000 +1`, `full 5000 +1`, cylinders 1 / 2 / 3 / 4 at +3 / −2 / −1 / +2** (`docs/engine-health/plan.md`, *Release 16*, *Release 17*).

SHA-256 `133934aa83c4f9aba529064257309a22c955e20a3e0ae9a473f8a713377e4428`; 3,048 bytes
from release 15, most of them our own code laid out anew (its version 6) and 75 the
checksum's balance, 9,400 from the original. **Built anew 28/12/2026, evening, under
its number** — the first build of the day, `75a8b327…7d2c`, was never written and is
not to be (the independent audit's A027.1, below: the guard of each cylinder's spark). *The owner*, 28/12/2026 (`docs/engine-health/plan.md`, *Release 16*): **the
lambda controller no longer carried lean into a pull, a spark of each cylinder's own to
be found over CAN, the common spark a step earlier at 4,000 and 4,600 rpm, and the
converter's test on a frame.** The idle — its setting, the trim, its target and centre —
and every other map are release 15's. **The converter stays 9.1** and the MFD's file as
it is: nothing of the converter's reads a byte this image moves (below).

- **The lambda controller is held at nought while the full-load flag stands** (C71,
  variant B; S32, the hesitation felt at a quick shift from 4th to 5th on `146`). In a
  lift of under a second from a pull the loop can close on a probe still rich from the
  enrichment; the controller then ran lean, to −25 %, and the next pull began on it for
  up to a second, the fuel short with the torque byte right. Twelve bytes of our own in
  the common area and three of the factory's code at `0x04BF7`: the 10 ms update's own
  test of "the controller alive" now sends it to its rest at nought while the full-load
  flag (`88` bit 0) is up. **`146`'s own lift on the desk at forty moments of the slow
  loop: carried into the pull at none, release 15 at three; the controller at −5 % and
  under behind the plate for 0.04 s at the most, release 15 for up to 0.70 s.** The flag
  rises at once at any engine speed from a hundred seconds behind the start on (corrected
  30/12/2026; before that from 4,200 rpm or after ten seconds of an open plate); the lean
  reopenings on file were at 4,531 to 5,380 rpm. Nothing of the overrun's cut,
  of the loop at a held pedal or of the adaptations is touched.
- **A spark of each cylinder's own at full load, at nought until it is asked for** (C72).
  The factory's code has a signed byte for each cylinder in the sum of its spark, behind
  a switch its calibration never turns; three bytes at `0x0F0D0` leave the switch's test
  out, and our code writes the four bytes every pass from **four new cells of the tuning,
  `cyl 1` to `cyl 4`**, a step 0.75 °CA, −8 to +7, whole from 4,000 rpm and a load of 138
  and nothing under 3,000 rpm or 110 — the idle and part throttle never. A step earlier
  is taken back by the ECU itself, to the key's end, once a cylinder's knock retard
  reaches 6 °CA, as the common spark's is — **in the very pass that reads the retard,
  before the byte is written**: as first built the byte was written first and the
  retard read behind it, so a step earlier could stand, and fire once, for the 10 ms
  in which the guard fell (the audit's A027.1; the image built anew for it, 75 bytes of
  our code more). **With the four at nought, as written, the
  image fires as its maps say.** The cells take the place of the fuel's four at full
  throttle to 3,000 rpm, never moved since release 10. At the desk two steps on a
  cylinder move that cylinder's coil by 1.5° and no other.
- **The common spark one step earlier at full load at the rows of 4,000 and 4,600 rpm**
  (0.75°; the columns from a load of 140 whole, 130 by the tuning's fade; the rows of
  3,600 and 3,800 rpm their share, as a correction found by driving is folded in): the
  one stretch the pulls on release 15's maps show no knock in. The second step is looked
  for over CAN.
- **The converter's test on 0x6B6's new page 10** (C70; P0422 after `146`): the amplitude
  figure the ECU judges the converter on, its count of evaluations, the converter's
  modelled temperature, the running bit and the two amplitudes — cells read and sent, no
  rule of the test touched. `tools/catscan.py` puts them beside its own reading. **0x6B6
  goes round in 400 ms for 360** with the page more.
- **What the converter (9.1) makes of it**: page 10 is passed over; its knock figures
  are 0x6B5's own retards, which a cylinder's spark does not enter; its idle-air digit
  and the fault code's walk count pages and so run a ninth slower (22, 11 and 67 s for
  20, 10 and 60; a code shown 3.6 s). No new converter.
- **Not in it**: C73 (the overrun's bar of the loop whatever the load: the hold above
  does the same for the pull and leaves a held pedal its loop) and C68 (the trim's first
  window after an arrival: at the desk it brought nothing, closed).
- **The gate** (format 12; three checks new with this image): 62 of 62 at the desk,
  release 15 as the image in the car — **the guard on the whole board: a cylinder's
  step earlier neither written nor read by the ignition with a retard at 6 °CA from
  before the load, 24 runs and 2,404 of the ignition's reads**; 34 of the spark map's 41 moved cells stood on, seven read only beside (the audit's A028.4); each
  cylinder's cell two steps off at 4,600 rpm and full throttle moves that cylinder's coil
  by 1.5° and the other three by under 0.4°, nothing at part throttle; the plate opened
  on a controller at +8 to +18 %, at nought within 7.5 ms of the full-load flag, where
  release 15 held it for 1.5 s; an upshift at a hundred moments with no cut to an old
  cap; our frames 6.1 % of the bus's bits (8 the ceiling), our code 3.0 % of the
  processor at the idle and 2.5 % at 6,150 rpm (4 the ceiling).

---

## Release 15 — written 28/12/2026, about 01:10

SHA-256 `14a6bda0a99a547525ed977d671ee402686b6459540b994f2cb5c46c10881395`; 7 bytes from
release 14. **The trim's target by the ECU's own counts** (*the owner*, 27/12/2026 night,
on release 14's first stops, built on his word the same night; was C67 of `docs/proposals.md`;
`docs/engine-health/plan.md`, *Release 15*). Nothing else is moved: the maps, the code,
the trim's centre and rule, the idle's setting and every frame are release 14's. The
converter stays 9.1 and the MFD's file as it is.

- **The trim levels the four to new targets**: cylinder 1 at −0.4 of a unit of the ECU's
  roughness, 2 at −0.2, 3 at −0.1 and 4 at nought, for 1 and 3 at −0.3 and 2 and 4 at
  nought. In fuel, at the trim's rest: **cylinder 2 about a step richer** — it had no
  target, was leaned until it read level, stood on the range's floor of 124 for most of
  release 14's first warm stop and carried the most misfire counts of the four;
  **cylinder 3 about a step leaner** — it carried a fifth of any other's counts; cylinder
  1 half a step richer, 4 as it was.
- **What is expected, and it is small**: the trim's rule replayed with these targets on
  the ECU's own evaluations of releases 13 and 14's warm stops (`140`–`145`, 148
  minutes) gives the four's counts 15 % fewer (90 % of the resamplings 9 to 20), the
  weak strokes 5 % fewer, `IdleHealth` 2 % lower, and cylinder 2 at the range's floor
  for 8 minutes where it stood there 24. One stop scatters by more than that, and the
  intake air moves the counts by more: the image is read on several stops, not on one.
- **On the display's page 3** the four rest at about −0.2 / 0 / +0.1 / +0.2 on cylinders
  1 / 2 / 3 / 4 (each less the four's mean): that is the target met, not a fault.
- **Six bytes of the four words at `0x06CC0` and the release's number.** The records'
  compatibility is release 14's; a write empties the ECU's kept memory all the same, so
  the trim starts from the image's own four, 129 / 127 / 138 / 130.
- **The gate**: 59 of 59 checks at the desk, release 14 as the image in the car — the
  spark and the injection beside it to 0.04° and 0.1 % at every point, the trim's step
  made and kept, every start and every request as release 14's.

**Written 28/12/2026, 00:55–01:11** (`--slow`, the checksum as built, no read-back) and
read on `146` the same night: the image's own four and its setting on the first key
(`firstlook.py` GO at the third look and NO GO on the first idle — all three NO GOs the
tool's, mended since); **the mean roughness at rest −0.2 / 0 / +0.1 / +0.15 on both
warm stops, the target met**; the drive's eight figures inside what one drive shows;
the misfire counts no verdict yet, two warm stops of the three it is read on
(`docs/engine-health/idle-log.md`, 28/12 night; `evidence.md` S1, *Release 15's
stops*). **P0422 stood in the memory after the drive** — the converter's test, run
behind 25 minutes of idling; nothing of this image's bears on it
(`docs/engine-health/evidence.md`, *Other*).

---

## Release 14 — written 27/12/2026, 21:28

SHA-256 `3c219aa27503281a3564a8085e6b4c0798d42be705212c21774a5a7f6db47c3e`; 2,681
bytes from release 13. **Six of the open proposals for the ECU in one image** (*the
owner*, 27/12/2026: C47, C49, C60, C62, C63 and C64 of `docs/proposals.md`, at once;
`docs/engine-health/plan.md`, *Release 14*): the trim's centre moved to where the four
rest with the earlier injection, the idle's spark no longer taken back in warm intake
air, the spark at a light load nearer the ECU's own best, two holes in the trim closed,
and the ECU's own freeze frames on the bus. Built at the desk and through the gate, which
has a check more for it (the released pedal's spark by the intake air). The converter
stays 9.1 and the MFD's file as it is.

**Written 27/12/2026, 21:11–21:28** (`--slow`, the checksum as built, no read-back), over
the flash the first build's write had left erased, and read on `143`–`145` the same
evening: `firstlook.py` GO before the start and on the first idle, the freeze frame
filed and read, the drive's eight figures inside what one drive shows
(`docs/engine-health/idle-log.md`, 27/12 night; `plan.md`, *Release 14*).

**Built anew the evening of 27/12/2026** (*the owner*, on the audit's A023.3). Its first
build, `afbe1dae…0d85`, never ran in the car: its one write, 27/12, 20:25–20:29, stopped
at 20 % with the flash erased; it has no verdict any more and is not to be written. The
new build is other by seven bytes: the light load's raise now fades out between
3,000 and 4,000 rpm, and the released pedal's row at 4,000 rpm is release 13's again
(below).

- **The trim starts from 129 / 127 / 138 / 130** on cylinders 1 / 2 / 3 / 4, for 128 /
  131 / 137 / 132. With the injection ended thirty teeth earlier cylinder 1 wants two
  to three steps more fuel and cylinder 2 three to four less, and release 13's trim
  stood there through its stops — cylinder 3 on 140, its ceiling, for the whole of one
  (`142`). The new centre is where the four rested, each byte one step lower, so that 3
  has two steps left upward and 2 three downward. **The four together are 524 for
  528**: the idle is fed 0.8 % less by the bytes and the lambda loop puts it back, so
  the idle's adaptation is expected some 0.8 % higher by this alone.
- **The idle's spark is not taken back in warm intake air to 60 °C**: the factory's
  curve took 3° off at 60 °C and 6° from 80 °C with the pedal released, and the fuel
  went up 6 % with it; now nothing to 60 °C and 3° from 80 °C. Under 40 °C nothing
  changes. It acts on the overrun as well.
- **The spark at a light load is 6° earlier** at 1,800 to 3,000 rpm at a load of 30,
  fading to nothing at 20 and 40 — and **from 3,000 rpm to nothing at 4,000** (5.25°, 2.25°
  and 0.75° at 3,200, 3,600 and 3,800): it stood 5 to 12° under the ECU's own best there.
  The released pedal's table is moved with it to its row at 3,000 rpm, so the
  closed-throttle flag's turn steps the spark no more than it did. **Its row at
  4,000 rpm stands for every speed above, where the main map is release 13's: that row
  is release 13's too.** The first build raised it by 6° with the main map's cell at
  4,000 rpm, and at 4,300 to 5,600 rpm a pedal held on the switch would then have
  stepped the spark 3 to 9° earlier at every turn (read on the ECU at the desk: 6° at
  4,600 rpm in intake air of 20 °C, where release 13 steps nothing) — the audit's
  A023.3, and the intake-air map's part on top of what it reckoned.
- **The trim's sums are held to a check**: a window whose sums or count were changed
  by anything but the trim itself is thrown away — no step, the four kept — and counted
  on the fault page. At the desk every one of their 72 bits turned in turn: none makes
  a step (on release 13, 22 of 64 did).
- **The trim's half-made window is dropped where the idle's setting changes** — a
  STAND, a RESTORE, an order's start, its passes and its end: no step is made from
  evaluations of two settings.
- **The ECU's freeze frames are on the fault page**: for the first confirmed fault of
  53 kinds — every misfire code and P0171 among them — the ECU keeps the engine speed,
  the air, the coolant, the road speed, the lambda controller and the adaptation as
  they stood; VCDS never showed them. Each of the ten slots it holds is now sent behind
  the fault records (`frames.md`, page 6) and `tools/ecuframe.py --faults` reads them;
  the live page shows a fault's own in a tile while the memory holds one.
  Run at the desk on the ECU's whole program: the slots it filed by itself came over
  the bus byte for byte. **Filed on the car at once** (`143`, the injector of cylinder 4
  unplugged at the first idle): P1240 on the page 0.9 s after the first misfire counted,
  its slot read whole 12 s after it — 868 /min, a load of 54, coolant 28 °C, the road
  speed 0 — every cell the capture's own.
- **The gate: 59 of 59** (its format 9). Its first run failed two checks, and both were
  the desk's and not the image's, the original and release 13 failing them the same
  way: the probe's threshold was judged before the desk's lambda loop had closed, and
  the upshift ran into a fault only the bare board has (no throttle positioner), which
  freezes the load at a lift on the original too. Both put right; a third fault of the
  gate's own showed when release 13 was run again on it (one check looked for release
  14's layout of the code in release 13's). Releases 11 to 14 then run on the gate as
  it stands, one after the other (`README.md`, *The gate before a write*, *Format 9*).

---

## Release 13 — written 26/12/2026, 20:35

SHA-256 `19f75bf9dfdf72603f5d745ed1429bb5dbb40d5d10ccacd63a50d120b1743ce9`; 2,385
bytes from release 12. **Everything the readings of release 12's drives asked
for, in one image** (*the owner*, 26/12/2026; `docs/engine-health/plan.md`, *Release
13*): the trim given room and speed, a step of spark taken back where it knocked,
a little fuel back to cylinder 4, the idle's injection ended earlier, the lambda loop's
jump smaller, and a richer idle there to be tried. Built at the desk and through the
gate (three times that night under the one number: the first, `b829ab3c…8f5c`, had no
RESTORE; the second, `4582e5b0…6d25`, had its code five bytes over its room in bank 8).
**Written over release 12 the same evening, 20:35 to 20:52**, on the owner's word; its new
requests tried over CAN before the first start, every one accepted, and read on
`139`–`142` (`docs/engine-health/evidence.md` S1, *Release 13's stop*; `refuted.md` D21, *Release 13's
drive*).

**What the car said the night it was written** (26/12, one drive and three stops):
- **The idle as calm as it has been read**: the warm stop behind the drive graded 23
  (release 12's 31), the two stops after it 21 and 21 — the three lowest of 96
  captures. One evening; no order sets release 13 against release 12 whole.
- **The trim holds the four inside its room**: no byte at its reach for ten minutes
  together, the ECU's misfires 1.1 a minute of warm idle for 2.4.
- **The earlier injection calms nothing by itself**: the image's own idle against
  `tooth48` in one stop, the steps −0.6 ± 4.6 %; with release 12's order −2.2 ± 2.7 %.
  It harms nothing either, cold or hot, and stays as built.
- **The probe's threshold at 550 mV is 0.08 ± 0.13 % of mixture on this probe**, a
  fifth of the desk's figure, and nothing in the idle. Nothing is kept.
- **The loop's jump is two fifths of what it was** (0.39 % for 0.98), the loop's turn
  0.18 s longer.
- **The spark's step at 5,000 rpm**: one knock in 55 s at 4,800–5,300 rpm, none of
  those seconds in air under 12 °C; the three others came at 5,300–5,900 rpm, which
  this image left alone.
- **Cylinder 4 at a light load**: one count in four minutes for sixteen in eight; its
  roughness there as before.

- **The trim starts from where the four have been asking to be**: the idle's own
  bytes 128 / 131 / 137 / 132 for 131 / 127 / 136 / 134. Since release 12 the trim
  stood four steps out on cylinder 2 for most of two warm stops (`136`, `137`) and
  could go no further.
- **It may go six steps from them for four**, and no byte past 124 to 140 as before:
  from 137 cylinder 3 has three steps up.
- **It judges four times as often and steps by how far apart the cylinders stand**:
  every 64 evaluations of each cylinder (some ten seconds) for 256, one step where
  the roughest and the smoothest stand 0.5 of a unit apart, two from 0.9, three from
  1.3. Replayed on the 29 warm stops of `115`–`138` the four stand a third nearer
  their targets, and over a stop's first three minutes two fifths nearer. The dead
  band is 0.5 for 0.3: a shorter window is a noisier one.
- **The spark at 5,000 rpm is one step later again at full throttle**, from a load of
  130 up: release 10's row. On release 12's drive cylinders 2 and 3 knocked there
  seventeen times in air under 12 °C. The rows at 4,000 and 4,600 rpm keep what the
  search over CAN found, and the intake-air map is release 11's — so **in air of 20 °C
  and over the row at 5,000 rpm now stands a step later than release 10's did**
  (some 0.3 to 0.5 % of torque there, in warm air alone).
- **Cylinder 4 gets a little fuel back at a light load**: two steps at the load 36 and
  one at 43, from 2,000 rpm up, taken from cylinder 1. With four steps less off the
  idle its mixture was level and the cylinder ran rougher under a light pedal. From a
  load of 50 up — 5th at 65 to 85 km/h — the maps are release 11's.
- **The idle's injection ends thirty teeth of the crank earlier**, by itself: the
  image's own setting is `tooth48+early30` for `tooth48`. Standing at the idle with
  the pedal let go alone, as on release 12, where it was one of the settings to try;
  one order there (`138`) had the steps 3 % smaller, not decided. **`tooth48` alone is
  one request away, without a write** (`tools/ecutry.py --stand tooth48 --confirm
  --persistent --release 13`), release 11's idle another (`--stand 0`), and an order
  sets any two against each other as before.
- **The lambda loop's jump at the idle is 8 for 20** (the ramp stays 6): the third
  step the same way. The mixture swings less far at each turn of the loop, the turn
  takes a little longer. *Modelled*: the idle's slow swing some 8 % smaller, nothing
  else.
- **A richer idle can be tried, off by itself**: two new settings, `rich500` and
  `rich550`, make the lambda controller take the front probe for rich from 500 or
  550 mV for the image's 435, **only while the car stands at the idle with the pedal
  let go**; everywhere else, and with nothing asked, the threshold is the image's.
  The idle then runs a little richer — at the desk, the image with its engine,
  0.21 and 0.42 % — which is what the weak strokes go with. How much it is on this
  car's probe only an order says (`tools/abtest.py` prints the lambda controller's
  mean under each setting: the difference is the shift). **Nothing of it is kept
  before an order has shown the shift**; never for an emissions test.
- **The clearing of the fault memory over CAN is taken only as eight received
  bytes**, as every other request already was (the audit's A016.4). At the desk
  release 12 clears again on a frame of seven bytes, or of three, that comes behind a
  whole clearing; release 13 does not. Nothing on the car's bus sends such a frame.
- **The idle's kept setting can be dropped by a request, RESTORE** (*the owner*,
  26/12/2026: the converter is not to be rebuilt whenever an image's default
  changes): whatever was kept is gone and the image's own setting is in force, at
  once and at every later start — the same request on this image and on every later
  one, whatever its own setting is. `tools/ecutry.py --restore --confirm --persistent
  --release 13` sends it. Release 12 has no such request and refuses it.
- **What the tools and the display need**: `--release 13` on every line at the car.
  **The converter's 9.1 goes with it** (canfuel's `changelog.md`), **flashed after this
  image's write and its drive** (*the owner's* order; flashed 26/12, after the drive): CylConfig's digits 1 and 9 stand
  for four steps and more — 9.0 says "not known" at a fifth step — and its parking
  brake's gesture brings the law back with the RESTORE, where 9.0 asks for `tooth48`
  alone, without the earlier injection: **on 9.0 that gesture is not made on this
  image**.
- **At the desk** (`README.md`, *The gate before a write*): the gate's 58 checks of
  58 passed on it beside release 12 (format 8), the trim's step of three, the probe's
  threshold on the desk's engine, the clearing's frame of seven bytes and the RESTORE,
  cut off by the ignition too, among them — and its bytes held to the recipe and under
  each bank's bound, with nothing run.
- **What it costs the ECU**, beside the original (the gate's weighing; the table in the
  repository's README): 8,677 bytes of the flash, 84,011 left erased, bank 8 full to
  its bound; 71 of the kept window's 128 bytes laid out for our cells; 2.8 % of the
  processor's time in our own code at the idle and 2.3 at 6,150 rpm, a pass 0.16 ms
  under what it may be at the nearest point, 4,500 rpm and full throttle; our frames
  6.1 % of the bus, 8 at the most. Release 12's are the same within 0.1 % and 0.07 ms.
- **Rollback: release 12**, by a write; the converter stays as it is, 9.0 or 9.1, both
  right on release 12.

---

## Release 12 — written 25/12/2026, about 03:14

SHA-256 `1adba47d3248e893cbc3d7d43b5484fa47598bbbca4eecc579705bdf45f7be3f`; 4,997
bytes from release 11 besides the balance. **A new law for the idle's spark, in
force by itself and switched over CAN, and a way to set it against the old one
within one stop**; two small repairs beside it (`README.md`, *The idle's settings,
tried against each other*). Written over release 11 on the owner's word, the new law
in force from the first start; read the same night on `133`–`135`
(`docs/engine-health/evidence.md` S1, *The last tooth read on the car*).

- **The idle runs at the setting `tooth48`**, from the first start after the write
  (the owner's wish, 24/12): its spark, which the ECU times by the speed of the
  half turn before, also looks at the crank's very last tooth, so a weak stroke is
  answered with what the crank does now, not with what it did half a turn ago.
  **Read on the car the night it was written** (`135`: the ECU itself went between
  it and release 11's idle 64 times in one warm stop): **the steps from stroke to
  stroke 15 % smaller (± 2.5), IdleHealth 38.8 → 28.7, the falls over 10 rpm to
  less than a third**, the slow swing a quarter smaller. The desk had said 10–14 %,
  20–25 % and a half.
- **Release 11's idle is one request away, without a write**: setting 0 asked for over
  CAN and kept (`tools/ecutry.py --stand 0 --confirm --persistent`), on the owner's
  word. It holds for every later start, until another is kept or the ECU's memory of
  it is lost, with the battery off or by damage, which 0x6B6 says; then `tooth48` runs
  again.
- **IdleHealth and the crank's falls are what is compared, not the misfires — and
  the car turned round what the desk had said of them.** With the law the ECU's own
  roughness scatters about a fifth **more** on every cylinder, though the crank runs
  calmer: the spark answers a weak stroke at once, the engine speed turns back one
  stroke sooner, and that turn is what the roughness measures. So the ECU counts **no
  fewer** misfires (0.9 a minute on the old law, 0.7 on the new with the four level)
  and **more on a cylinder that is not level** (2, lean while the trim waited: 5 on
  the old law, 15 on the new, in nine minutes each). Rough1–4, DrvWeakBy and
  DrvMisfIdle on the display read the same or a little higher for a calmer idle:
  before and after `tooth48` they are not one yardstick.
- **The trim goes elsewhere under it**: the law makes a weak cylinder read
  rougher and the one that fires after it smoother, so the four went from 130 / 127 /
  136 / 135 to 131 / 130 / 135 / 132 in the nineteen minutes after the order, 2
  three steps richer and a step still taken near the end; the idle then stood at an
  IdleHealth of 22 to 23.
- **Two figures in it are this car's own, its crank wheel's**: the last tooth
  reads 23.75 rpm quick before cylinders 1 and 4 and 4 slow before 2 and 3.
  `tools/abtest.py CAPTURE --wheel` reads them off any warm idle from release 10
  on: right on all twelve captures of `120` to `132`, **and on the car after the
  write** (+25.2 / −2.5 on `134`, +23.7 / −3.3 on `135`). **Before any work on the
  crank's sensor (G28) or its sender wheel on the crankshaft the idle goes to 0**, and
  they are read anew after it; after a flywheel or a clutch of another mass one
  `--wheel` on a warm idle is enough (`README.md`). A tooth 3 % off them makes the steps 39 % larger instead of smaller.
- **At a very low supply the old law is in force stroke by stroke**: where the coil's
  charge needs more time than the new one would leave it, the spark is release 11's.
- **Also there to be tried**, neither of them a candidate: the injection's end
  earlier at the standing idle, and the stabiliser's own curves halved.
- **Two settings against each other**: one request, and the ECU changes them by
  itself, a block at a time, in an order no drift and no fan can fall in step with,
  and says on the bus which is in force. It ends by itself when the car no longer
  stands at the idle, and at the key. `tools/ecutry.py` asks, `tools/abtest.py`
  reads. **Used the night of the write**: 64 blocks, through to its end.
- **The venting valve's test opens more gently** (C44): the lean dip it puts into the
  first long stand of a drive should be less than half as deep (*modelled*). At the
  desk its answer comes about as soon as before, a weak one passes as it does on
  release 11, and a stuck valve is filed after 17 s for 14. **Its first run on the
  car** (`134`): the answer 12 s after the valve began to open, at 30 % of its
  opening for the 40 to 55 before, no P0440, and the idle no rougher through it.
- **The coils' interrupt cannot lose a spark any more** where a tooth falls into the
  start of a charge. At the car's pace it does not lose one today: margin, no cure.
- **Its drive by the protocol** (`136`–`138`, 25/12 late night): the warm stop's grade 31
  for 38, the lowest last fifteen minutes on file; the injection ended ten teeth earlier
  no different, thirty not decided. The trim met its reach on cylinder 2, and in air under
  12 °C 2 and 3 knocked seventeen times on release 11's spark (`docs/engine-health/open.md`
  S1, `refuted.md` D21).
- **The converter stays as it is** (neither 7.4 nor 8.0 reads any of the four new
  bytes; its 9.0, in the car since the same evening, shows whether the law is in
  force and switches it by the parking brake). After a write the tuning over CAN stands at nought, its record of release 11
  not taken.
- **Rollback: release 11**, the converter as it is; release 11's idle alone is one
  request away (above), proved on the car before the first start: asked for, kept
  over a key cycle, and `tooth48` asked back.

---

## Release 11 — written 24/12/2026, 03:38

SHA-256 `829d277f1c4bcb57d52c4a0cb252c73bee8c87ce94419eddbd61d61e0c1071b1`;
2,569 bytes from release 10 besides the balance. **What the night of 23–24/12
found by driving, in the maps for good**, and the idle's trim on a better
footing (`README.md`, *Release 11*).

- **The four cylinders fed for one mixture off the idle**: at part throttle
  +2.3 / +1.6 / −0.8 / −3.1 % of fuel on 1 / 2 / 3 / 4, at full throttle from
  4,000 rpm +3.1 % on 1 and 2. In the car since 24/12 as a correction over CAN;
  now a write or a dead battery no longer takes it away.
- **More spark at full throttle**: 1.5 °CA at 4,000 and 4,600 rpm, 0.75 at
  5,000, in cold air. By the ECU's own maps 0.6 to 1 % of torque and 0.3 to
  0.5 %.
- **In warm intake air that spark is taken off again** by the intake-air map:
  from 20 °C full throttle is release 10's. **What it gives up**: that map
  knows no load, so at part throttle about 4,000 rpm warm air has up to
  2.25 °CA less too; at most about 1 % of torque, at the lightest loads.
- **The idle's own four are 131 / 127 / 136 / 134** (128 / 128 / 138 / 134): what
  the engine has asked for on 34 warm stops, so the trim has room both ways;
  the fuel together is the same.
- **The trim takes two steps at once where the cylinders stand far apart**
  (0.9 of a unit): after a drive the idle is level sooner.
- **The ECU says what its own four are** (0x6B6's page 9), so that the
  converter from 7.3 on shows 5555 for the image's own, whatever they are. **A
  converter to 7.2 works on**, and reads 8435 there until then. The front
  probe's age is on the same page.
- **Set 1 of release 10 is gone**: its fuel is in the maps.
- **Rollback: release 10**, the converter as it is.
- **Read on its first drive** (`132`): the image's own four, the mixture by
  cylinder, the spark and the idle as predicted; **cylinder 4, on less fuel at
  a light load, runs rougher there and has more misfires counted**
  (`docs/engine-health/refuted.md` D21, *Release 11 read*). The knock in warm air
  was not driven.

---

## Release 10 — written 23/12/2026, 22:12

SHA-256 `3a341476d08fddb87d2a56b04749221f8cf66d2b18f8457c4eab07de6402a590`;
8,429 bytes from release 9, nearly all of them the frames' code. **All of
23/12's work in one image**: the load's cap, the new frames, the tuning over
CAN.

- **The load's cap no longer falls off at the top**: its map's row at 6,240
  rpm (119–149) takes the row at 5,040's (150–184), and a shut plate reads
  160 in both. **Fixes the hesitation after an upshift with the pedal
  floored again** (S32) as far as the bus shows it: the ECU works the cap
  out about once a second at high revs, and the cap of the lift stood on
  into the next gear, taking 6 to 17 % of the fuel for 0.3 to 0.9 s. Given
  up for it: the cap guards against an air mass meter reading too high, and
  is a quarter looser at full throttle about 6,240 rpm.
- **The spark and the fuel can be moved from the seat**: a step at a time
  over CAN, 22 cells — the spark at full throttle at six engine speeds and
  at part throttle at four, the fuel of each cylinder off the idle — put
  back at the key or kept, no write needed. **Nothing is moved until it is
  asked for: from the start the car runs on release 9's spark and fuel.**
  The spark can go seven steps (5.25 °CA) earlier than the image's own, to
  about the best the ECU knows, and eight later; at full throttle alone —
  from a load of 110 on, whole from 138 —, since at 100 to 120 the maps stand
  at that best already.
  *Put right the evening of 23/12, before any write*: as first built
  (`55d42a29…`) a step of the spark was accepted and shown and reached the
  coils only with the pedal released, never at full throttle; the whole ECU
  run at the desk found it (`README.md`, *The gate before a write*).
- **Its guards**: a step at a time, each cell within its limits; spark added
  this way is taken back by the ECU itself once a cylinder's knock retard
  reaches 6 °CA, and a record that does not add up puts all 22 at nought —
  both looked at on every pass, whether the ECU sends on the bus or not.
- **The first stored set to try is the four cylinders fed alike from 1,480
  rpm**: at part throttle +0.8 / +1.6 / −0.8 / −1.6 % of fuel on 1 /
  2 / 3 / 4, at full throttle from 4,000 rpm 3 % more on 1 and 2.
- **The ECU's frames are new**: 0x6B4, 0x6B5 and 0x6B6 for 0x6B0, 0x6B1
  and 0x6B3 — its raw values, each once, the air mass meter's own reading
  among them, the front probe's and the lambda controller's at every pass.
  **A tool or a converter that reads the old three reads nothing here.**
- **Driven the night it was written** (`120`–`130`,
  `docs/engine-health/idle-log.md`): the cap never under 150 from 4,000 rpm and
  no slow reopening in 3rd to 5th — **S32 closed at the owner's word**; the fuel
  at part throttle found over CAN and **kept in the ECU, +3 / +2 / −1 / −4 steps
  on 1 / 2 / 3 / 4** (set 1's +1 / +2 / −1 / −2 was not enough on 1 and 4); the
  spark sought and left at nought. A pass over 5,200 rpm takes 11.7 to 11.9 ms,
  release 7's 11.6.
- **Goes in with the converter's 7.1** (canfuel's `changelog.md`), which
  reads these frames and no older ones; with either one alone the display
  says "not known" wherever a figure is the ECU's own. The MFD's file stays.

## Release 9 — written 23/12/2026

SHA-256 `eff80e17406d97a8ea91208090f0acf4fb9e2488e452cb76cf4869c3150643ca`;
twelve bytes from release 7.

- **The fuel is cut on the overrun only with the pedal let go**: the load
  has to be at 22 or under with the idle switch closed, where the factory
  does not ask it. **Fixed the jerk "as if it lost power" at a gentle
  pedal** (S12, closed with it): 28 cuts on `116`, none at a held pedal,
  eleven of 31 on `115`. The cut at a release comes about 0.4 s later.

## Release 8 — built 22/12/2026, never written

SHA-256 `7afbdac2…`: release 6 with the trim's target alone (release 7,
below). The base release 7 was built on, and the way back that keeps the
target without release 7's spark.

## Release 7 — written 22/12/2026

SHA-256 `10fdeee6a9a602da1a89d882a8d08c4f34ac5918f173a9b5bc55790bcce9b6cf`;
153 bytes from release 6.

- **The spark no longer steps as the idle switch turns at a light held
  pedal**: the released pedal's spark table brought to the main map's from
  1,800 rpm, its second column moved from a load of 30 to 26. **Took out
  the jerking at a light pedal**: the step 0.00 °CA at the median on
  `115`, 12.0 before.
- **A target of each cylinder's own for the trim**: it feeds 1 and 3 until
  they stand 0.3 units of roughness under 2 and 4.
- Built twice more earlier the same evening, without the target; neither
  was written.

## Release 6 — written 21/12/2026

SHA-256 `5a8fdb09de692d6ccf32e1e256406f857f5af3a4b7ab4b8f9cb8f047fb7830f8`;
2,769 bytes from release 3.

- **The ECU trims the idle's four fuel bytes by itself** from each
  cylinder's own roughness: a step from the smoothest to the roughest,
  standing, to 1,200 rpm, at most four steps from the image's own, what it
  learnt kept over the ignition.
- **Set B is the image's own four** (128 / 128 / 138 / 134).
- A request FIX that holds the image's four, and a SET with the engine
  running, standing at the idle alone.
- Against release 5: a CAN controller reset with the engine running no
  longer leaves a status of unknown content (the audit's A017.1).

## Release 5 — built 21/12/2026, never written

Release 4 with the audit's A016 answered: the trim's sums at even
addresses, the status held to its CRC, a request taken whole or not at all.
Held by the audit's A017; release 6 in its place.

## Release 4 — built 21/12/2026, never written

The first image with the trim. Held by the audit's A016 before the write:
its sums were words at odd addresses, which the processor does not promise
to read.

## Release 3 — written 21/12/2026

SHA-256 `d4e431f1562ec5cd3116720b605d5ca9d707d2b8f7ae3ea267dbeca4f1a585d9`;
272 bytes from release 2.

- **Less spark in warm intake air at 5,000 rpm and over**: nothing under
  9.75 °C, 5 steps of 0.75° at 25 °C, 8 from 40 °C. The original takes
  nothing off there, and the engine knocked about ten times a 10 s of full
  throttle from 30 °C. No knock on `103`'s pulls to 30 °C; warmer air was
  not reached there.
- **A third frame, 0x6B3**: the front probe at every conversion, 100 a
  second.

## Release 2 — written 20/12/2026

SHA-256 `bc6e786f5d9e75bbba36d2564566b33ec21dc22861e238fbe261bd5beb6209e2`;
124 bytes from release 1.

- The status 0x6B2 comes before the start again, every 160 ms. Set B was
  chosen and saved on it (`98`–`101`).

## Release 1 — written 20/12/2026, never driven

SHA-256 `8a09da68…`.

- **The idle's four fuel bytes chosen over CAN** before the start: for one
  key cycle (SET), for every later one (SAVE), or back to the image's
  (RESTORE); a status frame, 0x6B2, says which are in use and whose.
- *Fault*: the status went silent soon after the ignition came on.
  Release 2 the same night.
- Its forerunner `…-tel5`, the choice for one key cycle alone, was built
  the same day and never written.

---

## Before the numbers

### `cyl2860-…-wot4-tel4` — written 20/12/2026

**The fuel factor a map for each cylinder**, 27 bytes of new code: 130 /
128 / 136 / 134 at the idle. Until then the ECU had one map and a mask of
the cylinders it held for.

### `fuel34b-…-wot4-tel4` — written 19/12/2026

One byte of the second frame: the spark VCDS shows at a standing idle.

### `fuel34b-…-wot4-tel3` — written 19/12/2026

- **A second frame, 0x6B1**: the air, the plate, the spark, the idle
  regulator and the whole fault memory. A captured drive needs no VCDS
  since.
- **The fault memory cleared on a frame from the bus**, 0x6B8.
- The spark at 5,000 rpm on loads 130 and 140 back at the original's
  (`wot4`).

### `fuel34b-…-wot3-tel2` — written 18–19/12/2026

The frame 0x6B0 with the engine running too.

### `fuel34b-…-wot3-tel` — written 18/12/2026

**The first code of our own in the ECU**, 408 bytes: a frame of its own
figures, 0x6B0 — roughness, misfires and knock retard by cylinder, the
lambda loop, 032. *Fault*: it came with the engine stopped alone.

### `fuel34b-…-gate-wot3` — written 17/12/2026

The spark at 6,200 and 6,520 rpm capped at 29°, two steps back at 5,000:
one knock in 212 s of full throttle on `87`, none from 5,900 rpm.

### `fuel34b-…-gate-wot` — written 17/12/2026

- The fuel factor on 3 and 4 alone, 134.
- **Misfire detection counts the warm idle**: its load gate at 26 for 30
  and 32.
- **More spark at the top**: up to 3° at 4,600–6,520 rpm.

### `fuel134-adv8-swing6-throttle` — written 16/12/2026

- **The throttle model fitted to the throttle body of 2/10**: five columns
  read at the angles this body really has. The hesitation after an upshift
  fell from 36 of 130 reopenings to 2 of 33 with it.
- **A smaller swing of the lambda loop at the idle**, 6 / 20.

### `fuel134-adv8` — written 15/12/2026

`fuel134`'s fuel with the idle's spark 8 steps (6°) earlier; kept since.

### `fuel3`, `fuel13`, `fuel34`, `fuel134`, `fuel134b` — written 15/12/2026

The factory's per-cylinder fuel factor at the idle, tried on 3 alone (148),
on 1 and 3 (138), on 3 and 4 (138), on 1, 3 and 4 at 138 and at 134.

### `steep`, `idle860-z10` — written 14/12/2026

The idle's spark tilted about 780 rpm; then the idle at 860 rpm on the
spark of Stage Z 10. Neither kept.

### Stage Z and the spark series — written 12–14/12/2026

The idle's spark later by 4, 8 (the idle rows alone, then every row) and
10 steps of 0.75°, and earlier by 8.

### The original — 3/11/2026 and 12/12/2026

The factory calibration back in place of the 2018 remap, by the tuner; on
12/12 the same file written by the owner himself, his first write over OBD,
half an hour before Stage Z.
