# The ECU's own frames — designed anew (`…-tel9`)

**In release 10 (`README.md`, *The frames made anew and the tuning over
CAN*), in the car since 23/12/2026 and read on `120`–`130`; release 11 adds
`0x6B6`'s page 9; **release 12, written 25/12 and read on `133`–`135`,
puts the idle's two settings into the four bytes that were spare**; the
tools read them (`tools/busframes.py`), and `tools/firstlook.py` holds each
cell to where it stands with the engine stopped, before the first start.**
**Release 16 adds page 10, the converter's test, and has each cylinder's own
spark in four cells of the tuning's record** (*the owner*, 28/12/2026). **Release 19 adds page 11: the knock control's own decisions counted by cylinder, and where the camshaft's edge stands on the crank wheel, and page 12: the crank's teeth round each dead centre on the overrun's fuel cut, summed by cylinder. Release 20 adds page 13: how loud each decided knock was** (*the owner*, 30/12/2026). The images to release 9 send `0x6B0`, `0x6B1`,
`0x6B2` and `0x6B3` (`README.md`); this design keeps `0x6B2` and puts three
frames of its own in the others' place. The layout, the code and the reading
are one table, `m59bus.py`; `test_m59bus.py` holds this file to it.

## Why

*The owner*, 23/12/2026: the values sent twice are dropped and the fast copy
alone stays; **the ECU's raw cells, no arithmetic on the way**; clean frames
before compatibility, the converter and the display changed with them where
that needs it; the air as the sensor measures it.

- **Sent twice until now**: the lambda controller on two pages of `0x6B0`;
  the front probe on `0x6B0` every 40 ms beside `0x6B3`'s every conversion;
  `0x6B1`'s pages 0 and 4 alike.
- **The air was never sent.** `0x6B1`'s "air" is register `4E`, which the ECU
  reckons back from the load it settled on (`0x186A6`–`0x186BD`). The air
  mass meter's own is `CD6E`: the samples of a segment summed (register
  `20`, their number in `58`), their mean less `0x640`, times the meter's
  correction `CD72` (`0x0DC32`–`0x0DC90`). **It is of `4E`'s own size**, equal
  to it in a steady state (0.069 g/s a count), not twice it: `0x0DC57` halves
  the word that is stored, and the load is made of the one before. Read as
  twice until 23/12/2026, when `119` showed half the air. The load follows from it: `CD6E`
  × a constant ÷ the engine speed is `CD70`, filtered (`CA96`) and held under
  the cap (`CA92`) it is `CA90`, and the maps' `A6` is a hundredth of that.
  `0x6B4` sends `CD6E`, `0x6B6` the load the ECU used; the load before the
  cap is the air over the engine speed (`0x280`) and is not sent.
- **New identifiers**, so that a capture says by itself which layout it
  carries: an image of this design never sends `0x6B0`, `0x6B1`, `0x6B3`,
  and the tools go on reading the old captures as they are.

## The frames

| | when | what |
|---|---|---|
| `0x6B4` | every pass, 10 ms | the engine: the air, the plate, the spark, the front probe, the lambda controller |
| `0x6B5` | every pass, one cylinder each: 1, 2, 3, 4, 1 … (40 ms a cylinder) | roughness, misfires, knock retard, knock level, the fuel factor the injection took |
| `0x6B6` | every second pass, 20 ms, by pages: page 0 every 40 ms, pages 1 to 9 in turn between, 360 ms each (to release 10 pages 1 to 8, 320 ms; **from release 16 pages 1 to 10, 400 ms; from release 19 pages 1 to 12, 480 ms; from release 20 pages 1 to 13, 520 ms**) | the load, and everything slow: temperatures, adaptations, states, the fault memory, the tuning |
| `0x6B2` | every 160 ms, as before | the idle's four bytes, whose they are, the release |
| `0x6B8` | into the ECU | the requests: the clearing, the idle's four, **and the tuning's** (below) |

### How often each comes round

Where the program keeps its 10 ms. A page of 0x6B6 but page 0 comes every fourth pass, so
it comes round in 40 ms × the image's last page (`m59bus.page_ms()`): each page more slows
all the others.

| | to release 10 | 11 to 15 | 16 to 18 | 19 | from 20 |
|---|---|---|---|---|---|
| `0x6B4` | 10 ms | 10 ms | 10 ms | 10 ms | 10 ms |
| `0x6B5`, each cylinder | 40 ms | 40 ms | 40 ms | 40 ms | 40 ms |
| `0x6B2` | 160 ms | 160 ms | 160 ms | 160 ms | 160 ms |
| `0x6B6` page 0 | 40 ms | 40 ms | 40 ms | 40 ms | 40 ms |
| `0x6B6`, the last page | 8 | 9 | 10 | 12 | 13 |
| each page from 1 on | 320 ms | 360 ms | 400 ms | 480 ms | 520 ms |
| page 6: a fault's record, three parts | 0.96 s | 1.08 s | 1.20 s | 1.44 s | 1.56 s |
| page 6: a freeze frame, four parts (from release 14) | — | 1.44 s | 1.60 s | 1.92 s | 2.08 s |
| pages 7 and 8: the tuning's record, a half each | 320 ms | 360 ms | 400 ms | 480 ms | 520 ms |
| page 11: the knocks, each cylinder | — | — | — | 1.92 s | 2.08 s |
| page 12: the compression, each pair | — | — | — | 0.96 s | 1.04 s |
| page 13: how loud, two knocks | — | — | — | — | 520 ms |

- **Frames a second**: `0x6B4` 100, `0x6B5` 100, `0x6B6` 50, `0x6B2` 6, some 256 of ours
  beside the factory's 400 (`0x280`, `0x288`, `0x480`, `0x488`, one of each a pass).
- **At high engine speeds everything is slower**: from some 4,500 rpm a pass outlasts its
  10 ms, in the original too, and every frame and page with it — release 19 at full
  throttle 10.9 ms at 5,250 rpm and 12.0 at 6,150 (the original 10.2 and 11.3; at the desk,
  [`../README.md`](../README.md)'s table of what a release costs), a fifth slower at the top.
- **What was sent is not what was caught**: the adapter loses some of it
  (`tools/ecuframe.py CAPTURE` says how much by the frames' own counter).

**b0 of the three**: the low half is the ECU's burst counter, 0 to 15 — the
same number, the same pass, and the pass `0x280` went out in. The high half,
from bit 4: `0x6B4` the cylinder counter (2 bits), 1 while the misfire
detection does not count, 1 while the front lambda loop is closed; `0x6B5`
the evaluation's batch (3 bits), 1 once the crank wheel's band 1 is learnt;
`0x6B6` the page.

A word is low byte first. `p` is the cylinder's place in the firing order (1,
3, 4, 2: 0 to 3); `0x6B5` itself runs in the cylinders' own order, cylinder =
counter mod 4 + 1.

```
0x6B4  every pass
  b1-2  CD6E     maf            the air by the air mass meter: the mean of a segment's samples, corrected (0x0DC5A)
  b3    00B9     plate          the throttle plate (003.3)
  b4    007F     spark          the last cylinder's spark, its knock retard in it (003.4)
  b5    C816     front          the front probe (033.2): one conversion a pass
  b6-7  C802     lambda         the front lambda controller (033.1 its high byte)
0x6B5  a cylinder a pass
  b1-2  CBF0+2p  rough          the roughness (202), a signed word
  b3    CC06+2p  misf           the misfires counted, the low byte (015 / 016)
  b4    CDF7+2p  retard         the knock control's retard, 0.75 degCA a unit (020)
  b5-6  CDB4+2p  knock          the knock sensor's level (026)
  b7    048A+p   factor         the fuel factor the injection took, 128 = 1.0
0x6B6 page 0
  b1-2  CA90     load           the load the maps read, behind the filter and the cap: A6 is a hundredth of it
  b3-4  CA92     cap            the cap on the load
  b5    C817     rear           the rear probe (036.1)
  b6    007E     spark_all      the spark before the cylinder's own retard
  b7    C73E     spark_tune     the tuning's step in that spark, signed, 0.75 degCA a unit
0x6B6 page 1
  b1    C00D     altitude       the altitude factor (006.4)
  b2    009A     intake         the intake air (004.4, 006.3)
  b3    009C     supply         the ECU's supply (004.2)
  b4    C829     adapt_add      the additive adaptation (032.1), a signed byte
  b5    C825     adapt_mul      the multiplicative adaptation (032.2)
  b6    C86D     rear_term      the rear loop's integrator (037.3), a signed byte
  b7    005D     idle_set       the idle speed asked for (056.2)
0x6B6 page 2
  b1-2  CEA8     idle_reg       the idle regulator (055.2, 056.3), about 0x8000
  b3-4  C4CE     idle_learnt    the learnt idle air (055.3), about 0x8000
  b5    00C5     idle_c5        the idle's states: bits 6 and 0 are 055.4's
  b6    00C4     idle_c4        the idle's states: bit 1 is 055.4's
  b7    C74E     trial_kept     the idle's setting kept for every start, 128 + it; 0 none (m59try.py; 0 to release 11)
0x6B6 page 3
  b1    C804     loop_front     the front lambda loop's states (030.1)
  b2    C873     loop_rear      the rear loop's states (030.2)
  b3    D280     heat_front_on  the front heater's state: bit 0 is 041.2's
  b4    D288     heat_rear_on   the rear heater's state: bit 0 is 041.4's
  b5    C126     evap_state     the venting test's states (070.4 reads its bit 0)
  b6    C51D     ready          readiness (100.1)
  b7    C128     ready4         100.4's byte
0x6B6 page 4
  b1    D158     heat_front     the front probe's heater (041.1)
  b2    D159     heat_rear      the rear probe's heater (041.3)
  b3    D3A5     evap_duty      the tank's venting valve (070.1)
  b4    D224     evap_lambda    the lambda controller's move in the venting test (070.2), a signed byte
  b5-6  CD24     evap_flow      the venting's flow (070.3)
  b7    E8A9     cleared        the fault memory's clearings over CAN since the key
0x6B6 page 5
  b1-2  C12C     run_time       the ECU's running time, a count every six minutes
  b3-4  CD2A     since          100.3's word
  b5-6  CC18     misf_sum       014.3's own sum
  b7    C755     trial_left     what is left of the order's block, 2.56 s a unit (0 to release 11)
0x6B6 page 6  the fault memory
0x6B6 page 7
  b1    C730     tune0          the tuning's record
  b2    C731     tune1          the tuning's record
  b3    C732     tune2          the tuning's record
  b4    C733     tune3          the tuning's record
  b5    C734     tune4          the tuning's record
  b6    C735     tune5          the tuning's record
  b7    C736     tune6          the tuning's record
0x6B6 page 8
  b1    C737     tune7          the tuning's record, its other half
  b2    C738     tune8          the tuning's record, its other half
  b3    C739     tune9          the tuning's record, its other half
  b4    C73A     tune10         the tuning's record, its other half
  b5    C73B     tune11         the tuning's record, its other half
  b6    C73C     tune12         the tuning's record, its other half
  b7    C73D     tune13         the tuning's record, its other half
0x6B6 page 9
  b1    map      own1           the image's own idle byte for cylinder 1, from its fuel map
  b2    map      own3           for cylinder 3
  b3    map      own4           for cylinder 4
  b4    map      own2           for cylinder 2
  b5    E8A2     scan           the A/D scan's place as 0x6B4 took the front probe: a pointer's low byte, A2 + 4 an entry
  b6    E8A3     trial_now      the idle's setting in force: bits 1-0 the last tooth's gain, 2 the curves halved, 5-3 the injection's teeth, 6 (release 13 on) the front probe's threshold raised, 500 mV or with bit 2 550, the curves then not halved; bit 7 an order of two settings runs (0 to release 11)
  b7    E8A6     trial_block    4 x the order's block, from 0 -- or 4 x why the last one ended (0 to release 11)
0x6B6 page 10
  b1    C8C4     cat_mean       the converter's test: the mean of its evaluations so far (046.3), 256 = 1.0; over 115 (0.45) in driving the fault
  b2    D0AC     cat_temp       the converter's modelled temperature (046.2), 4 C a count from -48
  b3-4  C8F6     cat_count      the test's evaluations counted: from 25 to 2,500, where it reports
  b5    C8FC     cat_state      the test's states: bit 7 it is running
  b6    C8C5     cat_rear       the rear probe's amplitude as the test has it
  b7    C8C7     cat_model      and the model's: what a converter at the limit would let through
0x6B6 page 11
  b1    C6F1     knock_at       bits 1-0 the slot this page's counts are of, the firing order (cylinders 1, 3, 4, 2), the next each time the page comes; bits 7-2 the camshaft edge's place as the ECU has learnt it, degCA less 78 (108 at a reset, held to 78-138)
  b2    C6F2     knock_ref      the slot's knocks by the reference: the window's integral over the slot's reference times its threshold; a count that turns over
  b3    C6F3     knock_level    its knocks by the level outright (over 179), the reference's threshold not passed; turns over
  b4    C6FA     knock_put      the times a stored retard that is not nought was put back into it on entering a region; turns over
  b5-6  C6FE     knock_judged   the ignitions the knock control has judged, all four slots'; turns over
  b7    D3EB     cam_edge       the camshaft's edge on the crank wheel, half teeth behind the gap, 3 degCA a count
0x6B6 page 12
  b1    D611     teeth_at       bit 0 the pair this page's sums are of (0 cylinders 1 and 4, 1 cylinders 3 and 2: each pair passes its dead centres on the same teeth), the other each time the page comes; bit 1 the overrun's fuel cut stands
  b2-3  D600     teeth_first    the pair's first cylinder (1 or 3): the sum over its segments of the time the crank took for the 54 degCA from 18 behind its compression's dead centre less the 54 up to 18 before it, us; with the fuel cut at 1,280-2,559 rpm; turns over
  b4-5  D604     teeth_second   the same of the pair's second (4 or 2)
  b6    D608     teeth_first_n  the segments in the first's sum; turns over
  b7    D60A     teeth_second_n the segments in the second's
0x6B6 page 13
  b1    D619     heard_at0      a decided knock: its number since the boot in bits 7-2 (the low six), its slot in bits 1-0, the older of the two shown
  b2    D629     heard_loud0    how loud: the window's integral as the decision compares it, the older of the two shown
  b3    D639     heard_limit0   what it was held to: the slot's reference, in the same units, the older of the two shown
  b4    D619     heard_at1      a decided knock: its number since the boot in bits 7-2 (the low six), its slot in bits 1-0, the newer
  b5    D629     heard_loud1    how loud: the window's integral as the decision compares it, the newer
  b6    D639     heard_limit1   what it was held to: the slot's reference, in the same units, the newer
  b7    D617     heard_n        the knocks decided since the boot, all four slots'; turns over
```

**Page 0's b7 from release 17** (the code's version 7): the step the spark's own sum
last added, as before — **and 0x40 where it held a step earlier back on a retard at
6 °CA** (`m59tune.WITHHELD`; `README.md`, *Release 17*). The pass's own part takes
that as the guard's fall and puts the cell back to nought before it sends, so a frame
shows it only where the sum ran between the two; a reader takes it as nought, never as
64 steps (`tools/livepage.py` does).

**Page 6, the fault memory**, is `0x6B1`'s page 5 as it was: b1 the records,
b2 which record and which part of it, the part's cells; the code looked up in
the ECU's own table — the one value here that is not a cell. A record is
three parts, 1.08 s (0.96 s to release 10, 1.2 s from release 16, 1.44 s from release 19).

**From release 14 the page shows the ECU's freeze frames as well** (*the owner*,
27/12/2026: the conditions at a fault into a frame; `README.md`, *The conditions at a
fault*, *Release 14*) — behind the last record's third part, before the first record
comes again, **a fourth kind of part**, bits 7–6 of b2 both set:

```
  b1        the records, as on every fault page
  b2        C0 | slot x 4 + chunk        slot 0-9, chunk 0-3
  chunk 0   b3-b7 = the slot's bytes 0-4      the entry, its kind, the fuel system's state, the air's low byte
  chunk 1   b3-b7 = bytes 5-9                 the air's high byte, the coolant, the lambda controller, 032.2, a second bank's
  chunk 2   b3-b7 = bytes 10-14               a second bank's, the entry's attributes, the engine speed (a word), the road speed
  chunk 3   b3 = byte 15 (the slot's place, bit 7 once confirmed), b4 = the slots held (C0E6),
            b5 = the trim's windows thrown away since the start (E8F4), b6-b7 = 0
```

A slot is four pages, 1.44 s (1.6 s from release 16, 1.92 s from release 19); each of the slots the ECU holds (`C0E6`, ten at the
most) is shown, in the table's order, a confirmed misfire's first. **No slot is shown
with no record in the list** (the empty page is the only one then), nor while `C0E6`
reads over ten, as the cleared table's `FF` does. **The empty page's b4** (b2 = `FF`,
b3 the clearings) **carries the trim's thrown windows too** — and between them the
count is on the bus with an empty memory or with a slot shown; **with a record in the
list and no slot it is nowhere** (*corrected 27/12*, the audit's A023.4: this said
"whatever the fault memory holds"), and `ecuframe.Freeze` says so, never nought. **One
round** is 0.36 s × (3 a record + 4 a slot): 2.5 s with one of each, 25 s with ten
(from release 16 0.4 s ×: 2.8 s and 28 s; from release 19 0.48 s ×: 3.4 s and 34 s); a
slot is taken when two showings of its whole sixteen bytes agree. A reader of an older release sees parts it does not
know and passes them by: `ecuframe.py` reads parts 0 to 2 for the list, and the
converter takes a page only where b2 is the record it waits for (canfuel's
`decode.c`). `ecuframe.py --faults` puts each slot read twice alike into words.

**Page 7 and 8, the tuning's record**, fourteen bytes as they stand in the
kept RAM: `m59tune.py` (its docstring has them, `read()` reads them). **From
release 16 four of its 22 cells are each cylinder's own spark at full
throttle** — cells 11, 14, 17 and 20, cylinders 1, 2, 3, 4, 0.75 °CA a step, −8
to +7 (`cyl 1` to `cyl 4`; `README.md`, *Release 16*). To release 15 they were
the fuel factor at full throttle to 3,000 rpm, which no recipe and no request
ever moved. **From release 21 cell 12 is the dashpot's pace** (`pace`, 0 to 2;
`README.md`, *The dashpot's pace over CAN*), to release 20 the fuel at full throttle from 4,000 rpm of cylinder 1,
and cells 15, 18 and 21 act on nothing. **On every capture before release 16 those four are nought**, and a
reader that does not know them reads nought as before. The record's size, its
pages and its CRC are as they were.

**Page 10, from release 16** (*the owner*, 28/12/2026, after P0422 on release
15's first drive; `README.md`, *The converter's diagnosis*): the cells of the
ECU's own test of the catalytic converter, read and sent — no rule of the
test is touched.

- **`cat_mean`**: the mean of the test's evaluations so far (VCDS 046.3),
  256 = 1.0. **Over 115, 0.45, as the count reaches its end, the ECU files
  P0422** (0.55 under VCDS's 046).
- **`cat_count`**: the evaluations counted, from 25 at each start to 2,500,
  where the test reports once a trip (`C126` bit 7, page 3's `evap_state`).
- **`cat_state`**: bit 7 set while the test is running — the engine inside
  its window (1,720 to 3,200 rpm at a middle load, on the loop, the model
  steady).
- **`cat_temp`**: the converter's temperature by the ECU's model (046.2), 4 °C
  a count from −48 °C; the test wants 100, a modelled 352 °C.
- **`cat_rear`**, **`cat_model`**: the two amplitudes an evaluation is made
  of — the rear probe's, and what a converter at the limit would let through
  by the model. An evaluation is the first less the second plus 133.

`tools/catscan.py` reads them; a release to 15 sends no page 10.

**Page 11, from release 19** (the code's version 9; `README.md`, *The knock
control's decisions counted*, *The camshaft's edge on the crank wheel*):

- **`knock_at`**: bits 1–0 the slot whose counts this frame carries — the
  firing order, cylinders 1, 3, 4, 2 —, the next slot each time the page
  comes, so each cylinder's every 1.92 s; bits 7–2 the place the ECU has
  learnt for the camshaft's edge, °CA less 78 (`C4EC`'s high byte: 108 at a
  reset, held to 78–138).
- **`knock_ref`**, **`knock_level`**: the slot's knocks as the ECU decided
  them (`0x0F817`–`0x0F828`) — by the window's integral over the slot's
  reference times its threshold, or, that not passed, by the level over 179
  outright.
- **`knock_put`**: the times a stored retard that is not nought was put
  into the slot on entering a region (`0x2194E`).
- **`knock_judged`**: every ignition the knock control judged, the four
  slots together — the rate's denominator.
- **`cam_edge`**: the camshaft sender's edge on the crank wheel, half teeth
  behind the gap (`D3EB`), 3 °CA a count; 35, seldom 36, less the half turns on the car (`166`: 105 °CA, the factory's nominal 108).

**The counts turn over and are never set** (bytes at 256, the word at
65,536; kept RAM, `C6F1`–`C6FF`): a reader takes the difference from one
frame of a slot to the next. They are the ECU's decisions, not the engine's
knocks. `tools/ecuframe.py --knocks` prints them beside its own reading of
the retards; a release to 18 sends no page 11.

**Page 12, from release 19** (the code's version 9 as built anew, was
`docs/proposals.md` C82; `README.md`, *The crank's teeth on the fuel cut*):
a relative compression, read where nothing burns.

- **`teeth_at`**: bit 0 the pair this frame's sums are of — 0 cylinders 1
  and 4, 1 cylinders 3 and 2, the other each time the page comes, so each
  pair's every 0.96 s; bit 1 set while the overrun's fuel cut stands.
- **`teeth_first`**, **`teeth_second`**: for the pair's first cylinder (1 or
  3) and its second (4 or 2) the sum, over its segments, of the time the
  crank took for the 54 °CA from 18 behind the compression's dead centre
  less the 54 up to 18 before it, in µs, signed — what the cylinder did not
  give back of what its compression took.
- **`teeth_first_n`**, **`teeth_second_n`**: the segments in each sum.

**A segment is added only while the fuel cut's own flag stands** (register
`98` bit 0), from 0.3 s behind its coming, at 1,280 to 2,559 rpm — never
with fuel, at the idle or under load. **The two of a pair pass their dead
centres on the same teeth of the wheel**, so the wheel's own unevenness and
the car's slowing fall out of their difference; cylinders of different pairs
are not comparable. The sums turn over (the words at 65,536, the counts at
256; RAM cleared at every start, `D600`–`D615`): a reader takes the
difference from one frame of a pair to the next. `tools/teethscan.py` reads
them; a release to 18 sends no page 12.

**Page 13, from release 20** (the code's version 10; *the owner*, 30/12/2026, was
`docs/proposals.md` C88; `README.md`, *How loud each decided knock was*): the last knocks
the ECU decided, two a page.

- **`heard_at`**: bits 7–2 the knock's number since the boot, its low six bits; bits 1–0
  its slot (cylinders 1, 3, 4, 2).
- **`heard_loud`**, **`heard_limit`**: the window's integral as the decision compares it and
  what it was held to. **`loud` over `limit` is by how much it passed**; `loud` at the limit
  or under it is a knock by the level outright.
- **`heard_n`**: all the knocks decided since the boot; turns over at 256.

The ECU keeps the last sixteen, all nought at every start, and the page goes on from where
it was: the next two, or with one new it and the one before, or with none the last two
again. `m59bus.heard()` takes a page apart, `tools/ecuframe.py --knocks` prints a line a run
of one cylinder's. A release to 19 sends no page 13.

**Page 9, from release 11** (*the owner*, 24/12/2026): what the image itself
says, whatever was saved in the ECU or trimmed by it since.

- **`own1`–`own4`**: the idle's four as this image's maps have them, read from
  the maps on every page. `0x6B2` says what the ECU feeds *now*; the
  difference of the two is how far the trim, a FIX or a request stands from
  the image, and **the converter counts `CylConfig` from these four from its
  7.3 on: 5555 is the image's own, in every image from release 11**. A
  release to 10 sends no page 9 and the converter keeps the four of set B,
  128 / 128 / 138 / 134, for it.
- **`scan`**: the A/D scan converts a channel a millisecond and comes to
  the front probe on every tenth; where it stands as `0x6B4` takes the
  probe says how old that sample is (`m59bus.scan_age()`, 0 to 9 ms). `0x6B3` carried it to release 9; without it `120`–`130`'s probe
  has no age.

**The idle's setting, from release 12** (`m59try.py`; `README.md`, *The
idle's settings, tried against each other*): the four bytes to release 11 sent
as 0. While nothing is asked of release 12 the first is 1, `tooth48`, which
it runs by itself, and the other three 0. A converter to 8.0 reads none of
the four; **from its 9.0 it reads `trial_now`** (bits 1–0 are Learn's last digit,
bit 7 holds its STAND back) and page 7's `b2`, the number of the record's last
request, which its own has to follow.

- **`trial_now`**, page 9: bits 5–0 the setting in force, 0 to 63 (0 is
  release 11's idle); **from release 13 bits 6–0, 0 to 127** — bit 6 is the
  front probe's threshold raised while the car stands at the idle, to 500 mV
  or, with bit 2, to 550 (`m59try.rich()`; bit 2 then no longer halves the
  curves); bit 7 set while an order of two settings runs. **Release 13 runs
  49 by itself**, `tooth48+early30`: the last tooth and the injection's end
  thirty teeth earlier.
- **`trial_block`**, page 9, a multiple of 4: with an order running four times
  the block that runs, from 0; with none, four times why the last one ended —
  0 none since the key, 1 it went through, 2 a request ended it, 3 the car
  left the standing idle, 4 a cell of it was not whole.
- **`trial_left`**, page 5: with an order running how much of its block is
  left, in 2.56 s.
- **`trial_kept`**, page 2: the setting kept for every later start, with bit
  7 on it — `80` is release 11's idle, asked for and kept; `00` is nothing
  kept: the image's own runs.

A page comes every 360 ms (400 ms from release 16, 480 ms on release 19, 520 ms from release 20), and a block's number and
its setting stand on one page: a switch is known to 0.36 s (0.4 s, 0.48 s).
`m59try.read()` reads the four.

## What it costs and what is lost

- **The code**: 206 bytes in bank 6 and 1,460 in bank 8 (release 11, with page 9: 211
  and 1,471, and 47 that read the own four) for 0x6B0's, 0x6B1's
  and 0x6B3's 2,595. A pass of the running engine takes some 210 instructions
  in the mean (146 to 610) where `…-tel8`'s takes 148 (123 to 375), `0x6B2` and
  the trim in both (*at the desk*; what that is in time is read on the first
  capture, `tools/bursttime.py`).
- **The adapter's misses.** On `115` the USBtin caught 94 % of `0x6B0` and
  `0x6B3` and **75 % of `0x6B1`**, which went out right behind `0x6B0`.
  Now `0x6B4` leaves at the pass's start and `0x6B5` and `0x6B6` later in
  it, one behind the other: the larger loss is left on the slow frame
  (*expected, not measured*). A lost `0x6B4` is one probe sample lost;
  `0x6B3` carried six, two of them again in the frame after.
- **The slow cells** come every 360 ms (320 ms in release 10, 400 ms from release 16, 480 ms on release 19, 520 ms from release 20) where some came every 80.

## The requests of the tuning, on `0x6B8`

b0 `54` ("T"; the idle's four have "F", the clearing "C"), b1 what, b2–b5 its
bytes, b6 a number other than the last one's, b7 the CRC-8 over the seven.

| b1 | | b2 | b3 |
|---|---|---|---|
| `71` CELL | one cell to a step | the cell, 0–21 | the step, signed, at most one from where it stands |
| `72` LOAD | a numbered set from the flash into the correction | the set | 0 |
| `73` KEEP | the correction as it stands, for every later start | 0 | 0 |
| `74` TRY | from release 12: two of the idle's settings against each other. b4 the block's length in 2.56 s, 1–255; b5 the blocks, even, 2–64. Four noughts end the order that runs | setting A, 0–63 | setting B, 0–63 |
| `75` STAND | from release 12: one setting for this and every later start, 0 release 11's idle, kept like any other; ends an order. b4, b5 0 | the setting | 0 |
| `76` RESTORE | from release 13: the kept setting dropped — the image's own for this and every later start, whichever that image's is; ends an order. b4, b5 0; release 12 refuses it | 0 | 0 |

Taken before the start, or with the engine running while the car stands at
the idle (an order, TRY, with the engine running alone); refused otherwise,
and the record's b0 bit 2 says so. **`tools/ecutune.py`
sends one**, on the owner's word alone, each time, as every write to the bus;
the converter from its 9.0 a STAND of 0 or 1, on his three pulls of the parking
brake, **and from its 9.1 a STAND of 0 or a RESTORE** — release 12 alone still
asked for its own by a STAND of 1 — so that it names no image's setting
(canfuel's `frames.md`, *0x6B8*).
