# ecu — the car's engine ECU, not the canfuel firmware

**Nothing here touches the converter.** This folder is about the car's own
engine control unit: Bosch Motronic M5.9.2, VW `06A 906 018 EJ`, hardware
`0 261 206 327`, software `1037352075`, an AM29F200 flash of 256 KB. It
exists for the ECU's image changes: first **Stage Z**, the idle's ignition
taken later so that the idle governor holds 780 rpm on more air, then the
**shaped images** — the idle-speed curves, the per-cylinder fuel factor,
the lambda swing, the throttle model and full throttle
(`docs/engine-health/idle-log.md`, 12–19/12) — and since 18/12 **code of our
own**: the ECU's figures on the bus, requests over CAN, the idle's trim.
**What is in the car now, and what each image changed, is
[`changelog.md`](changelog.md)**; the sections below stand in the order the
work was done, each written as of its day.

**No image ever enters the repository** — not the original, not the remap,
not a Stage Z image (VW/Bosch software; the repository is public).
`.gitignore` refuses `*.bin` here, and the desk's side file anywhere
(*The gate before a write*). The original and the 2018 remap are in
the owner's private artifact *Beetle AQY ECU flashes*; the Stage Z images
are in the private artifact *Beetle AQY Stage Z flash*. Each carries its
SHA-256; every image is checked against it before use.

| file | what |
| --- | --- |
| `m59img.py` | reads an image: ident, checksums, every table, one table, a comparison; builds Stage Z and the shaped images and verifies them |
| `cylfuel.py` | the fuel factor, a map for each cylinder: shows each cylinder's factor, holds the 27 bytes of code that give each its own map and runs them at the desk, fits what the warm stops have answered and reads a set of bytes ahead on it, makes a recipe from bytes named by cylinder (*A factor for each cylinder*, below), and replays a trim of the idle's four bytes by the ECU's own roughness (`trim`; *The idle's bytes trimmed by the ECU*); `cyl_recipes.json` holds what it stored |
| [`changelog.md`](changelog.md) | **the release notes**: every image written or built, newest first, what changed in each, its SHA-256 and the day it went into the car |
| `sparkmap.py` | the main spark map: shows it by engine speed and load, the spark along the full-throttle line, and makes a recipe from cells named that way (*The main spark map*, below); and the intake air's, the released pedal's, the overrun's fuel cut and the load's cap, each with a view of its own (`air`, `closed`, `cut`, `cap`); `spark_recipes.json`, when a recipe has been stored, holds what it made |
| `flash_m59.py` | drives NefMoto's `ecuflash.exe` on the laptop: `check`, `read`, `probe`, `write`, each guarded and logged; at a `write` and a `probe` the ECU's own count of its flash writes, where the tool logs it (*The count of writes*) |
| `ecuflash-ident-answers.patch` | the change to NefMoto's source that logs the ECU's answers to the write's three ident requests, the count among them; GPL-3.0 as that source, built on the laptop alone |
| `ecuflash-connect-retries.patch`, [`ecuflash-build.md`](ecuflash-build.md) | the connect's ten tries and 3 s between them; **how the ecuflash in use is built on a new laptop**, NefMoto's commit and both patches |
| `m96dis.py` | a small MCS-96 disassembler: a listing of any range of an image, or every instruction that names an address (`--xref`); reads only |
| `lambdasim.py` | the front lambda controller's update as the listing reads, against a pure delay: what a step of the bias is worth; holds no ECU code and reads no image |
| `m59tel.py` | the ECU's own frame, 0x6B0: its layout (the one description every reader works from), the source of the 404 bytes that make the ECU send it, and their desk checks; holds no ECU code |
| `m59bus.py`, [`frames.md`](frames.md) | **the frames designed anew**, 0x6B4, 0x6B5 and 0x6B6 in the place of 0x6B0, 0x6B1 and 0x6B3 (`…-tel9`; *the owner*, 23/12/2026): the layout, the code, the reading, the desk checks; `--freeze` keeps the code by version in `tel9_code.json`, which the images are built from |
| `m59tune.py` | **the spark and the fuel off the idle moved over CAN** (`…-tel9`; *The correction, its cells and its limits*, below): the correction's record, the requests, the code beside the maps, the same rules in Python, the desk checks; **`recipe`** builds an image with it (`tune_recipes.json`), **`image`** runs the checks on that very image |
| `m59try.py` | **the idle's settings, tried against each other** (`…-tel9` from release 12 on, written 25/12; its section below): the crank's last tooth in the idle's timed spark, the injection's end, the curves halved, the order of blocks, the coils' interrupt mended, **and from release 13 the front probe's threshold raised at the idle**; the same rules in Python and the desk's checks; holds no ECU code |
| `m96cpu.py`, `m59ecu.py` | **the whole ECU at the desk** (*The whole ECU at the desk*, below; *the owner*, 23/12/2026): the processor, every instruction with its interrupts and their transfers by the PTS; and the board round it — the banks, the RAM, the timers and compare channels, the crank wheel, the sensors, the CAN controller, the watchdog. An image runs on it from its reset as it is |
| `preflash.py` | **the gate before a write**: 83 checks of an image on that ECU at the car's pace (format 22), its verdict kept by SHA-256 in `preflash.json` with what the image costs the ECU; `flash_m59.py write` refuses an image without a passed one |
| `m59shift.py` | **an upshift at every moment** (*An upshift at every moment*, below; 28/12/2026): the gate's upshift begun at a hundred moments of a second, the original beside, the altitude factor the throttle model reads at its reset value and learnt — at which the ECU takes the model's load in the meter's place and for how long; the owner's images and side file, read only |
| `m59replay.py` | **the ECU at the desk driven by a recording** (*The ECU at the desk driven by a recording*, below; 28/12/2026): a stretch of a `-tel9` capture put on the board every 10 ms — speed, air, plate, idle switch, both probes, intake air — and the desk's own frames set beside the car's: the load, the cap, the spark, the lambda controller; `--phases N` the stretch at N moments of the air mass meter's diagnosis; the owner's image and side file, read only |
| `budgets.py` | **what an image costs the ECU**, beside the original: the table in the repository's README — flash, RAM, processor, bus — from the gate's verdicts; `--write` puts it there, and `test_budgets.py` is red until a new release's figures stand in it (*What an image costs*, below) |
| `writewatch.py` | follows a write's output at the car: its progress every 5 %, every error, the verdict |
| `tel_releases.json` | each release's recipe, commit and SHA-256, held to `changelog.md` by its test |
| `m96asm.py` | what `m59tel.py` and `cylfuel.py`'s loop are written with: an assembler for the MCS-96 instruction forms they use, and an interpreter of them — and of what the ECU's own map lookup is written in — for the desk checks |
| `test_m59img.py`, `test_sparkmap.py`, `test_cylfuel.py`, `test_flash_m59.py`, `test_m96dis.py`, `test_lambdasim.py`, `test_m59tel.py`, `test_m59bus.py`, `test_m59tune.py`, `test_m59try.py`, `test_m96cpu.py`, `test_m59ecu.py`, `test_preflash.py`, `test_budgets.py`, `test_tel_releases.py`, `test_writewatch.py` | the tests, on a synthetic image, a fake `ecuflash`, hand-built instruction bytes, the controller's model and the frame's code run at the desk (CI runs them) |

## The tables — read off the image, no definition behind them

There is no public map definition for the 2.0 8v on M5.9.2 (NefMoto's
thread on the 06A906018AB, 2024). Every table in this image is its axes —
a type byte, a count, the increments — then its data, so the tables walk
out of the image by their own structure (`m59img.py tables`). What a table
*is* is inferred from its shape and from VCDS readings, and marked so.

- **How an axis is stored** (*measured*, 14/12; until then every axis
  here was read as the running sum of its bytes, which names each row one
  place and a constant off): the bytes after the count are steps, and
  **the last one only fills the sum up towards 256** — the first point is
  256 less the sum of them all, each next point one step on. Three
  readings that do not lean on each other:
  - **`70`** (`stagez-8-idle.bin`: every row of both tables lowered 8
    steps, 6°, but the first two). 003's advance at a closed throttle,
    against the original's at the same engine speed: **0.0° at 760 rpm,
    −1.2° at 800, −6° over 1,000–1,300** (748, 599 and about 30 samples;
    the original 3,800 and 2,100). The first two rows are 600 and 760
    rpm, the third 960: the idle sits just above the second. Read as
    running sums they were 160 and 360 rpm, and the warm idle would have
    moved by the whole 6°.
  - **The idle speed against the coolant** (every log with 001 and 003,
    a closed throttle): 805 rpm at 40–50 °C, 806, 798, 795 at 70–80 °C,
    781 warm. The curve at `0x0A283` gives 805, 798, 792, 786 and 780
    read this way, 864 to 814 and 801 as running sums.
  - **The figures it gives are a calibrator's**: the idle speed curve's
    points fall on −30, 0, 20 and 85 °C (0.75 °C a unit, −48), the three
    ignition maps share 1,000 … 6,200 and 6,520 rpm where the sums gave
    280, 680, 1,080 … and a last row at 9,520.
  The full-throttle fit that gave 40 rpm a unit and 0.75° a step (the
  owner's artifact *Beetle AQY remap diff*) does not tell the two
  readings apart (the same error either way), so both scales stand; that
  artifact's row and column figures are the running sums, one place off.
- **The idle speed target**: four identical curves from `0x0A283`, on axis
  type 155 (the coolant: −30 / 0 / 20 / 85 °C), 117 / 95 / 82 / 78 —
  1,170 rpm at −30 °C, 950 at 0 °C, 820 at 20 °C and **780 warm**, at
  10 rpm a unit; the idle read in the logs follows it (above). Not
  changed.
- **The idle's ignition, `0x0B850`** (data at `0x0B85F`, 7 × 4): rows on
  the rpm axis (type 164, 40 rpm a unit) at 600 / 760 / 960 / 1,280 /
  1,800 / 3,000 / 4,000 rpm, columns on load (type 166) at 22 / 30 / 36 /
  44. 39 up to 1,280 rpm, more above (43–58: 7 to 18° at 1,800–4,000
  rpm). 39 is 4.25° BTDC on the scale fitted to VCDS 003 (0.75° a step,
  −25°), and 003 reads a median 3.8° at the warm stop. **This is the
  table the warm standing idle runs on** (`70`, above: the step in the
  advance falls at 760 rpm, this table's second row; the other's is at
  720 and would have given −1.1 to −1.4° at 760–780 rpm), **and the
  closed throttle above it**: the original's advance there holds 4.5° to
  1,400 rpm and climbs to 6–9° by 1,500–1,700, this table's shape. Its
  rows reach 4,000 rpm at a low load — the closed throttle from the idle
  up through the overrun.
- **Its twin, `0x0B87B`** (data at `0x0B88A`, 7 × 4): rows at 600 / 720 /
  960 / 1,280 / 1,360 / 1,520 / 1,600 rpm, columns at load 40 / 58 / 74 /
  90. 39 up to 1,280 rpm, less above — at the lowest load down to 24 and
  21 (−7 and −9.25°) at 1,520 and 1,600 rpm. **When it runs is not
  known**: not at the warm standing idle, not with the A/C on at it
  (`docs/engine-health/evidence.md` S1, *`75`, the idle at 860 rpm, read*:
  the A/C took 2–3° off on `steep.bin` and on `idle860-z10.bin` alike,
  where `0x0B87B` stood 7.5° apart) and not at a closed throttle over
  1,300–1,700 rpm (above). Its axes are an engine near the idle's
  speed on about twice the idle's charge, with the spark taken away
  hard once the speed passes 1,300 rpm — the run-up after a start, a
  cold fast idle or the idle under a load would each look like that
  (*reasoned*); on the original the two tables hold the same 39 wherever
  the recordings reach, so none of them tells. Stage Z changes both;
  an image that changed one alone would say (canfuel's
  [`9eff23b:docs/engine-health/roi-plan.md`](https://github.com/PoJD/canfuel/blob/9eff23b/docs/engine-health/roi-plan.md),
  *Stage Z*). **Where the code chooses between them** (an independent
  review's disassembly, 14/12/2026; the bytes checked in the original
  image): a pointer list at `0x899C` holds `0xB850` then `0xB87B`
  (`50 B8 7B B8`), reached as `0x855A` + `0x0442` / `0x0444`. At
  `0x21042` the code reads `32 FF 11`, a jump on bit 2 of register
  `0xFF` (Intel MCS-96 `JBC`): with the bit set it loads `#0x0442`
  (`0x0B850`), with it clear it jumps to `0x21056` and loads `#0x0444`
  (`0x0B87B`). What sets that bit is *not known*; the review traced it
  to a state byte at `0xD409` and did not name it.
- **The per-cylinder fuel factor** (an independent review found it,
  14/12/2026; the code read again here in the original, every byte
  below checked): `0x1F0B1`–`0x1F0CF` loads the mask byte at **`0x06D8C`
  (`05`)** (`LDB FC, 008C[R24]`, R24 = `0x6D00` from `0x0033F`), shifts
  it and for i = 3 … 0 stores at `0x048A`+i either the factor or `0x80`
  (1.0) by bit i. **Bit i is the i-th cylinder in firing order** (1, 3,
  4, 2): the output selectors at `0x007D6` (`01 04 08 02`) and the
  injector test's codes E1–E4 at `0x00654` give the same order. So the
  original's `05` gives the factor to **cylinders 1 and 4**, the
  ends. The factor comes from the map **`0x092CC`** (rpm axis 800 /
  1,000 / 1,480 / 2,000 / 3,000 / 4,000, eight load columns 36–130 on
  axis type 166, data at `0x092DE`; 128 = 1.0: 130 / 129 at 800 rpm,
  up to 133 at 1,480–2,000) times a coolant curve `0x092C0`, all 128
  — **the product's half doubled, so an even byte alone reaches a
  cylinder** (*A factor for each cylinder*, below).
  At `0xEA6C` (and `0xE97E`, `0xEBBE`) each cylinder's value is
  multiplied by its factor unless it is `0x80`. **The map is held
  beyond its last row and column** — 132 (3.1 %) at 4,000 rpm and
  load 110–130 — so the mask reaches full load as well, if the path
  runs there (the audit's A011.3; `docs/engine-health/plan.md` at 27bb6c3, *The
  spark at the top*, *Cylinder 1 at full load*). **It runs only** with
  bit 6 of register `0x7B` set and bit 2 of `0x88` clear (`0x1F08A`):
  the camshaft's phase known and the start over (*A factor for each
  cylinder*, *The gate*, read 22/12) — **so at every load, full
  throttle with it**. **It runs at the warm idle** — `fuel3`
  took cylinder 3 from about −11 % of a stroke's work to +12.5 % (`76`;
  `docs/engine-health/cylinder-fuel.csv`); whether at full throttle was
  *not known* until the gate's bits were read. `fuel3` (`m59img.py`, `--recipe fuel3`) is the
  mask `02` and the 800 and 1,000 rpm rows at 148
  (`docs/engine-health/plan.md` at 27bb6c3, *`fuel3`*).
- **The processor** is of the Intel MCS-96 (80C196) family: the
  instructions, their lengths, the jumps and the register names NefMoto
  uses (`RWF4`, below) are that family's (the same review, checked on
  the bytes above). The exact part is *not known*; its timer, internal
  RAM and one-time memory are the 8xC196 KR / NT group's (*The ECU's own
  figures on the bus*, *general*).
- **The checksum**: a 16-bit byte sum, big-endian at `0xBF00`, over
  `0x200`–`0xBEFF` less `0x400`–`0x4FF`, `0x1B00`–`0x1BFF` and
  `0x1F00`–`0x201F`, plus `0xC000`–`0x3BFFF` — NefMoto's
  `FirstWakeFlash.cs` (`M38M59ByteSum`). It reproduces this image's stored
  `0xA808` with the hole ending at `0x2020` and not at `0x2000`. The hole's
  end is not guessed: NefMoto finds it in the ECU's own code (`M38M59HoleEnd`:
  a compare with `#0x1F00`, then `ADD RWF4,#0x120`), at `0x2F261`/`0x2F269`
  in this image — the ECU's own checksum routine, most likely.
- **What ECUFlasher sends** (`PrepareImage`): `0x000`–`0x1FF` and
  `0x400`–`0x4FF` filled with `0xFF`, then the `0xBF00` word rewritten from
  that sum — always, unasked. **For the original and both Stage Z images
  the prepared image equals the file byte for byte** (`m59img.py info`,
  *NefMoto*; `verify` refuses an image for which it would not).
- **The 2018 remap balanced its change** in the erased block
  `0xBD00`–`0xBE00` (257 bytes of `0xFF` written lower), keeping the
  16-bit sum of every byte: its sum differs from the original's by exactly
  −65,536. Stage Z does the same in the same block, so every sum over any
  range holding both stays as it was.

## Stage Z — what `m59img.py stagez` does

1. Refuses anything but the original (SHA-256).
2. Lowers **every cell** of `0x0B850` up to 1,280 rpm (its first four
   rows) and of `0x0B87B` up to 1,520 rpm (its first six) by `--steps`
   (0.75° each): the shape kept, so the spark above the target never
   exceeds the spark at it.
3. Takes `65,536 − removed` out of the `0xFF` block, keeping the sum.
4. Runs `verify`: same size and ident, the whole-image and the
   `0x0000`–`0xBFFF` sums unchanged, `0xBF00` matching and unchanged, no
   byte changed outside the two tables and the block, no NefMoto marker,
   NefMoto's preparation leaving it unchanged, and the file equal to a
   fresh Stage Z at the same steps. A failing image is not written, and
   `flash_m59.py` will not send it.

The idle target stays 780. **Why more air follows** (*reasoned*): the
cell is the spark's base at idle, 4.25° before top dead centre — already
far later than the spark that would give the most torque, on purpose, so
that the ECU can catch a dip by advancing the spark within one firing
while the air would take a fraction of a second. Stage Z sets the base
later still (4 steps: 1.25° BTDC; 8 steps: 1.75° after TDC), so each
charge gives less torque; the engine would slow, and the idle governor
opens the throttle until 780 rpm holds again — on more air, with the fuel
following at λ = 1. **Read on VCDS 003 at the warm stop**: the advance
lower by about steps × 0.75°, the air mass higher; 055's idle learning
higher. Neither moving means the other table, or none of them, runs the
idle. **Read 12/12 at 4 steps** (`67`; `docs/engine-health/idle-log.md`):
the advance 3.5 → 0.4°, as reckoned; the charge about 4 % higher (the
air 3.07 → 3.18 g/s and the fuel 1.10 → 1.14 l/h, each 3.8 %; 055's
learnt air −1.04 → −0.98 g/s), b7 2 % lower — at 4° before top dead
centre three degrees cost few per cent of a charge's work, so the
charge grows by little (*reasoned*); 8 steps later, fitted to it, 7–11
% (`docs/engine-health/evidence.md` S1, *What Stage Z 4 changed,
measured*).

**What else it touches**: rows are interpolated, so above the last row
lowered the change fades out towards the next row — `0x0B850` from
1,280 to 1,800 rpm, `0x0B87B` from 1,520 to 1,600 — and **above 1,800
rpm nothing is changed**: the overrun keeps the original's spark. **The
owner wanted the change only up to about 1,500 rpm**, the cold idle's
range (11/12): at a closed throttle 1,500 rpm keeps 58 % of the steps
and 1,800 none, so the images as built nearly are that (until 14/12
this said the change reached 3,000 rpm and beyond, on the axes as they
were read then). The cold idle's own late spark (003 −5 to −12° at
880–920 rpm in the seconds after a start at 22–27 °C, the original and
Stage Z alike) is not these tables' 39: something else takes it there. The 8-step image of 11/12 (every
row) is the one written as `ecu3c` on 13/12, after the idle-only one
had missed the idle (*Which rows the idle runs on*, below).

## The opposite direction — `stagez --advance`

**Asked by the owner** (12/12, after `67`): the same 40 cells **raised**
by `--steps` instead, the idle's base spark earlier — 4 steps: 4.25° →
7.25° BTDC. `m59img.py stagez ORIG OUT --steps 4 --advance` and `verify
... --steps 4 --advance`; `flash_m59.py write ... --steps 4 --advance`
refuses a lowered image and the other way round. **The sum**: the cells
add 160, so the `0xFF` block gives exactly 160 back (one byte, `0x0BD00`
`0xFF` → `0x5F`) rather than 65,536 less a removal. **The shape**: in
`0x0B87B` the row above the last one raised still carries less spark
(1,600 rpm: 21/35/34/33 against the 1,520-rpm row's 28/40/39/38 at 4
steps); in `0x0B850` the 1,280-rpm row meets the 1,800-rpm row's first
cell, 43, so that column is flat between them.

**The series was planned on 12/12 as idle rows only** (`--idle-only`,
both tools): the first two rows of each table stay the original's — a
decision, `67` having cranked 1,120 ms against 672 on `66`, taken on
the axes as they were read then (120/160 and 360 rpm, "the cranking
rows"); they are 600 and 720/760 rpm, the warm idle's own — so 24 cells
change, not 40. Built and in the private
artifact: 8 steps lowered (−1.75°, after top dead centre), 4 and 8
raised (7.25° and 10.25° BTDC). **Only the first was written** (`ecu3`,
13/12): it missed the warm idle (below), and the night went on with
every-row images — `stagez-8.bin` (`ecu3c`), `advance-8.bin` (+8,
`ecu5c`) and `stagez-10.bin` (−10, `ecu6`; the one kept, *the owner*,
14/12), the last two built at the
car with `stagez ... --steps 8 --advance` and `--steps 10`, `verify`
passing (their SHA-256 in the laptop's commit of 14/12, [`b2cd18e`](https://github.com/PoJD/canfuel/commit/b2cd18e));
they are not in the private artifact.

**Why it is safe to drive** (*reasoned*; no datasheet settles it): the
change fades out above the last row raised exactly as Stage Z's did —
gone by 1,800 rpm in `0x0B850` and by 1,600 in `0x0B87B`. Neither
table's load axis reaches a wide-open throttle (44 and 90 at most,
where the main map's runs to 180), and at a full-throttle pull 003 read
15.0° at 2,040 rpm and 15.8° at 2,480 (`67`), where `0x0B850` holds
10.25° at most — the spark at full load is not these tables'. The knock control (022/023,
`docs/engine-health/vcds.md`) stays the backstop, and the drive's pulls
are where it would show. **What it touches besides the idle** is the
mirror of Stage Z's: a closed throttle up to 1,800 rpm a little earlier
spark.

## Shaped images — `m59img.py shaped`

**Asked by the owner** (14/12): `ecu7` and `ecu8`
(`docs/engine-health/plan.md`, Part 2, *`ecu8` — why*, which has
every cell and why). Stage Z moves every cell by the same steps; a
shaped image sets the cells its recipe names — the first ones **rows of
`0x0B850`** and **the four idle-speed curves** (`0x0A283`, `0x0A28D`,
`0x0A297`, `0x0A2A1`, data six bytes on), the later ones the fuel factor,
the swing, the throttle model and the full-throttle cells — on the original
or on a Stage Z base. The recipes live in `m59img.RECIPES` (29 written
out there: `steep` and the `idle860-…` pair, the `fuel…` family and its
`-adv…`, `-swing…` and `-throttle-gate…` variants, and `…-wot3-tel`,
`…-wot3-tel2`, `…-wot4-tel2`, `…-wot3-tel3` and `…-wot4-tel3`, the five
that change **code** — *The ECU's own figures on the bus*, *The build*,
*The fix*, *A second frame, 0x6B1*; **and every one
`sparkmap.py` has stored in `spark_recipes.json` or `cylfuel.py` in
`cyl_recipes.json`**, read at import; the
`--recipe` choices of `m59img.py shaped` and `flash_m59.py write` list
them), and nothing else is built:

```
python m59img.py shaped original.bin steep.bin --recipe steep
python m59img.py verify original.bin steep.bin --recipe steep
python flash_m59.py write steep.bin --orig original.bin --out DIR --recipe steep
```

`shaped` refuses a source that is not the original and a cell whose
original value is not the one the recipe expects; the balance is one
pass over `0x0BD00`–`0x0BE00` for the whole change, a Stage Z base
included. `verify --recipe` runs every check `verify` runs for Stage Z,
with the recipe's cells as the only ones allowed to differ and a fresh
build of the same recipe as the reference. Built 14/12; the images
and their SHA-256 are in the private artifact *Beetle AQY Stage Z
flash*.

## The main spark map — `sparkmap.py`

**Asked by the owner** (19/12/2026, with `wot4`): this map will be
changed again, and no change should need the map found and decoded
anew, nor a recipe written out by hand. `sparkmap.py` keeps once what
had to be worked out, and makes the next recipe from cells named as
the car is read — by engine speed and load:

- **Where the map is and how it is read**: `0x0B72C`, sixteen rows of
  engine speed (720 … 6,520 rpm) by sixteen columns of the load `A6`
  (20 … 180), a byte a cell, 0.75 °CA a step (*The tables*; *Full
  throttle on the fitted model*). The tool reads the axes from the
  image and holds them against those figures every time: a file that
  is not this ECU's is refused.
- **What the ECU does with a cell** (*What 003.4 is, by the code*):
  0.75 × (the map + the curve `0x0B6A6` − 60) °BTDC, each lookup
  interpolated and floored to a step — `--deg` and `line` print it.
- **The load the pulls stand at**: `FULL_LOAD`, the medians of `91`'s
  frames a second or more into a pull (132 at 3,300 rpm, 148 at
  4,300, 141 at 5,000, 135 at 5,600, 124 at 6,200) — the columns a
  full-throttle change has to name, and the line it is read along.

```
python sparkmap.py show original.bin                      # the whole map, rows of engine speed by load
python sparkmap.py show original.bin --recipe NAME --against NAME2 [--deg]
python sparkmap.py diff original.bin other.bin            # a read-back or the remap: its cells apart
python sparkmap.py cells NAME                             # a recipe's cells in the map, no image needed
python sparkmap.py line original.bin --recipe NAME NAME2  # the spark along the full-throttle line
python sparkmap.py recipe NEW original.bin --from BASE --step 5000:130,140=-1 [--set 5600:120-140=orig]
python sparkmap.py recipe NEW original.bin --from BASE --step ... --why "..." --write
```

**The next change of the map, start to end**: read where the knock
stands (`tools/ecuframe.py --knocks`, `tools/knockbus.py --gears`;
`docs/engine-health/refuted.md` D21) — a row and its columns; `recipe`
without `--write` as many times as it takes — it prints the cells, the
full-throttle line before and after, and the image's SHA-256 once
`m59img.verify()` has passed it; then once with `--write` and `--why`,
and the recipe is in `spark_recipes.json`: `m59img.py shaped`, `verify`
and `flash_m59.py write --recipe NEW` know it with no code changed.
The file is committed with the document that proposes the change. **A
stored recipe is a proposal until the owner names it** — the tool
decides no cell.

`--step` counts from BASE's cell, `--set` gives a byte or `orig` (the
original's cell again); rows and columns are the map's own, one, a
list (`130,140`) or a run (`120-150`). A recipe holds every cell of its
BASE — the fuel mask, the swing, the throttle model, the frame's code
— with these over them, and may stand on one stored before it. **The
guards**: only cells of this map (and of the intake-air map, below);
a cell more than 4 steps over the
original's or 12 under it needs `--beyond` (the most ever written here:
`gate`'s +4, the cap's −11), so that a slip in a figure does not reach
an image; a name taken, or a change that changes nothing, is refused;
a row that then rises with load at a changed cell, or a cell under the
row before it, is said and not refused (`wot4`'s row at 5,000 rpm
stands a step under the row at 4,600 on purpose). **The oracle**
(`test_sparkmap.py`): `…-wot3-tel2` with `--step 5000:130,140=-2` is
`…-wot4-tel2`, the recipe written out by hand, to the byte — SHA-256
`2bd6e13f…fc8f` on the real original.

`spark_recipes.json` holds for each recipe its `from`, its `why` and
for each cell the original's value beside the new one, so `shaped`
still refuses an image whose cell is not the original's; a bad entry
stops `m59img.py` at import with the recipe's name.

### The spark by the intake air — `sparkmap.py air`, read and changed 21/12/2026

**Asked by the owner** (21/12/2026: is the knock about 5,000 rpm still
too much — and, the answer being that it rises with the intake air, the
spark taken off so that it stands within the rule in air over 30 °C
too, the summer in mind).

- **Where it is and how it is read**: `0x0BAAA` (the word at `0x089A4`,
  entry `0x444` of the table the map routine `0x03CC9` indexes), eight
  rows of engine speed — 680 / 920 / 1,000 / 1,480 / 2,000 / 3,000 /
  4,000 / 5,000 rpm — by eight columns of the intake air (`9A`, the
  byte 0x6B1 sends: 0 / 9.75 / 20.25 / 39.75 / 50.25 / 60 / 75 / 90 °C),
  a byte a cell, data from `0x0BABE`. The routine at `0x10762` looks it up
  (slot `0x044A`) into `D403`, and the spark's sum adds the byte at
  `0x21030` and takes 30 off (*corrected 23/12, on the whole ECU run at the
  desk: this said the lookup stood at `0x2103C`–`0x21065`, which is the
  released pedal's table*): **30 adds nothing, a
  byte under it takes that many steps of 0.75 °CA off**, the lookup
  floored like the main map's, so a line between two points takes a
  whole step off as soon as it leaves 30. The last row stands for
  every speed above it.
- **The original's map**: 30 through the rows at 680 and 920 rpm and
  through the row at 5,000 rpm; between them it takes spark off in warm
  air — 30 30 30 28 22 19 18 17 at 1,000 rpm, 30 30 30 30 28 27 26 25
  at 4,000. **From 5,000 rpm the original takes nothing off in any
  air**, and the full-throttle corner `wot` to `wot4` added spark there
  on drives in winter air.
- **Held to the car** (`94`, `97`–`101`, 0x6B1's spark `7E` a second
  and a half or more into a pull, against `sparkmap.angle()` at the
  frame's `A6`): **at 3,000–4,000 rpm in intake air of 20–40 °C, 417 of
  461 samples stand on the sum with this map and 30 without it**; in
  air under 20 °C, where the map holds 30, 391 of 467 stand on the sum
  alone; at 4,000–5,000 rpm from 40 °C 10 of 16 with it and none
  without; from 5,000 rpm it adds nothing at any intake air (2,009 of
  2,608 samples on the sum, the others mostly a step under it: a
  sample and a frame are never of the same instant).
- **The change, `…-wot4-air-…`** (`spark_recipes.json`, made with
  `sparkmap.py recipe … --air`): `wot4`'s main map as it is, and **the
  row at 5,000 rpm at 30 / 30 / 26 / 23 / 22 / 21 / 20 / 19** — floored,
  1 step off at 12 °C, 3 at 16, 4 at 20, 5 at 25, 6 at 30, 7 at 35, 8
  from 40 to 50, 9 at 60. Why those: on the six frame captures on
  `wot4` full throttle at 4,800–5,900 rpm knocked 0.11 times a 10 s in
  intake air under 12 °C, 0.97 at 12–20, 2.92 at 20–30 and 9.84 from
  30 (`docs/engine-health/refuted.md` D21, *The knock by the intake air*);
  by a rate that about doubles with a step (1.9) the stretch at
  5,300–5,900 rpm needs 2, 5 and 7 steps in those bands to stand under
  the rule's 0.3, the stretch at 4,800–5,300 rpm 2, 3 and 5. **Its
  cost**: between the rows at 4,000 and 5,000 rpm both are weighed, so
  at 4,500 rpm half of it comes off (2 steps at 16–20 °C, 3 at 25–30,
  4 at 35–40) where the knock did not ask for it; and at 4,800–5,300
  rpm in warm air a step or two more than that stretch needed. In air
  under 9.75 °C nothing moves.

```
python sparkmap.py air original.bin [--recipe NAME]       # the map, and the steps it takes off by intake air
python sparkmap.py recipe NEW original.bin --from BASE --air 5000:20=26 5000:40-90=23 --why "..." --write
```

`--air` names a row and a column in whole degrees (0, 10, 20, 40, 50,
60, 75, 90: the points above), one, a list or a run, with a byte or
`orig`. **The guards**: a cell never over the original's (the map only
takes spark off) nor more than 12 under it without `--beyond`; the
axes are held against the figures above every time. A recipe may move
cells of both maps; `spark_recipes.json` keeps them apart (`spark`,
`air`).

## When the fuel is injected — read at the desk 24/12/2026

Asked by the owner (what in the ECU could still calm the idle; C20 of
`docs/proposals.md` then, in `docs/engine-health/plan.md` since 25/12). Read in the listing, the original's bytes and release
11's alike, and **release 11 run whole on `m59ecu.py`**, each injector's
opening dated by the crank's own time; scratch scripts, not kept.

- **The end of the injection stands at an angle, the start follows from its
  length.** Before the top dead centre between a cylinder's exhaust and intake
  stroke, warm: 36–38° at 780–860 rpm, 41 at 960, 49 at 1,100, 61 at 1,300,
  81 at 1,600, 91 at 2,000, 96 at 2,600 — 6 to 8 ms at every speed, and the
  idle's is the latest end on the whole map. The load moves it by a tooth at
  most. All four alike, at any coolant, any pulse and from any place the crank
  starts at.
- **Which dead centre** is the ECU's own: cylinder 1's retard cell (`CDF7`)
  held at another value moved the spark at the dead centre one turn away from it.
- **The map is `0x98FA`** (slot `0x012C`): engine speed 800 / 1,400 / 2,000 /
  3,000 / 4,000 / 5,000 rpm, load (type 166) 30 / 40 / 60 / 90, data at
  `0x9908`: 42, 48, then 52, the same in every column. **A unit is a tooth, 6°,
  earlier: the end is 6 × the value − 216°**, and up to 6° more, the start being
  rounded up to a whole tooth. Tried: the first row at 45 / 48 / 52 / 56 ended
  it 18 / 36 / 60 / 84° earlier at 795 rpm; the spark and the load stood, no
  reset; at 2,600 rpm nothing moved. Between 800 and 1,400 rpm the change fades
  out.
- **How the ECU comes to it** (`0x10640`–`0x1071C`). The map less 128, a curve on
  the coolant (slot `0x012E`, `0x9920`, flat at 128) and 12 (`032F`) added; at a
  high load (bit 0 of `88`) a curve on the engine speed in the map's place (slot
  `0x0132`, `0x9938`, flat at 47); **in a start two curves of its own**, on the
  coolant (slot `0x0130`, `0x992E`: 128 / 128 / 138 / 138) and on the engine speed
  (slot `0x0134`, `0x9946`: 48 / 49 / 56 / 56 / 56 / 46), so its first injections
  end 140–250° before that dead centre. Never later than a curve on the engine
  speed lets it (slot `0x0138`, `0x9962`: 13 / 22 / 33 / 46 / 54, and the 12). The
  end then walks to the new value by 12° a half turn at most (`041E`, `033A`).
  **`0x106C6`–`0x106E1` is Bosch's own way in**: with bit 2 of `8B` set the cell
  `D3CB` less 128 is added; nothing on the car sets it.
- **From the angle to the injector.** One pulse for all four (`0400`), turned into
  half teeth by the last tooth's time (`041A`, `0x0E87B`–`0x0E8AB`); the start is
  the end plus that. The cylinder is the half turns ahead plus the counter `3E`,
  modulo four (`0x0EE57`; 0 to 3 are cylinders 1, 3, 4, 2); `3E` steps once a half
  turn (`0x0DB5F`) and is set at the wheel's gap by the camshaft sensor's level
  alone (`0x0DCD7`–`0x0DD8E`): neither the temperature nor the pulse has a say in
  which half of the cycle a cylinder is injected in. The interrupt
  `0x02CD2`–`0x02E0D` opens the valve and writes the time it closes, the pulse ×
  the cylinder's own factor (`048A`): **the four open at one angle and the richer
  one closes later.**
- **What 0x480's counter counts: the common pulse, before any cylinder's factor** (the
  audit's A034.2, 30/12/2026; read and run). `0404` is added into `CE26`
  (`0x0E851`–`0x0E868`, not on the overrun's cut), drained into `CE28` by the scale
  `CE24` (`0x1941C`–`0x19483`) and sent as 0x480's b2 and b3 (`0x15BC7`); the factor
  `048A` is applied later and nowhere else, in the injector's interrupt above. At the
  desk, the owner's side file in force, the four factors held at 132 for 128 at a
  standing 800 rpm: **the pulses' sum +3.11 %, the counter's rise the same 795** — on
  the original and on release 18 alike, twenty injections a cylinder in each run; at a
  load of 34 for 30 both rise (the sum +13.9 %, the counter 921). **So three things are
  kept apart**: the *common command* the counter carries; the *electrical pulse* each
  injector gets, that times its cylinder's factor (the four's mean is 131 at this
  car's idle and 128 to 132 through the maps: the counter reads that much under the
  pulses); and the *fuel delivered*, which only the pump measures. A cylinder's dose
  is not read off the counter, and a pump-to-counter difference is not the injectors'
  calibration alone.
- **A longer pulse** (cold, the A/C, load) opens earlier by whole teeth and ends
  where it did. Swept from 780 to 1,300 rpm and back: no injection lost, none
  twice.
- **No extra injection at a tip-in.** The code for it is there
  (`0x0E70E`–`0x0E803`: a running one lengthened, further cylinders given one
  more), and the data switch it off: its bit (4 of `88`, `0x0E36B`) wants the
  throttle model's load `D0D2` over 240 (`0x7349`), and with the throttle thrown
  open at 795, 1,500 and 3,000 rpm it reached 145 at the desk. The transient's
  fuel goes into the ordinary pulse.
- ***Until the evening of 24/12 this said* "1 and 4 a turn away in the cold"**,
  not explained. **It was the desk's**: `Ecu.angle()` read a whole turn out in
  the wheel's last half tooth, where 1's and 4's valves open on a pulse of 8.8 to
  10.3 ms. By the crank's own time not one injection stands a turn away, at any
  pulse from 8.7 to 37.5 ms, coolant, intake air or place of the start, on the
  original as on release 11.
- **Why not in the map** (16 bytes from `0x98FC`) but by Bosch's way in, a cell of our
  own written only standing at the idle (release 12's `early…`; 433 injections through
  ten switches at the desk, none lost, none twice): the map's first row serves the car
  rolling with the clutch in as well, and there a quick blip would leave one to three
  strokes 11 to 55 % short (3 of 15 openings, *modelled* on the recorded ones).
- **Nothing of it was ever changed**, by the 2018 remap (the same bytes) or
  here, and no recording holds another end by accident: a warm standing idle is
  over 880 rpm in 0.12 % of its strokes. What the end does to this engine only
  the car can say.

## The idle's spark stabiliser and its air regulator, as they are — read 24/12/2026

For the owner's question what could still calm the idle (`docs/proposals.md`
C42). The original's code and tables; release 11 has the same. It closes what
*The idle's spark is fired by time* (below, 19/12) left open. *Read*, unless it
says that it was moved at the desk or measured on the car.

**The speed both go by.** `CA8C` is the mean speed of the last half turn, made at
the segment's mark (its time is `CD5C`), **72° before the dead centre of the
cylinder about to fire** — at the desk the spark comes `CEE0` microseconds after
that mark, to 0.01°. `D0C8` is that speed in steps of 10 rpm, rounded down; `5D`
the target in the same steps (78 warm); `C0` how far they stand apart; bit 6 of
`91` is set over the target, **and at it**.

**The stabiliser** (bank 8, `0x213D0`–`0x214A3`, every 20 ms).

- **When it works.** Not with the throttle open (bit 1 of `88` clear), in a start
  (bit 2 of `88`), at the reset (bit 5 of `89`), on bit 3 of `8A` or bit 4 of
  `D346`, nor over the speed in `0x7215` (255: never by that); the overrun's fuel
  cut puts it off too (bit 0 of `98`). Otherwise it is armed once the speed has
  been at the target or over it, and **comes on at the first pass that finds the
  speed under it** (moved at the desk: an engine held at 781 rpm never gets it, at
  779 it does); then it works on both sides. `0x7216` at 1 would keep it off while
  the catalyst is heated; it is 0. **Rolling with the pedal up it comes on the same
  way, and no jerk of the car goes with it** (`docs/engine-health/refuted.md` D27, S30):
  `0x7215` stays as it is.
- **What it fires**: `CEE0` = 12,500 / `5D` (a whole number, 160 at 780 rpm) × (`7E`
  + `D2B9`) × the curve's factor / 128, held to 8–14 periods of the newest tooth.
  `D2B9` is the mean of the knock control's stored retards, nought at this car's
  idle. The curves are *The idle's spark is fired by time*'s table; for five
  passes after a start (`0x7214`) the side over the target stands at 128.
- **What it has not**: no filter, no dead band but the rounding to 10 rpm, and
  no part that answers how fast the speed is changing.
- **A fresher speed lies beside it.** The interrupt that sets the spark (`0x0F415`)
  has made the half turn's new speed itself, 0.6 ms and more before (`CA8C`,
  `0x0DC2A`), and divides by the newest tooth's period (`0x0F3CA`–`0x0F407`; the
  quotient `D348`); but the time it sets, `CEE0`, was made in the slow task out of
  the speed before (`0x1816F`, `0x200DB`, `0x21496`).
- **Why the factory left it so** (*the owner's* question; gone through in the code
  the same evening). *Not for want of time*: C42's sum on a fresh speed takes 45 µs
  of the 7.6 ms that are left (*Time enough*, below). *Nothing else needs the old one*:
  the timed spark's cells are read by the coils' interrupt alone and `D348` by VCDS's
  handler; the knock control, 0x280's torque, the misfire detection, the lambda
  control and the crank sensor's diagnosis hear of this spark only through the
  engine. Two reasons are left, both *reasoned*:
  - **the interrupt was to do no arithmetic**: the sums stand in the time task, the
    interrupt takes the finished number. A Siemens patent of such a timed spark says
    it outright, an angle reckoned anew for every ignition wanting a faster and
    dearer computer
    ([US 4,872,436](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4872436));
    Lucas's, the same spark between the same two kinds of limit, would have a term on
    the speed's change put to it
    ([US 5,000,147](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5000147));
  - **the last tooth before the mark of 1 and 4 is the first whole one after the
    wheel's gap** (`0x059A`, `0x0592`: 2 teeth on from it, then 30; followed edge by
    edge at the desk), read about 24 rpm high where the one before the mark of 2 and 3
    is 4 low (*measured*). The ECU learns the wheel's halves for its misfires and
    nothing of single teeth, so a law for every car could not lean on one. On one car
    whose error is measured it can — and in the spark by angle, that is in all
    driving, the ECU does lean on single teeth (`0x026AA`), as the coils' charge
    (`0x0F35B`) and the injection (`0x0E87B`) do.

  *Not known*: Bosch's own word on it; no description of this ECU's functions was
  found.
- **Which tooth it divides by hangs on the engine speed.** `F8` is the difference of
  the two **newest** edges (`0x0F3CA`, behind the PTS's pointer `016C`), and the
  interrupt gets there 0.91 ms after the mark, 1.09 at the most (the desk at the car's
  pace, 3,185 marks). At 800 rpm the next edge comes at 1.25 ms: it is the tooth
  before the mark, with some 0.15 ms to spare. **From about 1,000 rpm it is the one
  after the mark**, which has none of the wheel's error. *Measured* on the car, the
  same change (`118`–`132`; the period by `D348` over the crank's mean tooth, ± 0.001
  to 0.005):

  | rpm | 740–830 | 830–900 | 900–1,000 | 1,000–1,050 | 1,050–1,100 | 1,100–1,200 | 1,200–1,800 |
  |---|---|---|---|---|---|---|---|
  | before 1 and 4 | 0.975 | 0.974 | 0.986 | 0.989 | 1.001 | 1.006 | 1.000–1.006 |
  | before 2 and 3 | 1.009 | 1.010 | 1.014 | 1.000 | 1.007 | 1.005 | 1.001–1.010 |

  It changes over where the desk does: the desk's pace held to the car in this very
  interrupt. The mark's own two edges are kept beside the ring, `0448` and `0446`
  (`0x016B1`–`0x016D2`): their difference is the tooth before the mark at any speed.
- **The law that comes out**, at the coils of release 11 (moved at the desk;
  degrees after the mark, more is later):

  | rpm | 740 | 762 | 772 | 785 | 792 | 802 | 812 | 832 | 862 |
  |---|---|---|---|---|---|---|---|---|---|
  | the spark | 51.7 | 55.0 | 57.1 | 59.5 | 61.0 | 63.2 | 64.9 | 68.0 | 72.0 |

  It is two laws. **The time's own**, 0.076° a rpm, has no delay at all: it acts
  on the stroke in compression, by the speed the crank has then. **The curves'**,
  0.09 to 0.14° a rpm near the target, goes by the half turn's mean.
- **By angle**, while it is off, the regulator has a spark term of its own
  (`0x20140`–`0x20251`; tables `0x815E` over the target, `0x816E` under it): 0.043°
  a rpm at the desk. **A term on the speed's change stands in that code and the
  data switch it off** (the curve at `0x0A333`, all nought; its filter `0x7196`).

**Held to the car** (`94`–`132`, the ECU's own frames; *measured*):

- The law above gives 91 to 97 % of 107,000 sparks to about a unit (0.75°).
- **98.5 % of the sparks go by the speed of the mark before**, a stroke, 38 ms,
  old: the pass that makes the time has not yet seen the new one.
- **Not at the idle alone** (`118`–`132`, 154,000 strokes with the pedal released):
  the timed spark fires all of them at the warm idle, some 65 % at 830–900 rpm, 7 to
  12 % at 900–1,100, **18 to 29 % at 1,100–1,600**, 10 at 1,600–1,800, 7 at
  1,800–2,000 — rolling in gear, in 402 stretches over 1,050 rpm in 122 minutes, half of
  them under 0.15 s, the longest 5.7. The target is lifted after every drive (it
  follows the speed up with the pedal down, `0x20B79`, to 1,520 rpm at the most on the
  car, and runs down again by 150 to 400 rpm a second); an engine that falls faster
  comes under it and the stabiliser on, and on it stays until the pedal goes down, the
  fuel is cut or 2,550 rpm. From 1,300 rpm up the spark then stands 0 to 12° **after**
  the dead centre, where the angle would have 10 to 12 before it: the original's law,
  the same in every image.
- The idle stands at 796 rpm, 16 over the target, so on the curve for over it,
  and the spark at 9.5–10.5° before the dead centre.
- **What a degree does.** The rounding to 10 rpm moves the spark by a third of a
  degree from stroke to stroke in a way nothing else does, an experiment at every
  stroke: a degree later, the next frame's speed is 0.67 rpm lower and the one
  after 1.45 ± 0.03. It depends on where the spark stands: 2.05 rpm at 3.5° after
  the dead centre, 1.71 at 3.4° before it, 1.46 at 9.7, 1.14 at 11.5, 0.85 at
  13.3. *Reasoned*: the best torque lies near 17–20°, and from about 11° on the
  stabiliser has less and less to work with.
- 69 % of what the spark does answers the last four strokes (81 % the last
  eight): it runs after each stroke's own scatter, and the most of it too late to
  undo the step. What that leaves to be had is C42.

**Time enough** (*the owner*, 24/12: does the ECU keep up, and was it not left so
for a reason; the whole program at the car's pace, `Ecu.pace()`, turning a fitted
engine). At the warm idle, 3,171 and 3,185 strokes, with the term 1,589:

| | the original | release 11 | C42's image, the term on |
|---|---|---|---|
| the mark's edge → the spark set, the mean / the most | 0.93 / 1.13 ms | 0.93 / 1.13 | 0.98 / 1.17 |
| then left until the coil's charge begins, the mean / the least | 9.5 / 8.4 ms | 7.8 / 6.8 | 7.6 / 6.5 |
| a pass of the 10 ms task | 7.5 ms | 7.8 | 7.8 |

No spark, tooth or injection lost in any of them, every other interrupt served as
soon as before, 65 bytes of the stack to spare. **The processor slowed further**, to
find what gives way first (release 11; with C42's term the same to 0.3 ms, and at
the same places):

| times slower than the car's | 1 | 1.2 | 1.5 | 2.2 | 2.8 | 3.5 | 4.2 | 4.8 |
|---|---|---|---|---|---|---|---|---|
| passes of the 10 ms task that run, of 100 | 100 | 100 | 68 | 38 | 23 | 13 | 7 | |
| left until the charge has to begin, the least, ms | 6.9 | 6.5 | 6.1 | 4.9 | 2.9 | 0.8 | −2.0 | |
| what is lost | | | passes | passes | passes | passes | 0.8 ms of 4.2 of the charge | the ECU resets itself |

So the first to give way is the 10 ms task, from about 1.25 times slower (on the car
it runs over its 10 ms above 5,400 rpm as it is), and the spark is the last: it
would take an ECU four times slower. The reset is the program's own, `RST` at
`0x018DD`, the next mark there before the last one's work is done.

**The air regulator** (bank 8, `0x20000`–`0x2052E`, every 20 ms), in counts of
055.2, 0.00054 g/s each:

| the speed off its target, rpm | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 70 |
|---|---|---|---|---|---|---|---|---|
| over: P (`CEAE`), −128 × `0x812E` | 0 | 0 | 0 | 1 | 2 | 3 | 4 | 5 |
| over: I (`CEAC`), less a pass, `0x810E` | 0 | 0 | 0 | 1 | 1 | 2 | 2 | 2 |
| under: P, +128 × `0x813E` | 0 | 0 | 1 | 1 | 2 | 2 | 3 | 3 |
| under: I, more a pass, `0x811E` | 0 | 1 | 5 | 11 | 23 | 31 | 40 | 49 |

- Their sum is `CEA8`. **Nearer than 30 rpm over or 20 under the P does nothing, and
  nearer than 30 over the I takes nothing either**; from there it feeds ten to
  twenty-five times as fast under the target as it takes away as far over it. Moved
  at the desk, the tables did to the count what is written here. **A term on the
  speed's change is switched off here too** (`CEAA`; the curve at `0x0A31B`, all
  nought).
- *Measured*: at a warm stop the speed it reads stands at 780–809 rpm for 96.6 % of
  the time, where the sum does not move.
- *Modelled* on the fitted engine: with no regulator at all the step from stroke
  to stroke would be 0.6 % smaller and the slow swing 3 %; with the switched-off
  term on, the swing 9 to 18 % smaller and what is faster than it 17 to 41 %
  larger. The air comes ten to twenty strokes late. **It neither feeds the warm
  idle's unrest nor can calm it: its bytes are left alone there.** What it does
  after an arrival is the next section's.

## The learnt idle air, and what every write does to it — read 24/12/2026

055.3, the word `C4CE`: what the regulator's integral has had to add or take at a
warm idle, kept over the ignition. The actuator gets it and the regulator's sum
alike (twice each, `0x0534C`; *The altitude factor, the throttle model and the
cap*). On the road the integral stands at nought, so **what the engine arrives
with is the learnt value alone**.

- **How it learns** (`0x1D951`–`0x1DB6D`, *read*): only from 85 °C of coolant
  (`0x7170`), after 1,000 passes, 20 s, of idling (`0x7172`), towards itself plus
  the integral with a time constant of 50 s (26 / 65,536 a pass, `0x7174`) — **and by
  no more than 512 counts either way from where this idle found it** (`0x716E` =
  `0x8200`, one reader, `0x1DAD3`); within ± 5,120 in all (`0x716A`, `0x716C`).
- **An opening of the throttle begins a new idle for it**, with its own 20 s and
  its own 512: the pass that finds the idle ended forgets where it began
  (`0x1DA4A`), the next one lets it begin anew (`0x1DA5E`–`0x1DA6E`). Seen once on
  the car, on `96`: at −512 and held there for 20 s, one blip at a stand, and 20 s
  after it the value went on, by some 200 in the nine seconds that were left.
- **A write and the battery off set it to nought** (`0x0C40E`, in the start-up
  that finds the kept memory invalid; a clearing of the faults does not).
- *Measured* (`94`–`132`): a warm idle wants some −2,500 counts of the two
  together (38 stops, ± 250 between them; −1.3 g/s). After a write the learnt part
  goes 0 → −512 → … → −2,200 to −2,800 **over four to six warm stops**: ten stops
  moved it by exactly 512 each, in 10–31 s, beginning 20–49 s in.
- **Until then the engine comes to a stop with that much too much air.** The
  integral takes it away at some 150 counts a second; the speed hangs 50 to 270
  rpm over its target for up to 25 s and longer in the cold (the surplus against
  the seconds over +35 rpm: r 0.86, 51 arrivals), and from 40 rpm over **it swings
  ± 20 to 27 rpm every 1.24 s**, where it is 5 to 8 within 30 rpm: the regulator's P
  with nothing beside it, for the stabiliser waits until the speed has once been under
  the target (*An engine on its crank*, below, has it on the car). What that is to the display:
  `docs/engine-health/evidence.md` S1, *The jumps to 60 and 70*; to a comparison of
  two images: `docs/engine-health/plan.md`, *After a change*.
- **Release 18 begins it at −1.1 g/s** (*the owner*, 29/12/2026; written that day, and right on the car: `159`, learnt behind one touch):
  the word `7800`, four of the ECU's steps, in the working word, in `CE9E`, where an
  idle began, and in the two kept cells of the A/C off (`C4D2`, `C4D6`). **Why there**:
  54 judged warm stops on `133` to `154`, six writes, settle at −1.04 to −1.55 g/s,
  median −1.30 — `7800` is the least of what this engine wants, so one step or none is
  left to learn and an arrival has 0 to 0.45 g/s to work off for 1.0 to 1.5. **What was
  looked for against it**: with the A/C on the code floors the word at `8000` in every
  pass (`0x1DB0A`), so its two cells stay `8000`; the limits and the learning's fault
  are absolute (± 5,120 about `8000`) and are not touched; if the engine ever wanted
  nought again — a throttle body changed, a leak mended — a fresh ECU would arrive 1.1
  g/s short, which the regulator adds at 150 counts a second and the word learns up a
  step an idle, the state a learnt ECU is in after such a repair with no write at all.
- **What is done about it**: one stand after every write, the accelerator touched
  five times 45 s apart, each touch a new idle with its own 512 — in the plan since
  24/12/2026 (**once, twice at the most, since release 18**, 29/12), **done for the first time 25/12** (`134`, release 12's write: the first
  512 by themselves a minute into the stand, then nothing until the first touch, and
  a further step behind each of the five; −1,955 counts and the regulator at −0.07
  g/s eight minutes after the car stopped; `docs/engine-health/plan.md`, *After
  every write*). The 512 itself could be turned (one byte, `0x716F`), and was not
  (`docs/proposals.md`, *Declined, settled or tried*; was C45).
- **Whether it is learnt, by rule** (*the owner*, 24/12/2026: the regulator at the
  idle "under ±0.2"; `tools/idleair.py`, the live page's standing view, and the
  last digit of the converter's Learn from its 8.0, the second of four from 9.0). At a standing idle with the
  A/C off: **not learnt, at once**, while `C4CE` stands on `0x8000`; **learnt**
  once the regulator `CEA8` has stood within 370 counts (0.20 g/s) of nought for
  10 s, the idle 20 s old and the coolant byte over 177, the code's own two
  conditions above; **not learnt again** only after 60 s of one idle with it more
  than 1,024 counts under nought — under only, a load asks for more air. With the
  A/C on (`C5` bit 0) nothing is read: the cell the frame then carries cannot go
  under `0x8000`, and the regulator stands 1,900 to 2,100 counts under nought
  whatever was learnt. *Measured* (`92`–`132`): learnt at the third to the fifth
  warm stop of half a minute and more after a write; with the value learnt, in
  14,000 s of warm idle, the regulator was more than 1,024 under for 5 s at the
  longest, and one or two steps short for 27 to 53 s.

## The throttle body's adaptation, and what a write does to it — read 26/12/2026

*The owner*, 26/12/2026: could VCDS's basic setting 098 be found in the image and asked
for over CAN, so that a write needs no VCDS at all. Read in the original image, run on
`m59ecu.py` with a throttle body and a serial EEPROM put to it for the purpose (the desk
has neither: below), and held to the car's captures where they carry it.

**In short.** A write does not lose the adaptation: its eight values are in the ECU's
serial EEPROM, which a write of the flash leaves alone, and the ECU takes them back by
itself at the next ignition-on. So nothing has to be asked for after a write. What 098
does is one call, `0x05156`, and a request over CAN that makes it would be a few bytes —
of use after work on the throttle body, not after a write, and **closed by the owner
the same day**: he had meant it for the write alone (`docs/proposals.md`, *Declined,
settled or tried*; was C61). **In the plan since**: no 098 after a write, and at the
first ignition-on after one the accelerator left alone until the positioner is quiet
(`docs/engine-health/plan.md`, *After every write*).

- **The parts** (J338: a plate on a cable, an idle positioner behind it). The
  positioner's pot is A/D channel 3 (`CE82`, filtered `CE77`: 098.2 and 060.2 as a
  percentage), the plate's channel 4 (register `B9`: 003.3, 0.434° a count), the idle
  switch F60 `E028` bit 7 (0: closed). **Both pots count up towards the closed plate.**
  The positioner's set point is `CE63`. Its faults are five flags of `C0F4` (the table at
  `0x115B` gives each entry its bit): bit 1 P1543/P1544 (entry 0x25), bit 2 P1580 (0x26),
  bit 3 **P1579, adaptation not started** (0x24), bit 4 P1558 (0x27), bit 6 P1565, the
  lower stop not reached (0x28).
- **What is learnt**: eight points of each pot from the closed stop to the open end of
  the positioner's travel — `C575`–`C57C` the positioner's, `C57F`–`C586` the plate's,
  the two ends found by running against them, six between at even steps of the
  positioner (`0x06098`) with the plate's pot read at each (`0x05FFF`) — the two pots
  at rest (`C574`, `C57E`) and the count of adaptations (`C587`). The state: `C4C4`
  (bit 0 a complete adaptation asked for, bits 1–4 the four stop values still to learn,
  bit 5 learning, bit 6 the points computed, bit 7 on the way to the start), `C4C5`
  (bit 0 finished, bit 7 an error), `C4C6` (bit 2: the 20 s ran out, below).
- **098 and 060 are one thing** (block title 0x28, `0x2CDEF`; the two groups share their
  four fields, `0x81B6`): `LCALL 05156` (`0x2CE34`), then the group is read like any
  other. Field 4 (`0x2DE1D`): "running" while `C4C4` bit 0 stands with the engine
  stopped, or bit 5 with `C4C5` bit 0 clear; "ADP OK" with bits 0 and 5 clear and no
  error (`C4C5` bit 7, `C0F4` bits 3 and 6); else "ERROR".
- **`0x05156`, the request.** Two callers: 098/060 and the set-up after a recoding
  (`0x2D6E2`). With the engine stopped (`CA8C` = 0), once a key (`BF` bit 3, cleared when
  another block title comes and at power-on), the supply over 10.0 V (register `9C` over
  `0x8F`, `0x7152`) and no fault of the pots, the switch or the output stage, it loads
  the defaults (the closed stop `B8` and `D4`, the open end `69` and `C7`; `0x7144`–`0x7158`)
  and sets `C4C4` = `1F`: everything to learn. Otherwise `C4C5` bits 0 and 7: an error.
- **The state machine** (`0x2E84E`–`0x2F21D`, bank B, by the trampoline `0x06992`) runs
  in every pass of the loop before the start (`0x14258`): both pots three times alike
  and the switch closed, a small move and back, then **up to the closed stop** at 0.75
  count a pass until the controller's cell `CE7C` says the positioner follows no more,
  50 ticks, the two readings taken; **down to the open end** the same way; the six
  points; finished (`0x2F180`: `C4C4` bits 0 and 5 cleared, `C4C5` bit 0 set).
- **The eight are kept in the EEPROM** (*read; run at the desk*). The table at `0x0500`
  names `C574`, `C575`, `C57C`, `C57E`, `C57F`, `C586`, `C4C4` and `C57D`. The EEPROM's
  code is bank A's (`0x2A802`–`0x2AE13`): a 24C02 on two pins (port `1FD5` bit 4 the
  clock, bit 5 the data, read back on `1FD7` bit 5; device `A0`), sixteen blocks of 16
  bytes with a checksum word each (`0x0650E`), blocks 0 to 5 each with a twin in 6 to B
  (`0x0510`), block F saying which twin is the current one, the whole mirrored in RAM at
  `C328`. The eight live in block 3 or 9; `0x2B141` holds them to the mirror once the
  sixteen blocks have been read and writes the other twin when they differ. **At the desk
  that is within the first half second of an ignition-on, once a key**: a value learnt
  in one key reaches the EEPROM at the next ignition-on (whether the car's ECU has
  time for it as the key is turned off, the desk does not say). Beside them: block 2/8
  ten bytes (`C534`–`C53D`, defaults at `0x0544`), block 5/B the part number's text; blocks
  0/6, 1/7 and 4/A the ECU's own run at the desk never wrote (what they hold was not
  read; the immobiliser's data are in this EEPROM, *general*), and **only both twins of
  one of those failing file entry 0x5A, P0605** (`0x2AB54`).
- **After the RAM is lost — a write, the battery off** (*run at the desk*). The start-up
  that finds the kept memory invalid (`0x0C273`, the one that sets the learnt idle air to
  nought) leaves `C003` at 0, and power-on sets `BF` bit 7 on that (`0x0D604`–`0x0D679`;
  on `C4C4` bit 5 as well, a learning left unfinished); the state machine's first pass
  goes by it (`0x2E872`):
  - **with the EEPROM whole** (register `90` bit 0, set by the EEPROM's code when the
    blocks are read: `0x2A9E4`) the eight are back from block 3/9 0.2 s into the
    ignition, the six points are computed and **the positioner is run over the six of
    them, the plate's pot read at each; neither stop is touched** (`0x2E8F4`). "ADP OK"
    0.5 to 1.2 s into the ignition by how quick the model's motor is. A plate pot with
    a bend put into the model came out in the six points to a count.
  - **with it not whole** (entry 0x5A's flag, `C0E8` bit 3: `0x2E877`) the defaults are
    loaded and the complete adaptation runs by itself, as `0x05156` asks for it. This
    is a new ECU — and the desk as `m59ecu.py` is, which has no EEPROM.

  So **a write needs no 098**: the stops are the EEPROM's, and what 098 after a write
  did, from `ecu8` to `cyl2860`, was to find the same two stops again. What the EEPROM
  cannot know is a throttle body cleaned or changed since: stops that have moved. With
  the closed stop moved by 5 counts in the model, a write left the old one in force
  (217) and the request learnt the new (222). By the code the battery off is the same
  case as a write; VW's manual asks for 098 there, and `vcds.md` keeps it.
- **Every ignition-on: 20 s at the start's position** (*read, and measured*). `0x2E577`
  (trampoline `0x0693B`, every pass before the start): for 2,000 ticks of 10 ms from the
  ignition the positioner is driven to where the start wants the plate, then its drive
  is switched off (`D301` bit 0) and the spring takes it back to rest. A request starts
  the 20 s anew. **On the car** (0x6B4's plate): `136`, cold, from 5.6° to 11.3° within
  0.2 s of the key, held, back at 5.6° from 20.02 to 20.11 s; `134`, coolant 35 °C, 9.1°
  to 20.02 s; `120`, warm, 7.4° to 20.02 s. **This is what the owner hears after every
  ignition-on — the positioner's buzz, and a click at its end** (*the owner*,
  26/12/2026) — and why VCDS says "ADP OK" some 10 s into 098 while the positioner is
  heard for 10 more: the adaptation is done, the 20 s are not (098.2 by his reading 55
  to 60 % while it is held, 71.8 % at rest). Not an adaptation, and no fault of a flag.
- **What else the desk showed**, each on the model's throttle body:
  - **the request as one call** — `LCALL 05156` put into the loop before the start,
    nothing else set, 25 s into the ignition with the positioner's drive already off:
    the 20 s begin anew, both stops and the six points are learnt, "ADP OK" 3.1 s after
    it, the positioner held to 20.02 s after it; the count one more; the EEPROM's eight
    written 0.2 to 0.3 s into the next ignition-on;
  - **the accelerator during the pass after a write**: nothing, the pass ends "ADP OK".
    **During a complete adaptation**, a second into it: "ERROR", a wrong closed stop,
    P1579, and the next ignition-on does not put it right — a request does;
  - **the engine cranked within the first second after a write**: the pass is broken
    off, the six points stay as computed, 098.4 would read "ERROR" (learning, and the
    key's 20 s given up), no fault is filed, and the pass is made up at a later
    ignition-on (the second after it, here);
  - **a positioner slower than some 150 counts a second**: "ERROR", in the model. The
    car's has the plate at the start's position within 0.2 s of the key (`136`).
- **What the desk had to be given, and what that leaves open.** The throttle body is a
  model: a positioner following `CE63` at a set rate between two stops, the plate's pot
  linear in it. The output stage answers its test (`E02B` bit 7 high; the positioner's
  diagnosis, bank 9, `0x25540`–`0x25A1F`, pulses the stage and reads it back three
  times). The EEPROM is three of the ECU's routines answered from a memory of 256 bytes
  that outlives the RAM (`0x06320` a word read, `0x062F6` a word written, `0x06349` a
  block read), not its two wires, and its blocks 0/6, 1/7 and 4/A were given a valid
  checksum over nothing. **Without the EEPROM the desk does the complete adaptation
  after every loss of the RAM, and this reading first took that for what a write does;
  it is not.** **The first ignition-on after a write from its start is on `143`**
  (release 14's, 27/12/2026; `117`, release 10's, begins 15 s into one, and VCDS came
  between at releases 12 and 13): 0x6B4's plate at 5.6° as the ECU's first frame comes,
  **on its closed stop (0.0°) from 0.5 s, up to 23.9° from 1.8 to 2.2 s and held there
  to 3.0 s, down to 3.9° at 3.6 s, at the start's position (11.3°) from 3.9 s, and back
  at rest (5.6°) at 20.1 s** — the pass over the stops as the code and the desk have
  it, some four seconds ahead of the 20 s at the start's position. `tools/firstlook.py`
  holds the plate to the pedal only from five seconds after the key for it. The scripts were the session's and
  are not kept.

## The venting valve's own test — read 24/12/2026

The diagnosis of the tank's venting valve (N80; VCDS 070), which puts a lean and a
rich swing into the first long stand of every drive. *Read*, the opening curve run
on the ECU's own code, and held to the car (`94`–`132`).

- **The routine** `0x12D60`–`0x13365`; its state `D22D`, `CD10` bit 1 = still to be
  done in this key cycle (set in the start, `0x3AB3`; cleared at the answer,
  `0x1322F`). At a closed throttle, standing, warm, with the altitude factor at 0.72
  and over (`0x7D05`), it waits, takes the lambda controller's mean (`D338`)
  **and opens the valve by a curve on the time** (slot `0x012A`, `0x98E8`, one
  reader, `0x13258`): 3 / 12 / 20 / 31 / 64 / 156 / 254 of 256 at 0 / 4 / 6 / 6.5 /
  7.5 / 11 / 14 s.
- **It ends** when the controller has moved by 7.8 % either way (`0x7CF3`, `0x7CF4`:
  10 counts of 100 / 128 %) or the idle's air has fallen by 0.60 g/s (`0x7CFA`,
  1,229); at 98 % open (`0x7D02`) with neither the fault is filed (index `0x63`,
  P0440), 13.8 s after the opening began. Then it shuts by 9 % a second and the
  controller is put back to its mean (`0x4BFA`). `0x7D06` = 1 switches the test on.
- **It has no clock but the curve's, and nothing else has one on it** (*read*). A
  pedal pressed, the car rolling, a load come on (`0x12E58`–`0x12F22`, looked at on
  every pass) break it off: the valve shuts, nothing is filed, and it is wanted again
  at the next stand. Its state (`D22B`) is read at fourteen places outside it, each
  of which holds something off or takes another table while a bit of it stands, and
  goes on when the valve is shut: the ordinary venting (`0x1A892`), what 032 learns
  (`0x2A092`, from the opening on), what the idle's air learns (`0x1D984`), four
  diagnoses (`0x13951`, `0x1DC55`, `0x1FCA7`, `0x2B4AD`), the stabiliser's curve
  (`0x2145D`). No code of ours reads it; the idle's trim sees the ten seconds as it
  sees any others, once a drive.
- **On the car** (*measured*, 19 runs in 17 captures): once a drive, in its first
  long warm stand, the answer 18 to 26 s after the standstill (14 of 16; the other
  two 43 and 69), 9–10 s long, the valve to 40–55 %. Sixteen times the mixture
  answered, once the air, twice it was broken off and run again. The valve opens
  faster than the loop can follow (3 to 4 % of mixture a second against 1.8), so the
  cylinders run 5–6 % lean for two to three seconds (*modelled*: fitted to the
  loop's own course, no probe reads it) and then 3–5 % rich.
- What it does to the idle is in `docs/engine-health/evidence.md` S1, *The jumps to 60
  and 70*; a gentler curve is in release 12 (*The idle's settings, tried against each
  other*, below; it was `docs/proposals.md` C44).

## A hole in the coils' interrupt — found at the desk 24/12/2026

In the original's code as in every image. **At the car's pace it is shut**, and the
car's recordings show no spark lost in it: found at the desk's quick pace, it is no
fault of the car's.

- **The code** (`0x02837`, run when a coil's charge has begun). It sets a compare on
  the tooth counter for the eighth tooth after the mark (`0x02854`–`0x02860`),
  reads the counter again (`0x02865`), and if a tooth has gone by meanwhile goes
  round and to `0x028A9`, which sets a new event 6 µs on. The compare just set may
  have matched in between and left its interrupt pending. The two then follow
  each other: the first makes the spark ready, the second fires it at once, **after
  72 µs of charge — no spark**.
- **When**: the charge begins just before the eighth tooth, 48° after the mark, 24°
  before the dead centre — and within how much of it hangs on how fast the program
  runs. 24 charges run again at each pace, the tooth's edge moved past them by half
  microseconds:

  | states a byte of code (`Ecu.pace()`) | 0, the desk's quick pace | 0.1 | 0.2 | 0.25 | 0.3 | 0.35 | 0.4 | **0.45, the car's**, to 2 |
  |---|---|---|---|---|---|---|---|---|
  | the hole, release 11 | 0.67 µs | 0.69 | 0.38 | 0.35 | 0.19 | 0.06 | **none** | none |
  | the original | 0.60 µs | | 0.50 | | 0.25 | | **none** | |

  At the quick pace that was four sparks lost of some two thousand, with the charge
  held beside the tooth.
- **How near the car comes to it** (the charge is 60 µs × the byte `CF67`, which goes
  by the load; run at the desk at 795 rpm and the car's supply): 4.25 ms at `A6`
  25–30, 3.7 at 32, 2.6 at 36, 2.05 at 38, 1.5 at 42–59. The car's warm idle stands at
  `A6` 27–33, 30–35 with the A/C on: the charge begins about 41° after the mark
  and well clear of the tooth, and an earlier spark takes it further away. It would
  stand beside the tooth at about `A6` 35 to 37, an idle with more load on than that.
- **On the car** (*measured*; a lost spark is a fall of 39 rpm two frames on): in 450
  minutes of idle of `94`–`132` the charge began within 0.4 ms of the tooth 26,671
  times, and two falls over 30 rpm followed where chance gives 1.4. **At the most five
  sparks in those 450 minutes** (95 %), as well none; the quick pace's hole would have
  taken 22. The original's spark had the charge right beside the tooth: in 720 minutes
  of `19`–`66` cylinders 2 and 4 fell so 14 times in 572,600 strokes, everything
  counted.
- **The repair is still worth its 33 bytes**: the hole opens at code 2 to 5 % quicker
  than the car's, that is a mean, and how the waits fall on these very instructions
  is not known. In place from `0x028A9`, no RAM: `FA EC 71 EF 8B A1 40 00 F0 C3 01 64
  1F F0 A3 01 9A 1F F0 65 06 00 F0 C3 01 66 1F F0 B1 02 C3 F5 F0` → `EC 71 EF 8B AD
  40 F0 A1 64 1F F4 C2 F5 F0 71 F7 09 A3 F4 34 F0 65 06 00 F0 C2 F4 F0 B1 02 C3 F5
  F0`. Shorter forms of the same instructions, and what they free takes the pending
  interrupt back once the channel is switched over (`ANDB 09,#F7`), as the program does
  itself at `0x0278A`. With it none of 3,168 such charges was lost at 0, nor at 0.1,
  0.2 or 0.3. It is meant for the next image; nothing on the car waits for it.
  (*It is in release 12, in the car since 25/12: *The idle's settings, tried against
  each other*, below.*)

## Which rows the idle runs on — read 13/12, settled 14/12

**Measured** (`70`, `stagez-8-idle.bin`; VCDS 003 at the warm stop,
`test/fixtures/vcds/`): with the first two rows of each table kept and
every row from the third up lowered 8 steps, the warm idle's advance
read 2.8–3.0° and its air 3.06–3.07 g/s — the original's (3.0–3.8°,
3.06–3.12 g/s), not the −2.7° (6° below it) the image was built for. The same 8
steps in every row (`71`) and 8 earlier and 10 later in every row
(`72`, `73`) moved the warm idle's advance as reckoned: −2.8°, +9.8°,
−4.4° (`docs/engine-health/evidence.md` S1, *The spark series read*). **So
the warm idle runs on the rows `--idle-only` keeps**, and an image
meant for the idle changes every row (decision, 13/12; `m59img.py`
says so when `--idle-only` is given).

**Why** (14/12, *The tables*, *How an axis is stored*): the rows kept
are 600 and 760 rpm (720 in `0x0B87B`) and the first one lowered is 960
— the idle's 780 rpm lies a tenth of the way from the second row to the
third. The laptop's reading of 13/12 (the labels some 380–400 rpm
under the engine's speed, "360" at the target) was this, seen from the
side of the data; at a closed throttle over 1,000–1,300 rpm the series
reads as built on `70` and `71` (−6°), `72` (+6°) and `73` (−5 to −7°,
three or four samples a step of engine speed); what stood against it,
Stage Z 4 reading above the original there (`67`: 1.5 to 8° against
4.5, as few samples, the blips' own spark among them), is left as it
is — nothing rests on it. **What `70` was, then**: the original's spark at
and under 760 rpm and 6° less from 960 up — **the idle's spark made
steeper against engine speed above its target, its level left alone**
(0.03° a rpm added there; `captures.csv` reads the spark's gain 30 %
up, −0.28° a rpm against −0.21 to −0.22). What that did to the idle is
in `docs/engine-health/evidence.md` S1, *`70` read as what it was*.

**The start** (14/12, *measured*): 003's advance while the starter
turns (120–240 rpm) read 5.3, 6.8 and 5.3° on Stage Z 4, Stage Z 4 and
the idle-only image (coolant 25, 4.5 and 22 °C) and 1.5 and 0.0° on 8
later and 8 earlier (77 and 86 °C) — following the coolant, not the
image: **the cranking spark is not these tables'**. And the crank to
the first firing that made the decision of 12/12 (`67` 1,120 ms, `69`
1,440) is inside the original's own cold starts — 1,152 to 1,376 ms on
four of them at 13–20 °C (`27`, `30`, `31`, `40`), 672–896 on the
rest; `69` started at 4.5 °C, the coldest start recorded. The three
warm starts straight after a write read 800–928 ms, 8 earlier among
them, against the original's 640–736 warm: after a write, whichever
way the spark went. **A longer crank from a later idle spark is not
shown.**

## The closed throttle's flag, and the spark it switches — read 22/12/2026

**Asked by the owner** (22/12: which map the released pedal reads, and
whether the counts off the idle could be the jerk he feels). On the
frames of nine drives (`97`–`103`, `107`, `109`;
`docs/engine-health/refuted.md` D19, *The closed throttle's flag at a held
pedal*):

- **The flag is register `88` bit 1**, and the bus shows it: 0x280's
  throttle byte (b5) stands at its floor, 35, whenever the flag is set,
  whatever the plate's angle (0x6B1's plate reads 8 to 16° beside it);
  with the flag clear the byte follows the plate, about 33 + 2.2 a
  degree.
- **The flag is the throttle body's idle switch, read straight** (the
  routine `0x18249`–`0x184A0` read to its end, 22/12; set `0x1849D`,
  cleared `0x18498`, set once more at `0x1777C` where the throttle's
  cells are set up). `FF` bit 4 is the switch closed — the input `C5`
  bit 7 clear with no fault of it filed (`D301` bit 5; set `0x182DC`,
  cleared `0x182CE`). On the ordinary path (`0x18449`): **the switch
  closed sets the flag in that pass**; the switch open clears it in
  that pass too, unless the flag was set **and** the plate still stands
  within two counts of its learnt stop (`C586` less `0182`, `CMPB
  F0,#02` at `0x18484`) **and** `D263` is no more than three over
  `D264` (`0x18462`–`0x18474`: a position `CE77` plus a byte of slot
  `0x0379`, less the learnt stop through `0x03B6C`) — a hold for the
  plate at its stop, the idle's own, and nothing else. **Off the idle
  there is no hysteresis and no time in it: the flag is the switch,
  pass by pass.** The curve of slot `0x0180` on engine speed
  (`0x1834C`: 6.5 / 8.2 / 9.5 / 10.8° at 1,600 / 1,920 / 2,240 /
  2,560 rpm, `FF` bit 5: the plate `B9` = `C57F` − `0182` under it) is
  the stand-in for the switch when its fault is filed (`0x18493`), not
  the rule. *Not identified*: what `CE77` holds (the idle actuator's
  position or the plate's second track).
- **On the car the switch turns at one plate angle that climbs with
  engine speed** — 8.2° at 1,000–1,500 rpm, 9.1 at 1,500–1,750, 10.0,
  10.8, 11.7, 12.6 at 2,500–2,750, 14.3 to 16.5 from 2,750 to 4,000
  (the plate at every flip inside a chatter episode, 2,500 flips).
  *Reasoned*: this throttle body's idle actuator holds the plate open
  as a dashpot, further the faster the engine turns, and the switch
  closes when the pedal's lever comes to rest on the actuator; **a
  pedal held just there rocks the lever on and off it**, and the
  switch — so the flag — with it. On the throttle body before
  (`17`, `19`, `24`) the same was there at about a third of the rate
  (`refuted.md` D19).
- **The spark it switches** (*measured*, 0x6B1's ignition byte each
  side of a flip): with the flag set the engine runs on the idle's
  table `0x0B850` (*The tables*) at every engine speed, with the flag
  clear on the main map — **12.0 against 19.5° at 1,000–1,500 rpm, 12.0
  against 23.2 at 1,500–2,000, 13.5 against 26.2 at 2,000–2,500, 15.0
  against 27.0 at 2,500–3,500, 13.5 against 28.5 at 4,000**, the load
  `A6` 31–35 on both sides and the ECU's torque byte two counts apart.
  The table's cells, 0.75 × the byte − 25, read 2.25° under the frame's
  figure at its upper rows and at the idle alike (9.6 for 12.0 at
  1,500–2,000 rpm, 13 for 15.0 about 3,000, 10.25 for 12.75 at the
  idle; `sparkmap.closed_angle`): the released pedal's spark **is this
  table**, the same constant over it everywhere. `adv8` moved its rows to 1,280 rpm (47
  for 39); **its rows at 1,800, 3,000 and 4,000 rpm are the factory's**
  — 43 / 45 / 46 / 47, 46 / 51 / 53 / 54 and 46 / 53 / 57 / 58 at the
  loads 22 / 30 / 36 / 44. The sum is made at `0x20FFE`–`0x21097`
  (into `D401`); `0x21042` chooses between this table and its twin
  `0x0B87B` by `FF` bit 2.
- **What the flag does on the road**: `refuted.md` D19 (the jerk at a
  light held pedal) and S31 (the jerk as the pedal is released).
- **What else reads the flag** (23/12, the 68 places that test `88` bit 1
  found in the image, each read a few instructions either side; what a
  cell is for is said only where its readers were followed). *Into the
  spark*: the table's choice (above); the knock control's stored
  retards, kept apart for the two states, by cylinder (`CDEE` clear,
  `CE10` set: `0x0F8C8`, `0x11963`, `0x2193F`); the terms of the start
  and the warm-up (`0x108AD`, `0x1F78D`); the filter of the driver's
  wish (`0x2866B`: two constants of its own with the flag set), whose
  distance from the engine's torque becomes a retard (`D40D`) for all
  four; and the transient's retard `D2A3`, held at nought with the flag
  set (`0x2900C`). *Into the fuel*: the overrun's cut (below) and
  nothing else found — the fuel factor by cylinder asks `88` bit 2 and
  the camshaft's phase alone (*A factor for each cylinder*). *Into the
  misfire detection*: nothing. The rest are the idle's control, the
  learning of the plate's stop and the altitude, the bus's throttle
  byte (`0x24F38`) and conditions of diagnoses; **not followed to what
  they move**: `0x205A2`, `0x209F8`, `0x1CC2A`, `0x283BC`. **The damping of the driveline's shuffle** (`D09B`,
  `0x21209`–`0x213CB`) tests the flag for the speed it starts from, and
  both values are the same (2): it is alike on both sides.
- **The spark's step shook the car, and the shake is what the ECU
  counted most of** (23/12, on the frames of `97`–`103`, `107`, `109`
  against `115`): `evidence.md` S3, *Read again at the desk*.

### The table brought to the main map — `…-air-target-closed-tel8`, release 7, written 22/12/2026

**Asked by the owner** (22/12/2026, on the reading above: the image
approved "with the change that softens the finding" — the end of the
idle's table higher, its loads lower, or both, "so that the plate's
state turning over does not bring such a step of the spark"; S12
reopened on it). The switch cannot be made to hold still from the
calibration — the flag is the switch, above — so **the table is given
the main map's spark where the switch turns**, and a turn then steps
nothing:

- **Where it turns** (`tools/closedflag.py`: 3,629 flips in 127
  minutes of driving on nine drives, 227 episodes of chatter; 2,661
  flips inside them): by engine speed 0.6 % at 900–1,300 rpm, 2.2 % at
  1,300–1,550, 18.0 % at 1,550–2,050, **50.6 % at 2,050–2,700**,
  19.2 % at 2,700–3,300, 8.3 % at 3,300–4,300, 1.0 % over; by the
  load `A6`, of the 2,559 at 1,550–4,300 rpm, 2.5 % under 22, 1.6 % at
  22–24, 2.3 % at 24–26, 3.8 % at 26–28, 10.4 % at 28–30, **79.4 % at
  30 and over**. **The step a turn makes** (0x6B1's spark
  beside each flip, the flag clear less the flag set): 0.4 °CA at
  900–1,300 rpm, 7.5 at 1,300–1,550, **12.0 / 12.75 / 11.25 / 11.25 at
  1,550–2,050 / –2,700 / –3,300 / –4,300**; over the cells below 12.0 at
  the median, 99 % of 2,084 flips at 6 °CA and over.
- **The nine cells, and the second column at load 26** — rows 1,800 /
  3,000 / 4,000 rpm by the table's second, third and fourth columns:
  **61 / 63 / 63, 66 / 69 / 71, 68 / 70 / 71** for the
  factory's 45 / 46 / 47, 51 / 53 / 54, 53 / 57 / 58 (13 to 17 steps
  up, 9.75 to 12.75 °CA): the main map's spark at each cell's own
  point, by the frame either side of the flag and by the code's sum,
  never more than 0.75 °CA over it (`sparkmap.py` refuses more without
  `--beyond`). **The table's load axis is 22 / 26 / 36 / 44 for the
  factory's 22 / 30 / 36 / 44** (*the owner*, 22/12 night, before any
  write: the column moved down as well, "into this image"): two steps
  of the axis, `0x0B85B`–`0x0B85C`, `08 06` to `04 0A` (*How an axis
  is stored*). The main map holds one spark from load 20 to 30 in
  these rows, so the second column's cells are the same at 26 as at
  30; from 26 to 36 the table then runs in one line where the main
  map turns at 30, and stands at most 0.5 °CA over it there (`sparkmap.py
  closed` prints the least step). **The step left, by the code's
  sum**: −0.5 to 1.75 °CA at 1,800–4,000 rpm and the loads 26–36 (11.5
  to 15.25 before), up to 2.5 at load 44; 4.75 to 5.5 at 1,400 rpm
  (7.75 before), where the table runs down to the idle's row; **7 to
  9.25 at load 24** (13.75 to 16.75 before), half-way to the column
  left alone. **Of the flips in chatter at 1,550–4,300 rpm 94 % stand
  at load 26 and over** (79 % at 30 and over, the column where it
  was).
- **What is left alone, and why.** **The column at load 22**
  (43 / 46 / 46): the plate really shut — the overrun before the fuel
  is cut and as it comes back, and the fall to the idle with the
  clutch in, which `afterpull.py` reads; and with it the table still
  takes the spark down as the load falls away after a release, over a
  few tenths of a second and not in one pass (S31). **The rows to
  1,280 rpm**: the idle's, `adv8`'s (`m59img.closed_cell` refuses
  them). **The axis's outer columns**, 22 and 44
  (`m59img.closed_load_cells` moves the inner two alone). **The code**: a time
  or a hysteresis on the switch would be the routine above changed,
  with the fuel cut and the idle control reading the same flag
  (`docs/proposals.md`).
- **What else it moves** (*reasoned*): whenever the flag is set at
  1,300 rpm and over with the load over 22, the spark is that
  much earlier — the first tenths of a second after a release (S31:
  the torque falls with the load, not at the switch), a start's flare
  through 1,300–1,500 rpm (up to 3 °CA at 1,400 rpm), and a coast in gear down to
  the fuel's return if the load stands over 22 there. **How much of
  the driving that is** (the nine drives, the flag set with the car
  moving): at 1,550 rpm and over 2,535 s, **73 % of it under load 22**
  — the column left alone — 5 % at 22–26, 5 % at 26–30, 16 % at 30
  and over; at 1,300–1,550 rpm 246 s, 31 % under 22. Not the warm
  idle, not full throttle, not the knock control's range (it works
  from `A6` 50).

```
python sparkmap.py closed original.bin [--recipe NAME]    # the table, and the spark's step at the flag by engine speed and load
python sparkmap.py recipe NEW original.bin --from BASE --closed 3000:30=66 3000:36=69 --release N --why "..." --write
python sparkmap.py recipe NEW original.bin --from BASE --closed-load 22,26,36,44 --closed 3000:26=66 --release N --why "..." --write
```

`--closed` names a row from 1,800 rpm and a column of the table's load
(22, 30, 36, 44). **`--closed-load 22,L,L,44`** moves the axis's two
inner columns between the outer ones, which stay; `--closed` then
names its cells by the new columns, a recipe made from it keeps the
axis, and a column that moves is held to the main map at its new load
whether its cells are given or BASE's (the recipe's `closed_load`,
`m59img.closed_load_cells`). **`--release N`** is needed where BASE carries a
release (a `…-tel6` image or later): two images are never one release
on 0x6B2, and `tel_releases.json` names each. (An image not yet in the car
is built anew under its number: `changelog.md`, *Versions*.)

**Built — `cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-tel8`,
release 7**: `cylb-adv8-swing6-throttle-gate-wot4-air-target-tel8`
(release 8: release 6 with the trim's target, *The trim's target*,
below — built into this release at the owner's word, 22/12 night) with
those nine cells and the axis. **SHA-256
`10fdeee6a9a602da1a89d882a8d08c4f34ac5918f173a9b5bc55790bcce9b6cf`**,
`m59img.py verify` OK, built from the owner's original at the desk;
**written 22/12/2026, 22:35, at the first try, the checksum matched, and
read on `115`** (*Read on the car*, below).
**153 bytes from release 6**: the nine cells and the axis's two steps
(11), the trim's call at a window's end (1), `t_goal` behind the trim
(90 of its 99 bytes; nine are the erased flash's `FF`), the four
targets (8), the release at `0x06CCA` (6 to 7) and the balance (42).
*Its two earlier builds* — the nine cells under the factory's axis
(`3af24e07…10e7`, at `911f748`) and with the axis moved but no target
(`6ba94ad8…f62d`, at `5cc8450`, the recipe `…-air-closed-tel8`) — each
stood for a few hours and were never written; release 7 names this one
alone. The maps, the trim's limits and **the kept records'
compatibility (`8C 0F`) are release 6's**, so a record release 6 kept —
a SAVE, the learnt four — would read whole if the kept RAM outlived the
write; **it did not** (0x6B2 after it: IMAGE, 128 / 128 / 138 / 134 on
1 / 2 / 3 / 4, where 129 / 127 / 136 / 136 had stood) — as after
release 3's write: **a write empties the kept RAM**. The tools at
the car went by `--release 7` while it was in the ECU, and `tools/ecuframe.py`'s
`trims()` knows release 7 as a trimming one by its recipe's ending.
Rollback: release 6 (`…-air-tel8`, its recipe and its code as they
were — the target is another recipe's and another code's), or release
8 to keep the target without the table.

**Read on the car** (`115`, 22/12 night, 19.4 minutes moving, asked for
at a light held pedal; `tools/closedflag.py`): **the step at a turn over
the cells moved 0.00 °CA at the median, one flip of 1,216 at 6 and over**
(12.0 and 99 % before); under load 22, the column left alone, 13.9 °CA
on 12 flips; at 22–26 4.5 at the median, 39 % at 6 and over (23 flips);
at 1,300–1,550 rpm 4.5 (60 flips). The switch turned as before: 40
episodes of chatter, 2.06 a minute. What it did to the drive, and what
it left: `docs/engine-health/refuted.md` D19, *Release 7 read*.

### The released pedal's spark by the intake air — `sparkmap.py warm`, read 24/12/2026, changed in release 14

A curve of three points on the intake air, **`0x0BB36`** (its slot `0x0452`, read at
`0x21069`; the header `9A 03 1B 1B 55`, the data at `0x0BB3B`): **30 / 26 / 22 at
39.75 / 60 / 80.25 °C** in the original, 0.75° a step from 30 — nothing to 40 °C, 3°
later at 60 °C, 6° at 80 °C and over, between the points along the line. **It acts with
the pedal released alone**: the idle and the overrun, on the spark the released pedal's
table gives (*The closed throttle's flag*, above); a held pedal's warm air is the other
map's (*The spark by the intake air*). *Measured* on the car before it was read in the
code: the warm idle's spark 12.75° to 40 °C of intake, 11.25° at 47–50, 9° at 62, the
fuel 6 % up with it; over 21 warm stops −0.17° a °C over 40 °C
(`docs/engine-health/evidence.md` S1). A fifth of a winter's warm idle stands over 40 °C,
a summer's mostly. *Not known*: what Bosch had it for — the knock control sleeps at this
load and stood at nought throughout.

```
python3 ecu/sparkmap.py warm ORIG [--recipe NAME]
  degC of the intake air                          20    30    40    45    50    55    60    65    70    80    90
  the original (30 26 22)                          0     0     0  -1.5  -2.2  -2.2  -3.0  -4.5  -4.5  -6.0  -6.0
  ...-warm-light-tel9 (30 30 26)                   0     0     0     0     0     0     0  -1.5  -1.5  -3.0  -3.0
```

**A recipe's `warm`** is the second and third point, each [the original's byte, the new
one]: `"warm": [[26, 30], [22, 26]]` (`m59img.warm_cells()`: neither earlier than at the
first point nor later than the original, the third no earlier than the second;
`m59img.warm_at()` is the ECU's own lookup, what the gate holds an image to). **Release
14 has 30 / 30 / 26**: everything given back to 60 °C, where the car was read (stops to
63 °C), and half the factory's kept at 80 °C, where it was not.

### The overrun's fuel cut, and why it comes at a held pedal — read 23/12/2026

**Asked by the owner** (22/12 night, after release 7's drive: the
jerking at a light pedal gone, but at a gentle pedal the car now and
then still jerks "as if it lost power" — is it the column at load 22
that was left alone?). *Measured* on `115`: it is the fuel. With the
flag above set without a break for 1.2 s the ECU shuts all four
injectors, the pedal held or not (0x280's b1 at 0, the fuel counter
standing, the front probe lean) — eleven of the drive's 31 cuts came at
a load over 22, where the plate stands 6 to 9° open and the pedal is
held (`tools/closedflag.py`). Read in the listing of the original
(`python3 ecu/m96dis.py original.bin 0x21540 0x21680`):

- **The cut is register `98` bit 0**, set at `0x215B6` and cleared at
  `0x2163B` and nowhere else.
- **It is armed** in a pass where the engine speed `A4` is over `D382`
  (`0x2155E`) **and**, with the released-pedal flag (`88` bit 1) clear,
  the load `A6` is at or under `D384` (`0x21577`). **With the flag set
  the load is not asked** — `0x21574 JBS 88,1,2157E` jumps over the
  comparison. Armed, `D0` is loaded once from `D383` and counted down a
  pass; at nought the cut is set (by the last gate, `0x215A7`, either
  `D262` bit 3 is set or the load is under `D384`). A pass that fails
  the condition starts the count again (`0x215BB`).
- **It ends** with the flag clear once the load is over `D384` + 5
  (`0x215E6`), or with the flag set or the load low once the engine
  speed is down to `D381` (`0x215FA`).
- **The figures.** The wait: slot `0x0384`, `0xADF4`, a row a gear by
  the coolant, 20 ms a count — 60 warm in 1st to 3rd, 50 in 4th, 40 in
  5th: **1.2, 1.0 and 0.8 s; on the car 1.20–1.21, 1.00 and 0.80–0.82**,
  and the shortest the flag stood set before any of 319 cuts on ten
  drives is 0.79 s. The speed it comes back at: slot `0x0388`,
  `0xAE6C`, by the coolant, 1,320 rpm warm (*measured* about
  1,300–1,430); the speed it goes in over is that and a term more,
  about 1,830 rpm warm on the car (the sum not rebuilt to the end). The
  load limit with the flag clear: slot `0x038E`, `0xAE9E`, **10 / 12 /
  14 / 14 at 1,000 / 2,000 / 3,000 / 5,000 rpm**.
- *Reasoned*: VW's rule takes the idle switch for a pedal let go. On
  this throttle body the switch closes at a plate 8° open and more (*On the
  car the switch turns at one plate angle*, above), so a pedal resting
  there is, to the ECU, let go. The code is the original's, in every
  image so far.

**What takes it out — release 9, `cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8`,
built 23/12/2026 at the desk, written the same night: the image in the
ECU** (SHA-256
`eff80e17406d97a8ea91208090f0acf4fb9e2488e452cb76cf4869c3150643ca`,
twelve bytes from release 7). Ten
bytes in place, `0x21574`–`0x2157D`, no new code beside them (two of
the twelve are the balance, one the release):

| | release 7 and the original | release 9 |
|---|---|---|
| `0x21574` | `39 88 07` — flag set: skip the load | `31 88 44` — flag clear: no cut (to `0x215BB`) |
| `0x21577` | `9B 01 84 D3 A6` — `A6` against `D384` | `99 16 A6` — `A6` against 22 |
| | `D9 3D` — over it: no cut | `D9 3F` — over it: no cut |
| | | `FD FD` — nothing |

The cut then needs the flag set **and** the load at 22 or under, and its
1.2 s run from the load's fall there. **Why not the curve `0xAE9E`**
raised: the flag skips it, and with the flag clear the same curve holds
the cut's end. **Replayed** over the 319 cuts of ten drives (`97`–`103`,
`107`, `109`, `115`; a scratch replay on the bus's own `A6`): **34 of the
38 at a held pedal gone; of the 281 at a pedal let go 15 gone and the
rest later by 0.38 s at the median, 0.64 at the ninth tenth; 92 % of the
time without fuel kept.** A limit of 20 to 24 gives much the same: 274 of
the 281 stand at a load of 20 or under, the 38 at 23 to 32. In the listing
of the bank (`0x20000`–`0x24000`) nothing jumps into the ten bytes but to
their first.

**The tool** is `ecu/sparkmap.py`: `cut FILE [--recipe NAME]` prints the
rule an image has and runs it, `recipe NEW ORIG --from BASE --cut-load 22
--release N --why ".."` builds one (a limit of 18 to 26, between the two
kinds of cut). **Run at the desk before it is stored** (`cut_check`, the
routine `0x2154C`–`0x21680` of both images on `m96asm.Cpu` with the
owner's original, 98,304 single passes over the flag, the load, the
engine speed, the wait's state and the gates): 5,904 passes end apart,
**every one where the factory arms the cut and this rule does not, and
there the cut stays off, unarmed, its wait whole**; anything else would
have refused the image. Pass by pass (the wait of 60, warm 1st to 3rd):

| | the original | release 9 |
|---|---|---|
| a pedal held at the switch: flag set, `A6` 30 | cut at pass 60 | never |
| a pedal let go: flag set, `A6` 15 | cut at pass 60 | cut at pass 60 |
| held for 50 passes, then let go | cut at pass 60 | at pass 110 |
| flag clear, `A6` 10 | cut at pass 60 | never |

The last row is the one thing the change takes away beside its aim: a cut
with the switch open at a load of 10 to 14. None of the 319 was one: the
flag had stood set 0.79 s or longer before each.

**Read on the car** (`116`, 23/12 night, 21 minutes moving;
`tools/closedflag.py`): **28 cuts, none at a load over 22**, and eleven
times the factory's rule would have cut there; the flag set for 1.61 s
before a cut at the median, 1.21 on release 7. The tools at the car go by
`--release 9`. Rollback: release 7. What he felt:
`docs/engine-health/refuted.md` D19, *Release 9 read*.

**What it leaves.** (1) *The cut's end is the factory's*: with the flag
set the cut ends only by the engine speed (`0x215FA`), the load not
asked. A pedal let go for the wait, the fuel cut, and the pedal then
taken up only as far as the switch keeps the injectors shut in both
images until it goes past the switch or the engine falls to about 1,320
rpm (was `docs/proposals.md`, C34; closed by the owner 24/12). (2) *A second rule is not touched*: with
`8A` bit 3 set (`0x21565`) the cut is armed by the flag and a compare of
`4E` with `CF50`, without a wait and before the ten bytes; what sets
that bit is not read, and every cut measured waited its 0.8 to 1.2 s, so
none was by it.

### The dashpot — how the air is let go at a release; read 1/1/2027

**Asked by the owner** (1/1/2027, after a drive in a new Škoda Superb: the
whole car jerks far less there at a release and in a change of gear — can
the ECU let the engine's work go less abruptly, the engine braking and the
fuel's cut kept?). The idle positioner is this ECU's dashpot (*The closed
throttle's flag*, above), and its rule is a map and a curve
(`python3 ecu/m96dis.py original.bin 0x2060B 0x206D0`; bank 8, run with
the air regulator every 20 ms):

- **The cell is `CF58`**, added to the idle's air demand at `0x053B0`
  (`CE8E` + `CF58` = `CE90`, which the positioner's characteristic turns
  into its outputs; *The altitude factor, the throttle model and the
  cap*, below).
- **Its target while the pedal is held** is a map of 8 × 8, slot `0x03AA`
  (`0xAEE6`; with the A/C on, `C5` bit 0, slot `0x03AC`, `0xAF8E`, the
  same bytes): by `D259` — 0 / 2 / 12 / 23 / 35 / 46 / 69 / 185 — and the
  engine speed, 1,000 / 1,520 / 2,000 / 2,520 / 3,000 / 3,520 / 4,000 /
  5,000 rpm. `D259` is made at `0x1828B`: the positioner's place in the
  plate's counts (`D260`, made of `CE8A` at `0x1826C`) less the plate's own reading
  (`0182`) — *reasoned*: how far the pedal holds the plate off the
  positioner — **and nought with the closed throttle's flag set**
  (`0x18281`). Its row at 0 is all nought, its row at 2 is 0 / 12 / 25 /
  44 / 60 / 79 / 94 / 106, its last 34 … 200: the positioner follows the
  plate up, further the faster the engine turns. While the target is at or
  over the cell, and `D25C` (a speed of the plate, `0x18310`–`0x18341`,
  not read to its end) is nought, the cell takes the target at once
  (`0x20667`–`0x20678`).
- **Once the pedal is let go the target is nought and the cell goes to it
  by a share of what is left, every 20 ms** (`0x20687`–`0x206C6`; the step
  `0x002C0`: the cell less the difference × the byte / 256; the period's
  word, `0x72C6`, is nought: every pass of the routine). The byte is a
  curve on the engine speed, **slot `0x03AE`, `0xB036`: 12 / 14 / 16 / 22 /
  28 / 34 at 1,000 / 1,520 / 2,000 / 3,000 / 4,000 / 5,000 rpm** — a time
  constant of 0.43 / 0.37 / 0.32 / 0.23 / 0.18 / 0.15 s. **With the A/C on
  another, slot `0x03B0`, `0xB052`: 5 / 8 / 13 / 22 / 28 / 34** — 1.0 /
  0.64 / 0.39 s to 2,000 rpm, the same above. (C52's note of 24/12 had this
  second curve for the clutch: it is the A/C's, and this car's ECU has no
  clutch switch — 0x280's clutch bit is never set.)
- **Switched off** (the cell nought) with `D140` bit 5 or `C0FA` bit 1
  set, a fault of the positioner (`C0EC` bit 0) or its adaptation not done
  (`C4C4` bit 6 clear); what the first two are is not read. **The brake is
  not among them**: on the car the plate falls alike with the brake pedal
  down (below).
- **A second set** of the four stands behind them — slots `0x03B2` to
  `0x03B8`: `0xAF3A` and `0xAFE2`, the map some ten counts higher, and
  `0xB044` and `0xB060`, the two curves byte for byte — reached by the
  variant's offset `C5C2`; which set this car runs is not read, and **a
  change of the curve is made in both copies**.
- **On the car** (`117`–`168`, releases in gear with the pedal let go for
  1.5 s and more; a scratch reading, as D28's): the plate falls from the
  flag to 37 % of its way in **0.37 / 0.31 / 0.27 / 0.24 s at 1,500–2,000 /
  2,000–2,500 / 2,500–3,200 / 3,200–4,200 rpm** (27, 82, 64 and 32
  releases), the curve's 0.33 / 0.29 / 0.25 / 0.20; over 4,200 rpm 0.26 for
  0.15, the positioner's own pace (*reasoned*). With the brake pedal down
  in the first 1.5 s the same to a count (42 releases against 259).

What a slower curve would do at a release, and what it would cost in a
change of gear: `docs/engine-health/refuted.md` D28, *Read again 1/1/2027*.

### The dashpot's pace over CAN — release 21, built and written 1/1/2027; on 1 by itself from release 22

**Read on the car** (`169` to `171`, `../docs/engine-health/refuted.md` D30): the kick × 0.79 ± 0.05 at 1 and × 0.81 ± 0.04 at 2, the cut 1.2 s behind the pedal and 1.61 s at the latest. **Release 22 begins on 1** (its set 1, `m59img.own_tune`).

- **Where**: the curve's lookup at `0x206AB` leaves for 24 bytes of ours in the common area (`0x06C68`), those for bank 9
  (`m59try.build_pace`, `build_order`'s `pace` part). The common area is full with them.
- **The rule** (`m59try.pace_share`): under 4,000 rpm the smaller of the ECU's own byte — the A/C's curve with that on —
  and the curve without the A/C cut by the step's part: 85 and 128 of 256, whole to 3,000 rpm and gone at 4,000. **12 / 14 /
  16 / 22 / 28 / 34 at 0, 8 / 9 / 11 / 15 / 28 / 34 at 1, 6 / 7 / 8 / 11 / 28 / 34 at 2.** Reckoned and not a table: a read of data
  from `0xC000` up is the RAM's whatever bank is named, and under it there was no room.
- **The step is the tuning's cell 12**, `pace` (`m59tune.PACE_CELL`), to release 20 cylinder 1's fuel at full
  throttle from 4,000 rpm; cells 15, 18 and 21 are spare. Over 2 is taken as 2, and `ecutune.py` sends none.
- **The fuel's cut waits for the air twice** (read for it, and corrected 1/1/2027 evening). Its count runs from the moment the load is at
  22 and under (release 9's rule, *The overrun's fuel cut*), and the load falls with the dashpot's air: *measured* on 97 releases in gear of `160`–`168`, the load there 0.42 /
  0.45 / 0.39 s behind the pedal in 3rd / 4th / 5th and the cut 1.19 / 1.01 / 0.81 s behind that, the table's 1.2 / 1.0 / 0.8. And its last gate wants `D262` bit 3, set at
  `0x184D6` while `CF59`, the dashpot's high byte, is under 5 — at the desk 0.75 / 1.1 / 1.5 s behind the pedal at 0 / 1 / 2 —, or the load under `D384`.
- **So with the factory's wait the pace of 2 cut too late for the owner's 2 s**: by the car's own load (11 and 37 times the dashpot's share, to 1.4 at the median of
  91 releases over 2,000 rpm), 1.98 s in 3rd at the median and over 2 s in 12 of the 91. The desk's check had let the load fall at once and read 1.57 s: it was the check's fault.
  **The wait is now 5th gear's 0.8 s in 2nd, 3rd and 4th as well** (`0xADF4`, the two warm columns, 60 / 60 / 50 to 40; a recipe's `cut_wait`, `m59img.cut_wait_cells`).
  The desk with the car's load: **1.31 / 1.46 / 1.63 s behind the pedal at 0 / 1 / 2 from 2,500 rpm in 4th, 1.37 / 1.56 / 1.73 from 2,050 in 3rd, 1.73 the latest met**; with the factory's wait the same check fails at 2.13.
  At the pace of 0 the cut so comes 0.4 s sooner than release 20's in 2nd and 3rd, 0.2 in 4th; some one release in 25 in those gears, the pedal back within that time, gets a cut it did not get before.
  **Under some 2,000 rpm the factory's own cut comes as late as 2.1 to 2.5 s** (four of `164`–`168`'s), near the speed it needs; that is as it was.
- **The desk driven by eight recorded releases** (`m59replay.py`'s way, the three paces over CAN): at 0 the cut within 0.03 s of the car's own in six; the other two began at 1,846 and 1,892 rpm, at that speed's edge.

### Cylinder 2's sound at 2,000 to 3,000 rpm — release 21, built 1/1/2027

*The owner*, 1/1/2027: the knocks the ECU books to 2 there spoil the record of every drive, and are most likely the exhaust's
resonance; gone altogether if it can be, only there, and not at full throttle.

- **The threshold table knows no throttle** (ten rows of engine speed by five of noise, a table a slot), so the condition is in the
  decision's own code (`m59try.build_knock`, `hum_limit`): slot 3, `A4` 50 to 75 (2,000 to 3,039 rpm), **the plate `B9` under
  120 counts, 52°** — **a level over the ECU's own limit is then held to that and a quarter of it.** One that does not pass
  is no knock: no retard, in no count, in no ring. It goes on with `F5` for `FA`, as a decided one does, so the slot's reference does not
  learn the sound. The level outright (`D296`, 179) counts as before.
- **Why a quarter**: the thirteen of `167` with their level stood at 1.03 to 1.18 of the limit. The table's own highest anywhere is 6 %
  over cylinder 2's there, which would leave eight of the thirteen.
- **Why the plate and not the full-load flag** (the audit's A037.1a; the flag, `88` bit 0, in the image's first build): the flag comes up
  at 65 to 70°, 149 to 161 counts, but in the first hundred seconds behind a start under 4,200 rpm only after ten seconds (*The
  lambda controller*, below), and the quarter would have held at a floored pedal till then. The plate's count is there from the first pass. The car's sounds stood at
  34 to 112 counts. At the desk, full throttle just started and the flag still down: every one of 2's levels within the quarter decided (`preflash.py`, `hum`).
- **Behind it the retard's room, and it is not cylinder 2's alone** (`0xA1ED`, `m59img.RETARD_AT`; a recipe's `retard`): 12 and 14 at 2,000 and
  2,520 rpm to 6. **The table has one row an engine speed for all four and knows no pedal: any one cylinder knocking by itself there, at full
  throttle too, is held back 6° at the most** (two and more together have the table's other column, as ever). The row at 3,000 rpm is the
  factory's 14; between two rows there is no step of the way, the lower one holds. At the desk, one cylinder alone knocking,
  each of the four in turn: 5.25° at 2,200 and 2,700 rpm, 13.5° at 3,030 and 3,400; on release 20 11.25 and 13.5° at the first two.

## The lambda controller — read 16/12/2026

Found by the independent audit's A006.2 and **read again here, every
address below, in `m96dis.py`'s listing of the original** (the review's
own interpreter was not used for it; `docs/engine-health/audit-responses.md`,
A006.2). *Read* means the instructions say it; *not known* means they
do not.

**The memory window is a decision**, not a datasheet fact: file offsets
below `0xC000` are the same logical address; code at or above `0xC000`
runs at `0xC000` + (offset mod `0x4000`), and a relative jump or call is
resolved on the 16-bit logical address (`m96dis.py`'s docstring). Every
routine below resolves consistently under it.

- **What VCDS shows** (selector table at `0x81B6`, four bytes a group,
  handlers at `0x087E` + 2 × (selector − 1), the word read in the
  common window — `ADD F4,#087E` at `0x2CDD6`; selector `0x16` reads
  `0xD901` at `0x08A8`, the bank's `0x2D901`; corrected 16/12 after
  A007.5, it read `0x2087E`): **033.1 and 001.3**
  through `0x2D901` the high byte of the controller `C802` (`C803`;
  unity `0x8000`, 0.78125 % a count); **033.2 and 031.1** through
  `0x2D9AD` the front probe `C816` less 38 (5 mV a count); **036.1,
  031.2, 037.2** the rear probe `C817`; **037.3** `C86D`, one of the rear
  loop's timing terms; **032.1** `C829` (centred), **032.2** `C825`;
  **006.4** `C00D`; **004.4, 006.3** `9A` (the intake air, G42);
  **001.2** `9B` (the coolant, 0.75 × `9B` − 48 °C). The load field of
  **002.2, 005.2, 006.2, 010.2, 014.2, 022.2, 023.2, 028.2, 037.1** is one
  handler, `0x2D88E`: **floor(256 × `A6` / D)**, D = floor(`CA92` / 100)
  — the gain maps' load axis `A6` scaled by a dynamic D, never `A6`
  itself. A handler for raw `A6` exists (`0x2D8B7`); no group 001–146
  selects it.
- **The update** (`0x4C49`–`0x4D37`): the probe byte `C816` against
  `0x71A9` (**125**, 435 mV on 033.2's scale) at `0x4C71` — a switching
  threshold, not a lambda; after a crossing the mask `C81B` (reloaded
  from `D337`) holds the old side. `D337` is the curve `0xA7FD` on
  engine speed (55 at 720 rpm, 25 at 2,200: about 53 at the idle). The
  asymmetry `C81A` = `D336` + `D339` + `C874` + `C88C`, each about 128,
  saturating (`0x4CA1`–`0x4CF1`); above 128 the high side waits that many
  updates (`C819`), below it the low side.
- **The step** (`0x4D38`–`0x4DC1`): while waiting it holds; on an
  accepted crossing it moves `C802` by 16 × `C81D` (**the jump**), else
  by `C81C` (**the ramp**); the high side subtracts, the low side adds;
  limited by `CEC0` (low) and `C808` (high, `0x71AA`, 160, as the high
  byte on the ordinary path). **The update's period: 10 ms, one each
  pass** — *measured* 19/12 on the ECU's own frame, which carries
  `C802` whole every 10 or 30 ms (`91`'s warm stop: the ramp of `…-swing6`
  steps 6 counts between frames 10 ms apart and 18 between frames 30 ms
  apart, every one; `tools/ecuframe.py --lambda`).
- **The hold after a crossing, read instruction by instruction**
  (16/12 night; `0x4C4C`–`0x4C67`): while `C81B` is not zero it is
  counted down one an update, **the probe is not read**, the side is
  the old one (`FC` bit 5 copied to `F4` bit 2) and the crossing flag
  (`F4` bit 1) is cleared — no crossing is accepted for `D337` updates
  after one (reloaded at `0x4C97`; about 53 at the idle, 25 at 2,200
  rpm). The step routine then ramps through the hold.
- **The cycle at the idle** (*reasoned* from the above and the three
  logs of 001 alone, `docs/engine-health/evidence.md` S1, *What sets the
  cycle*; the update's period inferred here, measured since, below): the ramp at the
  idle is 10 counts of `C802` an update (0.0305 %) and measures about
  2.6 %/s, so **an update is about every 10–12 ms and the hold about
  0.55–0.65 s**. With the gas reaching the probe a time *Td* after the
  injection, a crossing is accepted *Td* after the command passes the
  middle, or when the hold ends, whichever is later. **Jump over ramp
  is 54 updates at the idle (16 × 34 / 10), the hold's own length**:
  the jump takes the command back to about the middle and the ramp
  runs on from there. If *Td* is under the hold the half cycle is the
  hold and the peak (jump + ramp × hold) / 2; if over, **the peak is
  ramp × *Td*, whatever the jump, and the half cycle 2 *Td* − jump /
  ramp**. The logs read a mean half cycle of 0.68–0.76 s, uneven from
  one to the next: the second case, *Td* about 0.6 s. **So the ramp
  sets the swing's height and the jump over the ramp its period**; a
  period shorter than 2 *Td* is not to be had from any map, and the
  hold's curve `0xA7FD` is not what limits it.
- **The cycle measured, update by update** (19/12/2026, `91`'s warm
  stop of nine minutes on `…-swing6`, the ECU's own frame;
  `tools/ecuframe.py --lambda`): **an update every 10 ms**, the ramp 6
  counts an update (1.83 %/s; the map's 6 unscaled, so the factory's 10
  was about 3.05 %/s, where 001 at 0.78 % a step read 2.6), **the jump
  0.98 %** (16 × 20 counts, ± one ramp), **half cycles 0.63 s up and
  0.68 s down** (the quartiles 0.52–0.79), the period 1.31 s (1.24–1.48
  over three-minute pieces), the peaks +1.14 / −0.96 % about the
  median, **the gas's time *Td* 0.55 s** (the controller crossing its
  median to the next jump; quartiles 0.44–0.64) — the reasoning above,
  measured: *Td* over the hold, the peak ramp × *Td*, the period as
  `81`'s on the factory's gains (jump over ramp unchanged). **The two
  sides are not alike**: a jump down follows the probe reading rich at
  once (0 ms, the quartiles 0–11), a jump up follows the probe reading
  lean by 87 ms (9–129) — about nine updates of wait on the lean side,
  the asymmetry `C81A` (*reasoned*: the rear loop's `C874` with the
  rear probe at 0.63 V, the bias map's share not read). In 103 of 387
  jumps up and 57 of 390 down the probe's last frame (every 40 ms)
  still stood on the old side: the ECU read a crossing the frame did
  not catch.
- **The crossing to the jump, at every conversion** (21/12/2026;
  `103`'s warm stop of eight minutes and `102`'s cold standing idle on
  `…-tel7`, the front probe every 10 ms on 0x6B3; `tools/ecuframe.py
  --lambda`, of the jumps seen between two frames one pass apart):
  **the jump down comes 11 ms after the conversion that read rich**
  (the quartiles 10–12) — the update of the next pass; **the jump up
  101 ms after the one that read lean** (70–122 on `103`; 102, 101–133,
  on `102` from its second minute) — **nine or ten updates of hold
  with the command at its bottom**, the asymmetry `C81A` at 118–119
  (*The rear loop and the bias*). **No crossing went unseen** (138 and
  91 jumps): what 40 ms missed was the probe gone back — in 24 of
  `103`'s 72 jumps up and 14 of `102`'s 52 the probe stood rich again
  at the jump, the next cylinder's gas (`docs/engine-health/evidence.md`
  S1, *The probe at every conversion*), and **the hold ran on through
  it**, as the code has it: the crossing is taken once and the wait
  counted down.
- **The gains** (`0x13BF3`–`0x13D0B`): the ramp from slot `0x02D8`
  (map **`0xA57F`**: engine speed 800 / 1,400 … rpm, load `A6` 30 / 35 /
  46 …, data at `0xA593`, first row 11 11 18 18 …), the jump from slot
  `0x02DA` (map **`0xA5D3`**, 840 rpm first, data at `0xA5E7`, first row
  35 35 51 …, 51 everywhere else); each × `0x80` (`0x71B5`, `0xC0`, when
  bit 0 of the caller's `F8` is set) and doubled, so **2 × floor(raw /
  2)**: 11 and 10 act alike, 9 and 8 alike. Then the ramp × the curves
  of slots `0x02E6` (**`0xA821`**, on the coolant `9B`: 32 to `9B` 104,
  64 from 157, about 70 °C) and `0x02E8` (**`0xA82F`**, on `CF70`'s high
  byte: 64 from 115, i.e. from 0.90; 83 at 0.40), the jump × `0xA82F`
  alone. At a warm idle `0xA821` reads 64 (001.2 shows the coolant);
  **`0xA82F` reads 64 only if `CF70` stays at 0.90 or above, which is
  assumed, not read**: `CF70`'s high byte has a handler (`0x2D924`,
  selector `0x19`) that no group 001–255 selects, and 032.2 is `C825`,
  another term (A007.5). States in `C911` bypass
  the maps for fixed gains (`0x71B3` 28, `0x71B4` 84); `D160` bit 3
  scales by `D15F`. What sets either at the idle is *not known*.
- **The ramp off the idle, and a lift from a pull** (28/12/2026, for the
  hesitation of `docs/engine-health/refuted.md` D29). The ramp's map
  rises with the engine speed: its rows at 3,000 / 4,000 / 5,000 / 6,000
  rpm read 52–56 / 71–74 / 73–89 / 98–101 counts an update, **16 to 31 %
  of the controller a second** for the idle's 3 (11 counts, which act
  as 10; 6 on the images with `swing6`). *Measured* on `146` at 2,758 s, the controller
  on every frame: **in a lift from 5,640 to 4,670 rpm, the load 13 to
  18, it ran at 25.2 to 25.8 % a second throughout** — not the map's 27
  falling to 23: **the ramp's cell (`C81C`) is looked up in the slow
  loop, and through a lift it stands at what the pull left in it**, 84
  to 90 counts on the desk driven by that stretch (*The ECU at the desk
  driven by a recording*; `C911` stands at nought there throughout, so
  no state of it is in this — it was first read as the fixed 84 of
  `0x71B4`) —, **and in the pull that
  followed, the load 144 at 4,570 rpm, at 22.4 %** — the map's last
  column there, 72 counts, 22.0 %. Its lean limit is −25 %. So a loop
  that closes in a lift of 0.7 s on a probe still rich has the
  controller at −19 % when the plate opens, and at the limit 0.3 s
  later (`docs/engine-health/plan.md`, *Release 16*, C71).
- **Who closes the loop, and when** (28/12/2026, `docs/proposals.md`'s
  F27; the original's code, as every image's). **The verdict is the slow
  loop's, not the 10 ms pass's**: `0x128B4`–`0x12B18` works it out into
  `D33D` and `D33E` once a turn, and the pass only copies it
  (`0x24E6E`: `D33E` bit 4 into `C804`'s bits 2, closed, and 4, the
  controller alive, with the probe ready; `0x4C11` holds the
  controller's word `C802` at nought while bit 4 is clear). `D33E` bit 4
  wants, of `D33D`, bit 0 set (the coolant) and bits 2, 3 and 7 clear,
  `D33E`'s bit 1 set (the times behind the start run out), bit 2 set and
  bit 0 clear, `88` bit 2 and `D335` bit 6 clear. Two of them are the
  pedal's:
  - **`D33D` bit 3, full load**: set while the full-load flag (`88`
    bit 0) stands with the engine speed `A4` over 15 (`0x71EA`, 600
    rpm), and for a time behind a load that rose or fell fast (`D3C3`
    bits 0 and 1, the timers `CED8` and `CEDA`).
  - **`D33E` bit 0, the overrun**: with the idle switch closed (`88`
    bit 1) it bars the loop **only with the load `A6` under 22**
    (`0x71F7`) and the engine speed at 29 and over (`0x71F8`, 1,160
    rpm) — and whatever the switch, while `D0B4` or `CD3A` is not
    nought, `94` bit 1 is clear, `8E` bit 4 is set or the timer `CED4`
    runs.
  **A turn of the slow loop is 0.08 s at the idle and 0.7 to 1.2 s at
  full throttle from 4,500 rpm** (the desk at the car's pace; *The car's
  pace*). **So in a lift from a pull** the loop closes where a turn's
  verdict falls in the first tenths of a second behind the switch,
  while the manifold still holds a load of 22 and over (128, then 52 on
  the desk 0.01 s behind it; under 22 the overrun bars it), or in the
  moment the pedal goes down again before the full-load flag is up —
  **and it then stays closed until the first verdict behind the
  full-load flag, up to a whole turn into the pull**, the controller
  running lean on a probe the enrichment left rich. A verdict that
  falls in neither leaves the loop open through the lift. **Which it is
  is where the slow loop stands when the pedal comes up**: *The ECU at
  the desk driven by a recording* has the same lift at forty moments.
  **From release 16 the controller is held at nought while the
  full-load flag stands** (C71, variant B; *Release 16*): the 10 ms
  update's own test of bit 4 (`0x04BF7`: `JBC FC,4` to the hold at
  `0x4C11`) goes through twelve bytes of ours that take the same hold
  with `88` bit 0 set. The loop's verdict is left as it is — only what
  a closed loop does with the fuel while the plate is wide open.
- **When the full-load flag rises** (`0x184E7`–`0x18557`, read
  28/12/2026 for that hold, and at the desk; **who waits, 30/12/2026**):
  the plate over its curve sets it **at once from a hundred seconds
  behind the start on, at any engine speed**. `0x13813`–`0x1383F` adds
  up the tenths of a second since the start in `CD56` and at 1,000
  (`0x6D00` + `0x0373`, 10 hundreds) sets `D262` bit 2, which stays;
  this routine reads it as `FF` bit 2. Before that it is at once from an
  engine speed `A4` of 105, 4,200 rpm, or in intake air of 50 °C and
  over (`9A` at 131), else only once the plate has been open for the
  timer `CD58`, ten seconds. *Measured*: in all 48 pulls opened under
  4,000 rpm on `146`–`166` the loop was open and the controller at
  nought in the first second. **Until 30/12 this said that a floored
  pedal under 4,200 rpm leaves the loop closed for ten seconds**: that
  is an engine just started, as the gate's is, seconds before what it
  asks (`m59replay.py` and `lab/drive.py` set `CD56` past it since).
- **The bias** (`0x12BFE`–`0x12C3E`): `D336` = the map of slot `0x02DC`
  (**`0xA627`**, or **`0xA70B`** at pointer offset `0x12`; the two are
  byte for byte the same; first row 123 123 123 129 …) **plus `C539`
  (0–16)**; `D3D8` bit 3 bypasses the map. `D339` is `0xA807` on the
  coolant (178 cold, 128 from `9B` 144, 60 °C). **Which way it works,
  what a step of it is worth and what fills `C539`**: *The rear loop
  and the bias*, below.
- **The rear loop** writes `C874` (`0x1B522`; `0x0D86E` only sets it to
  128), which enters `C81A` at `0x4CBF`: the rear probe moves the
  front's asymmetry. It is a PI controller whose integrator stands
  still at the idle and is still applied there (*The rear loop and the
  bias*).
- **The output**: `C806` = `C802` × `C824` (032.2's multiplicative
  cell) × `CF70`, each doubled and saturating (`0x29636`–`0x29653`).
  The call for a second bank at `0x2962B` is skipped always (`CMPB
  00,#00; JE`): one bank. From `C806` to the injection time
  (`0xE97E`, `0xEA6C`, `0xEBBE`, with the per-cylinder factor
  `0x048A`+i) is the review's static trace, not read again here.
- **The adaptations — learnt, applied, limited, reset** (read 22/12, *the
  owner's* question: what moving the fuel's constants to where 032 stands
  would do). **Three cells, two alive**, each a word in the kept RAM with
  a low word of its own under it: `C824` the factor (032.2, `0x8000` =
  1.0), `C828` the idle's additive term (032.1, signed about nought) and
  `C82C`, a second additive term that the calibration switches off
  (`0x71CE` = `04`: bit 2 set, and `0x29E5B` writes it nought on every
  pass; bit 0 would do the same to `C828`, bit 1 to `C824`). **Learnt**
  at `0x29D40`–`0x2A01D`, each in its own range of the engine's
  (`C2` bit 1 the factor, bit 0 the idle's term, bit 2 the dead one),
  moved by `C830` — looked up afresh on every fifth pass — through a
  filter whose constants are `0x71D0`–`0x71D4` (*not read through*).
  **Applied**: the factor multiplies the controller into the fuel on
  every pass (*The output*, above) — at the idle, at part load and at
  full throttle, the loop closed or open; the idle's term is **`C82E` =
  `C828` × 640 / the engine speed + `C82C`** (`0x2A022`–`0x2A05A`), × 50 /
  256 added to the injection time after the load and its factors
  (`0x0E47E`–`0x0E498`, before `CFDC` and the least time `0408`; left out
  while `94` bit 7 stands, *not read*) — **a time added to every pulse
  that falls as the engine speed rises: a mass of fuel a second**, the
  cell's whole per cent at the idle and a share that shrinks as the
  fuel's flow grows. **Limited**: the factor is held to ±25 %
  (`0x71B6` `A000`, `0x71BA` `6000`) and files **P1128 at +22.7 %, P1127
  at −22.7 %** (`0x7C8C` `9D0E`, `0x7C8E` `62F2`; entry `3A`, by
  `0x19B4F`); the idle's term is held to ±18.0 % (`0x71BE` `1700`,
  `0x71C2` `E900`) and files **P0171 at +17.2 %, P0172 at −17.2 %**
  (`0x7C90` `1600`, `0x7C92` `EA00`; entry `3C`, by `0x19BA0`). VW's ±10 %
  for 032 is the workshop's reading of it, not a limit of the code. A
  second pair of limits (`0x71B8`/`0x71BC` ±22.8 %, `0x71C0`/`0x71C4`
  +17.5 / −14.8 %) stands in while `D3A2` bit 7 does, and `0x199AE`–
  `0x19A50` watches how far a cell has moved since its last look
  (`C90A`, `C908`) — both *not read through*. **Reset** by one routine,
  `0x03E2B` — `0x8000` to the factor, nought to the two terms and the
  low words — called by the clearing (`0x2F742`), by `0x0C45F` and at
  the start when a factor in the kept RAM is outside ±25 %
  (`0x0D7BD`–`0x0D7E5`). **Nothing else reads the cells**: the
  diagnosis above, VCDS's two handlers, a copy at `0x031EE` and the
  frames of this project.
- **Where each cell learns — the ranges and the gate** (read 28/12/2026,
  *the owner's* question: do the closed throttle's states in ordinary
  driving teach the idle's term; `0x2A065`–`0x2A10F`, called on every
  fifth pass of the routine above). **The range is chosen by engine
  speed, air and load, and by nothing of the throttle**: `C2` bit 0, the
  idle's term, **under 1,200 rpm (`0x71D8` 30) with the air `4E` under 80
  (`0x71D6`; 5.54 g/s)**; bit 1, the factor, **from the air 100
  (`0x71DA`; 6.93 g/s) with the load `A6` at 32 and over (`0x71DC`)**;
  bit 2, the dead third cell, asks under 2.4 g/s (`0x71DE` 35) with `A6`
  at 200 and over (`0x71E1`) and under 12 (`0x71E2`) at once, and is
  never set. Between the two — 5.54 to 6.93 g/s, over 1,200 rpm under
  6.93 g/s, `A6` under 32 — nothing learns. **The gate** (`F8` bit 3,
  for both cells alike): the coolant over 69 °C (`0x71E3` 156); the
  throttle model's load `D0D2` at or under the curve of slot `0x02FC`
  (`0xA83D` on engine speed: 90 at 840 rpm, 94 at 1,800, 104 at 2,400,
  120 at 2,600, 150 from 3,000 to 4,000, 130 from 5,600; kept in `D33B`
  at `0x12B33`); `88` bit 0 clear — **the full-load flag** (set
  `0x18557`, cleared `0x18552`: the plate over the curve of slot
  `0x0182`, 149 to 161 counts, 65 to 70°, four counts of hysteresis;
  with the plate's signal faulted `A6` over slot `0x0184`'s 130 to 145),
  **not the idle switch, which is bit 1** (*The closed throttle's flag*);
  `C2` bit 7 clear — the intake air at 65.25 °C or under (`0x71E4` 151,
  register `9A`, `0x12B3E`) and none of eleven fault bits (`C0EA` to
  `C107`, `0x12B4A`–`0x12B9F`); the venting valve's test not running
  (`D22B` bit 2); `8E` bit 4 and `D1D5` bit 0 clear and `D3A2` bit 5 set
  (*not read*); **and the front loop closed (`C804` bit 2) through 26 of
  these evaluations, 1.3 s** (`0x71E5`; the count `C833` starts anew
  whenever the loop opens). While the gate is shut the filtered
  controller `C830` is started anew from its middle on every pass
  (`0x29D39`). *Measured* on
  the frames of `90`–`146` (57 captures, 215 steps of the idle's term
  and 275 of the factor; `docs/engine-health/lambda-adaptation.md`,
  *Where each cell learns*): with the air on the frames 202 of 205 steps
  of the term and 247 of 252 of the factor lie inside these ranges by
  the frames' own cells, the rest at an edge a frame apart; none under a
  coolant of 70.5 °C, with the loop closed for less than 2.6 s, with the
  intake air over 64.5 °C or the plate over 62°; the idle's term never
  stepped over 1,160 rpm. **And every step came with the tank's venting
  valve at nought** (`D3A5`, 070.1; all 252 of the factor's and all 205
  of the term's from `92` on, where the valve is shut for a quarter of
  the standing idle and a third of the steady light cruise): **one of
  the three bits not read is the venting's phase** — the likeliest
  `D3A2` bit 5, in the venting's own block (*measured*; the bit itself
  *not read*). So the two cells are learnt on the injectors' fuel alone,
  and what the canister gives — 1.6 to 2.8 % of the fuel at the light
  cruise through a drive's first hour — is left to the controller.
- **The 2018 remap** changes none of `0xA57F`–`0xA83C`.

### The rear loop and the bias — read 18/12/2026

Asked by the owner: is a richer mean through the bias map workable, and
would the rear loop take a shift of one or two steps back? Read in
`m96dis.py`'s listing of the original, the words of `C874` and `C539`
searched at every byte position and not only along the disassembler's
sweep. **The 2018 remap changes no byte of `0xA57F`–`0xAA40` nor of the
constants `0x71A0`–`0x7220`.** A table's axis type is the register it
is read on (164 = `A4`, engine speed at 40 rpm a unit; 166 = `A6`; 155
= `9B`; 240 = the caller's `F0`); the rear loop's tables are read at
pointer offset 0 (`C5EA`; at `0x12` those slots do not hold these tables).

- **Which way the bias works** (`0x4CF6`–`0x4D1D`, `0x4D4E`–`0x4D82`):
  `C81A` above 128 — on the crossing from lean to rich the controller
  **holds `C802` at its top for `C81A` − 128 updates**, then jumps
  down: **richer**. Below 128 it holds at the bottom after the crossing
  from rich to lean: leaner. One count is one update of hold, and one
  update more in the cycle.
- **The map** (`0xA627`): rows `A4` 21, 33, 35, 40 … 125 (840, 1,320,
  1,400 … 5,000 rpm), columns `A6` 28, 30, 35, 39 … 130. **The idle's
  three cells (840 rpm, `A6` 28 / 30 / 35) are 123 and are the only
  cells under 128**; every other cell is 128 to 137. So the factory
  holds the idle five updates on the lean side and the rest of the map
  up to nine on the rich. At a warm idle `D339` is 128 and `C88C` is
  128 outside the converter's diagnosis (`0x1B52D` puts `D345` there
  only while `C88D` bit 0 is set): **`C81A` = 123 + `C539` + (`C874` −
  128)**.
- **What a step is worth** (*reasoned*; `lambdasim.py`, the update
  above against a pure delay of 55 updates — a crude engine, good for
  the size only): the hold keeps the command at its peak, ramp × the
  gas's time, for one update in a cycle of about twice that time, so
  **a step moves the mean by about half a ramp: 0.014 % of mixture at
  the factory's 10 / 34, 0.008 % at 6 / 20**. The factory's −5 at the
  idle is −0.08 % (−0.045 % at 6 / 20). The byte's end, +127, gives
  +0.9 % (+0.5 % at 6 / 20) and a cycle of 243 updates for 116.
- **`C539`** (`0x12BFE`–`0x12C1A`): read, limited to 16 and written
  back (the lower limit's branch is never taken). Zeroed at `0x0D751`
  with the controller's reset. **No other instruction names it.** Two
  indexed arrays start under it (`C504` + `FC` at `0x02F91`…, `C51E` +
  `F2` at `0x12294`) and would reach it at index `0x35` / `0x1B`; their
  indices were not followed. **What fills it is a tester** (read 24/12):
  KWP1281's adaptation writes `C534`–`C53D` by its channels 1 to 10
  (`0x2C8AB`–`0x2C8DE`; the pointers at `0x0530`, the defaults at `0x0544`,
  `C539`'s 0) — 1 the idle speed, 2 and 3 the transient fuel on a rise
  (`C535`, × 1.0–2.0) and on a fall (`C536`, × 0.90–1.10), 6 this one, 8 the
  start's fuel, 9 the spark, 10 the injection's factor. Whether this ECU
  takes the login they ask for is *not known*, and an adaptation written by
  VCDS is the owner's alone.
- **The rear loop is a PI controller** (`0x1B171`, called from
  `0x1949E`: the set point and the actual value; `0x1B2D9`, called from
  the task at `0x1AC49`: the controller; its gains loaded at
  `0x1F811`–`0x1F8EC`):
  - **The actual value**: the rear probe's byte `C817` (036.1's: less
    38, 5 mV a count, `0x2D9BB`) through the curve of slot `0x031C`
    (`0xA9B3`, falling with the voltage: 255 at raw 48, 128 at 125, 107
    at 173, 25 at 192) into `C87B`, **averaged over one cycle of the
    front loop** into `C87E` (the states of `C87F`, table at `0x07F0`;
    `0x7209` bit 5 is clear).
  - **The set point** `D343`: the map of slot `0x0306` (`0xA87F`), 113
    in every cell the idle and part load reach — raw 164, **0.63 V** on
    036.1's scale — less a filtered offset (`C872`, 128 = none) that
    only follows the converter's diagnosis.
  - **The error** `C877` = set point − actual + 128, shaped by the
    curves of slots `0x030C` (`0xA93B`, for the integrator: 192 at 77,
    129 / 127 at 126 / 130, 64 at 179) and `0x030E` (`0xA951`, for the
    proportional part: 153 at 77, 121 at 179). A rear probe under 0.63 V
    asks for richer.
  - **The proportional part** (`0x1B3E2`–`0x1B43C`): (shape − 128) ×
    `D341` × 4 / 256, × `C87A` / 256, × `D340` / 128. `D341` is the
    curve of slot `0x0312` on register `A5` (69 … 26), `C87A` that of
    slot `0x0310` on `C8F8` (255 … 0); **what `A5` and `C8F8` are is
    *not known***. `D340` is the map of slot `0x0308` (`0xA8B3`): **255
    at 840 and 1,000 rpm**, 128 at 2,400, 83 at 4,000.
  - **The integrator** (`0x1B44B`–`0x1B4D0`): 24 bits, `C86A`–`C86C`,
    the top byte the value; each call adds `D342` × (shape − 128) ×
    0.3125 in 65,536ths of a count (`D342`: slot `0x0318` on `A5`, 16 …
    9), so **at most 320 / 65,536 of a count a call** — a count in 205
    calls at the largest error, the whole range in 26,000. **Limited to
    −128 … +127** (`0x7203`, `0x7204`: the byte's own range). `C86D` is
    its value rounded, and **037.3 shows `C86D`** (`0x2D95D`). It acts
    as `C86D` × `D340` / 128. **The call's period is *not known*.**
  - **`C874`** = 128 + (proportional + integral), limited to the byte.
  - **When the proportional part runs** (`C873` bit 1): `D33F` bit 1
    (`0x1F811`–`0x1F855`: `D0AC` at 100 or over, `0x7207`, and six
    fault and state bits clear), the front loop's `C804` bits 1 and 2
    for ten calls (`0x71FE`), `C0FE` bits 3 and 4, `C106` bit 7 and
    `C90C` bit 4 clear, and no diagnosis running. **Neither engine
    speed nor load is in it.** Whether `D0AC` reaches 100 at a warm
    idle was *not read* — **and on the car the proportional part runs
    there** (*measured* 21/12, `103`'s warm stop, the hold on the lean
    side read at every conversion against the rear probe, half a minute
    at a time, 037.3 at −1 throughout): **no hold with the rear probe
    at 0.535 V** (the jump up 10–11 ms after the lean reading, as the
    jump down), **2 updates at 0.555 V, 7 at 0.575, 9 to 12 at
    0.59–0.65 V** — `C81A` from 128 or over down to 118 as the rear
    probe climbed through the stop's first three minutes. The map's
    123 and the integrator's −1 doubled give 121, seven updates; the
    rest, +7 to −2 counts, is the proportional part following the rear
    probe about its 0.63 V. In mixture it is what *What a step is
    worth* says: ten updates at 6 / 20 are under 0.1 %.
  - **When the integrator integrates** (`C873` bit 0): all of that and
    `D33F` bit 0 (`0x1F858`–`0x1F886`): **`A4` from 38 to 100 —
    1,520 to 4,000 rpm** (`0x7206`, `0x7205`) — and **`A6` between the
    curves of slots `0x0314` and `0x0316`** (from 48 up to 1,920 rpm
    and 38 from 2,000; up to 110 at 2,800 rpm, 90 at 2,920–3,200, 80 at
    4,000), and enough air through since the diagnosis last ran
    (`C864`–`C866`, `0x71FC`).
  - **So at the warm idle** (780 rpm, `A4` 19, `A6` 27–33) **the
    integrator stands still, and what it learned on the road is still
    applied, doubled** (`D340` 255); the proportional part follows the
    rear probe there if its conditions hold.
  - **It is kept**: the block that resets the loop's other cells
    (`0x0D7F7`–`0x0D8A0`, `C874` to 128 among them) does not write the
    integrator; `0x0C474` and `0x2F75A` set it to `0x7202` (−2), the
    first beside the front controller's `C812` / `C814`. *Reasoned*:
    it outlives the key like 032's cells, and goes with them.
- **What this says of a richer mean through the bias map**:
  1. **One or two steps are 0.01–0.03 % of mixture** — nothing any
     reading on this car could show, and less than the factory's own
     −5 there.
  2. **The rear loop would not integrate an idle-only shift away**: at
     the idle it does not integrate, and on the road, where it does,
     the idle's cells are not in play. Its proportional part answers
     the rear probe, not the map, and is small against a real shift
     (the shape's whole range is −7 … +25 before the gains).
  3. **But the rear loop's own terms at the idle are larger than the
     edit**: a rear probe at 0.14 V (two of the five warm-idle logs
     of 036 on file have a median of 0.14–0.20 V, the other three
     0.58–0.59 V; the ninth decile of all five 0.59–0.65 V) asks +11
     steps at `D341` 36 and `C87A` 128,
     up to +43 at their largest, and the integrator's stored count
     acts twice over. The idle's asymmetry is what they make it, not
     the map's 123.
  4. **A shift worth having is tens of steps**: +40 … +127 for +0.25
     … +0.5 % at 6 / 20, with the cycle 1.35 to 2.1 times as long —
     the mean bought with a slower, more lopsided swing, against what
     the 6 / 20 image was built for. The map's own largest cell is
     +9.
  5. **Across the integrator's window an edit would be taken back**:
     there the loop holds the rear probe at 0.63 V with ±127 counts
     against the edit's few.
  6. **There is an instrument after all, for the direction**: 037.3 is
     the integrator and 036.1 the rear probe it steers by — a rear
     probe sitting over 0.63 V at the idle is a mean gone rich. Neither
     gives its size.

### The converter's diagnosis — read in outline, 28/12/2026

Asked by a fault: **P0422** on the display after release 15's first drive
(`docs/engine-health/evidence.md`, *Other*), the first on this car. Read in
`m96dis.py`'s listing of the original, **in outline**: what is compared and
when is followed below, the window and the thresholds as numbers since the
same day (the table's base register resolved, below); nothing of it was run
at the desk. No image changes a byte of it.

- **Where it is filed.** Entry `0x32` of the fault table is P0422 (the
  generic table at `0x7460`, VCDS's numbers at `0x79EE`). The result is
  three bits: `C126` bit 7 *done* — the converter's bit of the readiness
  byte `C51D`, which `0x12128` builds from the done bits of `C126` /
  `C127` and the fault bits of `C106` / `C107` —, `C106` bit 7 *fault*,
  `C8FC` bit 7 *running*.
- **VCDS 046 shows it** (the selectors `01 B6 3F 6E`): engine speed
  (`0x2D836`), **the converter's modelled temperature** `D0AC`, 4 × raw −
  48 °C (`0x2D86D`), **the amplitude figure** `C8C4` (`0x2E404`, 046.3)
  and the result (`0x2DC05`). 046 is a basic-setting block
  (`docs/engine-health/vcds.md`), and under it (`D3D9` bit 0) the test
  takes its own window and threshold.
- **What is measured** (`0x2B2EB`–`0x2B930`): the front controller's
  deviation (`C802` from `0x8000`) times the air (`4E`), through two
  low-pass filters (`08FE[26]`, `0900[26]`; register `26` = `0x7384`) and a
  curve (slot `0xB6`), is **a modelled rear-probe signal** (`C8C8` /
  `C8C9`) — what a converter at the limit would let through. The model and
  the real rear probe (`C817`) are each high-passed, rectified and
  low-passed into an amplitude (`C8C7` the model's, `C8C5` the probe's,
  scale `08D6[26]`). **Each evaluation is `C8C6` = the probe's amplitude −
  the model's + `08E3[26]` (133)**, summed (`C8F2` / `C8F4`) and counted
  (`C8F6`); the mean is `C8C4`.
- **The table behind `FC`** (`0x049E7`, `0x2B2D8`: `FC` = the byte `C5A2`
  + the word at `0x6D00`, which is `0x6D00`): a variant's table, and
  **variant 0 is this car's by its own figure** — `015F[FC]` then reads
  141, 141 / 256 = **0.55, the limit VCDS's label gives 046.3**; another
  variant reads 29.
- **When it runs** (`0x2B5E5`–`0x2B6CD`): engine speed inside a window —
  **in driving over `0162[FC]` = 42 and under `0161[FC]` = 80 of `A4`,
  1,720 to 3,200 rpm**; under 046 `08EB[26]` / `08EC[26]` = 81 / 69,
  2,760 to 3,240 rpm —, **the load `A6` between two curves on the engine
  speed** (slot `0x00BC`, `0x95BE`, the least: 40 / 40 / 36 / 36 / 40 at
  640 / 1,200 / 1,600 / 2,000 / 2,520 rpm; slot `0x00BA`, `0x95A6`, the
  most: 56 / 76 / 76 / 84 / 80; under 046 16 to 60), **`D0AC` over
  `08F2[26]` = 100, a modelled 352 °C**, the front loop closed and swinging
  (`C804` bits 1 and 2), no fault or state that forbids it, the model
  itself steady (`C8E4` within the curve of slot `0x00B8`, `C8C8` within
  `08E6[26]`), and a settling timer `C8CB` (`08F4` 13, `08F5` 25) run out
  after each interruption.
- **How long** (`0x049AF`, `0x2B83F`–`0x2B89C`): the count `C8F6` starts at
  `08DA[26]` = 25, the sum primed with the last result that many times,
  and goes up one an evaluation to **`0164[FC]` = 2,500** (under 046
  `08EE[26]` = 1,500). *Measured on the captures* (`tools/catscan.py`): in
  the fifteen trips of `94` to `144` in which the test reported, the
  engine had spent **132 to 224 s inside the window** by then; in the
  twelve in which it did not, 126 s at most — about two minutes of
  evaluations, the rest the steadiness, the timer and the modelled
  temperature.
- **The verdict** (`0x049F1`–`0x04ADF`): once the count is there the mean
  `C8C4` is held to **`015E[FC]` = 115, 0.45, in driving** (`015F[FC]` =
  141, 0.55, under 046): over it, the fault bit. **Once a trip, whether
  readiness is open or not**: `C126` bit 7 is tested before the result is
  filed (`0x04B42`) and is clear at every start — on the frames it sets
  in each trip that spends its two minutes in the window (`99`, `109`,
  `123`, `136` with readiness complete), and with the converter's
  readiness bit where that was open.
- **The temperature is a model** (`0x11060`–`0x111C0`): filtered map
  values, `D0AA` the exhaust's and `D0AC` the converter's. It falls in an
  idle and rises with load by the maps' time constants — the engine's as
  built, with its own converter. **The diagnosis has no other knowledge of
  whether the converter is lit.**
- **The bias the rear loop's section names** (`0x1B52D`: `C888`, `C88D`
  bit 0, `D345`, the constants `0x720A`–`0x7213`) is a state machine of
  its own beside this, which moves the mixture's mean for the
  measurement; not followed further.
- **On the bus**: nothing of the measurement. The frames carry the
  readiness byte and `C126` (0x6B1's and 0x6B6's `evap_state`), whose bit
  7 says the test has reported in this trip, and the fault page the
  fault; `tools/catscan.py` reads from a capture when it reported, the
  seconds in its window and the two probes' swings there
  (C70). **From release 16 0x6B6's page 10 carries the measurement**
  (`m59bus.REST_PAGES[10]`, `frames.md`): the amplitude figure `C8C4`
  (046.3: the fault from 115), the modelled temperature `D0AC`, the
  count of evaluations `C8F6` (25 at its start, the verdict at 2,500),
  `C8FC` with its running bit, and the two amplitudes `C8C5` and
  `C8C7` — cells read and sent, nothing of the test's rules touched;
  `catscan.py` prints them beside its own reading of each trip, and
  `--now` at the car.
  **That bit is all that is certain of the test's progress**: the
  seconds are a tool's reckoning of the engine's time inside the two
  curves on the loop, which runs ahead of the count — the count wants
  `D0AC` and a steady load too. `tools/standready.py` and the live
  page's header hold a drive's first stand to the bit, never to the
  seconds.

### The load field — D rebuilt, read 16/12/2026

The load field's D, read in `m96dis.py`'s listing of `fuel134-adv8.bin`
(its maps here are the original's; the image differs from the original
at `0x092DE` on, not in what follows). `CA92` at `0x1E3C3`–`0x1E446`:
the slots `0x0068` and `0x006A` through the table at `0x855A` +
`C5DD` — **`0x8D26` and `0x8D7A`, byte for byte the same**, so the
blend by `D367` changes nothing; rows the engine speed (type 164, first
point 1,040 rpm), columns `B9` (type 185, first point 92; 003.3 shows
`B9` as 0.434° a count, about 4 at a warm idle); **155 at the corner**,
156 at the next column. The high byte × 100 (`MULUB F0,F1,#64`), then
× `C00F` / 128 and × `D0D5` / 128, each floored and saturating, then ×
the curve of slot `0x0070` (`0x8DEE`, **flat at 128**) unless `D0C5`
bit 0; stored as `CA92`. **`C00F`** is `C00D` (the high byte of `C00C`,
stored at `0x1E586`) clamped at `0x1E5B5`–`0x1E5D1`; **`D0D5`** is the
curve of slot `0x007A` (`0x9298`, on `9A`: 138 / 133 / 128 / 122 / 117
at 37 / 64 / 94 / 137 / 171) at `0x1E640`. The display: 006.2 the
handler `0x2D88E` (format 2, scale 195: 0.39 % a count, 255 when `A6`
≥ D); 006.3 `0x2D851` (format 5, `9A` / 2 + 68); 006.4 `0x2D91D`
(format 20, scale 100: 100 × (`C00D` − 128) / 128 %). **`C5DD` is
taken as 0** — *a decision*: no write to it was found, and offset
`0x12` would point the blend at `0x9298`, a curve. **What `loop1`
confirmed** (`tools/loadaxis.py`, its docstring): the interpolation
floors, and with `C00D` as 006.4 shows it the log is read with 5 of
2,728 samples refused; nothing else tried reads it. **What writes `C00C`:
the next section.**

### The altitude factor, the throttle model and the cap — read 16/12/2026

*The session the owner asked for* (`docs/engine-health/refuted.md` C46 (H23),
*The low state is the load's cap*). Every address below is read in
`m96dis.py`'s listing of the original; the 2018 remap changes none of
these tables or constants.

- **The load itself** (`0x0DF10`–`0x0DFC6`): the air mass meter's load
  `CD70` through a first-order filter (`CA96`, gains `D0C9` / `D0CA`),
  then **`CMP FA,CA92` / `LD FA,CA92` at `0x0DF85`: the load is cut off
  at `CA92`**, stored as `CA90` and, divided by 100, as `A6`. So `CA92`
  is not only the display's divisor (*The load field*, above): **it is
  the cap on the load every map reads**, and a load field at its top
  code, 255 (99.5 %), is the load standing on it. The cut value is also
  what the filter keeps (`ST FA,CA96` at `0x0DF91`, after the cut), so
  a load that has touched the cap stays marked by it for a while.
- **003's air is that same load** (the audit's A008.4, read 16/12
  evening): at `0x186A6`–`0x186BD` `CA90` × `CA8C`, shifted and
  divided, is stored as register `4E`, and selector `0x05` — 003.2 and
  002.4 — reads `4E` (`0x2E1B2`, × 25 / 2). **So VCDS's mass air flow
  is the load after the cap times the engine speed**: on the cap it
  shows the cap's air, not the meter's, and `A6` rebuilt from it is
  the ECU's own `A6` to the display's rounding (`loadaxis.py --air`:
  intercept about 0, r 0.92), not a second measurement. A log cannot
  say how much air the cap took away.
- **The throttle model** (`0x185F7`–`0x1869C`): the maps of slots
  `0x0076` and `0x0078` (**`0x8E08` and `0x9050`**, byte for byte the
  same; rows the engine speed, 760 … 6,400 rpm, columns the throttle
  `B9`, 7 … 185: 3° to 80°) × `D0D5` / 128 × `C00C` / 32768, × 100,
  stored as `CA98` — the load the throttle angle predicts at this air
  and altitude; `CA9A` is `CA98` through a filter of its own
  (`0x0DEB6`–`0x0DF0F`). **The routine stores three more bytes** (the
  audit's A008.4, read 16/12 evening; `0x18681`–`0x18691`): **`D0D2`,
  the maps' own value before the air's term and the factor**, `D0D3`,
  the scaled value's high byte, and `D0D6`, `D0D2`'s change since the
  pass before — or `A6` itself in the two bytes' place under
  conditions on `C0F4` bit 6 and `C0EC` bits 0 and 2 (`0x18663`–
  `0x1867E`; not read further). **Their readers, outside the routine**
  (`--xref D0D2 D0D3 D0D6`): `D0D2` at `0x0E35F`, `0x1667C`, `0x1669F`,
  `0x1C8FC`, `0x1CB83`, `0x1CB91`, `0x1E64C`, `0x1F7A1`, `0x2A080`;
  `D0D6` at `0x194B0`, `0x21A09`, `0x2904D`; `D0D3` at `0x29031`. **One
  path is traced**: `0x1669F`–`0x166AE` takes `D0D2`'s change against
  its own copy (`D3BA`), `0x16796` stores a term from it as `CFEC`,
  `0x0E340`–`0x0E351` adds `CFEC` into `CFDC`, and `0x0E49D` adds
  `CFDC` into the injection time on its way to `0404` (002.3's field,
  handler `0x2D8DB`) — a fuel term on the change of the load the
  throttle predicts, a transient's by its shape (*reasoned*); its
  enabling conditions and its size are *not read*. The other readers
  are *not read*. **`D0D2` does not carry the altitude factor**: the
  factor never moved this path, and a change to the maps' cells
  would. At full throttle the cap's map `0x8D26` stands
  1.27–1.32 times the model's (185 against 140 at 4,000 rpm; 1.14 at
  2,000): the cap is the model with about 30 % of headroom, both moving
  with the same factor.
- **The adaptation** (`0x1E49D`–`0x1E586`): with the switch `0x6D80` at
  0, as here (otherwise `C00C` is copied from `C010`, a pressure
  sensor's path this car does not have), and **inside a throttle
  window** — `B9` above the curve of slot `0x0058` (`0x8C98`) and below
  that of slot `0x0056` (`0x8C80`), both on engine speed: nothing below
  about 1,870 rpm, **25° to 50° at 2,120 rpm, 25° to 80° from 2,600 to
  4,000 rpm**, nothing from 4,520; full throttle (88–90°) is outside it
  — `C00C` moves by a step proportional to **`CA90` − `CA9A`**, the load
  less the model: down when the meter's load is under the model, up
  when over (`0x1E574`, `0x1E57F`). Further conditions (`C0EC`, `C0F4`,
  `D2BE`, a threshold on `CA69` from the curve of slot `0x005A` on the
  coolant) are *not read*. **So `C00C` settles where model × factor
  equals the measured load inside the window**: it is the ratio of the
  two there, whatever its cause, not a pressure.
- **Its limits and its reset**: `C00F`, the copy the cap uses, is
  clamped to 64–154 (`0x6D7B`, `0x6D7A`); a fault is raised outside
  58–154 (`0x6D79`, `0x6D78`). **The reset value is `0x7300`**
  (`0x6D7E`, stored at `0x0C2D8`): `C00D` 115, 0.898, −10.2 % on 006.4.
  A second writer (`0x1ABEF`) adds the curve of slot `0x0054` on `D233`
  every hundred passes while `D233` is above 4 (`0x6D7C`); what `D233`
  is (it is copied from `D279`) is *not known*.
- **Who else reads it — every reference traced, 16/12** (`--xref C00C
  C00D C00E C00F`: 29 instructions; the cap, the model, 006.4's handler
  and the writers' own reads apart, these). `C00D` is axis type 240's
  input where a curve is "on the factor"; 90 / 102 / 115 / 128 are 0.70 /
  0.80 / 0.90 / 1.00, a curve's ends held.
  - **The idle air — the one path into a warm idle.** `0x1D935`: the
    curve of slot `0x0292` (`0xA41D`: 114 / 119 / 123 / 128) → `D331`;
    at `0x20D08` the pre-control's sum (`CEB4` + `CEB6` + `CEBE`) ×
    `D331` / 128, plus `CEB8` and `CEBC`, is `CEBA`. `0x1D68B`: the
    curve of slot `0x024A` (`0xA267`: **186 / 161 / 143 / 128** — 128 /
    `C00D`, the air's density) × that of slot `0x024C` (`0xA271`, on the
    intake air `9A`: 113 … 144) → `D30C`; at `0x0534C` **(`CEBA` ± 2 ×
    the adaptation `C4CE`, 055.3, ± 2 × the regulator `CEA8`, 055.2) ×
    `D30C` / 128**, less `D30D`, is `CE8E`, and with `CF58` the demand
    `CE90` the actuator's characteristic turns into its two outputs
    (`CE8A`, `CE8C`). With bit 2 of register `C4` set — another unit's
    torque request, by the code that sets it (`0x16144`) — `CF12` goes
    in its place. **So at a factor of 0.70 or less the pre-control is
    × 0.89 × 1.45 = 1.29 and everything the regulator and the adaptation
    add or take × 1.45**, against 1.07 and 1.12 at the reset value and
    1.00 at a factor of 1.
  - **The start.** `0x105A4`: the fuel while register `88` bit 2 is set
    (set under 240 rpm, cleared at about 700: `0x10439`, `0x10461`) ×
    the curve of slot `0x0160` (`0x9B39`: 114 / 119 / 123 / 128) —
    **11 % less at 0.70 or below**, 4 % less at the reset value.
  - **The phase after a cold start** (register `90` bit 2; its curves
    act only between a coolant of about 10 and 40 °C: the idle 100 rpm
    up, slot `0x025E`). `0x1F4D3`: **the phase is ended when the factor
    is under 0.70** (`0x6D5A`, 22,938); `0x1F681`: its mixture term
    `D23F` × the curve of slot `0x0144` (`0x9A85`: 218 / 230 / 255 / 255
    of 255); `0x1F790`: off idle its spark term is neutral from 0.80 up
    (`0x7374`), else the map of slot `0x0460`.
  - **Four diagnoses that do not run under a threshold** — each only at
    a closed throttle (register `88` bit 1) with the car standing
    (`D233` zero: `D233` is the road speed by this use, *reasoned*):
    `0x12E34`, `C00D` under 92 (0.72; `0x7D05`) — the venting valve's
    own test (*The venting valve's own test*, above);
    `0x1DC78`, `C00D` 92 or less (`0x6F2E`) — the idle speed's own
    check (fault index `0x44`: the speed off its target with the air at
    a limit); `0x19D79`, the factor 0.72 or less (`0x7CDE`, 23,560) — a
    check that **takes hold of the lambda controller** (`C911` bits 3
    and 4: one of the states that put the fixed gains 28 / 84 in the
    maps' place, *The gains*, above; `C90E`, `CA1E` count its
    switches); `0x18AA2` and `0x1E96F`, the factor 0.74 or less
    (`0x6E8C`, 24,248) — bit 4 of the condition word `CC84` beside the
    intake air's and the coolant's windows; what it gates is *not
    read*.
  - **Nothing in this calibration**: `0x1961C`, `0x19669`, `0x1D2A7`
    (the maps and the curve of slots `0x0002`, `0x0006`–`0x000A` are all
    zero); `0x1D7BA` (slot `0x0260`, flat at 60); `0x11F4F` (wants the
    throttle above 255); `0x1FC78` (wants a factor above 1.70);
    `0x13A34` (loaded, never used).
  - **Not among them**: the idle's spark, the warm idle's fuel, the
    lambda controller's gains and bias, and the misfire detection —
    014.3 is `CC18` and 014.4 bit 7 of `CBF8` (handlers `0x2E37B`,
    `0x2DDF2`), and none of the readers above, nor a reader of what
    they store (`D30C`, `D331`, `D23F`, `CD32`, `CD38`), writes either.
- **When the model's load takes the meter's place** (`D0CC` bit 1,
  `0x186CE`–`0x18777`; read again 28/12/2026, *An upshift at every
  moment*): on `C524` bit 4, **the air mass meter's own diagnosis** —
  its air outside a ceiling by engine speed and throttle angle or under
  a floor, set at the first such pass and cleared by twenty good ones,
  2.3 s. The routine's other way — the meter's raw load `CD70` more
  than `0x6D88` under its filtered value while the throttle was closing
  within the last passes (`D25C`, the plate's closing rate, above
  `D0D0`; counted out to `D0CF`), the filtered load more than `0x6D8A`
  over the model's — wants a load above `D0CD` besides, and `D0CD`
  stands at 254: **never in this calibration** (to 28/12 read as a
  guard for a collapsing reading at a wide throttle).
- **What the logs confirm** (`tools/altfactor.py`): rebuilt from the
  load field, 003's air and the cap's map, the factor × `D0D5` / 128
  reads **0.85–0.90 at the start of every drive after a reset** (the
  reset value) and falls within minutes of driving inside the window;
  `loop1`'s 006.4 (0.648) and the rebuild at its idle (0.626 with the
  intake air's part) agree.

- **The transient fuel term, sized** (read 16/12, on `alt1`'s day).
  `0x1669F`–`0x1679C`: `D0D2`'s change a pass, less a dead band of 6
  (`0x734C`), × 100 × `CFE2` / 128 (`CFE4` for a fall) is `CFEC`, in
  the injection time's own unit (0404, about 1 µs a count by 002.3's
  format). `CFE2` is slot `0x03F4` (on the engine speed) × slot
  `0x03F8` (on the coolant) × `C535` (*"the learnt" until 24/12*: a
  tester's adaptation, at its default) × `CFEE`: **about 384
  warm at 2,000 rpm with `C535` at its floor 128 and `CFEE` settled at
  0x2000 — some 300 µs for each count of the model's step**, against
  about 10,000 µs for a full load; up to four times that cold by the
  coolant's curve. It runs while the throttle is under slot `0x0402`'s
  curve and the engine speed condition at `0x16667` holds. *Computed
  from the code, not measured.* **So the model's cells are the
  acceleration's fuel**, and a fit that lowers them at 15–35° lowers
  this term there — by how much is not their ratio: the pass adds
  what it carried (`CFD6`, `0x166C1`–`0x166EF`) before the dead band
  and subtracts what it last gave (`CFEC`, `0x16759`), so the same
  step in one pass or in five is dosed differently (the audit's
  A009.4).
- **`D0D2`'s other readers, by what they do**: `0x1E64C` the model
  filter's two gains (slots `0x007C`, `0x007E`, both flat: no effect);
  `0x194B0` `D0D6` over a threshold sets `8C` bit 1 and `D395` / `D396`
  (slot `0x03C4`); `0x21A09` `D0D6` under a limit as a steady-state
  condition; `0x1F7A1` the spark off idle in the phase after a cold
  start. **The last four, read 16/12 night as far as their use — none
  adds to the injection time or the spark**: `0x1C8FC`, `D0D2` as the
  input of slot `0x03BE`'s lookup, its result against two thresholds
  with a hysteresis (`0x72DE`, `0x72DF`; flags in `D394`), only while
  register `96` bit 2 is clear; `0x1CB83` / `0x1CB91`, in the same
  module (`D36x`–`D3Ax`), `D0D2` — or, with `88` bit 0 clear, 4 × the
  curve of slot `0x0374` × `D0D2` / 256 — stored as `D36F`, the input
  of slot `0x0376`'s lookup, whose result against `0x7266` steps a
  counter (`D36C`); `0x2A080`, in the lambda controller's bank, **the
  gate of the two lambda adaptations** (read through 28/12, *The lambda
  controller*, *Where each cell learns*) — the coolant above `0x71E3`,
  **`D0D2` at or under `D33B`**, the full-load flag `88` bit 0 clear,
  five more bits, held for `0x71E5` evaluations before it sets `F8` bit
  3 (*"`D0D2` above `D33B`, off the idle switch, three more bits" here
  from 16/12 to 28/12: the branch at `0x2A085` shuts the gate where
  `D33B` is the smaller, and the idle switch is bit 1*); `0x29031` /
  `0x2904D`, `D0D3` as the axis of a
  limit (slots `0x01CE`, `0x01D0`, with `D295`) that `D0D6`, the
  change a pass, must stay under — a steady-state gate of a check
  with timers at `D2A2`–`D2A7`. What the two modules are is *not
  read*. *Reasoned*: each takes `D0D2` as the load the throttle stands
  for, so a model fitted to the air gives every one of them the value
  its calibration was written against. The maps have no other lookup
  than `0x18601` / `0x1860B`.
- **The second writer** (`0x1AB99`–`0x1ABEF`) adds slot `0x0054`'s
  curve (0 / 16 / 32 / 47) on the road speed while the fuel is cut
  (`98` bit 0), or at a closed throttle above the speed `0x6D7C`, and
  only under 0x8000. On `alt1` it moved `C00D` by one count in 338 s
  of closed throttle; the window moved it 22 up and 12 down in 107 s.
- **The reset is the kept memory's whole clearing** (`0x0C2AA`:
  `C59C` on, 0x486 bytes, then `C00C` and `C00E` from `0x6D7E`).
  **A fault-memory clear does not reach it**: `alt1` read 006.4
  −34.4 % with 032 at 0.0 / 0.0, after the owner's clear (16/12).

- **The cap is up to a second old at high revs** (read 23/12/2026, on
  `docs/proposals.md` C3: what holds the torque after a reopening,
  `docs/engine-health/refuted.md` D20).
  *The code*: the engine running, `CA92` is written at one place alone,
  `0x1E446`, in bank 7 — **the background loop**, not the 10 ms pass
  (`0x1477F` is the loop's before the start) — while the load is cut to
  it in every pass that reads the meter (`0x0DF85`). That loop calls the
  dispatcher `0x022D4` from 118 places (45 in bank 4, 73 in bank 7), and
  each call runs a pass if 10 ms have gone. *Measured* (0x6B1's page 1,
  80 ms apart; the plate open, the engine speed moving where the map
  slopes): **one turn of the loop is 0.12–0.16 s at 2,400–4,200 rpm and
  about a second just above 5,000** — medians 1.12 s at 5,100–5,400
  (four), 0.78 at 5,400–5,700 (13), 0.61 at 5,700–6,000 (eight), 0.65
  above (two); between 4,200 and 5,100 the map is flat and says nothing.
  *Reasoned*: from 5,000 rpm a pass lasts its whole 10 ms (*Where the
  burst stands in the running engine's pass*), so every call finds the
  next one due and the loop moves one call on for each pass — 118 of
  them at 10.2 ms are 1.2 s, the longest turn seen; why it is quicker
  again above 5,400 is *not read*. **The map's last row makes it
  matter**: at 6,240 rpm the cap is 149 at full throttle and **119 with
  the plate under 40°**, against 184 and 150 at 5,040. A lift at 6,000
  rpm, one turn of the loop just then, and the cap of a shut plate at
  6,000 rpm stands on into the next gear. **What else of banks 4 and 7
  is as old up there is not read.** **The way out is release 10**, next:

#### The load's cap at the top row — in release 10, written 23/12/2026

**Asked by the owner** (23/12: the hesitation after an upshift a symptom
of its own, S32, and its fix built at once for
the next write; **driven the same night, the cap never under 150 from 4,000
rpm, and S32 closed**: `docs/engine-health/refuted.md` D20). Nine cells in each of the map's twins (`0x08D26`,
`0x08D7A`) and no code: the `maps` of release 10's recipe
(`tune_recipes.json`; *The frames made anew and the tuning over CAN*, below).

| the throttle, degrees | 40 | 50 | 55 | 60 | 65 | 70 | 75 | 80 |
|---|---|---|---|---|---|---|---|---|
| 4,000 rpm, untouched | 160 | 178 | 181 | 182 | 181 | 184 | 184 | 185 |
| 5,040 rpm | 150 → **160** | 174 | 179 | 181 | 182 | 184 | 184 | 184 |
| 6,240 rpm, the original | 119 | 138 | 143 | 146 | 146 | 148 | 149 | 149 |
| 6,240 rpm, release 10 | **160** | **174** | **179** | **181** | **182** | **184** | **184** | **184** |

**What it does**: the cap is as old as before — the loop is not touched —
but an old one no longer cuts. By the ECU's own routine at the factor 0.97
a shut plate gives 121 at 6,000 rpm and 115 at 6,240 on the original, **155
at every speed from 4,000 on this image**; the most the meter read after a
reopening is 154.6 (46 of them on nine captures).

**What it gives away**: the cap is the ECU's guard against a meter that
reads too high. At 6,240 rpm it stands a quarter looser at full throttle
(178 for 144), a third with the plate shut (155 for 115); at 4,000–5,000
rpm the factory has it that loose. At full throttle it was never reached
on a fresh cap: 4,978 samples from 4,800 rpm on ten captures, the most 136
against 143 at 6,000–6,300 rpm.

**The tool** is `ecu/sparkmap.py`: `cap FILE [--recipe NAME]` prints the
map and the cap by engine speed, a plate shut and open, worked out by the
ECU's own routine (`0x1E3C3`–`0x1E446`) run on `m96asm.Cpu`; `recipe NEW
ORIG --from BASE --cap 6240:50-80=row5040 5040,6240:40=160 --release N
--why ".."` builds one, always in both twins. A cell may stand neither
under the original's nor over the most the factory has in its column, and
**the image is refused unless `cap_check` passes**: the routine of both
images over 3,066 passes (800–6,560 rpm, fourteen angles, two altitude
factors, both ends of the twins' blend) — 954 end apart, **none lower**,
none outside the rows round the ones moved, the most by 40.

**The upshift run through on the whole ECU at the desk** (*the owner*, 23/12:
why not here; a scratch script on `m59ecu.py`): full throttle at 6,000 rpm,
the plate shut until the slow loop had worked the cap out, then at once 4,600
rpm and full throttle, the meter's load at 148, the factor held near the
car's (`C00F` 124). **The cap of the shut plate held for 0.6 s** by hand, as
old as the car's gets. (Run again 24/12 at the car's pace; at the desk's quick one
17 % of the injection was missing.)

| | release 9 | release 10 |
|---|---|---|
| the cap worked out at the shut plate | 120 | 153 |
| `A6` 0.15–0.45 s after | **120, cut to it** | 142–148, the meter's own |
| the injection then | **19 % less than release 10's** | whole |

The car's captures had 6 to 17 % missing. **With nothing held by hand, at the
car's pace and its loads** (the gate's own check, four upshifts at four moments of
the loop; run again 24/12): release 9 is cut to an old cap in all four, for
0.55, 0.49, 0.81 and 0.78 s, release 10 in none. At the desk's own quick
pace the old cap is gone after 0.07 s. **At the factor a write leaves, 0.898,
release 10's shut plate gives 142** and an old
cap still takes a little: `A6` at 141 where the air asked for about 156. It is
right once the factor has learnt.

**Read on the car by** the cap itself on 0x6B6 (never under 150 from 4,000
rpm, where nine captures' lowest is 115 to 139 on eight) and by
`tools/tipinscan.py`: `docs/engine-health/refuted.md` D20.
Rollback: release 9.

**One recipe holds the factor still** (16/12, `ALTITUDE_HOLD`:
`fuel134-adv8-alt` and `fuel134-adv8-swing-alt`, nine cells on either
image): the window's lower limit at 255, the second writer's curve at
zero, the reset value 0x7B00 (0.961, 006.4 −3.9 %). It leaves the model
and the cap as they are (`docs/engine-health/plan.md` at 27bb6c3, *The throttle
model's fit*); **the fallback only**: the owner chose the model's fit
(16/12), so it is not written to the car. **The lambda
gains have one** (16/12, `m59img.py shaped … --recipe
fuel134-adv8-swing`; `docs/engine-health/plan.md`, *Next*): at the warm
idle `A6` sits at 27–33 (`loop1`), between the gain maps' first two
load points, whose cells are equal — 10 / 34 effective — and the recipe
is `fuel134-adv8` with those two cells of each map's first row lower:
the ramp (`0xA593`, `0xA594`) 11 → 8, the jump (`0xA5E7`, `0xA5E8`)
35 → 28, so 8 / 28 act; 61 cells in all. **The throttle model has
one** (16/12 night, `THROTTLE_REMAP`; the recipes `fuel134-adv8-throttle`,
`fuel134-adv8-swing-throttle` and `fuel134-adv8-swing6-throttle`): the
logs' air against the model reads as **an angle misread, the same at
every engine speed** — where the throttle reads 15°, 20°, 30°, 35°
and 40° the body of 2/10 lets in the air the model holds at 14.3°,
16.9°, 20.8°, 27.3° and 38.2° (`tools/altfactor.py --fit`: 92 logs,
the same curve to a count from two disjoint halves of them) — so
**those five columns of both twins are read off their own rows at
the remapped throttle** (`remap_rows`; `B9` 35 → 33, 46 → 39, 69 →
48, 81 → 63, 92 → 88), linear between the row's cells, rounded half
up: 68 cells a twin on the original, 193 in all on `fuel134-adv8`,
197 with either swing. The columns at 3°, 5° and 10° and from 45°
stay, and so do the cap's map, the window and the factor's reset
value: **the adaptation is left working**. No byte of the image is in
the recipe — five pairs of axis values. **A larger step of the same
four cells** (`fuel134-adv8-swing6`, 16/12 night, the owner's
question): 6 / 20, the jump over the ramp kept at 53 updates (*The
cycle at the idle*, above); not on the car without the owner's word.

## Misfire detection — read 17/12/2026

*Read on the laptop at the car, the night of `image`'s first drive
(`85`), from the original image with `m96dis.py`; every address below
read again in the cloud the same day, and set against the capture.*
What VCDS shows in group 014 and what stores P0300–P0304.

- **The load gate** (`0x219EA`: `CMPB A6,CBD0`, no count below it).
  `CBD0` is the curve of slot `0x0098` (`0x12625`; the slot table at
  `0x855A` + slot gives **`0x9376`**), on engine speed: 800 / 1,000 /
  1,520 / 2,000 / 3,000 / 4,000 / 5,000 / 6,000 rpm → **30 / 32** / 31 /
  31 / 32 / 38 / 47 / 58, its data at `0x9380`. `A6` is the load the
  lambda gain maps run on (*The load field*): detection counts only
  with `A6` at or above the curve. A curve with the same axis and all
  but one value (46 at 5,000 rpm) stands at `0x9388`, slot `0x00A8`;
  no instruction loads that slot the way `0x12625` loads `0x0098`, so
  it is **left alone** (a decision: what reads it is not known). The
  other gates read beside it: engine speed from 18 × 40 = 720 rpm
  (`0x7C23`) to 160 × 40, and |`D0D6`| at most 20.
- **The threshold** (`0x208E8`–`0x20913`): each cylinder's roughness
  against the map of slot `0x009A` (`0x939A`, engine speed × load; at
  800 rpm 4 / 5 / 9 / 18 / 28 / 33 / 39 / 44 at load 24 / 36 / 52 / 68 /
  84 / 100 / 120 / 140) plus `CBC8`, the coolant's term (slot `0x009E`,
  `0x94EA`: 55, 33, 17, 6, 2, 0, 0, 0 — nothing warm), and never under
  `CBCA`. **`CBCA`** (`0x125CF`–`0x1260C`) is **the coarse curve of
  slot `0x0096`** (`0x936C`: 1,000 / 2,000 / 4,000 / 5,000 rpm → 10 /
  16 / 44 / 70) **while bit 0 of `C012` is clear** — the crank wheel's
  first band not learnt — the curve of slot `0x0094` (`0x9358`) where
  only the band the engine runs in is not learnt, and 0 otherwise.
  **So with the wheel unlearnt the idle's threshold is 10 where it is
  4 to 5 learnt**: a dead cylinder at a warm idle reads about 7
  (rebuilt from the bus), which is why **the cut of injector 4 on `85`
  stored P1240 alone, no P0300 and no P0304**, where every earlier cut
  stored both.
- **What else holds a count back, and a second level** (read 23/12).
  *Gates* (`0x219CE`–`0x21A6C`), beside the load and the engine speed:
  |`D0D6`|, the load's change, over 20; **the engine speed's change
  between two readings of its ring (`CA6E`–`CA80`), ÷ 32, over 15**
  (`0x7C24`); and bits of `94`, `A2`, `C4`, `D0BF` and `D0C2`, not
  traced. After any of them detection comes back some batches later
  (`CBB1`). *The second level* (`0x22201`–`0x2226A`): beside the
  roughness each evaluation makes `CBEC`, the third difference of four
  segment times over the time cubed, without its sign and through a
  filter — how unsteady the engine speed is running. **Where its high
  byte is over the map of slot `0x009C`** (`0x9442`; at 2,000 rpm 6 / 9
  / 14 at load 24 / 36 / 52) **the threshold is taken × 115 / 256, 0.45**
  (slot `0x00A0`, `0x94FC`; `0x222DC`–`0x222FA`), never under `CBCA`:
  while the engine already shakes, a smaller roughness counts. `CBEC` is
  not on the bus, so when it was in force on a drive is not known.
- **The crank wheel's adaptation** (`0x21960`–`0x21C2F`; register `98`
  bit 0 → `0x21A95`): learnt only **on the overrun fuel cut**, in four
  bands of engine speed whose edges are the bytes at `0x6DD9` × 40 rpm
  — **1,520 / 2,520 / 3,520 / 4,520 / 5,520** — one bit of `C012` for
  each band; the first 8 cycles of each overrun are not counted
  (`0x7C2B`), and a cycle counts only while the engine speed falls
  slowly (the laptop's reading of the limit: about 70 rpm/s at 1,520,
  150 at 2,000; about 380 accepted cycles a band). **The idle needs
  band 1, 1,520–2,520 rpm.** Every write of the flash forgets it (the
  state is in the adaptation memory the write clears). **Whether
  clearing the fault memory forgets it is not known** (`85`'s codes
  were cleared at 01:59 on 17/12; 204.1 before the next start
  settles it).
- **Where the wheel's correction enters, and where it does not** (read
  22/12/2026, at *the owner's* question why the roughness is not nought
  on the overrun). Each segment's time goes into a ring of thirty-two
  (`CAAA`, index `CBAA`) at `0x0DDC7`–`0x0DE15`, and the roughness is
  made of seven of them in a row (`0x220E5`, `0x2211C`). **With the fuel
  on** the time stored is the measured one × the cylinder slot's factor
  `CAA2` (a word, `0x8000` = 1.0, `0x0DDEB`) plus the slot's offset
  `CBB6` (`0x0DDF6`: a byte for each slot from `0x6DD0` × the curve of
  slot `0x0092`, `0x124B9`–`0x124EB`). **With register `98` bit 0 set —
  the overrun's fuel cut — the jump at `0x0DDE3` stores the time as
  measured**: the cut is where the adaptation learns the wheel
  (`0x21A95` → `0x2237A`), and it learns it from the raw times. **So
  the roughness the frame carries on the overrun is the wheel
  uncorrected, by the code's design, and says nothing of what is left
  with the fuel on**; no count is made there (`CBF8` bit 7 set on that
  path, `0x21B04`, and the compare at `0x222C0` skipped), and a
  hold-off of `0x08A1`[`26`] + 1 batches follows every stretch with
  detection off (`CBB1`, `0x21B0D`–`0x21B62`) before it counts again.
  **The four bands** (`0x2237A`–`0x223AB`): `C012` bits 0 to 3 for
  1,520–2,520, 2,520–3,520, 3,520–4,520 and 4,520–5,520 rpm, `0x0F`
  all learnt; a band above the first takes a count of its own
  (`C016`…) and is marked only with band 1 learnt; **while band 1
  learns, its value is written into every band not yet learnt as
  well** (`0x22513`–`0x2253D`) — a band never learnt runs on band 1's
  correction, not on none. The frame carries bit 0 alone (0x6B0's
  status, bit 6), so which of bands 2 to 4 are learnt is not on the
  bus. **On the car** (`97`–`109`, eight drives, half of (1 + 4) − (2 +
  3) in units, `docs/engine-health/refuted.md` D21): on the cut +0.62 /
  +0.81 / +1.09 / +1.35 / +1.48 at 1,520–2,000 / 2,000–2,520 /
  2,520–3,000 / 3,000–3,520 / 3,520–4,000 rpm; with the fuel on at a
  steady light load (the pedal held within three counts for a second,
  `A6` 35–70) **+0.36 / +0.33 / +0.25 / −0.13 / −0.63** — against a
  threshold of 4 and more.
- **The roughness itself, by the listing and at the desk** (read
  27/12/2026, for *the owner's* reading of the idle's symptoms anew;
  `m96dis.py` on the original, and the original idling on `m59loop.py`).
  `0x220E5` copies the ring's seven newest times into `CBD6`…`CBE2`, the
  oldest first, t0 to t6, and `0x2211C` makes of them

  > (t4 − t3) − (t6 − t2) / 4, over t3³

  — the step from one segment to the next, less the mean step of the
  four round it. The word stored (`CBF0` + …, signed) is that × 2⁴⁶ with
  the times in the ring's microseconds, the unit 256 of it: **a unit is
  200 µs on a segment of the warm idle's 37.7 ms**, half a per cent,
  about 4 rpm from one segment to the next. *Which trend is taken off* is
  bits 2 and 3 of `CBF9`, set at `0x12649` from three bytes: `0x7C26` is
  0 here, so by `0x7C27` (18, not nought) bit 2, the mean step, at every
  speed; were `0x7C26` not nought, a byte against `0x7C28` (75) would
  choose between it and bit 3, **the median of five steps** ((t2 − t0) / 2
  and the four single ones, sorted at `0x22296`); with neither bit no
  trend is taken off. `CBEE` keeps the value where it is over nought;
  `CBEC`, the second level's, is t4 − 3 t3 + 3 t2 − t1 without its sign,
  over t3³, filtered.
  **A segment is the 180° that end 114° after the mark, 42° after a
  cylinder's dead centre**, and is stored at the mark that follows (*at
  the desk*: the ring's index and its cell watched at every edge of the
  wheel — the cell holds the crank's time over the 180° that ended 66°
  before the mark at which the index moves, to 0.4 µs; three degrees to
  either side it is 3.7 µs off). So a cylinder's own segment begins 42°
  into its working stroke, and its evaluation needs the two segments
  after it: on the bus the word shows some eight half turns after the
  stroke it is about. **The word is the formula's** (*at the desk*, the
  same run: 147 evaluations, each slot's word against the formula on the
  ring's cells — 0.6 of a word off, at a scatter of 160 to 200; the four
  slots' t4 are the segments 6, 5, 4 and 3 before the newest as the batch
  runs).
  **What follows** (*reasoned from the formula*): in speeds the reading is
  the fall from one segment to the next, less a quarter of what the speed
  has lost from two segments before to two after. **A fall that stays
  reads three quarters of itself, one the next two strokes make good
  reads whole, one overshot more.** Whatever brings the speed back within
  two strokes — the last tooth's law is made to — makes the same weak
  stroke read up to a third rougher, and its answers to every other
  stroke are steps besides: with burns that owe each other nothing and a
  share *g* of a deviation taken back a stroke, the roughness scatters
  × 1.11 at *g* 0.2, × 1.16 at 0.3 and × 1.22 at 0.4 of what it does
  with none taken back. The car read + 19 % (*The idle's settings, tried
  against each other*, *Read on the car*). **No law after the stroke
  makes the stroke's own fall smaller**; what it can choose is how soon
  the speed is back, and the sooner, the more the ECU reads.
  `tools/idletwin.py` reads its own crank this way since (`roughness()`,
  `read()`; *An engine on its crank*).
- **VCDS blocks 202–204** (rows of the selector table's second part,
  at `0x840E` + 4 (g − 200) for groups 200 to 219; *The ECU's own
  figures on the bus*, *this said "row n of the table at `0x81B6`"
  until 18/12*): **202** the last roughness of each cylinder, 1 to 4;
  **203** the wheel's residual and its bands; **204.1** the learning
  state — the handler at `0x2DE90` shows `C012` << 4 | `C013` & 0x0F
  as eight binary digits, `00000000` with nothing learnt. **Groups 015
  and 016 have rows** — the misfire counts by cylinder, `CC06` … —
  though the car answers neither; and 014.3 is a weighted total (*The
  ECU's own figures on the bus*, *The misfire code's cells*; *this said
  "015 and 016 select nothing on this ECU" until 18/12*).
- **Measured on `85`** (17/12, `fuel134-adv8-swing6-throttle.bin`
  written before midnight): 014 counted nothing through the drive
  out, the pulls and the 47-minute warm stop, though 014.4 read `aktivováno` for 74 % of the stop; 204.1 read
  `00000000` at 01:18:39, `00000001` at 01:29:03 (about 5,013 s of the
  capture), `00010000` at 01:29:47, `00110000` at 01:33:24, and 014's
  first rise came at about 01:38:24. **Which digit is the band**
  (the audit's A011.5, read again 17/12 night): `C012`'s bit 0 is
  204.1's **fifth digit from the right**; the low four are `C013`'s
  and flicker (`00000001`, `00000010` from 400 s of the log on the
  way home). By the log itself, set on the bus by engine speed
  (4,547.4 s), **the band's digit first stood at 441.8 s — about
  4,989 s of the capture** — so the count below, made to 5,013 s on
  the laptop's clock times, runs some 24 s long. **Counted on the bus** (the fuel
  cut as `tools/coastscan.py` reads it, 1,520–2,520 rpm, the first 8
  cycles of each overrun dropped, the slope limit a crude stand-in —
  70 × (rpm / 1,520)³ rpm/s): from the restart at 1,790 s to the bit
  at 5,013 s about 710 cycles on the cut, about 435 of them slow
  enough — **of the order the code asks** (*reasoned*: the stand-in
  is crude). The owner's restart at 00:36 threw away what
  the first half hour had collected (about 970 cycles on the cut, 490
  slow enough, by the same count); the three first drives of the
  images before it collected 860–2,240 before their warm stops and
  counted misfires at them. **So a drive after a write is read for
  014 only once 204.1 shows band 1** — or the wheel is relearnt first:
  4th or 5th gear from about 2,700 to under 1,500 rpm on the overrun,
  no pedal, clutch or brake, a few times.
- **Why detection drops out at the warm idle since `fuel134-adv8`**
  (*corrected in the cloud, 17/12: the laptop's note put it to the
  throttle model's fit*). The gate is on `A6`, and the fit does not
  move `A6` at the idle — it moves the altitude factor, so **014.2,
  the load VCDS shows, reads on another scale** (`A6` over D, and D follows the factor: `A6`
  30 was 014.2 of about 28–30 % with the factor at 0.65, and is about
  19.5–20 % with it near 0.97). What lowered the idle's `A6` is **the
  spark 8 steps earlier**, which takes about a tenth off the charge:
  014.4 read `aktivováno` for 98–100 % of the warm stop on every image
  before it, **31 % on `72`** (8 earlier on the original), **43 % on
  `81`, 56 % on `82`, 74 % on `85`** (`captures.csv`, `cover014`). The
  idle's `A6` now runs 27–33 with its middle on the gate's 30.
- **The recipe** (`m59img.MISFIRE_GATE`; agreed by the owner 17/12,
  `docs/engine-health/plan.md` at 27bb6c3, *Misfire detection's load gate*): the
  curve's first two cells, **30 and 32 → 26** — 014.2 of about 17 % on
  today's scale, under `85`'s lowest idle minute (17.6 %); the cells
  from 1,520 rpm up as they are. The threshold map already has a row
  for it (4 at load 24, 5 at 36), so nothing else is changed. It goes
  **only into an image written for another reason** (a write forgets
  the wheel): `fuel134-adv8-swing6-throttle-gate`, the image in the
  ECU with the two cells, 199 cells, SHA-256 `9e93476a…35af`; and
  `fuel34b-adv8-swing6-throttle-gate` (below).

### Full throttle on the fitted model — read 17/12/2026

*The owner's question after `85`: the pulls felt weaker again above
about 5,000 rpm — has the throttle model's fit taken fuel away under
load?* **It has not; it gave the pulls their true load back, and the
spark map at that load is later.**

- **The fuel** (the bus, 0x480's counter a stroke, and 0x288 b6):
  `85`'s pulls carry **the most fuel a stroke of any drive** — 54.0 µl
  at 4,500–5,000 rpm in 3rd (`83`, `84` 53.5; `81`, the load on the
  cap, 49.6; the original's `60`, `65` 51–51.7). The front probe at
  full throttle (033.2) 0.865 V, the richest of the drives that log it
  (`83`, `84` 0.79–0.81; `81` 0.68–0.74 with the loop closed).
- **The air** the ECU reckons with: 518 / 505 / 486 / 447 mg a stroke
  at 4,500 / 5,000 / 5,500 / 6,000 rpm and over; 420–445 with the load
  on the cap. The load field 79–84 % through the pulls.
- **The spark** (003.4 at full throttle): **21.8° at 4,500–5,000 rpm,
  22.5° at 5,000–5,500, 24.4° at 5,500–6,000, 32.3° above** — as
  `alt2` and `alt3`, whose pulls stood at the cap's edge on the old
  model (014.2 at its top code in 11 of 12 and 15 of 16 paired
  full-throttle samples, b7 still high; A010.1); on the drives with
  the load deep on the cap **24.0 / 25.9 / 29.6 / 33.8°** (`81`) and
  25.5–25.9 / 27.0 / 31.5 / 36.0° (`60`, `65`). **In the image**: the
  spark map at `0x0B72C` (engine speed × load; not in *The tables*
  until now) at 5,000 rpm falls from 68 at load 100 to
  63 at 120 and 60 at 130 (0.75° a step) — the capped load read the
  map two columns to the left, **3.5–5° more advance than the factory
  calibrated for the air the engine was taking**, on a mixture near
  λ 1 (the loop stayed closed on the capped load) where the true load
  runs open, rich. Whether the knock control took any of it back is
  not known: 020 has never been logged with the load on the cap.
- **The torque the acceleration needs** (the capture's speed and an
  assumed car; 3rd gear at 4,000–4,500 / 4,500–5,000 / 5,000–5,500 /
  5,500–6,000 rpm): `85` 161 / 147 / 141 / 127 Nm, `81` 167 / 158 / 144 /
  128, `65` 165 / 156 / 141 / 127, `60` 183 / 169 / 161 / 145, `84`
  187 / 162 / 150 / —; 4th at 4,500–6,000: `85` 153 / 138 / 125, `81`
  153 / 142 / 132, `60` 148 / 140 / 126. **`85` lies with `alt2`,
  `alt3` and the middle of the original's drives, 0–5 % under `81`
  above 5,000 rpm** — inside what the method tells apart (the tank
  41 l against 5 l is about 27 kg; the road's slope and the wind are
  not known). So his impression has a mechanism — less advance and a
  rich mixture where the capped days ran 4° more on λ 1 — and a size
  the bus cannot show.
- **Part load** (his other question: 032's part-load cell at +3.9 %
  where the days before read +7): before the fit the load stood on
  the cap at 35–50° of throttle with the loop closed — 37 % of such
  samples on `alt2` (the loop adding 1.9 %), 9 % on `81` (3.1 %) —
  and the controller's correction for the clipped load was learnt
  into the cell. **On `85` none stand on the cap** and the controller's
  mean is within ±1.2 % in every band of throttle: the cell is lower
  because the clipping is gone, not because fuel is. (`81`'s cell
  read +3.9 too, one drive from a reset.)
- **The cap after the fit**: six full-throttle samples of 014.2 at
  99.5 % on `85`, each the first sample after the throttle reopened
  on an upshift (the sample before at 26–88°), none in a pull's
  steady part — the load overshooting the model as the manifold
  fills, said as it reads.
- **What is done about it** (*the owner*, 17/12 evening; `plan.md`
  Part 2 at 27bb6c3, *The spark at the top*): **the spark's full-throttle corner,
  `m59img.WOT_STEPS`** — nineteen cells of the main map at `0x0B72C`
  (data `0x0B750`; rows 720…6,520 rpm, columns load 20…180), **each
  row on the columns its own pulls read**: 4,600 rpm +1 +2 +2 on
  120 / 130 / 140; 5,000 and 5,600 rpm +2 +4 +4 +2 on 120 / 130 /
  140 / 150; 6,200 and 6,520 rpm +1 +2 +2 +1 on 110 / 120 / 130 / 140.
  **The pulls do not stand at load 120–128**, as the corner was first
  laid out for (all five rows on 110–140; the audit's A011.2): `A6`
  is 140 at 4,500–5,000 rpm, 137 at 5,000–5,500, 132 at 5,500–6,000
  and 121 above, by 003's air and by 014.2 × the cap × the factor
  alike. There the first layout added +1.1 / +2.0 / +2.4 / +1.6°,
  about half of what `81` ran over `85` below 6,000 rpm; **moved
  (*the owner*, 17/12 night, before any write) the cells add +2.25 /
  +3.0 / +2.9 / +1.5°** — `81`'s spark to 5,500 rpm and 2° under it
  above — and +0.25° at 4,000–4,500 rpm (0.75 at most; the cell at
  4,600 rpm and load 150 is left for that). **003.4 at full
  throttle is this map alone**: 0.75 × the map at (engine speed,
  `A6`) less 22.0°, 0.63° rms over `85`'s 362 samples from 3,000 rpm
  — a fit, and **at a flat cap from 6,000 rpm 1.75° low**.
  **What 003.4 is, by the code** (read 17/12 night, for `wot3`'s
  30.75° at the top where the fit gave 29.0): selector 4
  (`0x2D973`) shows register `7F`, the last cylinder's ignition
  byte, as **0.75 × (96 − `7F`) °BTDC** (KWP type 4, a = 75, b =
  `7F` + 31). `7F` is `80` — the common angle `7E` reached by a
  ramp of a few ignitions (`0x0EFEB`–`0x0F0BB`) — plus that
  cylinder's knock retard (`CDF7`, 020's byte) and terms that stand
  at zero warm and steady (`0x0F1DA`–`0x0F305`; the per-gear term's
  targets at `0x7FDE` are all 0). `7E` (`0x210DD`–`0x211F3`) is 156
  − `D3F9` − `D401`, every other term at its neutral 30 or 60 in
  this calibration; `D401` is this map (`0x20F85`–`0x21097`; the
  intake-air map `0x0BAAA` added to it takes up to 2 steps off at
  1,000–4,000 rpm in warm air and nothing from 5,000 rpm — the
  original's; *The spark by the intake air*), and
  **`D3F9` a curve on engine speed, `0x0B6A6`: 30 / 31 / 32 / 33 at
  640 / 2,000 / 4,000 / 6,000 rpm**. So **003.4 = 0.75 × (map +
  curve − 60), less the cylinder's knock retard**, each lookup
  floored to a whole step (`0x03C47`, `0x03CC9`): the map's less
  20.25° from 6,000 rpm, less 21.0° at 4,000. On `87` every
  full-throttle sample from 6,200 rpm reads 30.75° = 0.75 × (68 + 33
  − 60) exactly (13 of 13, four pulls and the limiter), and so do
  5,900–6,100 rpm, where the map stands flat; below 5,800 rpm the
  samples read 1–2 steps under it at full throttle and about one at
  part throttle, on `85`, `86` and `87` alike (020 at 0) — **the
  load, settled on `91`** (19/12/2026, the first drive with the ECU's
  own `A6` on the bus, 0x6B0's page 0; a scratch script, its rule
  kept in `sparkmap.py`): of the 177 samples of 003 a second and a
  half or more into a pull with every retard at zero, by 020 and by
  the frame, **121 stand on the sum and 176 within a step of it** (38
  one under, 17 one over — a sample and a frame are never of the same
  instant — one two under) when the map is read at the frame's `A6`;
  read at `A6` from 003's air (8 × g/s ÷ rpm) the same samples stand
  on it at 15 and one or two steps under at 155, as the earlier
  drives did — **that `A6` reads 6.3 under the ECU's own at full
  throttle** (quartiles 5.6 and 7.1). So the columns a pull runs on
  are the frame's, about 6 over what `tools/knockscan.py --cells`
  reckons from 003.
  The fit's −22.0° is that average below 6,000 rpm; **on the cap
  from 6,000 rpm a cell of 68 is 30.75°, and 29.25° would be 66**.
  **The code can blend a second map in** — `0x20F99`–`0x20FD4`: slot
  `0x0440` is this map, slot `0x0448` the map at `0x0B986` (same
  axes), mixed by the weight `D08D` (written at `0x1971E`, a ratio
  of `D08A` to `D08C`; what drives it is *not known*) — and a branch
  at `0x20F85` (bit 1 of `FF`) can take the three-by-three map of
  slot `0x0454` (`0x0BB3E`) instead; **fitted to the logs the second
  map's share at full throttle is nil** (−0.01 on `85`, within ±0.1
  on `alt2`, `alt3` and 10/12's two), so neither is what the pulls
  run on. Every row still falls
  with load; the columns from 160, which no pull reaches, are left
  (the 2018 remap raised the columns from 150 by up to 4 steps from
  2,000 rpm without ever running them). Built
  17/12 night on both fuels: `fuel34b-adv8-swing6-throttle-gate-wot`,
  218 cells, SHA-256 `e16cf98e…3d82`, and
  `fuel134-adv8-swing6-throttle-gate-wot`, 218 cells,
  `768c2be3…c1e7` (*the first layout's images, never written:*
  219 cells, `f9f57f23…d5fc` and `feed2440…4f7b`). 020 is logged through the first drive's pulls —
  the knock control's retard, cylinder 4's above all (`docs/engine-health/refuted.md` D21).
  **`fuel34b-adv8-swing6-throttle-gate-wot2`** (built 17/12 night,
  SHA-256 `5ddb00cf…87f1`; `WOT2_STEPS`): the same corner to 5,600
  rpm with **the rows at 6,200 and 6,520 rpm capped at 68 (29.0° by
  the fit; 30.75° as the ECU computes it, above) on load 110–140,
  2.25–8.25° under the original** — *the owner*'s aim
  after `gate` (this car is the yardstick: no knock above 6,000 rpm,
  where 020's field 2 knocked on the original map too;
  `docs/engine-health/plan.md` at 27bb6c3, *The spark at the top*, *`wot2`*);
  never written.
  **`fuel34b-adv8-swing6-throttle-gate-wot3`** (built 17/12 night,
  SHA-256 `69cc4028…8707`; `WOT3_STEPS`; *the owner*: written before
  the drive home): `wot2`'s cap and **the row at 5,000 rpm at 63 /
  62 / 60 / 57 on load 120–150** — two steps under the image in the
  ECU, the original's with +2 on 130 and 140 — where `gate` knocked
  1.0 a 10 s at full throttle by cell (`tools/knockscan.py --cells`;
  *`wot3`* in the same section of the plan).
  **`fuel34b-adv8-swing6-throttle-gate-wot4`** (built 19/12/2026;
  **taken into the plan the same day by the owner, written the same
  evening as `…-wot4-tel3`** (`94`: 0.15 knocks a 10 s held in 5th at
  4,800–5,300 rpm, as predicted) — [`plan.md` at 2518fc7](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md), *`wot4` — why*;
  `WOT4_STEPS`;
  with the frame's code `…-wot4-tel2`, SHA-256 `2bd6e13f…fc8f`, two
  cells apart from `…-wot3-tel2`; **what the plan writes is
  `…-wot4-tel3`**, these maps and the second frame's code in one
  image, at the owner's word the same day): `wot3` with **the row at 5,000 rpm
  at the original's 63 / 60 / 58 / 57 again** — its +2 on load 130
  and 140 out, where `91` holds nine knocks in 87 s of full throttle
  in 5th (`tools/ecuframe.py --knocks`; `docs/engine-health/refuted.md`
  D21, *The row at 5,000 rpm by gear*). By the code's sum
  (`sparkmap.py line`, at the `A6` the pulls stand at) the
  full-throttle line then reads 21.75° at 4,600–5,000 rpm, 23.25° at
  5,100–5,200, 24.0° at 5,300, 24.75° at 5,400 and 27.0° at 5,600
  (now 21.75 / 22.5 / 23.25 / 24.0 / 24.75 / 25.5 / 27.0 at 4,600 /
  4,800 / 4,900–5,000 / 5,100 / 5,200–5,300 / 5,400 / 5,600; at 5,000
  rpm the line crosses the column at load 140, and a unit of load
  under it reads a step more — 24.0 now, as 003.4 had it at `91`'s
  knock at 5,040 rpm, 22.5 then). The row at 5,000 rpm is
  then a step under the row at 4,600 on those two columns, the
  corner's +2 staying there (no knock at 4,300–4,800 rpm in 56 s of
  full throttle on `wot3`). **No term of the spark goes by gear
  steadily**, so the row cannot be made right for 5th alone (read in
  part, 19/12: the per-gear term above, `D09B`, is set at
  `0x21209`–`0x213CB` — indexed by the gear `C59C`, from the filtered
  engine speed's difference, `CA8C` against `CA46` / `CA48`, with
  thresholds of engine speed, load and time — and ramped back to its
  neutral `0x80` a step at a time at `0x0F204`–`0x0F25F`: the
  driveline's shuffle damped, *reasoned*).

### A factor for each cylinder — `cylfuel.py`: built 20/12/2026 at the desk, written the same night

**Asked by the owner** (20/12/2026): the factory's mask and its one map
dropped for a correction of each cylinder's own, with what the values
would be and a tool that moves each correction simply and says what to
expect. *Read first 17/12, for his question how to level the four at
the idle without 3's swells or 2's dropouts*: the mask gives every
masked cylinder **one value** — the map's — and every other one `0x80`:
two levels. After the lambda loop that is one free number, and the four
want three (`docs/engine-health/plan.md` Part 2 at 27bb6c3, *`fuel34b`*).

**What the factory's code does, instruction by instruction**
(`0x1F087`–`0x1F0CF`, read again 20/12 with `m96dis.py`):

- **The gate** (`0x1F08A`): bit 2 of register `88` set, or bit 6 of `7B`
  clear, and the factor is off — `F1` = `0x80` and on to the loop.
  **The two bits, read 22/12/2026** (every instruction that names them
  searched in the image, `ORB` / `ANDB` / `JBS` / `JBC`): **`88` bit 2
  is the start** — set at `0x10439` while the engine speed `A4` is under
  the curve of slot `0x0050` (240 rpm) and cleared at `0x10461` once it
  is over that of slot `0x0052` (760 to 680 rpm by the coolant) (and set at `0x146B3` with the cells of a new
  start); it is the bit the start's fuel is read on (`0x105A4`, *The
  lambda controller*). **`7B` bit 6 is the camshaft's phase known** —
  set at `0x0DD10` / `0x0DD4F` and `0x0D20F` / `0x0D240` with bits 5 and
  6 of the status byte `D1BB`, the two the cylinder counter `3E` is
  synchronised on a few instructions further (`0x0DD74`–`0x0DD8E`;
  *Knock control*), cleared at `0x0DD64` with both clear; the misfire
  code holds its own start to the same bit (`0x21979`). **So the factor
  is off only while the starter turns and until the cylinders are
  told apart: it runs at every engine speed and load, full throttle
  included** — nothing in the gate is the load, the throttle or the
  lambda loop's state. The four readers (`0x0E97E`, `0x0EA6C`,
  `0x0EBBE`, `0x02CFB`) were not read again for a condition of their
  own.
- **The one lookup** (`0x1F095`–`0x1F0B0`, the other branch): the
  coolant's curve `0x092C0` through the curve routine (`0x03C47`), the
  map `0x092CC` through the map routine (`0x03CC9`), `MULUB` of the two,
  the high byte doubled and held at 255. **So the factor is twice the
  half of the map's byte** — the curve is 128 throughout — and **an odd
  byte in the map was never given**: steps of 1.56 %. (`fuel3`'s 148 and
  `fuel34b`'s 134 are even; the factory map's 129, 131 and 133 reach the
  cylinders as 128, 130 and 132.)
- **The loop** (`0x1F0B1`–`0x1F0CF`): the mask, and `F1` or `0x80` into
  `0x048A`+i for i = 3 … 0.
- **The readers** of the four bytes: `0x0E97E`, `0x0EA6C`, `0x0EBBE` and
  `0x02CFB`, each `LDB F7,048A[F8]` / `CMPB F7,#80` / `JE` past / `CLRB
  F6` / `MULU F4,F6` / `SHLL F4,#1`, held at `0xFFFF` — **the quantity
  times the byte / 128, whatever the byte**: an odd one works, 0.78 % a
  step, and so would one under 128. The only other writer is the start's
  (`0x0CA63`: all four `0x80`). (`m96dis.py --xref 048A` also lists
  `0x20A60`, `0x20ABC` and `0x20AC3`: `048A[FE]` with `FE` a base into the
  calibration, another cell.)

**The design, and why this one** (a decision; nothing of it is the
ECU's maker's):

- **A map for each cylinder, in the factory map's own form** — six
  engine speeds by eight loads on the same two axes — looked up by the
  ECU's own map routine. A cylinder can then keep any part of what the
  factory map gave, the idle can be set alone, and no arithmetic of
  ours runs in the engine: the loop below only calls and stores.
- **Set aside**: 17/12's weight for each cylinder (128 + (map − 128) ×
  weight / 256 in the loop's own bytes) — it scales the rows above the
  idle with the idle, cannot go under 1.0 and keeps the old path's even
  bytes; four plain constants — they would apply at full throttle,
  where `wot4`'s spark was fitted on this fuel; one map of engine speed
  by cylinder — the load axis lost.

**The code** — 27 bytes in the branch of the one lookup, `0x1F095`–
`0x1F0AF`; `m59img.CYL_FUEL_PATCH`, written by `cylfuel.build()` and
read back by `m96dis.py` (`python cylfuel.py code`):

```
1F095  AD 03 F8           LDBZE F8,#03          ; the last in the firing order first
1F098  A0 F8 1A           LD 1A,F8
1F09B  64 1A 1A           ADD 1A,1A
1F09E  65 02 BE 1A        ADD 1A,#BE02          ; where this cylinder's map's address stands
1F0A2  EF 27 4C           LCALL 03CCC           ; the ECU's map lookup: 1D = the map's value
1F0A5  C7 F9 8A 04 1D     STB 1D,048A[F8]
1F0AA  05 F8              DEC F8
1F0AC  DB EA              JC 1F098
1F0AE  20 20              SJMP 1F0D0            ; past the factory's loop
```

- **What stays the original's**: the gate, the branch that sets `F1` to
  `0x80` and the factory's loop, which that branch still runs — with the
  factor off all four are `0x80` as before; every reader; the byte at
  `0x1F0B0`, the old branch's last, now reached by nothing.
- **The lookup is entered at `0x03CCC`**, past its first instruction
  (`ADD 1A,2A`, the slot's place in the table of addresses at `0x855A`):
  `1A` is given the address of a word that holds the map's — the same
  thing the routine's own first instruction makes. Register `2A` is
  reloaded all over the code and is not relied on.
- **Registers**: `F8` as the factory's loop uses it; `1A`–`1F` and
  `E0`–`EF` are the lookup's own, as in the branch replaced. The old
  branch also left the factor in `F0`/`F1` and the shifted mask in `FC`;
  the new one writes none of the three — `0x022D4`, called next, loads
  `F0` as a word before it reads it, `0x04EBF` after it touches none,
  and `FC` is loaded afresh at `0x1F0DF`.
- **The cost**: four map lookups a pass where there were a curve's and
  a map's — 380 to 470 instructions through the site for 160 to 180,
  twelve multiplications and twelve divisions for three and three
  between the maps' cells (counted by the desk run). By the family's instruction times a
  few tenths of a millisecond a pass of the background loop; *not
  measured*.

**Where the maps are** (`m59img.py`, `CYL_FUEL_*`): the four addresses
at `0x0BE02` (an even byte, as every word the code reads), in the
firing order; **cylinder 1's map in the factory map's place,
`0x092CC`**, cylinders 3, 4 and 2 at `0x0BE0A`, `0x0BE4C` and `0x0BE8E`
— 206 bytes of erased flash behind the balance block, inside the sums
it balances. Each map carries the factory map's two axes, copied from
the original. **The mask goes back to the original's `05`** and is read
by nothing while the factor runs; the coolant's curve is no longer
looked up. Nothing else in the image reads the map, the curve or the
mask (their slots at `0x85E4`/`0x85E6` and `008C[24]` are named at this
site alone).

**The recipes** are data, like the spark map's: `cyl_recipes.json`
holds for each its `from`, its `why` and the four whole maps;
`m59img.py` reads both stores at import, a recipe after the one it
stands on whichever file that is in, so a spark recipe may stand on
one of these and the other way about. Such a recipe is its `from` less
the mask's and the factory map's cells, with the patch beside whatever
code its `from` has. `shaped` refuses the maps without the code, flash
that is not erased and a map at `0x092CC` with other axes; `verify
--recipe` allows the four maps and their addresses and nothing more.

```
python cylfuel.py show original.bin [--recipe NAME] [--maps]   # each cylinder's byte, factor and fuel after the lambda loop
python cylfuel.py code [--image original.bin] [--recipe NAME]  # the loop as instructions and its desk run
python cylfuel.py model                                        # the fit of the warm stops so far
python cylfuel.py predict [--from BASE] --idle 1=130 3=+2      # what the stops expect of a set of bytes
python cylfuel.py suggest [--from BASE] [--steps N] [--level PCT]
python cylfuel.py recipe NEW original.bin --from BASE --idle 1=130 3=+2 [--share 1,4] [--set 3:2000:60=131]
python cylfuel.py recipe NEW original.bin --from BASE --idle ... --why "..." --write
python cylfuel.py stops ../test/fixtures/NN_name_z1.txt --recipe NAME --write   # a new capture's warm stops into the fit
python cylfuel.py trim ../test/fixtures/NN_name_z1.txt... [--signal] [--centre 1=128 3=138 4=134 2=128 [--carry]] [--target 1=-0.3 3=-0.3] [--double 0.9]   # a trim by the ECU's roughness replayed on the fit's line (*The idle's bytes trimmed by the ECU*)
```

`--idle C=V` sets cylinder C's byte on the rows at 800 and 1,000 rpm,
every column — the warm idle stands under the map's first column and
reads the first cell, and those two rows are what every fuel image so
far set; V is a byte (128 = 1.0) or `+N` / `−N` steps from BASE's.
**The rows from 1,480 rpm stay what BASE feeds** — cell for cell;
between cells a count apart where BASE was the factory's path (*Not
checked*, below) — unless `--share` names
the cylinders that take the factory map's rows there (as its path
delivered them, even; the others 128) — `fuel34b` gives them to 3 and
4, the factory to 1 and 4; `--set` names single cells. A cell under
124 or over 140 needs `--beyond` (128 to 138 have run at the idle, 148
once; under 128 nothing). `recipe` prints the four maps, the idle
before and after the lambda loop, what the stops expect and what looks
odd, and the image's SHA-256 once `m59img.verify()` has passed it;
`--write` with `--why` stores it. **A stored recipe is a proposal until
the owner names it.** A name keeps its `from`'s `-tel…` ending — the
readers know an image's frames by it.

**Checked at the desk** (`python cylfuel.py code --image original.bin
--recipe NAME`; the ECU's own lookup routine run by `m96asm.Cpu`,
which learnt its instructions for this; `test_cylfuel.py` runs the
same loop on the synthetic image with the lookup stood in for):

- **the tool's own reckoning of the lookup** (`cylfuel.ecu_lookup`:
  the row between its columns first, then between the two rows, in
  256ths, every division cut off) **is the routine's at all 65,536
  pairs of engine speed and load**, and with it the factory's code
  through the mask;
- **the factory's mask and map written as four maps give the factory
  code's four bytes** at 56,024 of the 65,536 and a byte apart at the
  rest — between two cells the old path made the result even, a map is
  made even cell by cell. At the maps' own points nothing differs, nor
  anywhere at the idle (to 1,000 rpm under the first column, where
  both rows hold one byte);
- **`cyl2860-…`'s four bytes are its four maps'** at all 65,536, and
  with the factor off all four are `0x80` with the patch as without;
- the loop writes the four cells and nothing else; the built image
  passes `verify` — the whole image's sum and the `0xBF00` word kept;
  against the image in the car it differs in the mask, cylinder 1's
  map, the 206 bytes behind the balance block, the 27 of code and the
  balance.

**Not checked, and not known** (*as written 20/12, before the write; it has
run in the car since that night, `97` on*): **nothing here has run in the car.**
The desk run is this project's reading of each instruction, not the
processor (`m96asm.py`); the time a pass takes is counted, not
measured; the two bits of the gate were not named then, and whether the
factor runs at full throttle was as unknown as before (*named 22/12:
the start and the camshaft's phase — it runs there; The gate, above*)
— the rows the
maps hold there are the ones the image in the car fed, cell for cell.
**Between the cells they are not byte for byte** (the audit's A012.5,
reproduced 20/12): the old path cut the looked-up byte to an even one,
a map gives the line cut off, so **from 1,480 rpm cylinders 3 and 4
differ from `fuel34b` by one count (0.78 %) at 8,832 of the 56,064
pairs of engine speed and load** — one higher at 13,980 of the 17,664
cylinder-pairs, one lower at 3,684 (5,000 rpm, `A6` 100: 130 → 131) —
and 1 and 2, 128 there, not at all. These are points of the grid,
not time driven. A code patch that is wrong can stop the engine
running; the flash itself is rewritten over the same cable, and the
image then in the car goes back the same way.

**What the car has answered so far — the fit** (`cylfuel.py model`;
`docs/engine-health/cylinder-fuel.csv`, 31 warm standing stops of four
minutes and more on `55`–`94`, each cylinder's level and weak strokes
by `tools/cylscan.py`, the bytes the image fed; a stop weighs by its
length up to twenty minutes):

| | 1 | 3 | 4 | 2 |
| --- | --- | --- | --- | --- |
| level, points a % of fuel after the lambda loop | +2.4 ± 0.4 | +2.0 ± 0.3 | +3.0 ± 0.5 | +2.6 ± 0.4 |
| its own level with the four fed alike, % | +4.3 | −8.4 | −2.3 | +6.4 |
| a stop off the line, points | ± 2.6 | ± 3.1 | ± 3.2 | ± 3.7 |
| weak strokes a % of fuel | −28 % | −30 % | −37 % | −34 % |
| a stop off that line | ×÷ 1.6 | ×÷ 1.5 | ×÷ 1.9 | ×÷ 2.2 |
| the fuel the stops hold, % | −3.8 … +3.8 | −0.8 … +11.3 | −3.8 … +3.8 | −5.5 … −0.8 |
| the fuel at which the line has the four level, % | −2.0 | +4.0 | +0.6 | −2.6 |

- **The level is a straight line of the fuel** (per cent of a stroke's
  work over the four's mean, against the cylinder's fuel over the
  four's mean — what the lambda loop leaves of the four factors), a
  slope a cylinder; the weak strokes fall by about a third for each
  per cent of the cylinder's own fuel.
- **A step of a byte is 0.78 % of fuel: about two points of level —
  less than one stop stands off the line** (± 3). Two stops on one
  image differ by more than a step moves them (`85`: cylinder 2 at
  −12.3 and −0.0 %; `86`: cylinder 4 at +0.2 and +4.5 %).
- **Each slope stands on a few stops**: without 15/12's five images
  (`76`–`80`, the only ones that starved 4 or fed 3 alone) cylinder
  4's slope is not found at all. The idle's spark differs between the
  stops (the original's on `55`–`66` and `76`–`80`, eight steps
  earlier on `72` and from `81`); by group the stops stand within
  2.3 points of the one line, so no term for it was fitted.
- **A prediction starts from the stops of the image it changes**, where
  there are enough (their weights' sum 2 or more), and moves them by
  the slopes: the fit's own levels are not asked to be right, only how
  far a per cent moves a cylinder.

**The values proposed — `cyl2860-adv8-swing6-throttle-gate-wot4-tel4`**
(stored 20/12/2026, SHA-256 `8f975bc1…4f33` on the real original;
**written to the car the same night, 03:57–04:14**, its drive not
read — `docs/engine-health/plan.md`, *`cyl2860`*): the image before it
with **two steps more on cylinders 1 and 3** at the idle — 130 / 136 /
134 / 128 on 1 / 3 / 4 / 2 for `fuel34b`'s 128 / 134 / 134 / 128 (the
name's digits: the steps over 128 in the firing order); the rows from
1,480 rpm as `fuel34b` feeds them.

| at the warm idle | 1 | 3 | 4 | 2 |
| --- | --- | --- | --- | --- |
| fuel after the loop, `fuel34b` → proposed, % | −2.3 → −1.5 | +2.3 → +3.0 | +2.3 → +1.5 | −2.3 → −3.0 |
| level, six stops on `fuel34b` → expected, % | −1.1 → +1.0 | −2.2 → −0.5 | +2.2 → +0.2 | +1.1 → −0.6 |
| weak strokes a thousand, the same | 4.5 → 3.5 | 5.2 → 4.0 | 1.2 → 1.7 | 0.9 → 1.2 |

- **Why these**: on `fuel34b` cylinders 1 and 3 are the low ones and
  the ones with the weak strokes, and the ones the ECU counts misfires
  on (`91`: 4 / 4 / 1 / 0 on 1 / 3 / 4 / 2; `94`: 13 / 11 / 1 / 1); 4
  and 2 can give. The old path could not do it: it has one value for
  every cylinder it feeds, this takes three (1, 3 and 4 each its own
  over 2), and its step was two of these.
  **The pairs 1/4 and 2/3 stay fed alike**, as on `fuel34b`
  (`docs/engine-health/evidence.md` S1, *The four against their fuel*), and
  no cylinder leaves the fuel it has been run at.
- **What to expect, plainly**: weak strokes over the four about 12 %
  fewer (2.95 → 2.6 a thousand) and no level over 1 % — **both inside
  what two drives on one image differ by**. One drive will not show
  it; what the change buys is the half step, each cylinder moved alone
  and the rows above the idle left as they are. Cylinder 2 goes to
  −3.0 %: at −3.4 % (`fuel134b`, the pairs not alike) it had 3 weak
  strokes a thousand for 0.9 now, more than the line's 1.2.
- **The others the fit likes as well** (`cylfuel.py suggest`): 129 /
  135 / 134 / 128, one step on each (weak strokes −7 %); 131 / 137 /
  134 / 128, three (−15 %, cylinder 2 at −3.4 %); 129 / 136 / 133 / 128,
  the flattest (every level within 1 %, −11 %). The fit cannot tell
  them apart. **The code alone, with `fuel34b`'s own bytes** (`recipe
  NEW original.bin --from BASE --idle 1=+0`), is the image that would
  show the patch and nothing else.
- **The four's mean rises 0.8 %** on those two rows: nothing with the
  lambda loop closed (it takes it out, and 032's idle cell learns it),
  that much fuel where the loop is open and the rows are read.

**What would show it working, after the write** (the plan's step and
its prediction, `plan.md` *`cyl2860`*): the engine starts and idles; `tools/cylscan.py` on a warm stop
of twenty minutes and more reads the four within a few points of the
row above (**a patch that fed nothing would read as the four fed
alike: cylinder 3 near −8 %, 2 near +6 %**, the original's signature);
`tools/ecuframe.py`'s misfires by cylinder and 032 beside it; then
`cylfuel.py stops CAPTURE --recipe NAME --write`, and the fit has a
stop on the new bytes.

## Knock control — read 17/12/2026

Read in the original image with `m96dis.py` at *the owner's* question
(17/12 night: is the retard above 6,000 rpm normal, and what does one
knock cost?); the remap's bytes here are the original's. What it means
for the car is `docs/engine-health/refuted.md` D21, `refuted.md` D22 (S5) and
`docs/engine-health/plan.md` at 27bb6c3, *The spark at the top*;
`tools/knockscan.py` counts 020 by it.

- **Four slots, in the order the cylinders fire.** The routine run at
  every ignition (`0x0F5A0`–`0x0FAE0`) takes its slot from the
  cylinder counter, register `3E` — set to 0 or 2 where the code
  synchronises it (`0x0DD84`, on two bits of a status byte; the
  camshaft's phase, *reasoned*) and stepped by one at every segment,
  0 to 3 (`0x0DB5F`; the same counter picks the coil pair, `09 06 09
  06` at `0x056A`): slot = (`3E` − 2) mod 4
  (`0x0F68F`), kept in `D2AB`, doubled as the index of every per-slot
  array, and not written again before the retard is stored
  (`0x0FAA0`). So successive slots are successive cylinders in the
  firing order 1-3-4-2; no table re-orders them.
- **Which slot is which cylinder — by the sensors.** The table at
  `0x6C02` (words `2 4 4 2`) gives each slot its knock sensor as a bit:
  slots 0 and 3 are on sensor 1, slots 1 and 2 on sensor 2 (`0x0FA8A`,
  `0x11AFA`, `0x11C00`). Sensor n's fault is entry `0x69` + n
  (`0x11B64`) of the fault table at `0x7460` (five bytes an entry):
  `0x6A` is **P0327**, `0x6B` **P0332** — knock sensor 1 (G61) and 2
  (G66). With G61 on cylinders 1 and 2 and G66 on 3 and 4 (*general*:
  each sits on the block between its pair), slots 0 and 3 are
  cylinders 1 and 2 in one order or the other, and the firing order
  leaves one answer: **slots 0 to 3 are cylinders 1, 3, 4, 2**.
- **VCDS shows the slots as they stand.** 020's selectors `25 27 29
  2B` (`0x2E223`…) read the retard bytes `CDF7` + 0 / 2 / 4 / 6; 022
  shows engine speed, load and slots 0 and 1, 023 the same and slots
  2 and 3; 026's selectors `26 28 2A 2C` (`0x2D9D4`…) read the word
  `CDB4` + 0 / 2 / 4 / 6 shifted right by 3 — each slot's reference
  level, the gain `CDC6` in it. **Block 202 is re-ordered and these
  are not**: its handlers read the roughness words `CBF0`, `CBF6`,
  `CBF2`, `CBF4` for fields 1 to 4, the misfire code's index being the
  same firing order from cylinder 1 (and 202's fields were checked on
  the car against a cut, `docs/engine-health/vcds.md`). **So by the
  code 020's and 026's fields 1 to 4 are cylinders 1, 3, 4, 2, and
  022 shows 1 and 3, 023 4 and 2** — where VCDS's label for 022 / 023
  says cylinders 1–2 and 3–4, and every document here read field n as
  cylinder n until 17/12. **Not checked on the car**: it rests on the
  listing and on which pair each sensor hears. What would check it:
  one knock sensor's plug off with 026 logged in neutral (its two
  fields fall to the floor and its code is stored). **An injector
  off does not**: 026's levels follow engine speed, not the charge —
  the same on a shut throttle as under load (25/9 and 9/10, the logs
  with 026 beside 003; `docs/engine-health/plan.md` at 27bb6c3, *The spark at
  the top*). **Left unchecked, and taken as read here, at the
  owner's word** (17/12/2026 night): which cylinder knocks changes
  nothing on the one spark map, and the code is trusted over the
  label, which does not fit this ECU.
- **What counts as a knock** (`0x0F7F2`–`0x0F826`): the window's
  integrator against the slot's own reference level (`CDCE`, a slow
  mean): a knock when integrator − integrator × f / 256 exceeds the
  reference, f from a table of ten rows of engine speed (0 / 840 /
  1,440 / 2,040 / 2,760 / 3,440 / 4,280 / 5,120 / 5,880 / 6,200 rpm,
  the row held, not interpolated) by five noise classes, **one table
  a slot** (`0xA01F`, `0xA051`, `0xA083`, `0xA0B5`) — or when the
  integrator passes 179 outright. In the first column the threshold
  is 2.7–3.3 times the reference, the same for all four slots to
  1,440 rpm and apart above: **the last row, from 6,200 rpm, is lower
  for slots 0 and 1** (×2.72 and ×2.88, against ×2.88 and ×3.12 the
  row before), a little for slot 3 (×3.12 against ×3.20) and not for
  slot 2 (×3.32); from 5,120 rpm slot 0 is the most easily tripped
  and slot 2 the least. In a transient the reference is raised by a
  quarter.
- **What a knock costs** (`0x0F8BE`–`0x0FAAA`; the parameters by a
  ten-point axis of engine speed — 760 / 1,480 / 1,720 / 2,000 / 2,520
  / 3,000 / 4,000 / 5,000 / 5,520 / 6,200 rpm — set at
  `0x11815`–`0x119B9`): **one step of the slot's retard, 4 map steps
  (3.0 °CA) below 2,520 rpm and from 5,000 rpm, 6 (4.5 °CA) between**;
  given back one map step (0.75 °CA) after 4 × n ignitions of that
  cylinder without a knock, n = 4 … 33 rising with speed — **2.1–2.5 s
  a step at every speed**. The most a slot may hold is 20 steps
  (15 °CA), and no more than 6–14 steps from the four slots' mean.
  A second, faster part answers transients (`CE06`: added at a tip-in,
  gone in a few ignitions). The control works only above a load `A6`
  of 50. **So one knock at the top is 3.0 °CA on its cylinder for
  about two seconds and some of it for eight** — four to six samples
  of a VCDS log of three groups.
- **It remembers by region** (`0x217EC`–`0x21961`; the map `C472`, 80
  bytes: five regions of engine speed from 0 / 960 / 2,000 / 3,200 /
  5,000 rpm, four of load with edges at `A6` 80 / 100 / 120 — 90 /
  120 / 150 in the lowest — for each slot). A knock stores the retard
  it met plus two steps if that is more than the cell holds; the cell
  comes down a step at a time with the slow give-back; **on entering
  a region the cell's value is put into the retard at once** and then
  decays on a faster count until the first knock there. That is the
  single-sample jump of 8–15 °CA on a tip-in (`docs/engine-health/refuted.md` D21): a stored value put
  back, not that many knocks. Above 6,000 rpm the pulls' load, `A6`
  about 121, stands on the edge between two regions. **In the logs**
  (`tools/knockscan.py --cells`, 17/12 night): under the load gate
  020 shows 0 whatever a slot holds, so a cylinder's remaining
  retard reappears as the throttle opens (71 such rises on fields 1
  and 4 in the 163 minutes logged before the fit, against 36
  knocks), and a value put back is gone by the next sample of a
  three-group log; **only a rise the next sample still holds is a
  knock**.
- **A sensor judged faulty** (flags `92.6`, `92.7`) gives its two
  slots the largest retard of the others plus 6 steps (`D29D`).
- *Not known*: where in the crank's turn the window opens and closes;
  the gain's steps; whether clearing the fault memory empties `C472`
  (a write of the flash does, with every adaptation).

### A spark of each cylinder's own — the term the code already has; read 28/12/2026, built in release 16

Read at *the owner's* question (28/12: where in the listing a spark for each
cylinder could go; `docs/engine-health/plan.md`, *Release 16*, C72 — by the pulls cylinder 2 knocks
first, 3 one to two degrees of spark behind it, 1 three to six, 4 never:
`docs/engine-health/refuted.md` D21, *The knock as a rate, by cylinder*).
**Taken into release 16 by him the same day and built** (*Release 16*, below:
the switch, the four cells of the tuning, the rule and the gate's check); what
follows is the reading of the original's listing it was built on.

- **Where one ignition's spark is summed** (`0x0F0BB`–`0x0F504`, at every
  segment, for the slot `E0` = (`3E` + `81`) mod 4 — the cylinder whose coil
  comes next, the index the knock control's cells have). A word begun at
  `80`, the spark of all four, and onto it in this order: **a signed byte of
  the slot's own, `D3CD` + slot** (`0x0F0DB`: `LDBSE F0,D3CD[E0]`, `ADD
  E2,F0`); the transient's retard `D2A3` (`0x0F1DA`) and `D40D` (`0x0F1E6`);
  **the slot's knock retard, `CDF7` + 2 × slot** (`0x0F1F2`); the driveline's
  damping, `D09B` − 128 (`0x0F254`); `D31D` less a constant, `D0BB` and 30 −
  `D0D9` (`0x0F262`–`0x0F2FF`, *not traced*); then no earlier than the word
  `62` under three flags (`0x0F30D`; a request for less torque, *reasoned*);
  then held between the constant at `0x7360`, **45: 38.25 °BTDC, the earliest
  any cylinder is fired**, and `D3FB` (`0x0F32B`); kept as `7F` and by slot
  in `D3F5` (`0x0F504`). Every term is in the map's steps, 0.75 °CA, and a
  larger sum is a later spark.
- **The slot's own byte has a switch, and this calibration never turns it.**
  It is added with bit 2 of `8B` set (`0x0F0D0`: `JBC 8B,2`), and in one
  engine cycle of (`0x6C12` + 1), which `D39E` counts; the constant is 0:
  every ignition. The bit is set in one place, `0x2D454`, and only where the
  constant at `0x6BC1` is not nought. **It is nought.** It is cleared at
  `0x0661C` with the cells behind it put to rest — `D3C9` = 30, `D3CA` to
  `D3CC` = 128, **`D3CD` to `D3D4` = 0**, `D3D5` to `D3D7` = 128 —, which
  runs at every power on (the desk: the RAM filled with `00`, `FF` or `5A`
  beforehand, the sixteen cells the same after it).
- **What it is** (*reasoned*): the adjustments of the tester the engine was
  calibrated with. The serial line's code has a set of commands by letter
  (`0x2D1A6`: `E`, `A`, `S`, `K`, `C`, `G`, `F`), and `S` (`0x2C4CE`) writes
  bytes into the RAM — anywhere with bit 4 of `99`, and without it into
  `D3C9` to `D3D8` alone. The same bit of `8B` lets `D3C9` stand for a
  constant 30 (`0x1096E`), `D3CA` scale a word (`0x1E32D`) and `D3CB`, `D3CC`
  and `D3D7` move a byte by their distance from 128 (`0x106C6`, `0x20B0D`,
  `0x16C68`); *not followed to what each moves*. `D3CD` to `D3D0` are named
  by the one instruction, and nothing found reads `D3D1` to `D3D6`.
- **At the desk** (28/12; `m59ecu.py`, the original with the three bytes at
  `0x0F0D0` as `FD FD FD` — the test left out — in memory alone; full
  throttle at the car's loads, the knock sensors quiet, each cylinder's
  spark read at the coils, 5,000 rpm unless said):

  | | at the coils | `D3F5` by slot |
  |---|---|---|
  | the original | 59.30 / 59.31 / 59.28 / 59.29° of the half turn | 67 / 67 / 67 / 67 |
  | the test left out, the four cells at 0 | 59.28 / 59.29 / 59.28 / 59.32 | the same |
  | slot 0 at −4 | **one spark 2.98° earlier**, three as they were | 63 / 67 / 67 / 67 |
  | slot 0 at −8; at +4 | 5.99° earlier; 3.04° later | 59; 71 |
  | slots 1, 2, 3 at −4, one at a time | each another coil's spark, 2.98–2.99° earlier | that slot at 63 |
  | slots 0 and 2 at −4, at 3,000 / 4,000 / 4,600 / 5,500 / 6,000 / 6,300 rpm | their two 2.93–3.06° earlier at each | two at −4 |
  | slot 0 at −4, its knock retard held at 4 | | 67: the retard goes on top |
  | slot 0 at −4, slot 1's knock retard held at 6 | | 63 / 73 / 67 / 67 |
  | the idle, 800 rpm, the pedal released, slot 0 at −4 | **not moved**, 81.17 all four: fired by time | 85 / 89 / 89 / 89 |

  A cell written once stands through the run: nothing in the running
  program writes it.
- **So a spark of each cylinder's own needs no code in the spark's path.**
  Three bytes at `0x0F0D0` (the bit of `8B` left as it is, and with it the
  five other adjustments), and our own code keeping the four cells: a
  cylinder's figure at full throttle, nought everywhere else — the tuning's
  code knows the engine speed, the load and its fade by them already (*The
  correction, its cells and its limits*). **Slots 0 to 3 are cylinders 1, 3,
  4, 2** (above). The knock control goes on over each slot as it does: its
  step, its limit against the four's mean and its memory are on the retards
  alone. The floor of 45 is six steps under the original's own spark at
  6,300 rpm (51), and further under release 15's.
- **What it would move in what is read**: `7F` carries the cylinder's own
  figure and `7E` does not — 003.4, 0x280's b1 and 0x6B4's b4 against 0x280's
  b4 and 0x6B4's b6 —, so **the difference of the two is no longer a knock
  retard alone** (`knockbus.py`'s rule and the converter's PullRetard,
  DrvRetard and DrvKnocks; `lab/pulls.py`'s rows); the retards themselves
  (`CDF7`, 020, the frames' four) are as they were. At an idle `7F` moves
  with a cell and the coil does not: nought off full throttle for that too.
- *Not known*: whether the letters' commands can be reached on this car's
  serial line, and a cell written from outside through them (our code
  writing the four every pass would leave such a write one pass); what
  `D3D1` to `D3D4` were for.

### The knock control's decisions counted — release 19 (30/12/2026)

*The owner*, 30/12/2026 (the audit's A034.1, its optional part; was `docs/proposals.md` C83).
The frames carry each cylinder's retard, and a rise of it is a knock or a stored value put
back — told apart afterwards, by its size and by what follows (`ecuframe.knocks()`). **The
ECU knows which, and release 19 counts it where it is decided.**

- **The decision** is bank 3's, at every ignition judged (`0x0F809`: the control active):
  `0x0F817` `CMPB F5,F1` / `JH` — the window's integral over the slot's reference times its
  threshold — else `0x0F81C` `CMPB FA,D296[00]` / `JNH` — the level over 179 outright; a
  knock sets `FC`'s bit 7 and takes `F5` for `FA` (`0x0F823`). Those eighteen bytes are a
  jump to `m59try.build_knock()` (75 bytes behind the last tooth's code, `0x0FD80`), which
  holds the same instructions and beside them **a count for the slot by which of the two it
  was** and **a word of the ignitions judged**, and jumps back to `0x0F829`. `FD` is its
  scratch: the ECU's next instruction loads it anew.
- **A stored retard put back** is bank 8's (`0x2194E`, `STB F2,CDEF[FC]`, in the loop over
  the four slots): a call of `m59try.build_put()` (31 bytes at `0x228C8`), the store
  itself, and where the region is entered (`FB`'s bit 5) with a value that is not nought,
  the slot's count one up.
- **The cells**: `C6F1`–`C6FF`, kept RAM under our window that no instruction of the
  ECU's names (`m59tel.KAM_GAP`) and no release's records read — a write of release 18
  over release 19 finds its own window as it left it. Counts that turn over and are never
  set: a reader takes differences, and whatever stands there at the first key is as good
  a start as nought.
- **On the bus**: 0x6B6's page 11 (`frames.md`), a slot each time the page comes — each
  cylinder's counts every 1.92 s. `tools/ecuframe.py --knocks` prints them by cylinder
  beside its own reading of the retard's rises.
- **What they are**: the ECU's decisions. Whether the engine knocked is still the
  sensors' to say; a count by the level outright is the sensor loud with the reference
  already high.
- **At the desk** (the gate's *the knock control's decisions counted*): 5,000 rpm at full
  throttle, the sensor's level raised twice, a region left and entered again — 1,161
  ignitions judged, 12 knocks, 4 stored retards put back, each counted by its slot; with
  the ECU's own bytes back in the hooks' places the same decision at every ignition, the
  same retards and sparks while the engine stands in one region. *Not seen there*: a
  knock by the level outright — the desk's sensor does not carry the reference up first.
- **What it costs**: some ten instructions an ignition judged — 0.03 ms of a pass at
  5,250 rpm and full throttle, which the passes' relief below pays for.


### How loud each decided knock was — release 20, built 30/12/2026, read 31/12

*The owner*, 30/12/2026 (was `docs/proposals.md` C88), behind `166`: cylinder 2's retard went to 12.75° twice at
2,540 to 2,640 rpm in 2nd, by decisions that less spark did not end, and nothing on the bus says whether they were
knocks or the exhaust's resonance in the sensor's window (`docs/engine-health/refuted.md` D22).

- **Where it is taken**: in the decision's own code (`m59try.build_knock`), once a knock is decided. `F5` is the
  window's integral as the decision compares it, `F1` the slot's reference it is held to (raised by the factory in a
  transient). They go with the knock's number and its slot into **a ring of sixteen** (`m59tel.HEARD_AT`,
  `D617`–`D648`: RAM over everything the factory's program uses, nought from the boot); the count is written last, so
  the page never sees half of one. With no knock not one instruction more runs. `F0` and `FD` are its scratch: the
  ECU loads both anew (`0x0F829`, `0x0F844`, `0x0F865`).
- **On the bus**: 0x6B6's page 13 (`frames.md`), two knocks a page of 520 ms, on from the last shown: sixteen in a row
  are out in some four seconds. `m59bus.heard()` takes a page apart; `tools/ecuframe.py --knocks` prints them, a run
  of one cylinder's a line, each at its retard's rise **where that rise can be only its own**: the count says in
  which stretch between two pages a knock was decided, and a rise outside it is none of its, and a silence of the page is
  bridged only by a record that comes again as it was (the audit's A036.5); a
  run with one not known so is given its stretch and how many are (A036.6).
- **What it tells** (*reasoned*): a knock is loud once and ends with the step later it brings; a sound of the
  exhaust or the body keeps its level from cycle to cycle whatever the spark. **What it does not**: a stroke not
  decided a knock is not in it, and the level is the sensor's, in no unit of pressure.
- **On the car** (`167`): cylinder 2's at a light to middling pull, 33 / 32 / 33 and 31 / 32 / 31 / 34; the second's four, each with a rise of the retard for its own, some one
  to three cycles apart (an estimate: the retard is read every 40 ms, a cycle is 51), while the spark went 9° later — most likely a sound (*reasoned*: page 13 gives the order
  and the level, not the cycle nor what made the noise; `docs/engine-health/refuted.md` D21, *Release 20's drive*).
  Cylinder 3's at the rev limiter it does not settle.
- **At the desk**: the gate's *the knock control's decisions counted* holds every knock's number, cylinder, level and
  limit on the page to the registers of the decision.

## The camshaft's edge on the crank wheel — read 30/12/2026

**Asked by the owner** (30/12/2026: does the ECU check the camshaft against the crank
today, and file a fault when the belt jumps — weeks of guessing put to the code). **It
does not.** It measures where the camshaft sender's edge stands, learns that place away,
and files a fault only for a sender whose signal has stopped turning over.

- **The edge is timed at every turn of the camshaft** (`0x024BD`–`0x02635`, the sender's
  falling edge on EPA5): TIMER2 counts the crank wheel's half teeth, and the capture less
  the gap's count (`D060`) is the edge's place. Its low byte is **`D3EB`, 3 °CA a count**
  (177 at the desk); divided by 60, the quotient is the half turn (`D3EC`) and three times
  the rest the place in °CA (`C4F2`).
- **The place is set against a reference the ECU learns** (`C4EC`, a word, its high byte
  °CA): 108° at a reset (`0x0C4C5`), moved by 5/256 of the difference at every edge under
  2,800 rpm (`0659[24]`; not while starting) and held to 78–138° (`0657[24]`, `0658[24]`).
  The difference is `C4EE`, its low-passed size `C4F0`; `C4EF` is 108° less the place
  (`0656[24]`). **A belt a tooth out is learnt away in some ten seconds of an idle** (a 51st of the difference an edge).
- **The one diagnosis that reads the difference is the camshaft adjuster's, and this
  calibration leaves it out** (bank 7, `0x1CC5A`–`0x1CF54`, the fault table's entries
  `0x56` and `0x57`, which hold no code): its switch `055D[24]` is nought, and the engine
  has no adjuster (`038D[24]` = `21`, one sender).
- **P0341 is the sender's signal alone** (entry `0x58`, the only code for the camshaft's
  sender; filed at `0x1C389`–`0x1C3E2`). Once a revolution of the crank the sender's level
  (`D1BB` bit 2, port `1FD6` bit 5) is shifted into register `A9` (`0x0DCD7`): `55` or
  `AA`, the level turning over every revolution, reloads the count `D1B9` with 12
  (`0311[24]`); anything else for twelve revolutions files it — `00` or `FF` as a level
  that stands, a mixed pattern as an implausible signal — and the cylinder counter is set
  anew from the level (`0x0DD6F`). **An edge that comes once a turn of the camshaft turns
  the level over wherever it stands.**
- **At the desk** (the original on `m59ecu.py`, 820 and 3,000 rpm; `Ecu.CAM` the half
  tooth of the pin): the edge put +5, ±6, +10, ±12, ±20, ±30, ±40, ±50 and +58 half
  teeth from the start, and jumped by ±6, ±12, ±30 and ±55 with the engine running — **no fault,
  no reset, the sparks and injections as before**, `D3EB` 177 plus the move, `A9` at `AA`;
  at 820 rpm the reference runs to the place and stops at 78° or 138°, at 3,000 rpm it
  stays. The sender's level held low or high: **P0341 within a second** (`C0F8` bit 1),
  `A9` `00` or `FF`, the engine firing and injecting on.
- **What a moved camshaft does on this engine is therefore the engine's to show** — the
  compression, the roughness, the idle's air — and no code of the ECU's.
- **VCDS shows the place today**: group 212, field 1 (selector `0x8D`, `0x2E2A9`) is
  `C4EF`, 108° less the edge's place in °CA, in steps of 3, made anew under 2,800 rpm.
  The reference and the difference (`0x8B`, `0x8C`, `0x8E`) are in no group.
- **Release 19 sends it** (`frames.md`, 0x6B6's page 11; was `docs/proposals.md` C84):
  `D3EB` in b7 and the learnt reference in b1's upper six bits, °CA less 78. **3° a
  count**: a belt a tooth out, some 15° (*general*; this engine's sprockets not counted),
  is five counts; a belt's stretch or the sender's delay is under one. The gate's *the
  camshaft's edge on its page* holds the byte to the pin's place and the program to
  filing nothing.
- **This car's edge** (`165`, `166`, 30/12/2026; 10,100 frames of page 11 through 85 minutes, 500 to
  6,000 rpm, the oil cold to 105 °C): **`D3EB` less its half turns 35, seldom 36** — 105 °CA, or 108 —, the
  share of 36 the greatest at the idle (a sixth) and under a twentieth driving, at no engine speed another
  value; the learnt reference 105 to 106 from the first seconds. **The factory's nominal place is 108**: the
  camshaft stands where it belongs.

### A fault for a moved camshaft — release 20, built 30/12/2026

*The owner*, 30/12/2026 (was `docs/proposals.md` C85): the ECU to file a fault of our own where the toothed belt
has jumped. **`m59try.py`'s `belt` routine, 24 looks and the 25th files** (`m59tel.BELT_…`):

- **The rule is a fixed window, no reference learnt**: `C4F2`, the place in °CA the factory's own code makes of
  the edge at every turn, at any speed. Under 94 is EARLY (kind 2), over 119 LATE (kind 1). The car stands at 105
  or 108, and **how far it may move goes by the side** (A036.3): from 105 −9° is let be and −12° is out, +12° is
  let be and +15° out; from 108 −12° is let be, +12° is out. A tooth of the belt, 15 to 18° (*general*, this
  engine's sprockets not counted), is out on either side from either. A learnt reference, as it was first meant,
  would have wanted kept RAM and forgotten a belt already out behind a battery off.
- **When it looks**: 520 to under 3,000 rpm, the start over (`88` bit 2), the ECU's own two verdicts on the
  senders clear (`C0F8` bits 0 and 1), the level turning over (`A9` `55` or `AA`) — else the count begins anew.
  25 looks running out of the window file it, **on whichever side each is**: 12 early and 13 late are 25, and the
  kind filed is the last look's (A036.3). A look comes with the ECU's own round of diagnoses: every 80 ms at
  the idle, 95 at 1,500 rpm, 170 at 2,600 — two seconds, two and a half, four.
- **Where it hangs**: at `0x1CF54` the factory, with the camshaft adjuster's diagnosis switched off
  (`055D[24]`), heals the fault table's entry `0x56` on every such round — `LD E0,#0056` / `LCALL 03601`, seven
  bytes. They call ours instead (`BELT_CALL` through the dispatch to bank 9). What follows them, the adjuster's
  bits of `C119`, is as it was.
- **How it is filed**: the ECU's own routine (`0x033A0`) with entry `0x56` and the kind; and once the edge is
  in the window again its own healing (`0x03601`), so the record is sporadic then and leaves as every other. The
  entry is filled in: **P0016 for every kind** (`0x79EE`'s table and its twin at `0x7460`), class and lamp as
  P0321's, the crank sender's; **the two cells it keeps are its entry's own in the factory's tables, the engine speed and the load**
  (`0x7838`, `0x7914`; P0321 keeps the supply and the coolant: "as P0321's" was written here to 31/12 and is not so,
  the audit's A036.2). **Confirmed at the first filing, the engine lamp at
  once**. VCDS words it 16400 / P0016. `tools/faultwords.py` has it beside the 99 codes of the original's table
  (`OURS`).
- **What the record says, and what not** (A036.1): that the edge stood out of its window for 25 looks while the ECU
  could judge it — a belt that has jumped, a wheel or a sender moved, no telling which. **A record is what was, page 11
  what the edge's last turn was**: a present record is taken back at the first look with the edge home *that is
  judged* (520 to under 3,000 rpm, the start over), so an edge at 105 beside it is a moment's and no fault of
  the program's; a sporadic one beside it is the usual sight afterwards. The page has no word that an edge came: with
  the sender silent the last place stays.
- **What it does not do**: no spark, no injection, no substitute value; the ECU still learns the edge's new
  place by itself.
- **On the car** (`167`, `168`, two hours): never filed, the edge at 105 or 108 throughout.
- **At the desk** the gate's *a camshaft out of its place filed* (below). `Ecu.CAM`, the pin's half tooth, is 38
  from here on, the car's own place; it was 60, 171 °CA, which this image would call a jumped belt.

## The crank's teeth on the fuel cut — a relative compression, built 30/12/2026

*The owner*, 30/12/2026 (was `docs/proposals.md` C82, the audit's A034 study; in simulation
first, `lab/README.md`, *A relative compression on the overrun*): **on the overrun's fuel
cut nothing burns, and a cylinder that loses charge gives back less behind its
compression's dead centre than it took before it** — the crank leaves that dead centre
slower. The 180° segments the ECU's roughness is made of cannot show it (the weak
cylinder's own segment holds both sides). The teeth can, and **the ECU keeps them by
itself**.

- **The ring is the factory's** (no code of ours): the PTS on the crank's interrupt stores
  every edge's time, 1 µs a count, into thirty words at `044A`–`0485`, its pointer `016C`,
  rewound at each segment's mark; the mark's own stamp stays at `0448`. Stamp *i* ends the
  tooth 6 (*i* + 1)° behind the mark, the dead centre is at stamp 11 — the mark stands 72°
  before it. In every other segment the two stamps of the gap (26 and 27) are made by
  code, not measured. The cylinder counter `3E` steps some 40 µs behind the rewind, in
  the interrupt, before the segment's first tooth (*measured at the desk*, 1,300 to 3,000
  rpm).
- **What release 19 takes of a segment: four stamps** — the mark's and those 18° before
  the dead centre, 18° behind it and 72° behind it (`m59tel.TEETH_AT`) — and of them
  **the time of the 54° behind less the 54° before**. The 36° about the dead centre are
  left out: the piston hardly moves there, and the stretch only adds the timer's noise
  (`lab/compress.py ecu`: with it in, half the reach; without, some four fifths of the
  thirty teeth's at 1,600 rpm). The gap's made stamps are in neither stretch.
- **Nothing of it is in an interrupt.** Once a pass, while the cut's own flag stands
  (register `98` bit 0; nine bytes in the tuning's step, bank 8, then bank 9's `teeth`),
  the routine reads the pointer, the four stamps and `3E`, and the pointer again: read
  alike, no tooth came between. A pass takes what the running segment has; the next
  pass, which finds the ring a segment on, takes the rest where the ring still holds it
  — every segment while a pass is shorter than one, to 3,000 rpm. A figure over ±512 µs
  is thrown away.
- **Only on an established cut**: the flag standing `m59tel.TE_SETTLE` passes, 0.3 s —
  the charge injected just before the cut has burnt and gone —, the engine speed at 1,280
  to 2,559 rpm; and nothing from the pass in which the flag falls, so a segment the
  returning fuel burns in is not added. The fuel comes back at some 1,320 rpm warm (*The
  overrun's fuel cut*): the flag, not the band, is the lower bound.
- **Nothing is kept from one cut to the next** (the audit's A035.2, mended before a write): the
  tuning's count of passes is a byte, and it told a cut going on from one that had begun —
  a cut 256 passes behind the last (2.56 s), or a multiple of it, read as the pass after it:
  no wait, and a half-taken segment finished with another's stamps, +276 µs a segment on an
  even ring; at 225 and 481 passes the wait was whole and the half a turn of the count old,
  the same figure (its follow-up). Every pass that takes no stamps drops the half, and with
  the cut away the cylinders' part (bank 9, one pass in four, the bus alive or not) begins the
  wait anew. The desk runs the cut again 30 to 768 passes behind the last, 384 runs with the
  engine out of the speeds among them: 78 wrong on the third build, none on this one, and the
  auditor's own replay (`A035-reentry.py`) 18 of its 144 for none.
- **The sums**: four words by `3E` and four counts of segments, at `D600`–`D615` — **RAM
  over everything the factory's program uses** (its RAM test at every start, `0x0C19B`,
  covers `CA22`–`D420`; the last cell it names is `D41E`). The kept window is full, and a
  cell in it would read as a foreign record to release 18 on a way back. Cleared at every
  start; `tools/firstlook.py` holds them at nought before the first start, both pairs heard
  twice. **Noughts are what the page sent, not the proof that this RAM takes a write on the
  car**: that is the first overrun's, where the counts have to move (the audit's A035.5).
- **On the bus**: 0x6B6's page 12 (`frames.md`), a pair a frame — cylinders 1 and 4, then
  3 and 2 —, a page every 480 ms for 440, each pair's sums every 0.96 s.
- **What it tells, and what not.** The two of a pair pass their dead centres on the same
  teeth, one compressing while the other, a turn of the crank later, does; the wheel's
  own unevenness and the car's slowing are in both alike. **So the weaker cylinder of a
  pair is named** — 1 against 4, 3 against 2. One pair against the other is the wheel's
  two halves and is not read: two cylinders of one pair equally weak, or all four, read
  as nothing. **No valve and no ring is named**: a charge lost past an inlet valve, an
  exhaust valve, the rings or the gasket slows the crank the same way. No bar either.
- **How much it sees** (`lab/compress.py ecu`, a synthetic crank; *the model's sizes are
  not checked against the car*): a cylinder at 12.3 bar for 13 at five errors in some
  forty seconds of the cut at 1,600 rpm, one at 11.3 in fifteen; at 2,200 rpm several
  times longer. `tools/teethscan.py` reads the page and says, pair by pair, the figure,
  its error and CYLINDER X GIVES BACK LESS, NO DIFFERENCE RESOLVED — with the size five of
  its errors would have shown, and the speeds it read at: a null at 2,200 rpm rules out little
  (the audit's A035.4) — or NOT ENOUGH YET (300
  segments a cylinder, five errors, the sign kept through each third); the live page has
  a view of it (`tools/livepage.py`).
- **What it costs**: 240 bytes in bank 9 and nine in bank 8, **which is now full to the
  byte**; a pass with the cut standing 10.00 ms for the original's 10.00 at 2,000 rpm;
  nothing at the idle, under load or over 2,559 rpm.

## The torque bytes of 0x280 — read 18/12/2026

Read in the original image with `m96dis.py` at *the owner's* question
(18/12: can the knock control's retard through a pull be had from the bus
alone, as an approximation of VCDS 020?). **It can: 0x280's b1 follows the
spark each cylinder is really given, its own knock retard in it, and b4
does not.** `tools/knockbus.py` reads the pulls by it, and **the converter
shows it from its version 3.0** (in the car since 19/12) (`PullRetard`, `DrvRetard`, `DrvKnocks`):
canfuel's [`docs/firmware/frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md),
*The knock control's retard through a pull*, and
[`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
*The knock control's retard on 0x280*.

- **Where the frame is built.** The CAN controller is memory-mapped at
  `0xE800`; its message objects are set up at `0x16473`–`0x164C1` from the
  table at `0x0680` (eight bytes an entry: 0x280, 0x288, 0x480, 0x488
  sent; 0x440, 0x1A0, 0x320, 0x050 received). 0x280's eight bytes are
  written at `0x159C9`–`0x15A63`, to `E817`…`E81E`: b0 the flags; **b1
  from the word `CEF6`**; b2–b3 the engine speed word `CA8C`; **b4 from
  `CEE8`**; b5 from `D376` (the throttle byte); b6 from `CEFA` (the
  friction torque); b7 from `CEE6` (the driver's wish). The torque words
  go through one routine (`0x163EC`): ÷ 20, × 256 ÷ a scale in register
  `FD`, held at `0xFE`.
- **Both torques are one map's value times an efficiency of the spark**
  (`0x2852D`–`0x28703`, run with the spark's own calculation). The map
  (slot `0x0356`, at `0xAACC`: twelve rows of engine speed, 800 to 6,200
  rpm, by nine of the load `A6`, 20 to 160) × 20 is the torque at the
  best spark, `CEF2`. A second map on the same axes (slot `0x0358`, at
  `0xAB51`) is **the spark the ECU holds to be the best**, `D359`: its
  value + 30 less a curve on engine speed (`D3F9`: slot `0x0418`, 30 at
  640 rpm to 33 at 6,000), in the spark's own steps of 0.75 °CA, larger
  being later. The efficiency is a curve (slot `0x035A`, at `0xABD6`) on
  **how many steps the spark stands after that optimum, held at nought
  where it stands before it**:

  | steps after the optimum | 0 | 4 | 8 | 12 | 16 | 20 | 24 | 28 | 32 | 40 | 56 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | °CA | 0 | 3 | 6 | 9 | 12 | 15 | 18 | 21 | 24 | 30 | 42 |
  | efficiency, of 255 | 255 | 254 | 251 | 246 | 240 | 231 | 220 | 207 | 190 | 153 | 79 |

- **b1 takes the spark of the cylinder being computed.** `CEF6` is `CEF2`
  times the curve at register `7F` − `D359`. `7F` is the spark angle the
  ignition routine has just finished for its slot (`0x0F0BB`–`0x0F504`,
  kept by slot in `D3F5`): the base spark `80` and on it the slot's own
  terms — **the knock control's retard of that slot, `CDF7`** (the byte
  020 shows; *Knock control*), with the others. So b1 is rewritten at
  every ignition for the cylinder then computed, and a frame carries
  whichever came last. (Otherwise `CEF6` is nought with flag `98.0` —
  the overrun fuel cut, by the captures; the smaller of `CF04` and the
  driver's wish under flags `C4.5` and `D363.0` or `C0FA.2`; and less
  an eighth for every count of register `9E`.)
- **b4 takes the base spark and the four slots' mean retard.** `CEE8` is
  `CEF2` times the same curve at `80` + `D2B9` − `D359`, and `D2B9` is the
  sum of the four slots' slow retards (`CDEE` + 0 / 2 / 4 / 6; `0x1195E`–
  `0x1199A`) divided by four. It carries no slot's fast part (`CE06`) and
  none of the other per-slot terms, and is then limited by a table on
  `D25A` (`0464`).
- **So b4 − b1 is one cylinder's own retard against the mean of the
  four, in torque**: the cylinder that knocked reads under b4 by what
  its retard costs on the curve, on the one frame in four that carries
  it; the three that did not read level or a bit or two over (the mean
  holds a quarter of the knocker's retard, theirs none). Both are
  truncated to whole bits of the bus's scale.
- **What a retard is worth in bits depends on where the map's spark
  stands on the curve.** From the optimum the first 3 °CA cost 0.4 %, 3
  to 6 another 1.2 %, 6 to 9 another 2.0 %; before the optimum nothing
  shows at all. **Measured against 020** (`tools/knockbus.py --vcds`, the
  captures of 17–18/12 on `gate-wot` and `wot3`): **about one bit a
  degree at 4,700–5,900 rpm** (3.0 °CA reads 3, 4.5 reads 5, 1.5 reads
  2), less above 6,000 rpm on `gate-wot` (3 to 5 °CA read 2, once
  nothing). **On the original calibration nothing shows above about
  5,900 rpm** (`49`, `55`: three slots at 3–4.5 °CA in 020 and b1 is b4
  in every frame) — read off the tables 23/12: its spark stands one to
  three steps after `D359` there, where four steps of retard cost one part
  in 255 (`sparkmap.py best`).
- **What else the difference holds, in a pull** (*measured*, 0x280's
  frames with the throttle byte at 205 or more): nought in 99.7–100 %
  of the frames at 3,600–5,900 rpm with 020 at zero; **two bits on every
  cylinder alike** in runs about 3,000–3,400 rpm, about 4,750–5,000 rpm
  and from 6,000 rpm on `wot3` — a term of `7F` that is not in `80` +
  `D2B9`, *not traced* (the transient `D2A3`, `D40D`; not the slot's own
  byte `D3CD`, which this calibration never adds: *A spark of each
  cylinder's own*, above); 41–46 on the rev limiter; 40 to 110 in a gear change
  or under the traction control; b1 nought in the fuel cut.
- *Not known*: which term makes the two bits; what `D25A` and the table
  `0464` limit b4 by; the scale in `FD`.

### How far the spark stands from the ECU's own best — `sparkmap.py best`, 23/12/2026

`python sparkmap.py best ORIG [--recipe NAME]`: the steps the spark at full
throttle stands after the one the ECU holds to be the best — `7F` − `D359`,
the curve on engine speed falling out: 126 less the main map, the intake-air
map's steps and the best's map — and what one, two, four and seven steps
earlier bring by the efficiency curve above; and, by the load, the same steps
at a pedal short of the floor. **On release 9 and 10, whose spark is the same**:

| rpm | in air of 5 °C | 15 | 25 | 35 | four / seven steps earlier bring, at 5 °C |
|---|---|---|---|---|---|
| 3,300 | 4 | 4 | 5 | 5 | 0.4 / 0.4 % |
| 4,000 | 7 | 7 | 7 | 7 | 1.0 / 1.3 % |
| 4,600 | 8 | 10 | 11 | 12 | 1.2 / 1.5 % |
| 5,000 | 8 | 10 | 13 | 15 | 1.2 / 1.5 % |
| 5,400 | 7 | 9 | 12 | 14 | 1.0 / 1.3 % |
| 6,000 | 4 | 6 | 9 | 11 | 0.4 / 0.4 % |

By the load, at 5 °C: at `A6` 100 to 110 the spark stands at the best or two
steps before it at 4,000–5,400 rpm, at 120 one or two after it, at 130 three or
four, at 140 six or seven. **All there is to gain is at full throttle.**

Held to the car by what a knock costs: four steps of one cylinder's retard
read 3 to 4 bits of about 187 on the bus (above, and `97`–`101`); the curve
gives as much from 7 or 8 steps after the best, and under one bit from the
best itself. *The ECU's model*, made on VW's engines, not a torque measured
on this one.

## The ECU's own figures on the bus — written 18/12/2026 night: the frame comes before the start only

Read in the original image with `m96dis.py` at *the owner's* word (18/12
evening; `docs/engine-health/plan.md`, *The ECU's own figures on the
bus*): can the ECU itself send the cells VCDS shows in 014, 202, 020, 033
and 032, and its cylinder counter, in a frame? **It can: a frame of its
own, 0x6B0, from a message object the CAN controller has free, by 404
bytes of code in erased flash and two changed calls.** He agreed the
design the same night ("build it as a recipe in `m59img.py`"), and it is
the recipe **`fuel34b-adv8-swing6-throttle-gate-wot3-tel`** (*The build*,
below), **written to the ECU the same night** (`89`).

⚠ **On that image the frame is sent with the ignition on and the engine
stopped, and never with the engine running** (*The first write*, below):
both changed calls stand in the loop the ECU runs **before the engine
starts**, which this section took for its main loop until `89` was read
(18/12, late night). The
engine starts and runs as before, the frame's bytes are right, and the
image is still in the ECU. **The fix is the recipe
`fuel34b-adv8-swing6-throttle-gate-wot3-tel2`** (*The fix*, below; *the
owner's* word the same night): `…-tel` byte for byte, and the one jump
that enters the running engine's pass turned to a second copy of the
frame's code. **Written 19/12 night (`90`, `91`): the frame comes with
the engine running** (*The fix*, below). **A second frame, 0x6B1, with
what a recording still asked of VCDS — 003, 004, 055, 026 and other
blocks, the fault memory read — is built as `…-tel3`** (19/12, at the
desk; written the same evening: *A second frame, 0x6B1*, below).

### What the image says

- **The CAN controller is an Intel 82527 by its registers** (*reasoned*
  from the layout, no marking read): control `E800`, status `E801`, the
  global mask `E806` / `E807`, the bit timing `E83F` / `E84F`, and fifteen
  message objects of 16 bytes from `E810` — control 0, control 1, four
  arbitration bytes, the configuration, eight data bytes. The set-up
  (`0x16409`–`0x164C5`, entered from the send routine whenever the
  controller stands in Init or bus-off) gives **objects 1 to 8** the
  entries of the table at `0x0680` through `0x163A6` — `95 55`, two
  arbitration bytes, `00 00`, the configuration: `88`, eight bytes sent,
  for 0x280, 0x288, 0x480 and 0x488; `80` for 0x440, 0x1A0 and 0x320,
  received; `40` for 0x050 — and `0x163D4` then writes `55`, not valid,
  to control 0 of **objects 9 to 15: seven are free**, and 9 to 14 can
  send (15 is the chip's receive-only object, *general*). No instruction
  addresses them otherwise, but `0x2491B`–`0x2499B`, which writes object
  14's two control bytes (*not read*). No object raises an interrupt
  (`95`: valid, both interrupt enables reset): the controller is polled
  from the passes.
- **The loop before the start** (bank 5, `0x140C3`–`0x145CA`; *"the
  main loop" here until `89` was read, and it is not: The first write,
  below*)
  is a 10 ms raster on
  TIMER1 (`1F9A`, 1 µs a count): `LCALL 068E1; LD F0,1F9A; SUB F0,36; CMP
  F0,#2710; JNC 140C3; ADD 36,#2710; INC 32`, then the pass's tasks, then
  `LJMP 140C3`. Register `36` is the pass's tick, `32` counts the passes.
  **The ECU runs it from its reset until the crank turns** and leaves it
  for good then (`0x145BD`–`0x145C8`, on to `0x14B4E`).
  **What it calls while it waits, `068E1`, is the ECU's own checksum**:
  a trampoline into bank B's `0x2F21E`, which sums 16 bytes of the flash
  a call over the ranges NefMoto's sum takes (the holes at `0x400`,
  `0x1B00` and `0x1F00`; the banks through `0x00350`), compares with
  `0xBF00` at the end and files fault entry `0x5C` on a difference. So
  **the checksum is checked by the running ECU, all the time** — at
  every turn of this wait before the start, and with the engine running
  once in two passes (`0x20D35`, the one other call of `068E1`) — (no
  image written so far has left a fault of the control unit itself in
  the memory), and the registers that routine uses — `F0`, `F2`, `F4`,
  `F8`–`FF`, `E0`–`EF` — hold nothing across the wait.
- **The bank register** is the latch at data address `E040` (read back at
  `E041`): its low nibble n maps file offset n × `0x4000` at `0xC000`
  (5 → `0x14000`, B → `0x2C000`), as every trampoline in the common area
  shows (`LDBZE F6,E041; PUSH F6; ANDB F6,#F0; ORB F6,#n; STB F6,E040;
  LCALL t; POP F6; STB F6,E040; RET`). **Code and data are separate
  spaces from `0xC000` up**: an instruction is fetched from the bank's
  flash, a data access there reaches the RAM (`C000`–`D4xx`), the latch
  and the CAN controller, never the flash. So a patch in a bank cannot
  read a constant of its own: every constant is an immediate, or stands
  under `0xC000`.
- **The processor's generation** (*general*, from memory of the family's
  manuals; the part's marking not read): TIMER1 at `1F9A`, internal RAM
  at `0x0400`–`0x04FF` (the cells `0404`, `048A`) and register `02`
  reading all ones are the 8xC196 KR / NT group's; the loader in one-time
  memory (*The procedure*) fits an 87C196 of it.
- **The send routine** is `0x15932`, called once in every pass of the
  loop before the start (`0x14480`) and from one other place, `0x171D0`
  — *not read until `89` was*: **the pass of the running engine** (*The
  first write*, below). It sends nothing
  while the controller is in Init or bus-off (then the set-up above),
  while the start's countdown `D0DA` runs, or with bit 3 of `D361` clear
  (*not traced*). Otherwise **all four frames, one after another, in
  every pass**: 0x280 from object 1 (`0x159C9`–`0x15A63`), 0x288 from 2
  (`0x15A68`–`0x15B52`), 0x480 from 3 (`0x15B57`–`0x15BF8`), 0x488 from 4
  (`0x15BFD`–`0x15C38`) — each by control 1 ← `FB` (the object held),
  the data bytes, control 1 ← `E6` (send). `D0DE` counts the bursts 0 to
  15 (`0x15A70`–`0x15AB0`; written nowhere else) and picks 0x288's
  multiplexed byte, four bursts a value; `D0DF` does the same for 0x480.
- **0x488's eight bytes** (`0x15BFD`–`0x15C38`): seven are register `02`,
  `0xFF`; b3 is `C011`, the high byte of the word `C010` (written at
  `0x1B145` and `0x1B16B`; held at `0xFE` where it would read `0xFF`,
  `0x16400`) — the altitude byte canfuel's
  [`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md)
  names. **The seven are free in this ECU and not in the frame**: it is
  the torque frame of VW's layout, the brake unit reads it (*general*),
  and what that unit does with a byte that stops being `0xFF` is *not
  known*. The design leaves 0x488 as it is.
- **Erased flash** (runs of `0xFF`): in the common area `0x06C44`–`0x06CFF`
  (188 bytes), `0x077C8`–`0x07834` and `0x0BCED`–`0x0BEFF` (the balance
  block in it); at the end of every bank — **bank 5, the send routine's
  and the loop's before the start: `0x17902`–`0x17FFF`, 1,790 bytes** (`0x17901` is a
  bare `RET` called from `0x1460A`); `0x0FCA9` (855), `0x13D2A` (726),
  `0x1BA8E` (1,394), `0x1FE5C` (420), `0x2286C` (6,036), `0x25A20`
  (9,696), `0x2B935` (1,739), and everything from `0x2F78B`. A routine
  placed in bank 5 is reached from that loop — and from the last part of
  the running engine's pass, `0x165B3`–`0x171EB` — by a plain `LCALL`, no
  trampoline. The checksum takes `0xC000`–`0x3BFFF`, so the patch's bytes
  are balanced in `0xBD00`–`0xBE00` like any recipe's.

### What the bus shows of it — the adapter loses most of the burst

`2026-12-16_alt2_unfiltered` (the `raw-captures` release; 1,010,205
lines, 134,121 frames of 0x280) read for the four frames, pass by pass:

| | 0x280 | 0x288 | 0x488 | 0x480 |
|---|---|---|---|---|
| frames caught | 134,121 | 112,681 | 97,680 | 30,740 |
| of the passes with a 0x280 | 100 % | 84 % | 73 % | 23 % |
| **of all the passes** (23/12/2026) | **94 %** | **79 %** | **69 %** | **22 %** |

**0x280 is lost too, about 6 in 100** (corrected 23/12: the passes were
counted by it, so it read as always caught). By any one of the four the
passes at an idle stand 10.00 ms apart and none in 55,762 is missing; by
0x280 alone 50 in a thousand look 17 ms and longer. canfuel's `busload.py
--catch` counts it so.

- **The ECU sends all four every 10 ms** (the code above; the pass on the
  adapter's clock is 9.9996 ms), **and the USBtin drops what it cannot
  take in**: a pass shows 0x280 with 0x288 and 0x488 (83,586 passes),
  with 0x480 alone (20,397), with 0x288 alone (9,193), with 0x288 and
  0x480 (7,083), with 0x488 alone (5,090). With no other unit's frame in
  the millisecond before the burst 0x288 and 0x488 are caught in 76.5 %
  of the passes and 0x480 in 6.5 %; with one, 0x480 in 26.4 %. Where a
  pass shows both 0x288 and 0x480 their multiplex counters agree 8,484
  times in 8,882. **So 0x480 has a period, 10 ms, and what the captures
  show of it is the adapter's choice** (canfuel's `can-decoding.md`,
  question 1, corrected 23/12/2026; whether a filter helps:
  `docs/engine-health/plan.md`, F2).
- **Any frame near the burst is lost alike.** 0x1A0, the brake unit's,
  counts its frames in b7: **46.5 % are missing of those due in the
  millisecond of a 0x280, 41.0 % a millisecond after it, 5.4 % at 2 ms,
  0.5–1.0 % from 3 ms on** (7.0 % of all). A new frame sent with the burst
  would be caught about half the time; one sent 3 ms or more after it,
  about 99 times in 100. That fixes when the design sends.
- **The burst wanders on its 10 ms grid** with the work before it in the
  pass: within −0.8 … +1.0 ms for the middle eight tenths under 1,000
  rpm, −1.5 … +1.8 ms at 2,000–3,000, and to −5.5 … +5.0 ms for 98 % at
  5,000–6,000 rpm — at high engine speed a pass can run over its 10 ms.

### The misfire code's cells — what 014, 015 and 202 read

Read beside *Misfire detection*, for the frame's bytes:

- **The roughness is evaluated four cylinders at a time, once in 720°**
  (`0x21B0D`–`0x21C1B`: a loop over `CBB0` = 0, 2, 4, 6 — the roughness at
  `0x2211C`, its compare at `0x222C0`, the count through `0x05473`). Each
  turn stores the signed word **`CBF0` + `CBB0`** — cylinders 1, 3, 4, 2
  — whose high byte is what 202 shows and what the threshold is compared
  with, so the word is in 1/256 of the threshold's unit; `CBAD` steps by
  8 (and `0x38`) with every batch; the segment times are the ring at
  `CAAA`. **This batch is the likely cause of the camshaft's mark**
  (*reasoned*: one piece of work once in 720° at one place in the cycle,
  and 0x280 comes late once in 720°, after cylinder 4's stroke —
  `tools/cammark.py`); it was not timed.
- **The ECU counts misfires by cylinder.** `CC06` + 0 / 2 / 4 / 6 are
  words, one a cylinder in the same order (1, 3, 4, 2); `CC04` is their
  plain total. **014.3 is `CC18`, a weighted total**: each counted
  misfire adds the byte `D130` to `CC18` and to its cylinder's `CC1A` +
  …, and `D130` is a map's value (`0x1CFB6`: slot `0x00B2` through
  `0x03CC9`) — **which is why 014 steps in twelves at the idle** (*the
  twelve itself is from the logs; the map's cell was not read*). **The
  windows** (`0x054FB`, once a batch, `0x21C03`): `CC0E` counts the
  batches to 100 — **200 crank revolutions**, the window measured on
  5/11 (`docs/engine-health/evidence.md` S3) — and at its end `0x05901`
  clears `CC18` and the weighted cells; `CC02` counts to 500 — **1,000
  revolutions, 77 s at 780 rpm** — and at its end `0x058E9` clears
  `CC04` and the four plain counts `CC06` …. A cylinder whose bit is set
  in the word `C040` is not counted at all (`0x05480`; *not traced*).
- **The selector table has two parts.** Groups to 150 are rows of four
  bytes at `0x81B6` + 4 (g − 1); **groups 200 to 219 are rows at `0x840E`
  + 4 (g − 200)** (`0x2CD5D`–`0x2CD9C`): 201 `01 1A 1C D5`, 202 `CD CE CF
  D0` (the handlers from `0x2E51A`: `CBF0`, `CBF6`, `CBF2`, `CBF4`), 203
  `3D A3 A4 A5`, 204 `A2 3A 3B 3C` (`0x2DE90`). *This section's* Misfire
  detection *had 202–204 as rows of the table at `0x81B6` until 18/12.*
- **015 and 016 have rows**: 015 is `43 44 45 97` — `CC06`, `CC0C`,
  `CC08`, cylinders 1, 2 and 3 — and 016 `46 7D 7D 97`, `CC0A`, cylinder
  4, beside 014's `01 02 7F 97`. The car answers neither (*the owner*,
  twice; `docs/engine-health/vcds.md`): **what refuses them was not
  read**. The cells are kept all the same, and the frame carries them.
  *Misfire detection said "015 and 016 select nothing on this ECU" until
  18/12.*

### The design — one frame, four pages

**Identifier 0x6B0**, eight bytes, from **message object 9** (`E890`–
`E89E`). No unit on this bus sends it (every identifier of the capture
above: 0x050, 0x0C2, 0x1A0, 0x200, 0x280, 0x288, 0x320, 0x420, 0x480,
0x488, 0x4A0, 0x520, 0x5A0, 0x5D0, 0x5D8; the converter's are
0x600–0x607), and it is the highest of them all, so it loses every
arbitration and delays nobody's frame. **One frame for each of the ECU's
own bursts** — 100 a second — **sent about 5 ms after the burst**, in
the middle between two (*so designed; on `…-tel` that holds before the
start alone, and `…-tel2` sends the running engine's at the start of its
next pass: The first write, The fix*). b0 is the ECU's burst
counter `D0DE`, 0 to 15: its two low bits name the page, the whole byte
counts the frames, so a reader sees every lost one. Each page comes every
40 ms; the lambda controller, on two pages, every 20 ms.

| page | b1 | b2 | b3 | b4 | b5 | b6 | b7 |
|---|---|---|---|---|---|---|---|
| **0** | `CBF0` low | `CBF1` | `CBF2` low | `CBF3` | status | `A6` | time in the pass |
| **1** | `CBF4` low | `CBF5` | `CBF6` low | `CBF7` | `C00D` | `C829` | `C825` |
| **2** | `CDF7` | `CDF9` | `CDFB` | `CDFD` | `C802` | `C803` | `C816` |
| **3** | `CC06` | `CC08` | `CC0A` | `CC0C` | `C802` | `C803` | `C817` |

| cell | what | size and scale | renewed |
|---|---|---|---|
| `CBF0`, `CBF2`, `CBF4`, `CBF6` | the last roughness of cylinders 1, 3, 4, 2 (202.1, .3, .4, .2) | signed word, low byte first; 256 = one unit of the threshold map (*Misfire detection*: 4 to 5 at a warm idle with the wheel learnt) | once in 720°, all four together |
| status, bits 5–3 | `CBAD`, the batch's counter | steps by one (8 in the byte) | with every batch: tells a new set of four from the last |
| status, bits 1–0 | `3E`, the cylinder counter | 0 to 3; the knock control's slot is (`3E` − 2) mod 4, slots 0 to 3 being cylinders 1, 3, 4, 2 (*Knock control*) | at every segment; the byte is read when the frame is filled |
| status, bit 7 | `CBF8` bit 7: detection **not** counting (014.4 "deaktiv."; *"counting" here until `89`: The first write*) | | |
| status, bit 6 | `C012` bit 0: the crank wheel's band 1 learnt (204.1's fifth digit) | | |
| `A6` | the load every map reads | byte (*The load field*) | |
| time in the pass | TIMER1 less register `36` when the frame is requested | 64 µs a count, modulo 256 | the patch's own: where in the pass it sends; with the engine running 0, or 192 and over for a pass started early (*The fix*) |
| `C00D` | the altitude factor (006.4) | byte, 128 = 1.0 | |
| `C829`, `C825` | the adaptations, 032.1 and 032.2 | the high bytes of the words `C828` and `C824`, as VCDS shows them: **032.1 a signed byte about nought, 032.2 centred on 128** (*both "centred" here until `89`*) | |
| `CDF7`, `CDF9`, `CDFB`, `CDFD` | the knock control's retard, slots 0 to 3: cylinders 1, 3, 4, 2 (020.1 to .4) | byte, 0.75 °CA a step | at that slot's ignition |
| `C802` / `C803` | the lambda controller (033.1 is the high byte) | word, low byte first; one count 0.00305 % (*The lambda controller*) | every 20 ms on the bus |
| `C816`, `C817` | the front and the rear probe as the ECU reads them (033.2; 036.1) | byte, 5 mV a count | |
| `CC06`, `CC08`, `CC0A`, `CC0C` | misfires counted on cylinders 1, 3, 4, 2 | the words' low bytes, one a misfire; a reader takes the rises | at each batch that counts one; cleared every 1,000 crank revolutions |

**Left out, each a candidate for a page 4 to 7** (the counter has four
bits; a page then comes every 80 ms): the knock sensors' reference levels
(`CDB4` + 0 / 2 / 4 / 6, 026), the rear loop's term `C86D` (037.3), the
meter's load before the cap and the cap (`CD70`, `CA92`), 014.3's own
`CC18` and the weight `D130`, the injection time `0404`, a segment time
from the ring at `CAAA`. **Register `4E`** (003.2's air; the plan had
it as the air a revolution) **is the load after the cap times the engine
speed** (*The altitude factor, the throttle model and the cap*) — `A6`
and 0x280's engine speed give it — and is not carried.

**The rule, and why two calls are changed** (*as designed, for what was
taken for the main loop; it is the loop before the start, and the rule
holds there*). The frame must stand 3 ms
or more clear of the burst (above), and where the burst stands in the
pass is not known from the image. So the patch does not count from the
pass's tick: **patch B**, in place of that loop's `LCALL 15932`,
notes TIMER1's high byte (256 µs a count) and jumps to the send routine;
**patch A**, in place of the wait's `LCALL 068E1`, runs at every turn of
the wait — and at least once a pass, when a pass leaves no wait — and
sends when `D0DE` has stepped since its last frame **and** 20 counts
(4.9 to 5.4 ms) have gone since the note; then it jumps to `068E1` as the
wait did. A pass whose own work runs longer sends as soon as the work is
done. **`D0DE` steps only when the ECU has really sent its burst**, so
the frame is silent whenever the ECU's own frames are: at the start, in
Init, in bus-off, with `D361`'s bit clear. The note is kept in **message
object 10's first data byte, `E8A7`** — the object is never valid, so the
byte is plain memory (*general*: the 82527's data sheet, not at hand) —
because no RAM cell can be shown free without reading the whole program.
The object is set up by the patch itself when it finds it not valid (the
ECU's own set-up clears objects 9 to 15 whenever it runs), with the
bytes the ECU gives its own sent frames.

**The two hooks and the patch** (file offset, the bank's address, bytes;
`0x17910`–`0x17AA3`, 404 bytes of the 1,790 erased in bank 5):

```
140C3  EF 1B A8 -> EF 4A 38     LCALL 068E1 -> LCALL 17910      the wait: patch A
14480  EF AF 14 -> EF 10 36     LCALL 15932 -> LCALL 17A93      the CAN call: patch B

17910 F910  B3 01 DE D0 F6     LDB F6,D0DE[00]      patch A: the ECU's burst counter
17915 F915  9B 01 97 E8 F6     CMPB F6,E897[00]     against b0 of the frame last sent
1791A F91A  D7 03              JNE 1791F
1791C F91C  E7 C2 6F           LJMP 068E1           nothing to send: on to the wait's own routine
1791F F91F  A3 01 9A 1F F0     LD F0,1F9A[00]       TIMER1; F1 its high byte
17924 F924  7B 01 A7 E8 F1     SUBB F1,E8A7[00]     less patch B's note: 256 us counts since the CAN call
17929 F929  99 14 F1           CMPB F1,#14          20 of them?
1792C F92C  D3 EE              JNC 1791C            not yet
1792E F92E  B3 01 90 E8 F7     LDB F7,E890[00]      object 9 valid?
17933 F933  3F F7 2F           JBS F7,7,17965
17936 F936  B1 D6 F7           LDB F7,#D6           no: the identifier, 0x6B0 >> 3
17939 F939  C7 01 92 E8 F7     STB F7,E892[00]
1793E F93E  C7 01 93 E8 00     STB 00,E893[00]
17943 F943  C7 01 94 E8 00     STB 00,E894[00]
17948 F948  C7 01 95 E8 00     STB 00,E895[00]
1794D F94D  B1 88 F7           LDB F7,#88           8 bytes, sent, standard
17950 F950  C7 01 96 E8 F7     STB F7,E896[00]
17955 F955  B1 55 F7           LDB F7,#55           control 1: nothing pending
17958 F958  C7 01 91 E8 F7     STB F7,E891[00]
1795D F95D  B1 95 F7           LDB F7,#95           control 0: valid, no interrupts
17960 F960  C7 01 90 E8 F7     STB F7,E890[00]
17965 F965  A3 01 9A 1F F0     LD F0,1F9A[00]       the request's time in the pass
1796A F96A  68 36 F0           SUB F0,36
1796D F96D  08 06 F0           SHR F0,#6            / 64 us
17970 F970  B1 FB F7           LDB F7,#FB           hold the object
17973 F973  C7 01 91 E8 F7     STB F7,E891[00]
17978 F978  C7 01 97 E8 F6     STB F6,E897[00]      b0: the burst counter
1797D F97D  31 F6 02           JBC F6,1,17982       pages 0 and 1
17980 F980  20 8E              SJMP 17A10           pages 2 and 3
17982 F982  38 F6 4D           JBS F6,0,179D2
17985 F985  A3 01 F0 CB F6     LD F6,CBF0[00]       page 0: cylinder 1's roughness
1798A F98A  C7 01 98 E8 F6     STB F6,E898[00]
1798F F98F  C7 01 99 E8 F7     STB F7,E899[00]
17994 F994  A3 01 F2 CB F6     LD F6,CBF2[00]       cylinder 3's
17999 F999  C7 01 9A E8 F6     STB F6,E89A[00]
1799E F99E  C7 01 9B E8 F7     STB F7,E89B[00]
179A3 F9A3  B3 01 AD CB F6     LDB F6,CBAD[00]      status: the batch counter
179A8 F9A8  90 3E F6           ORB F6,3E            the cylinder counter
179AB F9AB  B3 01 F8 CB F7     LDB F7,CBF8[00]      detection not counting
179B0 F9B0  71 80 F7           ANDB F7,#80
179B3 F9B3  90 F7 F6           ORB F6,F7
179B6 F9B6  B3 01 12 C0 F7     LDB F7,C012[00]      band 1 learnt
179BB F9BB  30 F7 03           JBC F7,0,179C1
179BE F9BE  91 40 F6           ORB F6,#40
179C1 F9C1  C7 01 9C E8 F6     STB F6,E89C[00]      b5: status
179C6 F9C6  C7 01 9D E8 A6     STB A6,E89D[00]      b6: the load
179CB F9CB  C7 01 9E E8 F0     STB F0,E89E[00]      b7: the time in the pass
179D0 F9D0  20 B6              SJMP 17A88
179D2 F9D2  A3 01 F4 CB F6     LD F6,CBF4[00]       page 1: cylinder 4's roughness
179D7 F9D7  C7 01 98 E8 F6     STB F6,E898[00]
179DC F9DC  C7 01 99 E8 F7     STB F7,E899[00]
179E1 F9E1  A3 01 F6 CB F6     LD F6,CBF6[00]       cylinder 2's
179E6 F9E6  C7 01 9A E8 F6     STB F6,E89A[00]
179EB F9EB  C7 01 9B E8 F7     STB F7,E89B[00]
179F0 F9F0  B3 01 0D C0 F6     LDB F6,C00D[00]      the altitude factor
179F5 F9F5  C7 01 9C E8 F6     STB F6,E89C[00]
179FA F9FA  B3 01 29 C8 F6     LDB F6,C829[00]      032.1
179FF F9FF  C7 01 9D E8 F6     STB F6,E89D[00]
17A04 FA04  B3 01 25 C8 F6     LDB F6,C825[00]      032.2
17A09 FA09  C7 01 9E E8 F6     STB F6,E89E[00]
17A0E FA0E  20 78              SJMP 17A88
17A10 FA10  38 F6 34           JBS F6,0,17A47
17A13 FA13  B3 01 F7 CD F6     LDB F6,CDF7[00]      page 2: the knock retard, slots 0 to 3
17A18 FA18  C7 01 98 E8 F6     STB F6,E898[00]
17A1D FA1D  B3 01 F9 CD F6     LDB F6,CDF9[00]
17A22 FA22  C7 01 99 E8 F6     STB F6,E899[00]
17A27 FA27  B3 01 FB CD F6     LDB F6,CDFB[00]
17A2C FA2C  C7 01 9A E8 F6     STB F6,E89A[00]
17A31 FA31  B3 01 FD CD F6     LDB F6,CDFD[00]
17A36 FA36  C7 01 9B E8 F6     STB F6,E89B[00]
17A3B FA3B  B3 01 16 C8 F6     LDB F6,C816[00]      the front probe
17A40 FA40  C7 01 9E E8 F6     STB F6,E89E[00]
17A45 FA45  20 32              SJMP 17A79
17A47 FA47  B3 01 06 CC F6     LDB F6,CC06[00]      page 3: misfires by cylinder
17A4C FA4C  C7 01 98 E8 F6     STB F6,E898[00]
17A51 FA51  B3 01 08 CC F6     LDB F6,CC08[00]
17A56 FA56  C7 01 99 E8 F6     STB F6,E899[00]
17A5B FA5B  B3 01 0A CC F6     LDB F6,CC0A[00]
17A60 FA60  C7 01 9A E8 F6     STB F6,E89A[00]
17A65 FA65  B3 01 0C CC F6     LDB F6,CC0C[00]
17A6A FA6A  C7 01 9B E8 F6     STB F6,E89B[00]
17A6F FA6F  B3 01 17 C8 F6     LDB F6,C817[00]      the rear probe
17A74 FA74  C7 01 9E E8 F6     STB F6,E89E[00]
17A79 FA79  A3 01 02 C8 F6     LD F6,C802[00]       pages 2 and 3: the lambda controller
17A7E FA7E  C7 01 9C E8 F6     STB F6,E89C[00]
17A83 FA83  C7 01 9D E8 F7     STB F7,E89D[00]
17A88 FA88  B1 E6 F6           LDB F6,#E6           send
17A8B FA8B  C7 01 91 E8 F6     STB F6,E891[00]
17A90 FA90  E7 4E 6E           LJMP 068E1           on to the wait's own routine
17A93 FA93  C8 F0              PUSH F0              patch B: keep F0
17A95 FA95  A3 01 9A 1F F0     LD F0,1F9A[00]       TIMER1
17A9A FA9A  C7 01 A7 E8 F1     STB F1,E8A7[00]      its high byte into object 10's first data byte
17A9F FA9F  CC F0              POP F0
17AA1 FAA1  E7 8E DE           LJMP 15932           on to the ECU's send routine
```

**What the desk checked** (with a small assembler and an interpreter of
these 22 opcodes — `m96asm.py` since the build; `python m59tel.py --image
ORIGINAL` prints the listing above and runs every check below again):

- **The bytes read back through `m96dis.py`** are the 94 instructions
  above, and both hooks read as the calls they are meant to be. **Every
  opcode stands in the factory's own code of bank 5 in the same form**
  (the rarest, `ORB` between two registers, twice; the rest 6 to 476
  times).
- **Run on the interpreter from the wait's hook to `068E1`**, with the
  cells set to known values: each page leaves its eight bytes as the
  table has them, control 1 at `E6`, the return address the instruction
  after the hook (`C0C6`), and **no write outside object 9**; 34 to 39
  instructions a frame. With no burst since the last frame: 5
  instructions, nothing written. Under 20 counts since the note: 9
  instructions, nothing written; at 20 it sends, wherever TIMER1's low
  byte and its wrap stand. With the object not valid: the arbitration
  bytes, the configuration, control 1, then control 0, in that order,
  then the frame.
- **Patch B from the CAN call's hook to the send routine's first
  instruction**: 6 instructions, one write (`E8A7`), every register as it
  was, the return address `C483`.
- **Registers.** Patch A writes `F0` / `F1` and `F6` / `F7` and nothing
  else: the wait loads `F0` anew in the instruction after the call
  (`0x140C6`), and `F6` is what every trampoline — `068E1` first —
  overwrites before it reads it. Patch B keeps `F0` on the stack.
- **The checksum**, on today's recipe (`fuel34b-adv8-swing6-throttle-
  gate-wot3`) with the patch on it: stored and computed `0xA808`;
  NefMoto would write the file unchanged; 92 of the balance block's 257
  bytes used; 568 bytes differ from the recipe's image — the balance
  block, the two calls' four bytes, the patch — and no cell of the
  recipe is among them. The desk's image and the recipe's are the same
  file (*The build*).

**What it could not:**

- **Run the processor.** The interpreter is this session's own and is
  right only as far as the listing's reading of each opcode is; **no
  changed instruction has ever run on this ECU** — every image so far
  changed data.
- **The controller by its data sheet**: the part is named from its
  register layout, object 10's data byte is taken as plain memory, and
  that object 9 sends as objects 1 to 4 do rests on giving it their
  bytes.
- **Where the burst stands in the pass and how long a pass runs**
  (*measured since, for the pass that matters — the running engine's:
  The first write*): page 0's b7 and the first capture measure both. The rule does not need
  them, but a pass that ends within a millisecond or two of the next
  burst — at 5,000 rpm and over, where passes run over — sends the frame
  where the adapter loses it; how often, the first pulls show.
- **What the other units make of 0x6B0.** They have had the converter's
  0x600–0x607 on this bus since it was fitted and stored nothing for it
  (*reasoned*); the fault memories are read after the first drive all
  the same.
- **A write over a program that does not run.** The loader is in the
  processor's own one-time memory and is started by pin 43, whatever the
  flash holds (*The procedure*; *reasoned* there too). It has not been
  tried on an ECU whose flash holds a program that hangs.
- **Every check of the flash there may be.** Two routines were found
  that sum it, both over the same ranges against the same word
  `0xBF00`: the wait's (above) and one in bank 9 (`0x24B74`–`0x24C0B`,
  its flags in `D375`; what calls it was *not traced*). The image keeps
  that sum. **The four bytes after the word, `0xBF02`–`0xBF05` (`36 33
  71 D5`), are named by no instruction found** and are not a sum of the
  image's bytes or 16-bit words, an XOR of its words or a CRC-32 over
  any range that starts and ends on a 256-byte boundary (tried, every
  such range; the 16-bit matches are as many as chance gives). Every
  image so far changed the calibration and left them alone, and the ECU
  stored nothing; **this is the first that changes the program**, and a
  check of the program alone that was not found would show on it first
  (*reasoned*: none is known).
- *Not traced*: `D361`'s bit 3; `C040`'s bits; `3E`'s phase against the
  crank (set once against the camshaft's mark on the first capture);
  what refuses 015 and 016. *Not looked at*: the converter's side,
  canfuel's.

**How sure** (*reasoned*):

- **That it can be done** — a free object, room in the right bank, the
  cells, the checksum: read off the image, **as sure as the listing**.
- **That the first image written sends the frame as designed, the engine
  running as before: about four in five.** The patch is two straight
  pieces of loads and stores behind two tests, every opcode the
  factory's own, the object driven with the factory's own bytes, read
  back and run at the desk. Against it: nothing here has run on the
  processor; the 82527 is named by its layout.
- **That the engine runs as before whether or not the frame is right:
  about nineteen in twenty.** A wrong frame or none costs nothing —
  the identifier is new and nothing reads it. The patch adds 5
  instructions to each turn of the wait, about 40 once a pass and 6
  before the burst: of the order of 50 µs in 10 ms.
- **What failing costs**: an engine that does not start or run is put
  back by writing the image before it through the same boot — an
  evening at the car. **An ECU that will not take a write** is the one
  outcome with no way back from the socket; the loader's place makes it
  unlikely, and it is *not zero*.
- **That the adapter then catches about 99 frames in 100** at an idle
  and at part load: from 0x1A0's count. In the pulls less, by an amount
  the first capture gives.

### The cells behind VCDS's other blocks, and the fault memory — read 19/12/2026

*At the owner's word* (19/12: can a recording do without VCDS
altogether — `docs/engine-health/plan.md`, *`tel3`*; was
`docs/proposals.md` C8). Every field of a group is a
selector (the table at `0x81B6`), every selector a handler in bank B
that loads one cell and scales it. Read with `m96dis.py` for the groups
a session has logged and 0x6B0 does not carry:

| VCDS | selector, handler | the cell | |
|---|---|---|---|
| 003.2, 002.4 — the air | `05`, `0x2E1B2` | register `4E`, a word, × 25 / 2 | the load after the cap times the engine speed (*The altitude factor, the throttle model and the cap*); the meter's own load before the cap is `CD70`, the cap `CA92` |
| 003.3, 010.3, 060.1 — the throttle plate | `03`, `0x2D801` | register `B9` | |
| 003.4, 010.4 — the spark | `04`, `0x2D973` | register `7F` (`D348` with bit 7 of `8D` set) | the last cylinder's ignition byte, 0.75 × (96 − v) |
| 004.2 — the supply | `0F`, `0x2D9A5` | register `9C` | |
| 004.4, 006.3 — the intake air | `07`, `0x2D851` | register `9A` | scaled as the coolant's `9B` (selector `06`), 0.75 °C a count |
| the load field — 002.2, 014.2 … | `02`, `0x2D88E` | `A6` over the word `CA92` / 100 | `CA92` is D, the cap |
| 055.2 — the idle regulator | `0B`, `0x2E1E8` | the word `CEA8` less `0x8000` | |
| 055.3 — the learnt idle air | `10`, `0x2E1EF` | the word `C4CE` less `0x8000` | |
| 055.4, 056.4 — the states | `14`, `0x2DE61` | bits 6 and 0 of register `C5`, bit 1 of `C4` | |
| 056.2 | `36`, `0x2D812` | register `5D` | |
| 014.3 — the misfires' sum | `7F`, `0x2E37B` | the word `CC18` | |
| 026.1–4 — the knock sensors' levels | `26 28 2A 2C`, `0x2D9D4`… | the words `CDB4` + 0 / 2 / 4 / 6, >> 3 | |
| 037.3 | `94`, `0x2D95D` | `C86D` | |
| 030.1, .2 — the lambda loops' states | `98`, `99` | `C804`; `C804` and `C873` | |
| 070 — the tank's venting | `18 66 67 70` | `D3A5`, `D224`, the word `CD24`, `C126` | |
| 041 — the probes' heaters | `5E 6A 5F 6B` | `D158`, `D280`, `D159`, `D288` | |
| 100 — readiness | `75 06 B4 B5` | `C51D`, the coolant, the word `CD2A`, `C128` | |

The engine speed (`A4`, selector `01`), the coolant (`9B`) and the
injection time (the word `0404`, selector `15`) are in the ECU's own
frames already.

**The fault memory is a list in RAM**: records of 16 bytes from `C12E`,
the word `C30E` pointing behind the last of them — room for 30.
`0x033A0` files a fault, register `E0` its entry's number and `E5` its
kind (the knock sensors' at `0x11B64`: entry `0x69` + the sensor, kind
1 or 2): it looks the list through for a record whose byte 0 is the
entry and appends one where none is; byte 1 takes the kind's nibble
and status bits, the bytes after it counters and limits (*not read*
one by one). **The codes are the table at `0x7460`**, five bytes an entry: the
P-code's high byte in BCD, then its low byte for each of four kinds
(`0x153B6`: the entry times five, the kind's bit shifted out to choose
among the four) — `0x6A` is `03 27 …`, P0327; `0x6B` P0332; `0x5C`, the
checksum's, `06 05`, P0605. **Clearing** (`0x15363`) puts `C30E` back to
`C12E`. The table stands under `0xC000`, so code in any bank reads it.
**That table is the generic OBD reader's; VCDS's own reading takes its
codes from a second one, at `0x79EE`**, and shows every record — read
the same day for the second frame (*A second frame, 0x6B1*, below,
with a record's bytes and how byte 1 becomes "sporadic").

### The build — 18/12/2026 night; written the same night (`89`)

*The owner's* word on the design: "build it as a recipe in `m59img.py`".

- **The recipe**: `fuel34b-adv8-swing6-throttle-gate-wot3-tel` — the
  image in the ECU, `…-wot3`, every cell as it is, and the frame's code:
  **215 cells and 408 bytes of code** (the 404 at `0x17910`–`0x17AA3`
  and the two calls' four changed bytes). A recipe carries code as
  `code`, beside its `cells`: `shaped` asks of each byte the original's
  value — erased flash under the patch, the two calls as the factory
  wrote them — and refuses the image otherwise; the code's bytes are
  balanced with the cells in one pass over `0x0BD00`–`0x0BE00`.
  **SHA-256 `dd047d82…0274`**, built from the owner's original in the
  session's scratchpad, verified and deleted; byte for byte the image
  the desk checked the design on.
  ```
  python m59img.py shaped original.bin tel.bin --recipe fuel34b-adv8-swing6-throttle-gate-wot3-tel
  python m59img.py verify original.bin tel.bin --recipe fuel34b-adv8-swing6-throttle-gate-wot3-tel
  ```
- **`verify` on a recipe with code** runs every check it runs on the
  others — the size, the ident, the word at `0xBF00` unchanged and equal
  to the sum computed, the whole image's 16-bit byte sum, no NefMoto
  marker, NefMoto's write leaving the file as it is, the image equal to
  a fresh build, no byte changed outside the recipe's cells, its code
  and the balance block — **but one**: the byte sum of `0x0000`–`0xBFFF`
  alone. The code stands above the calibration and is balanced inside
  it, so that sum moves (`0x7E44` on this image). Nothing found reads
  it: the ECU's and NefMoto's sum both run on over the banks.
- **The bytes are fixed in `m59img.py`** (`TELEMETRY_PATCH`,
  `TELEMETRY_HOOKS`), so nothing reaches an image out of an assembler
  unseen. Their source is `m59tel.py`: the frame's layout (`LAYOUT`, the
  one description the code is built from and every reader decodes
  through), `build()`, the desk's runs (`checks()`). `test_m59tel.py`
  holds the assembled bytes against `m59img.py`'s and against the
  listing above, and runs the desk's checks; `test_m59img.py` holds the
  recipe: every cell of `…-wot3` unchanged, the code where it belongs,
  one byte wrong or one beside it refused, the original's calls and
  erased flash asked for, nothing NefMoto takes for its hole.
- **The reader**: `tools/ecuframe.py` — what the adapter caught by the
  frame's own counter and against 0x280, when the frame was sent, and
  by cylinder the roughness an evaluation, the misfires counted and the
  knock control's retard; `--minutes`, `--dump`. **`--vcds LOG…` sets
  the frame against VCDS field by field** — 202's four fields (1.82 a
  count of the roughness word's high byte, cylinders 1 to 4), 020's
  (0.75 ° a count, cylinders 1, 3, 4, 2), 033.1 and 033.2, 036.1 and
  037.2, 032's two, 006.4, 014.4 and 204.1's fifth digit — each log set
  on the capture by its own values where they move, by its header's
  clock or engine speed where they do not; a cell that holds must be
  among the frame's values at VCDS's sample, one that moves within
  their range, and the exit is 1 unless every field agrees. **`--bus`
  holds the readings made without the frame to it**: the camshaft's
  mark (`cylscan.py`) against the ECU's cylinder counter in every
  standing idle — one step between them, the same in every run, holds
  the mark stroke by stroke — and `knockbus.py`'s pulls beside the four
  retards, the cylinder named. Its tests
  make their frames with `m59tel.encode()`, which `test_m59tel.py`
  holds against the patch's own bytes on every page. **`89` is the
  first capture that holds the frame, with the engine stopped alone**;
  the reader's windows for a running engine held on `…-tel2`'s first
  captures, `90` and `91`.
- **The write** (18/12 night; `89`): the image changes no map; a write
  forgets the adaptations and the crank wheel as every write does; the
  ECU sends its frames with the ignition on, and the frame was there
  before the starter turned; **the fixture's filter keeps 0x6B0 from
  `89` on**. What it showed is the next section.

### The first write — `89`: two programs, and the frame was put into the first

**What the capture shows.** 31,895 frames of 0x6B0, **every one with the
engine stopped**: from the ignition on to the start, and again from the
key back on after the engine was stopped. The crank first turns at
116.334 s; **the last frame comes at 116.388 s**, 54 ms later, at about
130 rpm; none in the 128.8 s the engine ran; 0x280 falls silent at
245.139 s for 3.15 s (the key off, the ECU's reset), and the frame is
back with it. The frame's bytes are right (below), the engine started
in 736 ms and idled as on `…-wot3`, no fault was stored but the "no
communication" codes of every write. 0x280's own gaps are what they
were in `88` — a fifth frame costs the ECU's nothing.

**Why: the ECU runs two programs, and both changed calls stand in the
first** (read in the original with `m96dis.py`, 18/12 night):

- **From its reset until the crank turns** it runs the loop at
  `0x140C3`–`0x145CA` (bank 5; entered by `0x0DADF: LJMP 2277`). Its
  last instructions test for the start (`0x145BD`–`0x145C8`: `JBC 8C,3`,
  `JBC 90,5`, `CMP 42,03D4[24]`, `JNH 145CD`); from there it runs
  `0x145CD`–`0x14B4E` once and leaves by `LJMP 0228A`, into bank 4.
  A sweep of `0x140C3`–`0x14B51` finds no other way out but two `RST`,
  and nothing jumps back in: **only a reset returns to it.**
- **With the engine running** it runs a background loop over banks 4
  and 7 (`0x1FE59: LJMP 228A`, `0x13B97: LJMP 233F`) that calls **a
  dispatcher in the common area, `0x022D4`, from 118 places**: `LD
  F0,1F9A; SUB F0,36; CMP F0,#2710; JC 022E3; RET` — nothing until 10 ms
  have gone — then `ADD 36,#2710; INC 32` and **the pass**: the bank
  latch to 6 and `0x022FB: LJMP 0C000`; bank 6 (`0x18000`–`0x1B0BE`)
  hands on through `0x022FE` to bank 8 (`0x20000`–`0x21EC3`; one of two
  halves by `32`'s bit 0, and in one of them the checksum's slice,
  `0x20D35: LCALL 068E1`), through `0x02311` to bank A
  (`0x28000`–`0x29A99`), through `0x02324` to bank 5
  (`0x165B3`–`0x171EB`), where **`0x171D0: LCALL 15932` is the send
  routine's call**, the pass's last work; then `0x171DC` files the
  pass's own length in `CFC4` and `0x02337` puts the bank back and
  returns into the background loop. The top of that loop
  (`0x10003`–`0x10011`) starts a pass early, by `LCALL 022E3`, once 7 ms
  have gone since the tick. Bank 6's first instructions note the pass's
  start (`CFC2`) and period (`CFC6`) and **check the stack pointer
  (`0x04FC`), the window register (0) and four words of the register
  file against constants** before anything else, to a fault path
  otherwise: what is put in front of them must leave all of it alone.
- So the wait's hook and the send call's hook (`0x140C3`, `0x14480`) are
  never reached once the engine has started. *What the image says*,
  above, had the first loop as "the main loop", the send routine's
  second caller as "not read", and the checksum as checked "at every
  turn of the wait"; all three are corrected there. `plan.md` had the
  start as what decides whether the frame is seen at all: the frame
  before the start proved the code and said nothing about the running
  engine.

**When the frame came, before the start**: 5 ms after 0x280 in most
passes (4 to 6), page 0's last byte 8.58 to 9.98 ms after the tick
(median 8.96) — the send routine's call stands about 3.9 ms into that
loop's pass, and the rule's 20 counts put the frame where it was meant.

**Where the burst stands in the running engine's pass** (the bus, `87`
to `89`; *reasoned* from the burst's place on the 10 ms grid): at the
start the burst moves about 1.7 to 2 ms later on the grid — **5.2 to
5.9 ms after the tick at a warm idle** — and later still with engine
speed, by about 0.3 ms at 1,000–1,500 rpm, 0.65 at 1,500–2,000, 1.1 at
2,000–2,500, 1.6 at 2,500–3,500 and 2.0 at 3,500–4,000. A pass keeps
its 10 ms to 5,000 rpm (the mean gap 10.00 ms), then runs over: 10.18 ms
at 5,000–5,500, 10.80 at 5,500–6,000, 11.28 above 6,000 — there the
passes follow one another with no wait between. At an idle 12 to 20 %
of the passes start 2 to 3 ms early (the background loop's own rule).

**Two faults of the reader, found on `89` and corrected** (`m59tel.py`,
`tools/ecuframe.py`; the patch's bytes are as they were):

- **032.1 is a signed byte about nought**, not centred on 128 like
  032.2: the frame held 0 where VCDS showed 0.0 % after the write's
  reset, and the reader printed −100 %. VCDS's own handler
  (`0x2D932`) adds `0x80` to `C829` before it scales it (`0x2D945`),
  and the reset writes 0 to `C828`.
- **The status byte's bit 7 says that misfire detection is *not*
  counting** (014.4 "deaktiv."; VCDS's handler, `0x2DDF2`): it was set
  in every frame of the stopped engine, where 014.4 showed the
  detection off. `decode()` gives `counting` as the bit clear.
- And of `tools/cutscan.py`'s `align()`, which `ecuframe.py --vcds`
  sets a log by: it took an offset where the overlapped samples' engine
  speed did not move at all — the log's standing part against the
  capture's — and set `89`'s 014 log 272 s early; an offset now counts
  only where the overlapped samples span half the log's range of engine
  speed. With the three: 020.1 to .4, 014.4, 032.1 and 032.2 agree with
  the frame in every sample, unaided (**weak evidence**: the engine
  stopped, 020 all zero).

### The fix — `…-tel2`: the frame at the start of the running engine's pass

*The owner's* word (18/12 night, on `89`): "the frames come with the
ignition on only, not with the engine running: find out why and propose
a fix"; then, on the proposal: **a frame the USBtin loses is no loss —
the converter loses none** (the adapter's older transceiver and small
buffers; seen on the bench in the summer) — and to build it at once.
(*Read in canfuel's source the same night*:
none of a burst — the PIC's receiver is a FIFO of eight in hardware —
and three or four of the frame at each write of its EEPROM.)

- **The recipe**: `fuel34b-adv8-swing6-throttle-gate-wot3-tel2` —
  **`…-tel` byte for byte** (what runs before the start stays as the car
  has proved it), **one jump changed and 376 bytes of code beside it**:
  the dispatcher's `0x022FB: LJMP 0C000`, the one way into the running
  engine's pass, goes to `0x1BA90` in the erased flash that ends bank 6
  (`0x1BA8E`–`0x1BFFF`, 1,394 bytes behind that bank's last `RET`) —
  the bank the latch holds at that jump, so no bank is switched. The
  code there sends the frame **for the burst the last pass sent** — the
  ECU's counter `D0DE` against b0 of the frame last sent, as before the
  start — and jumps on to `0xC000`, the pass's first instruction. No
  rule of time and no note of the burst: the burst stands at the pass's
  end, so the pass's start is the place farthest from it.
  **SHA-256 `72119708…b460`**, built from the owner's original in the
  session's scratchpad and verified (`verify`: every check `…-tel`
  passes); 204 of the balance block's 257 bytes used.
  ```
  python m59img.py shaped original.bin tel2.bin --recipe fuel34b-adv8-swing6-throttle-gate-wot3-tel2
  python m59img.py verify original.bin tel2.bin --recipe fuel34b-adv8-swing6-throttle-gate-wot3-tel2
  ```
- **The frame is the same** — one description (`LAYOUT`), one generator
  (`m59tel.py`, `_frame`), instruction for instruction the code that
  filled `89`'s frames. Page 0's last byte, the time in the pass, reads
  0 at a pass's start, and 192 to 255 where the pass was started early
  (a time before the tick, modulo 256: `0xD1` is 3 ms early).

```
022FB  E7 02 9D -> E7 92 D7     LJMP 0C000 -> LJMP 0FA90      the dispatcher's jump into the pass

1BA90 FA90  C8 F6              PUSH F6               keep F6 / F7: the frame's scratch
1BA92 FA92  B3 01 DE D0 F6     LDB F6,D0DE[00]       the ECU's burst counter
1BA97 FA97  9B 01 97 E8 F6     CMPB F6,E897[00]      against b0 of the frame last sent
1BA9C FA9C  D7 05              JNE 1BAA3
1BA9E FA9E  CC F6              POP F6                nothing to send, or the frame is sent: F6 / F7 back
1BAA0 FAA0  E7 5D C5           LJMP 18000            on to the pass's first instruction, as the dispatcher jumped
1BAA3 FAA3  B3 01 90 E8 F7     LDB F7,E890[00]       object 9 valid?
1BAA8 FAA8  3F F7 2F           JBS F7,7,1BADA
1BAAB FAAB  B1 D6 F7           LDB F7,#D6            no: the identifier, 0x6B0 >> 3
1BAAE FAAE  C7 01 92 E8 F7     STB F7,E892[00]
1BAB3 FAB3  C7 01 93 E8 00     STB 00,E893[00]
1BAB8 FAB8  C7 01 94 E8 00     STB 00,E894[00]
1BABD FABD  C7 01 95 E8 00     STB 00,E895[00]
1BAC2 FAC2  B1 88 F7           LDB F7,#88            8 bytes, sent, standard
1BAC5 FAC5  C7 01 96 E8 F7     STB F7,E896[00]
1BACA FACA  B1 55 F7           LDB F7,#55            control 1: nothing pending
1BACD FACD  C7 01 91 E8 F7     STB F7,E891[00]
1BAD2 FAD2  B1 95 F7           LDB F7,#95            control 0: valid, no interrupts
1BAD5 FAD5  C7 01 90 E8 F7     STB F7,E890[00]
1BADA FADA  A3 01 9A 1F F0     LD F0,1F9A[00]        the request's time in the pass
1BADF FADF  68 36 F0           SUB F0,36
1BAE2 FAE2  08 06 F0           SHR F0,#6             / 64 us
1BAE5 FAE5  B1 FB F7           LDB F7,#FB            hold the object
1BAE8 FAE8  C7 01 91 E8 F7     STB F7,E891[00]
1BAED FAED  C7 01 97 E8 F6     STB F6,E897[00]       b0: the burst counter
1BAF2 FAF2  31 F6 02           JBC F6,1,1BAF7        pages 0 and 1
1BAF5 FAF5  20 8E              SJMP 1BB85            pages 2 and 3
1BAF7 FAF7  38 F6 4D           JBS F6,0,1BB47
1BAFA FAFA  A3 01 F0 CB F6     LD F6,CBF0[00]        page 0: cylinder 1's roughness
1BAFF FAFF  C7 01 98 E8 F6     STB F6,E898[00]
1BB04 FB04  C7 01 99 E8 F7     STB F7,E899[00]
1BB09 FB09  A3 01 F2 CB F6     LD F6,CBF2[00]        cylinder 3's
1BB0E FB0E  C7 01 9A E8 F6     STB F6,E89A[00]
1BB13 FB13  C7 01 9B E8 F7     STB F7,E89B[00]
1BB18 FB18  B3 01 AD CB F6     LDB F6,CBAD[00]       status: the batch counter
1BB1D FB1D  90 3E F6           ORB F6,3E             the cylinder counter
1BB20 FB20  B3 01 F8 CB F7     LDB F7,CBF8[00]       detection counting
1BB25 FB25  71 80 F7           ANDB F7,#80
1BB28 FB28  90 F7 F6           ORB F6,F7
1BB2B FB2B  B3 01 12 C0 F7     LDB F7,C012[00]       band 1 learnt
1BB30 FB30  30 F7 03           JBC F7,0,1BB36
1BB33 FB33  91 40 F6           ORB F6,#40
1BB36 FB36  C7 01 9C E8 F6     STB F6,E89C[00]       b5: status
1BB3B FB3B  C7 01 9D E8 A6     STB A6,E89D[00]       b6: the load
1BB40 FB40  C7 01 9E E8 F0     STB F0,E89E[00]       b7: the time in the pass
1BB45 FB45  20 B6              SJMP 1BBFD
1BB47 FB47  A3 01 F4 CB F6     LD F6,CBF4[00]        page 1: cylinder 4's roughness
1BB4C FB4C  C7 01 98 E8 F6     STB F6,E898[00]
1BB51 FB51  C7 01 99 E8 F7     STB F7,E899[00]
1BB56 FB56  A3 01 F6 CB F6     LD F6,CBF6[00]        cylinder 2's
1BB5B FB5B  C7 01 9A E8 F6     STB F6,E89A[00]
1BB60 FB60  C7 01 9B E8 F7     STB F7,E89B[00]
1BB65 FB65  B3 01 0D C0 F6     LDB F6,C00D[00]       the altitude factor
1BB6A FB6A  C7 01 9C E8 F6     STB F6,E89C[00]
1BB6F FB6F  B3 01 29 C8 F6     LDB F6,C829[00]       032.1
1BB74 FB74  C7 01 9D E8 F6     STB F6,E89D[00]
1BB79 FB79  B3 01 25 C8 F6     LDB F6,C825[00]       032.2
1BB7E FB7E  C7 01 9E E8 F6     STB F6,E89E[00]
1BB83 FB83  20 78              SJMP 1BBFD
1BB85 FB85  38 F6 34           JBS F6,0,1BBBC
1BB88 FB88  B3 01 F7 CD F6     LDB F6,CDF7[00]       page 2: the knock retard, slots 0 to 3
1BB8D FB8D  C7 01 98 E8 F6     STB F6,E898[00]
1BB92 FB92  B3 01 F9 CD F6     LDB F6,CDF9[00]
1BB97 FB97  C7 01 99 E8 F6     STB F6,E899[00]
1BB9C FB9C  B3 01 FB CD F6     LDB F6,CDFB[00]
1BBA1 FBA1  C7 01 9A E8 F6     STB F6,E89A[00]
1BBA6 FBA6  B3 01 FD CD F6     LDB F6,CDFD[00]
1BBAB FBAB  C7 01 9B E8 F6     STB F6,E89B[00]
1BBB0 FBB0  B3 01 16 C8 F6     LDB F6,C816[00]       the front probe
1BBB5 FBB5  C7 01 9E E8 F6     STB F6,E89E[00]
1BBBA FBBA  20 32              SJMP 1BBEE
1BBBC FBBC  B3 01 06 CC F6     LDB F6,CC06[00]       page 3: misfires by cylinder
1BBC1 FBC1  C7 01 98 E8 F6     STB F6,E898[00]
1BBC6 FBC6  B3 01 08 CC F6     LDB F6,CC08[00]
1BBCB FBCB  C7 01 99 E8 F6     STB F6,E899[00]
1BBD0 FBD0  B3 01 0A CC F6     LDB F6,CC0A[00]
1BBD5 FBD5  C7 01 9A E8 F6     STB F6,E89A[00]
1BBDA FBDA  B3 01 0C CC F6     LDB F6,CC0C[00]
1BBDF FBDF  C7 01 9B E8 F6     STB F6,E89B[00]
1BBE4 FBE4  B3 01 17 C8 F6     LDB F6,C817[00]       the rear probe
1BBE9 FBE9  C7 01 9E E8 F6     STB F6,E89E[00]
1BBEE FBEE  A3 01 02 C8 F6     LD F6,C802[00]        pages 2 and 3: the lambda controller
1BBF3 FBF3  C7 01 9C E8 F6     STB F6,E89C[00]
1BBF8 FBF8  C7 01 9D E8 F7     STB F7,E89D[00]
1BBFD FBFD  B1 E6 F6           LDB F6,#E6            send
1BC00 FC00  C7 01 91 E8 F6     STB F6,E891[00]
1BC05 FC05  E7 96 FE           LJMP 1BA9E            the frame is requested
```

- **What the desk checked** (`python m59tel.py --image ORIGINAL`):
  the 376 bytes read back through `m96dis.py` as the 87 instructions
  written; **run on the interpreter from the dispatcher's jump to
  `0xC000`**: each page's eight bytes as `…-tel`'s code leaves them,
  control 1 at `E6`, **the stack pointer and every register but `F0` /
  `F1` as they were**, no write outside object 9 (33 to 38
  instructions); with no burst since the last frame 7 instructions and
  no write; the object set up first when the ECU's set-up has cleared
  it. **`F0` / `F1` are free there by the ECU's own code**: the pass's
  first instruction is `LD F0,1F9A[00]`. **The ECU's own dispatcher run
  from `0x022E9`** — where a pass is certain — **to `0xC000`, on the
  original and on the patched image**: the same bank written to the
  latch, the same word on the stack, the same registers. Nothing jumps
  into `0x022E4`–`0x022FD` from elsewhere in the image, so every pass
  comes through the changed jump. Each opcode stands in the ECU's own
  code (16 of the 19 in bank 6's, `PUSH` and `POP` in the dispatcher's,
  `ORB` between two registers in bank 5's), and all of them ran on the
  car in `…-tel`.
- **What it adds to a pass**: 7 instructions where nothing is sent,
  about 35 with a frame — of the order of 50 µs in 10 ms, before the
  pass notes its own start, so the ECU's measure of its pass (`CFC4`)
  does not see it.
- **What the adapter will catch** (*reasoned*, from where the burst
  stands and 0x1A0's count in *What the bus shows of it*): the frame
  comes 4.1 to 4.8 ms after the burst at a warm idle — about 99 in 100
  caught — but in the passes started early, 1 to 3 ms after it (some
  lost); 3 ms and over to about 2,500 rpm, 2 to 3 ms to 4,000 (about
  95 in 100); **above about 5,500 rpm the passes follow without a
  wait and the frame stands right behind the burst: about half
  caught**. By his word that is accepted. The frame is requested after
  the burst's four, from the object the controller sends last, so it
  cannot cost a 0x280.
- **What it could not**, beyond *The design*'s list: **run the
  processor** — this is **the first image whose changed code runs with
  the engine running**; `…-tel`'s ran before the start alone. That the
  CAN controller and the RAM answer the same with bank 6 in the latch
  as with bank 5 is *reasoned* (bank 6's own code reads the RAM there;
  bank 9's writes object 14). What reads `CFC6`, the period between two
  passes, was *not traced*: the patch stands before that note, so the
  period is not changed by it.
- **Considered and not built**: the frame from four places of the
  pass's chain (`0x022E9`, `0x022FE`, `0x02311`, `0x02324`) by a routine
  in the common area's erased flash, sent at the first one 3 ms after
  the burst's note — it would keep 3 ms to the top of a pull. More
  code on the running engine's path, a bank switched by the patch
  itself, and the common area's gap (`0x06C44`–`0x06CFF`) is not shown
  unused as a bank's end is. His word on the adapter settles it; it is
  where to go if the pulls show too little of 020's fields.
- **How sure** (*reasoned*): **that the engine starts and runs as
  before: about nineteen in twenty** — one jump and 87 instructions
  that keep the stack and the registers, in front of a pass whose own
  first instructions check both; **that the frame then comes with the
  engine running: about nine in ten** — the same code sent it in `89`.
  **What failing costs**: an engine that does not start, stalls or
  stores a fault of the control unit gets `…-tel` or `…-wot3` written
  back through the same boot, which the flash's program has no part in
  (*The procedure*).
- **Written 19/12/2026 night — `90` and `91`: the frame goes on with
  the engine running** ([`docs/engine-health/plan.md` at 27bb6c3](https://github.com/PoJD/aqyecu/blob/27bb6c3/docs/engine-health/plan.md),
  *The ECU's own figures on the bus*, *`…-tel2` read*). The write with `--slow`,
  four inits before the ECU answered, nothing touched; SHA-256 as
  above. Both starts as on `wot3`, no fault stored, the lamp only at
  the bulb checks. **Every field of VCDS's agrees** with the frame
  (202, 033, 036, 032, 006.4, 204.1, 020, 014.4). **Caught**: 94–100 %
  of 0x280's at a standing idle, 72–89 % at 2,000–3,000 rpm, 40–67 % at
  4,000–5,300 rpm — under *What the adapter will catch* at part load;
  sent 1 to 6 ms after the burst, page 0's own clock 0.1 ms (the pass's
  start). **The cylinder counter (`3E`) against the camshaft's mark**:
  the same cylinder in 99 % of the frames in the first 0.7 of each
  stroke the mark dates, every run of both captures; it turns to the
  next at about 0.8 of it (`tools/ecuframe.py --bus`).

### A second frame, 0x6B1 — `…-tel3`: what a recording still asked of VCDS; built 19/12/2026 at the desk, written the same evening (`92`–`94`)

*The owner's* word (19/12: a recording with no VCDS at all, the fault
memory read among it; [`docs/engine-health/plan.md` at 2518fc7](https://github.com/PoJD/aqyecu/blob/2518fc7/docs/engine-health/plan.md), *`tel3` — why*, has
why, what is predicted and the session that holds it to VCDS). **The
recipes `fuel34b-adv8-swing6-throttle-gate-wot4-tel3` and
`…-wot3-tel3`: `…-tel2` as it is but for one jump in each of its two
parts, 797 bytes behind each — and, behind bank 5's, the 208 bytes
that clear the fault memory on a frame from the bus** (*The fault
memory cleared over CAN*, below). Run in the simulator; **written
19/12/2026 evening as `fuel34b-adv8-swing6-throttle-gate-wot4-tel3`**
(SHA-256 `ae64df76…5789`) and read on the car (*The second frame, read
on the car*, below).

- **What is changed.** Each part of `…-tel2` ends, once 0x6B0 is asked
  for, in a jump back to the ECU's own code — `0x17A90` before the
  start, `0x1BC05` in the running engine's pass. **Those two jumps go
  on to the second frame's code** in the erased flash behind each part
  (`0x17AB0`–`0x17DCC` in bank 5, `0x1BC10`–`0x1BF2C` in bank 6, where
  211 bytes stay erased behind it). Bank 6's ends in the jump the part
  ended in; bank 5's goes on to the clearing's code right behind it
  (`0x17DCD`–`0x17E9C`; 355 bytes of the bank stay erased), which ends
  in it. The hooks are `…-tel2`'s three, and 0x6B0's
  code is its own byte for byte but those jumps' two bytes each — the
  converter's 3.0 reads 0x6B0 and filters every other identifier out in
  hardware (canfuel's `hal_can.c`).
- **The frame**: identifier **0x6B1**, eight bytes, from **message
  object 11** (`E8B0`–`E8BE`; set up like object 9 when the ECU's
  set-up has cleared it: arbitration `D6 20`, configuration `88`,
  controls `95 55`), held while it is filled, sent right behind 0x6B0
  — the controller sends the lower object first. **b0 is 0x6B0's b0**
  (read back from object 9), so the two frames of a burst carry one
  counter; **its low three bits are the page**:

  | page | every | b1 | b2 | b3 | b4 | b5 | b6 | b7 |
  |---|---|---|---|---|---|---|---|---|
  | **0, 4** | 40 ms | `4E` | `4F` | `CD70` low | `CD71` | `B9` | `7F` | `7E` |
  | **1** | 80 ms | `CA92` low | `CA93` | `9C` | `9A` | `5D` | `C5` | `C4` |
  | **2** | 80 ms | `CEA8` low | `CEA9` | `C4CE` low | `C4CF` | `CC18` low | `CC19` | `C86D` |
  | **3** | 80 ms | `CDB4` >> 3 | `CDB6` >> 3 | `CDB8` >> 3 | `CDBA` >> 3 | `C804` | `C873` | `C12C` |
  | **5** | 80 ms | records | which one, and its part | the part's five bytes (*The fault page*, below); with no record b3 is the count of clearings run over CAN, `E8A9` | | | | |
  | **6** | 80 ms | `D3A5` | `D224` | `CD24` low | `CD25` | `C126` | `C51D` | `C128` |
  | **7** | 80 ms | `D158` | `D280` | `D159` | `D288` | `CD2A` low | `CD2B` | `C12D` |

  | cell | what | as VCDS shows it (the handler in bank B) |
  |---|---|---|
  | `4E` / `4F` | the air, 003.2 and 002.4 | × 25 / 2, then KWP's g/s (the high byte × 1.421 and the low over 182): about 0.069 g/s a count |
  | `CD70` | the meter's own load before the cap | no block shows it (*The altitude factor, the throttle model and the cap*) |
  | `B9` | the throttle plate, 003.3 | 0.434° a count |
  | `7F`, `7E` | the last cylinder's ignition byte, 003.4, and the byte before the cylinder's own retard | 0.75 × (96 − v) °BTDC; 003.4 reads `D348` instead while bit 7 of `8D` is set — the idle's spark fired by time (*The idle's spark is fired by time*, below) |
  | `CA92` | the cap, D of the load field | `A6` / (`CA92` / 100) is 002.2, 014.2 |
  | `9C` | the supply, 004.2 | 0.07 V a count |
  | `9A` | the intake air, 004.4 and 006.3 | 1.5 °C × ((v >> 1) − 32) |
  | `5D` | the idle speed asked for, 056.2 | 10 /min a count |
  | `C5`, `C4` | the idle's states, 055.4 and 056.4 | four digits: 0, `C5` bit 6, `C4` bit 1, `C5` bit 0 |
  | `CEA8`, `C4CE` | the idle regulator (055.2, 056.3) and the learnt idle air (055.3) | less `0x8000`, × 256 / 2621, KWP's signed g/s: about 0.00054 g/s a count |
  | `CC18` | 014.3's own sum | the word |
  | `C86D` | the rear loop's integrator, 037.3 | a signed byte, 10 ms a count |
  | `CDB4` … `CDBA` | the knock sensors' levels, 026.1 to .4 | the word >> 3, 0.157 V a count (VCDS shows 40 V from `0x800` up; the frame carries the low byte) |
  | `C804`, `C873` | the lambda loops' states, 030 | 030.1: `D280` bit 0, `C804` bit 0, `C804` bit 2; 030.2: `D288` bit 0, `C804` bit 1, `C873` bit 1 |
  | `D3A5`, `D224`, `CD24`, `C126` | the tank's venting, 070 | 100 / 256 % a count; a signed byte, 100 / 128 %; × 3204 >> 16 as g/s; 070.4's text reads bit 0 and two bits more (`D22B`, `C106`, not carried) |
  | `C51D`, `CD2A`, `C128` | readiness, 100.1, .3 and .4 | bytes shown bit by bit; 100.3 the word over 51 |
  | `D158`, `D159` | the probes' heaters, 041.1 and .3 | 0.255 × (v × 1291 >> 8) |
  | `D280`, `D288` | their states, 041.2 and .4 | bit 0: on |
  | `C12C`, `C12D` | **the ECU's own running time**, the word a fault record takes at a filing | no block shows it; a count every six minutes (0.1 h). The low byte on page 3, the high one on page 7, 40 ms apart: a reader joins them where the low byte is the same before and after |

  Pages 0 and 4 are one page: the air, the plate and the spark come
  every 40 ms, the rest every 80. `m59tel.LAYOUT2` is the one
  description the code and every reader work from, as `LAYOUT` is
  0x6B0's.
- **VCDS's fault reading, traced** (bank B, `0x2C1AD`–`0x2C2E6`; the
  generic OBD reader's is bank 5's `0x152DE`, three codes a message
  from the table at `0x7460`). **Every record of the list is shown**,
  four a block, from `C12E` to the word `C30E`; an empty list answers
  `FF FF 88`. For each record: byte 0 is the entry's number, and **the
  code is the entry's five bytes in the table at `0x79EE`** (109
  entries, to `0x7C0F`; an entry beyond it, or a record with no kind,
  is sent as code 0) — its first byte the P-code's two high digits in
  BCD, then the two low digits for each of four kinds, **chosen by the
  lowest bit set in the record's byte 1** (bit 0 the entry's byte 4,
  bit 1 its 3, bit 2 its 2, bit 3 its 1). VCDS's number is `0x4000` +
  the code read as decimal (`0x4400` for a P1 code): entry `0x6A`,
  `03 27 …`, is P0327, 16711. **The status byte is always `0x23`
  ("35") with bit 7 — sporadic — set while the record's bit 6 is
  clear**: `0x033A0` sets bit 6 when a test files the fault, `0x03601`
  clears it when the test passes again. The two tables differ in 35
  entries (the generic one keeps to P0 codes).
  **A record's 16 bytes** (`0x033A0`, `0x034DD`): 0 the entry; 1 the
  kind's bits (3–0), two bits of `775B[entry]` (5–4), present at the
  last test (6), filed again (7); 2 what the generic reader is shown —
  0 while the fault is pending, the kinds once confirmed (*reasoned*
  from what the two readers do with it); 3 a count in its low nibble
  and flags from `7681[entry]`; 4 how long it has been present, half
  seconds added while bit 6 of byte 1 stands, to 255 (`0x12350`); 5 a
  count from `76EE[entry]`; 6 a count
  set to 40 or 80 (what counts 3, 5 and 6 down was *not read*); 7 how
  often it was filed, to 255; **8–11 what stood at the first filing
  and 12–15 at the last one after it** (`FE` in byte 12: none yet) —
  two cells the entry names in the pointer tables at `0x7838` and
  `0x7914` (for 84 of the 110 entries the engine speed `A4`, with the
  load `A6` or the coolant `9B`; the intake air `9A` for two; **the
  supply for 27** — `D276`, register `9C` × 180 / 256, about 0.1 V a
  count, `0x1C5BC` — beside the coolant or the engine speed; six
  entries name register 02, no cell), **and
  the word `C12C`, the ECU's own running time**. A new
  record's byte 0 is written last and `C30E` moved after it, so a
  reader of the list never meets half a record.
- **What dates a fault — read 19/12/2026 at the owner's question**
  (VCDS shows no time; does the frame give the moment a fault is
  filed?). **The record is made whole inside the one call of
  `0x033A0`** — by the test that failed, at the end of its own
  debounce (the knock sensors': a count in `C561` up to a limit, then
  the call, `0x11B5E`), pending or not, lamp or none — and the fault
  page reads the list at the start of a pass, the number of records in
  every one. **On a capture the filing therefore stands between two
  fault pages the adapter caught**: 80 ms apart where it caught both,
  a few tenths of a second where it lost some (`ecuframe.py --faults`
  prints the window and the engine speed), on the clock of every other
  frame. So do a record's later changes: `0x03601` clears bit 6 when
  the test passes (sporadic from then), a call for an entry already in
  the list sets bits 6 and 7 again, counts byte 7 and rewrites bytes
  12–15. **What the capture does not date**: what the list held at its
  first fault page, and anything filed on a drive nobody captured.
  **The ECU keeps its own time for those**: the pass adds its length
  in 10 ms to the word `C12A` (`0x122F9`; `D3AC` is the pass's count
  of 10 ms since the one before, `0x10042`) and counts `C12C` up once
  in 36,000 — **a count every six minutes of the ECU running**, the
  word a record takes at its first and at its last filing. Nothing
  names `C12C` but that counter and the filing; **a clearing of the
  faults leaves it, and only a start-up that finds the kept memory
  invalid — the battery off — puts it back to nought** (*How the
  fault memory is cleared*, below). VCDS shows none of it; **the fault
  page does** (the owner, 19/12: built into `…-tel3` before its
  write) — so a fault filed on a drive nobody captured is dated to
  six minutes of the ECU's running at the next capture, against the
  running time the frame carries now.
- **The fault page** (page 5) walks that list, **a record in three
  frames running, then the next record** — the whole of thirty
  records in at most 7.2 s: **b1 how many records, b2 which this is in
  its bits 5–0 and which part in bits 7–6** (255 with none, and then
  **b3 is `E8A9`, how often the memory was cleared over CAN since the
  ignition came on** — *The fault memory cleared over CAN* — and b4 to
  b7 are 0).
  **Part 0, the record**: b3 / b4 the code from `0x79EE` by the same
  rule, b5 to b7 the record's bytes 1, 2 and 7 (its states, what the
  generic reader is shown, how often it was filed). **Part 1, the
  first filing**: b3 / b4 the record's bytes 8 and 9, the entry's two
  cells as they stood; b5 / b6 its bytes 10–11, `C12C` then; b7 its
  byte 4, the half seconds it has been present. **Part 2, the last
  filing after the first**: b3 / b4 bytes 12 and 13, b5 / b6 bytes
  14–15 (`FE` in all four: not filed again), b7 byte 0, the entry's
  number — which names the two cells (`m59tel.record_cells()`, by the
  image's pointer tables; `ecuframe.py --faults --image ORIGINAL`).
  The codes' table stands under `0xC000`, where code in any bank reads
  it, so the frame carries the code as VCDS words it and no table of
  the ECU's goes into a tool. The b2 sent last is kept in **object
  10's second data byte, `E8A8`** (its first is patch B's note): the
  next page takes the part after it, and the record after its third;
  a record beyond the list's end starts again at the first. **The
  page reads; it writes nothing of the ECU's** — the two message
  objects and that byte.
- **The code** — `m59tel.build2()`; bank 6's copy is the same 797
  bytes but the last jump's two (`E7 71 FB`, `LJMP 1BA9E`, the pass
  part's own way out):

```
17A90  E7 4E 6E -> E7 1D 00     LJMP 068E1 -> LJMP 17AB0
1BC05  E7 96 FE -> E7 08 00     LJMP 1BA9E -> LJMP 1BC10

17AB0 FAB0  B3 01 B0 E8 F7     LDB F7,E8B0[00]        object 11 valid? (the ECU's set-up clears 9-15)
17AB5 FAB5  3F F7 32           JBS F7,7,17AEA
17AB8 FAB8  B1 D6 F7           LDB F7,#D6             the identifier's eight high bits, 0x6B1 >> 3
17ABB FABB  C7 01 B2 E8 F7     STB F7,E8B2[00]
17AC0 FAC0  B1 20 F7           LDB F7,#20             its three low bits, in the second byte's top
17AC3 FAC3  C7 01 B3 E8 F7     STB F7,E8B3[00]
17AC8 FAC8  C7 01 B4 E8 00     STB 00,E8B4[00]
17ACD FACD  C7 01 B5 E8 00     STB 00,E8B5[00]
17AD2 FAD2  B1 88 F7           LDB F7,#88             eight bytes, sent, a standard identifier
17AD5 FAD5  C7 01 B6 E8 F7     STB F7,E8B6[00]
17ADA FADA  B1 55 F7           LDB F7,#55             control 1: nothing pending
17ADD FADD  C7 01 B1 E8 F7     STB F7,E8B1[00]
17AE2 FAE2  B1 95 F7           LDB F7,#95             control 0: valid, no interrupt
17AE5 FAE5  C7 01 B0 E8 F7     STB F7,E8B0[00]
17AEA FAEA  B1 FB F7           LDB F7,#FB             hold the object while it is filled
17AED FAED  C7 01 B1 E8 F7     STB F7,E8B1[00]
17AF2 FAF2  B3 01 97 E8 F6     LDB F6,E897[00]        b0 of the 0x6B0 just asked for
17AF7 FAF7  C7 01 B7 E8 F6     STB F6,E8B7[00]        is b0 here too
17AFC FAFC  32 F6 02           JBC F6,2,17B01         the page: the counter's bits 2, 1, 0
17AFF FAFF  20 EC              SJMP 17BED
17B01 FB01  31 F6 02           JBC F6,1,17B06
17B04 FB04  20 57              SJMP 17B5D
17B06 FB06  38 F6 2A           JBS F6,0,17B33
17B09 FB09  C7 01 B8 E8 4E     STB 4E,E8B8[00]        pages 0 and 4: the air (003.2, 002.4): the load after the cap times the engine speed
17B0E FB0E  C7 01 B9 E8 4F     STB 4F,E8B9[00]        its high byte
17B13 FB13  A3 01 70 CD F0     LD F0,CD70[00]         the meter's own load before the cap
17B18 FB18  C7 01 BA E8 F0     STB F0,E8BA[00]
17B1D FB1D  C7 01 BB E8 F1     STB F1,E8BB[00]
17B22 FB22  C7 01 BC E8 B9     STB B9,E8BC[00]        the throttle plate (003.3)
17B27 FB27  C7 01 BD E8 7F     STB 7F,E8BD[00]        the last cylinder's ignition byte (003.4)
17B2C FB2C  C7 01 BE E8 7E     STB 7E,E8BE[00]        the ignition byte before the cylinder's own retard
17B31 FB31  22 8F              SJMP 17DC2
17B33 FB33  A3 01 92 CA F0     LD F0,CA92[00]         page 1: the cap on the load, D of the load field
17B38 FB38  C7 01 B8 E8 F0     STB F0,E8B8[00]
17B3D FB3D  C7 01 B9 E8 F1     STB F1,E8B9[00]
17B42 FB42  C7 01 BA E8 9C     STB 9C,E8BA[00]        the ECU's supply (004.2)
17B47 FB47  C7 01 BB E8 9A     STB 9A,E8BB[00]        the intake air (004.4, 006.3)
17B4C FB4C  C7 01 BC E8 5D     STB 5D,E8BC[00]        the idle speed asked for (056.2)
17B51 FB51  C7 01 BD E8 C5     STB C5,E8BD[00]        the idle's states: bits 6 and 0 are 055.4's
17B56 FB56  C7 01 BE E8 C4     STB C4,E8BE[00]        the idle's states: bit 1 is 055.4's
17B5B FB5B  22 65              SJMP 17DC2
17B5D FB5D  38 F6 39           JBS F6,0,17B99
17B60 FB60  A3 01 A8 CE F0     LD F0,CEA8[00]         page 2: the idle regulator (055.2, 056.3), about 0x8000
17B65 FB65  C7 01 B8 E8 F0     STB F0,E8B8[00]
17B6A FB6A  C7 01 B9 E8 F1     STB F1,E8B9[00]
17B6F FB6F  A3 01 CE C4 F0     LD F0,C4CE[00]         the learnt idle air (055.3), about 0x8000
17B74 FB74  C7 01 BA E8 F0     STB F0,E8BA[00]
17B79 FB79  C7 01 BB E8 F1     STB F1,E8BB[00]
17B7E FB7E  A3 01 18 CC F0     LD F0,CC18[00]         014.3's own sum
17B83 FB83  C7 01 BC E8 F0     STB F0,E8BC[00]
17B88 FB88  C7 01 BD E8 F1     STB F1,E8BD[00]
17B8D FB8D  B3 01 6D C8 F0     LDB F0,C86D[00]        the rear loop's integrator (037.3), a signed byte
17B92 FB92  C7 01 BE E8 F0     STB F0,E8BE[00]
17B97 FB97  22 29              SJMP 17DC2
17B99 FB99  A3 01 B4 CD F0     LD F0,CDB4[00]         page 3: the knock sensor's level, slot 0 (026.1)
17B9E FB9E  08 03 F0           SHR F0,#3
17BA1 FBA1  C7 01 B8 E8 F0     STB F0,E8B8[00]
17BA6 FBA6  A3 01 B6 CD F0     LD F0,CDB6[00]         slot 1 (026.2)
17BAB FBAB  08 03 F0           SHR F0,#3
17BAE FBAE  C7 01 B9 E8 F0     STB F0,E8B9[00]
17BB3 FBB3  A3 01 B8 CD F0     LD F0,CDB8[00]         slot 2 (026.3)
17BB8 FBB8  08 03 F0           SHR F0,#3
17BBB FBBB  C7 01 BA E8 F0     STB F0,E8BA[00]
17BC0 FBC0  A3 01 BA CD F0     LD F0,CDBA[00]         slot 3 (026.4)
17BC5 FBC5  08 03 F0           SHR F0,#3
17BC8 FBC8  C7 01 BB E8 F0     STB F0,E8BB[00]
17BCD FBCD  B3 01 04 C8 F0     LDB F0,C804[00]        the front lambda loop's states (030.1)
17BD2 FBD2  C7 01 BC E8 F0     STB F0,E8BC[00]
17BD7 FBD7  B3 01 73 C8 F0     LDB F0,C873[00]        the rear loop's states (030.2)
17BDC FBDC  C7 01 BD E8 F0     STB F0,E8BD[00]
17BE1 FBE1  B3 01 2C C1 F0     LDB F0,C12C[00]        the ECU's running time (`C12C`), its low byte
17BE6 FBE6  C7 01 BE E8 F0     STB F0,E8BE[00]
17BEB FBEB  21 D5              SJMP 17DC2
17BED FBED  39 F6 07           JBS F6,1,17BF7         pages 4 to 7
17BF0 FBF0  30 F6 02           JBC F6,0,17BF5
17BF3 FBF3  20 8B              SJMP 17C80
17BF5 FBF5  27 12              SJMP 17B09             page 4 is page 0
17BF7 FBF7  38 F6 43           JBS F6,0,17C3D
17BFA FBFA  B3 01 A5 D3 F0     LDB F0,D3A5[00]        page 6: the tank's venting valve (070.1)
17BFF FBFF  C7 01 B8 E8 F0     STB F0,E8B8[00]
17C04 FC04  B3 01 24 D2 F0     LDB F0,D224[00]        the lambda controller's move in the venting test (070.2), a signed byte
17C09 FC09  C7 01 B9 E8 F0     STB F0,E8B9[00]
17C0E FC0E  A3 01 24 CD F0     LD F0,CD24[00]         the venting's flow (070.3)
17C13 FC13  C7 01 BA E8 F0     STB F0,E8BA[00]
17C18 FC18  C7 01 BB E8 F1     STB F1,E8BB[00]
17C1D FC1D  B3 01 26 C1 F0     LDB F0,C126[00]        the venting test's states (070.4 reads its bit 0)
17C22 FC22  C7 01 BC E8 F0     STB F0,E8BC[00]
17C27 FC27  B3 01 1D C5 F0     LDB F0,C51D[00]        readiness (100.1)
17C2C FC2C  C7 01 BD E8 F0     STB F0,E8BD[00]
17C31 FC31  B3 01 28 C1 F0     LDB F0,C128[00]        100.4's byte
17C36 FC36  C7 01 BE E8 F0     STB F0,E8BE[00]
17C3B FC3B  21 85              SJMP 17DC2
17C3D FC3D  B3 01 58 D1 F0     LDB F0,D158[00]        page 7: the front probe's heater (041.1)
17C42 FC42  C7 01 B8 E8 F0     STB F0,E8B8[00]
17C47 FC47  B3 01 80 D2 F0     LDB F0,D280[00]        its state: bit 0 is 041.2's and 030.1's
17C4C FC4C  C7 01 B9 E8 F0     STB F0,E8B9[00]
17C51 FC51  B3 01 59 D1 F0     LDB F0,D159[00]        the rear probe's heater (041.3)
17C56 FC56  C7 01 BA E8 F0     STB F0,E8BA[00]
17C5B FC5B  B3 01 88 D2 F0     LDB F0,D288[00]        its state: bit 0 is 041.4's and 030.2's
17C60 FC60  C7 01 BB E8 F0     STB F0,E8BB[00]
17C65 FC65  A3 01 2A CD F0     LD F0,CD2A[00]         100.3's word
17C6A FC6A  C7 01 BC E8 F0     STB F0,E8BC[00]
17C6F FC6F  C7 01 BD E8 F1     STB F1,E8BD[00]
17C74 FC74  B3 01 2D C1 F0     LDB F0,C12D[00]        the running time's high byte
17C79 FC79  C7 01 BE E8 F0     STB F0,E8BE[00]
17C7E FC7E  21 42              SJMP 17DC2
17C80 FC80  A3 01 0E C3 F6     LD F6,C30E[00]         page 5: behind the last record of the fault memory
17C85 FC85  69 2E C1 F6        SUB F6,#C12E           less the list's start
17C89 FC89  D3 0B              JNC 17C96
17C8B FC8B  89 E0 01 F6        CMP F6,#01E0           its room, 30 records
17C8F FC8F  D9 05              JH 17C96
17C91 FC91  08 04 F6           SHR F6,#4              how many records
17C94 FC94  D7 2A              JNE 17CC0
17C96 FC96  C7 01 B8 E8 00     STB 00,E8B8[00]        no record: b1 nought,
17C9B FC9B  C7 01 B9 E8 02     STB 02,E8B9[00]        b2 all ones (register 02 reads them),
17CA0 FCA0  B3 01 A9 E8 F0     LDB F0,E8A9[00]        the clearings run over CAN since the ignition came on (object 10's third data byte),
17CA5 FCA5  C7 01 BA E8 F0     STB F0,E8BA[00]        in b3 of the page that says the memory is empty
17CAA FCAA  C7 01 BB E8 00     STB 00,E8BB[00]
17CAF FCAF  C7 01 BC E8 00     STB 00,E8BC[00]
17CB4 FCB4  C7 01 BD E8 00     STB 00,E8BD[00]
17CB9 FCB9  C7 01 BE E8 00     STB 00,E8BE[00]
17CBE FCBE  21 02              SJMP 17DC2
17CC0 FCC0  C7 01 B8 E8 F6     STB F6,E8B8[00]        b1: how many
17CC5 FCC5  B3 01 A8 E8 F0     LDB F0,E8A8[00]        b2 of the fault page sent last (object 10's second data byte)
17CCA FCCA  65 40 00 F0        ADD F0,#0040           the same record's next part: bits 7-6
17CCE FCCE  99 C0 F0           CMPB F0,#C0
17CD1 FCD1  D3 05              JNC 17CD8              one of its three
17CD3 FCD3  71 3F F0           ANDB F0,#3F            past the third:
17CD6 FCD6  17 F0              INCB F0                the next record, from its first part
17CD8 FCD8  11 F1              CLRB F1                which record: b2's low six bits
17CDA FCDA  90 F0 F1           ORB F1,F0
17CDD FCDD  71 3F F1           ANDB F1,#3F
17CE0 FCE0  98 F6 F1           CMPB F1,F6
17CE3 FCE3  D3 02              JNC 17CE7
17CE5 FCE5  11 F0              CLRB F0                past the last: the first again, its first part
17CE7 FCE7  C7 01 A8 E8 F0     STB F0,E8A8[00]        noted
17CEC FCEC  C7 01 B9 E8 F0     STB F0,E8B9[00]        b2: the part and the record
17CF1 FCF1  AC F0 F6           LDBZE F6,F0
17CF4 FCF4  09 04 F6           SHL F6,#4              its place in the list, 16 bytes a record,
17CF7 FCF7  71 03 F7           ANDB F7,#03            the part's two bits off
17CFA FCFA  3E F0 37           JBS F0,6,17D34         part 1: the first filing
17CFD FCFD  37 F0 68           JBC F0,7,17D68         part 0: the record
17D00 FD00  B3 F7 3A C1 F0     LDB F0,C13A[F6]        part 2 - its byte 12: the first cell at the last filing (FE: none)
17D05 FD05  C7 01 BA E8 F0     STB F0,E8BA[00]
17D0A FD0A  B3 F7 3B C1 F0     LDB F0,C13B[F6]        its byte 13: the second cell
17D0F FD0F  C7 01 BB E8 F0     STB F0,E8BB[00]
17D14 FD14  B3 F7 3C C1 F0     LDB F0,C13C[F6]        its bytes 14 and 15: the running time then
17D19 FD19  C7 01 BC E8 F0     STB F0,E8BC[00]
17D1E FD1E  B3 F7 3D C1 F0     LDB F0,C13D[F6]
17D23 FD23  C7 01 BD E8 F0     STB F0,E8BD[00]
17D28 FD28  B3 F7 2E C1 F0     LDB F0,C12E[F6]        its byte 0: the entry's number
17D2D FD2D  C7 01 BE E8 F0     STB F0,E8BE[00]
17D32 FD32  20 8E              SJMP 17DC2
17D34 FD34  B3 F7 36 C1 F0     LDB F0,C136[F6]        part 1 - its byte 8: the first cell at the first filing
17D39 FD39  C7 01 BA E8 F0     STB F0,E8BA[00]
17D3E FD3E  B3 F7 37 C1 F0     LDB F0,C137[F6]        its byte 9: the second cell
17D43 FD43  C7 01 BB E8 F0     STB F0,E8BB[00]
17D48 FD48  B3 F7 38 C1 F0     LDB F0,C138[F6]        its bytes 10 and 11: the running time then
17D4D FD4D  C7 01 BC E8 F0     STB F0,E8BC[00]
17D52 FD52  B3 F7 39 C1 F0     LDB F0,C139[F6]
17D57 FD57  C7 01 BD E8 F0     STB F0,E8BD[00]
17D5C FD5C  B3 F7 32 C1 F0     LDB F0,C132[F6]        its byte 4: how long it has been present, half seconds
17D61 FD61  C7 01 BE E8 F0     STB F0,E8BE[00]
17D66 FD66  20 5A              SJMP 17DC2
17D68 FD68  B3 F7 30 C1 F0     LDB F0,C130[F6]        part 0 - the record's byte 2: what a generic reader is shown
17D6D FD6D  C7 01 BD E8 F0     STB F0,E8BD[00]
17D72 FD72  B3 F7 35 C1 F0     LDB F0,C135[F6]        its byte 7: how often it was filed
17D77 FD77  C7 01 BE E8 F0     STB F0,E8BE[00]
17D7C FD7C  B3 F7 2F C1 F1     LDB F1,C12F[F6]        its byte 1: the kind's bits, present, filed again
17D81 FD81  C7 01 BC E8 F1     STB F1,E8BC[00]
17D86 FD86  B3 F7 2E C1 F0     LDB F0,C12E[F6]        its byte 0, for the code
17D8B FD8B  C7 01 BA E8 00     STB 00,E8BA[00]        no code unless the table has one
17D90 FD90  C7 01 BB E8 00     STB 00,E8BB[00]
17D95 FD95  99 6D F0           CMPB F0,#6D            the table's 109 entries
17D98 FD98  DB 28              JC 17DC2
17D9A FD9A  71 0F F1           ANDB F1,#0F            the kind's four bits
17D9D FD9D  DF 23              JE 17DC2
17D9F FD9F  5D 05 F0 F6        MULUB F6,F0,#05        five bytes an entry, as VCDS's reader (0x2C22C)
17DA3 FDA3  B3 F7 EE 79 F0     LDB F0,79EE[F6]        the code's high byte
17DA8 FDA8  C7 01 BA E8 F0     STB F0,E8BA[00]
17DAD FDAD  65 05 00 F6        ADD F6,#0005           bit 0 takes the entry's byte 4, bit 1 its 3, ...
17DB1 FDB1  05 F6              DEC F6
17DB3 FDB3  18 01 F1           SHRB F1,#1             the lowest kind set
17DB6 FDB6  D3 F9              JNC 17DB1
17DB8 FDB8  B3 F7 EE 79 F0     LDB F0,79EE[F6]        its low byte, by the kind
17DBD FDBD  C7 01 BB E8 F0     STB F0,E8BB[00]
17DC2 FDC2  B1 E6 F6           LDB F6,#E6             send: TxRqst and NewDat set, the hold released
17DC5 FDC5  C7 01 B1 E8 F6     STB F6,E8B1[00]
17DCA FDCA  E7 00 00           LJMP 17DCD             and on to the clearing's code, right behind
```

- **What the desk checked** (`python m59tel.py --image ORIGINAL`): the
  797 bytes of each bank read back through `m96dis.py` as the 189
  instructions written; **run on the interpreter from each hook to the
  ECU's own code**, before the start and in the pass: on every page
  0x6B0's frame as `…-tel2` leaves it and 0x6B1's behind it with the
  same counter, each cell at its byte, control 1 of both objects at
  `E6`, **the stack and every register but `F0` / `F1` as they were**,
  nothing written outside the two objects and `E8A8`; no burst since
  the last frame — no write; object 11 set up first when it is not
  valid, `D6 20` for 0x6B1. **The fault page**: three records round and
  round, each in its three frames running with every byte of the
  record's at its place; an empty memory, a pointer below the list or
  beyond its room (no record, and the clearings' count), one record, two, thirty, the list
  shorter than the record shown last, a wild b2 kept from before;
  every kind's bit
  against the entry's byte; **and on the image's own table all 109
  entries by each kind — 103 different codes, each the one VCDS's
  reader would send** (that reader written out in Python,
  `m59tel.fault_page`). The ECU's own dispatcher from `0x022E9` to the
  pass's first instruction, on the original and on the image with both
  frames: the same bank, stack and registers. Each of its 37 opcodes
  stands in bank 5's own code.
- **What it adds to a pass**: 7 instructions where nothing is sent, as
  before; **54 to 66 with the two frames where 0x6B0 alone took 33 to
  38, and up to 102 on the fault page with a record** — of the order of
  0.1 ms in 10, before the pass notes its own start. Before the start
  the look at object 12 is five more (60 to 72, 107 at most). A hundred frames a
  second more on the bus, at the lowest priority there is.
- **What the adapter will catch** (*reasoned*): 0x6B1 stands right
  behind 0x6B0, and of two frames back to back the USBtin caught the
  second 84 times in 100 (*What the bus shows of it*) — so about four
  in five of 0x6B0's at an idle, fewer in the pulls. The converter
  loses none of 0x6B0 and does not hear 0x6B1.
- **What it could not** (beyond `…-tel2`'s list): **the identifier's
  low bits** — every identifier the ECU sets up itself has them at 0,
  so that `20` in the second arbitration byte makes 0x6B1 is the
  82527's datasheet (*general*), not the image; were it wrong the
  frame would come under another identifier, at worst a second 0x6B0,
  and the first capture shows which. **The registers** (`4E`, `B9`,
  `7F`, `7E`, `9C`, `9A`, `5D`, `C5`, `C4`) are read where VCDS's
  handlers read them, but at the pass's start and not in the
  diagnostic's own task. **Which cylinder a slot of 026 is** was not
  read (the knock control's other arrays run 1, 3, 4, 2). **Whether a
  fault is filed from an interrupt**: a record changed while the page
  reads it is one odd frame, and a reader takes what two rounds agree
  on.
- **The build**: `…-wot4-tel3` — **SHA-256 `ae64df76…5789`**
  (`ae64df76f575711fd676dac9b7ede602897e146417da8852d4a3d728ce0e5789`),
  `…-wot3-tel3` `570b344e…9e3d`
  (`570b344e56c34409e70632a164952154a5cb900bf2401f4ea0811dab5ec69e3d`);
  built from the owner's original in the session's scratchpad,
  `m59img.py verify` OK, deleted. (Two builds of the same day came
  before it and were never written: `f813716a…46cf` and
  `05272e55…027a`, 649 bytes a bank, before the record's filings went
  onto the fault page; `70deddbe…d4af` and `7e95c8e4…8696`, 792 bytes,
  before the clearing over CAN.) Against `…-wot4-tel2` the image
  differs in the two jumps, the three blocks and the balance block. The
  bytes are fixed in `m59img.py` (`TELEMETRY3_PATCH`,
  `TELEMETRY3_PASS_PATCH`, `TELEMETRY3_CLEAR_PATCH`,
  `TELEMETRY3_JUMPS`) and held to `m59tel.py`'s and to the two
  listings by `test_m59tel.py`.
- **What reads it**: `tools/ecuframe.py` (19/12, with the build) —
  the report says what the adapter caught of 0x6B1, how many of its
  frames stand straight behind the 0x6B0 of their burst and each
  cell's range in VCDS's unit; `--vcds` holds its cells to VCDS's
  fields beside 0x6B0's (003, 004, 055, 056, 014.3, 026, 030, 037.3,
  070.1 to .3, 041, 100.1 and .4; 070.4's text and 100.3 are not
  held), `--dump --second` prints the frames, and **`--faults` the
  fault memory**: every record as `fault_text()` words it with VCDS's
  five-digit number, taken when two frames running agree, and every
  change with its second; **with `--vcds`, every reading of the fault
  memory VCDS saved beside the session's logs held to the page at its
  time**, exit 1 unless each agrees; **what the ECU stored with each record** —
  its first filing and its last by the ECU's own running time and how
  long before the capture's end that was, the two cells of each
  (named and scaled with `--image ORIGINAL`, the owner's original in
  the scratchpad; raw without), how long the fault has been present;
  **every record's code in words** — `tools/faultwords.py`, one line
  of this project's own for each of the 99 P-codes the table at
  `0x79EE` can give (45 P0 by their generic meaning, 54 P1 by VW's
  fault table for the 2.0 l Motronic; two not verified for this ECU
  say so), kept with the tool and held to the image by
  `faultwords.py --image ORIGINAL` —
  and **VCDS's own text for a code it has read off this car**, from
  the fault readings saved in `test/fixtures/vcds`; **a clearing run
  over CAN** — each step of the empty page's count with its second.
  The scales it
  uses are `SCALE2`'s, read from the handlers and *not yet held to a
  log*: `plan.md`'s session is where they are. **`--labels FILE`**
  (or `VCDS_LABELS`, or a VCDS install on the machine) puts the name
  and the specification of VCDS's label beside each field the frames
  carry, in the report and under `--vcds` — **the reader's own copy,
  never the repository's, and the tool is the same without one**
  (`tools/vcdslabels.py`); where the label names another cylinder
  than the code (022 / 023) the line says so and the code's name
  stands. The label holds no fault text: the words VCDS prints with a
  fault are its own data, in its installation.
- **How sure** (*reasoned*): **that the engine starts and runs as on
  `…-tel2`: about nineteen in twenty** — the same two entries, the
  same registers, a straight run of loads and stores behind a frame
  that has run since 19/12, and one loop that ends within four turns;
  **that 0x6B1 comes and every cell is the one VCDS shows: about
  seventeen in twenty** — twenty-odd cells read from the handlers the
  same day, each a place to have misread. A wrong cell costs a field,
  not the engine; an engine that does not run gets `…-tel2` back.

### The second frame, read on the car — `92`–`94`, 19/12/2026 evening

**It came, under its own identifier**: 0x6B1 behind 0x6B0 from the
ignition on, 79–83 % of 0x6B0's frames in the captures (`94`: 206,507,
82 % straight behind the 0x6B0 of their burst), none sent twice, its
counter 0x6B0's; 0x6B0 as before (85.3 % of 0x280's on `94`, 19.18 %
lost by its counter — the adapter's loss growing with engine speed, as
on `91`). The ECU's running time stepped as the engine ran (0.8 h at
the end of `94`'s 51 minutes, from 0.0 after the write).

**The fault page is VCDS's memory** (`ecuframe.py --faults --vcds`):
with injector 4's connector off (`92`, 211.5–249.7 s) P1240 (17648)
stood on the page 0.8 s after the cut began, present and pending,
confirmed 4.3 s later, sporadic once the connector was back; P0304 and
P0300 pending after VCDS's reading. Each of VCDS's ten readings of the
session agrees with the page at its time. **The clearing over CAN
cleared** (`93`): three records, then the memory empty 0.16 s after the
frame and the count 1; VCDS read none afterwards; 032 0 / 0 before it
(the write had reset them).

**Field by field against VCDS** (`ecuframe.py --vcds`, `94`'s four
logs): 003.3, 004.2, 004.4, 026, 030, 037.2, 037.3, 041, 055.4, 056,
070 and 100.1, 100.4 agree. Four did not, read here:
- **055.2 / 056.3 and 055.3** read short: this tool decoded the
  handler's KWP type 0x35 as two bytes about 0x8000, which puts a step
  of +0.114 g/s into every negative value; VCDS shows none. **VCDS is
  the cell less 0x8000 times 0.00054 g/s** (246 pairs, −0.81 to −1.23
  g/s and a steady −0.28, 95 % of them to 0.01 g/s) — the figure the
  table above gives. `m59tel._gs_signed` is that line since; with it
  the three agree 99.6–100 %. The positive side is taken to be the
  same line, not yet seen beside VCDS.
- **003.4 was not VCDS's at the idle on `…-tel3`**: the frame carried
  `7F`; VCDS reads `D348` while bit 7 of `8D` is set (the table above),
  which is the idle's spark stabiliser at work. At 500–1,000 rpm 825 of
  1,252 samples differed (VCDS 2–13°, median 9°; the frame
  12.0–12.75°); from 1,000 rpm 97 % agreed. **`…-wot4-tel4` carries
  `D348` there** (written 19/12 night; [`plan.md` at ae227e4](https://github.com/PoJD/aqyecu/blob/ae227e4/docs/engine-health/plan.md),
  *`tel4` — why*; it was
  `../docs/proposals.md` F5), and **on `96` 003.4 agrees**: 95.1 % of
  1,256 samples of the start and five minutes of idling (83 % at a
  wrong moment of the log), the median difference 0 counts, where the
  same minutes of `94` gave 27 %. b6 now moves spark by spark at the
  idle (7.5–14.25°, median 9.0°, in a swing of about 1.6 s, the lambda loop's period) and b7
  stays the angle asked for (12.75°). What that cell is: *The idle's
  spark is fired by time*, below.
- **003.2** agrees in 85 % of the samples, 98 % within 0.3 s, the rest
  mostly two counts high — the air moves between the two reads; not
  read further.

### How the fault memory is cleared — read 19/12/2026

*The owner's* question (19/12: VCDS's clearing empties the memory and
resets the adaptations — does the ECU wait for a diagnostic frame on
CAN, and could a clearing over CAN be built?). Read in the original
image; what was built of it is the next section.

- **One clearing, whoever asks.** It is the pointer `C30E` put back to
  the list's start, `C12E`, and four calls into the fixed area:
  **`0x032EF`** zeroes the list (`C12E`–`C30E`), the word `C310` and
  `C312`; **`0x02FF4`** zeroes `C0E6` and `C51B` and fills the freeze
  frames `C046`–`C0E5` with `FF`; **`0x03880`** copies the words at
  `0x074C` over `C108`–`C127`; **`0x06B0B`** zeroes `C128` and `D148`
  and goes on in bank B (`0x2F311`): the diagnoses' own cells, the
  misfire counters (`0x058E9`, `0x05901`, `0x0596D`, `0x05987`,
  `0x059A1`), readiness (`C51D` = `6D`, `C51E`–`C523`) **and the
  lambda adaptations — `LCALL 03E2B` at `0x2F742`: `C824` to
  `0x8000`, `C822`, `C828` and `C82C` to 0, for both of its
  indices** — then back in the fixed area (`0x06B2D`) the bank as it
  was. **That call is why 032 reads 0 / 0 after every clearing**, and
  nothing in the sequence separates the faults from the adaptations.
- **Who calls it**: VCDS's 05 (KWP1281's block, bank B, `0x2C2E8`);
  **the generic OBD reader's mode 04** (bank 5, `0x15362`–`0x15367`,
  inside the handler `0x14B51` — the last task of the loop before the
  start, called at `0x145BA`); `0x1F3D2` (bank 7) and `0x2CFF8` (bank
  B), *not traced to what asks for them* — the latter right behind
  `0x2CFF5`, which marks a re-initialisation (`89` bit 6: read
  20/12/2026 for `…-tel6`, below); and the start-up's own (`0x0C308`,
  without `0x03880`).
- **What a clearing leaves**: the running time `C12A` / `C12C`, and
  everything else of the kept memory. **Only a start-up that finds
  the kept memory invalid** (`0x0C204`: the markers `CCCC` at `C000`,
  `C4FE`, `C8C2` and `C9D2`, and the list's own sanity) zeroes it —
  `0x0C273`: its RAM test `0x0FC49` writes and reads back every word of
  `C000`–`CA21` and leaves it nought — which is the battery off, not a
  clearing; **and the re-initialisation `0x2CFF5` marks**: the pass at
  `0x2D6CA` calls `0x066E6`, which zeroes `C000`–`C595` and 0x486 bytes
  from `C59C` (`0x0C29A`) and runs the cold set-up. *Until 20/12/2026
  this said that `0x0C273` zeroes those two ranges: they are
  `0x0C29A`'s, which `0x0C273` jumps over after its test.*
- **The ECU waits for no diagnostic frame on CAN.** Its set-up makes
  four message objects receive — 0x440, 0x1A0, 0x320 and 0x050 — and
  the 82527's global mask is `FF E0`: all eleven bits must match, so
  nothing else is ever taken in. Diagnostics are the K-line's alone
  (KWP1281 and the generic reader). Objects 9 to 15 are cleared by
  the set-up: 9 and 11 send the telemetry, 10's data bytes are its
  notes, 14 is touched at `0x2491B`–`0x2499B` (*not read*), 15 can
  only receive.
- **What a frame can do**: the next section.

### The conditions at a fault — the freeze frames, kept for the generic reader (read 27/12/2026)

The audit's A022.5 (the writer and a slot's sixteen bytes, run by it on the emulator
with made-up cells: ten slots, 160 bytes as written here); who reads the table, which
faults get a slot and where the first one is kept were read after it, in the original
image. **All of it read, none of it run on the car or held to a generic reader.** Three
things, kept apart:

- **The storage.** Beside the list of fault records (`C12E`–`C30D`, above) the ECU keeps
  **ten slots of 16 bytes at `C046`–`C0E5`**, their count in `C0E6`. A slot (`0x031B2`):

  | byte | from | what it is |
  |---|---|---|
  | 0 | `E0` | the fault's entry, the record's byte 0 |
  | 1 | `E5` | its kind |
  | 2, 3 | `C884`, `C994` | the fuel system's state, as mode 01's PID 03 shows it |
  | 4, 5 | the word `CD6E` | the load (PID 04) |
  | 6 | `D26E` | the coolant (PID 05) |
  | 7, 8 | `C803`, `C825` | the lambda controller's high byte and 032.2's — the short and the long fuel trim (PIDs 06, 07) |
  | 9, 10 | `C913`, `C935` | a second bank's, which this engine has not (PIDs 08, 09) |
  | 11 | `775B[entry]` | the entry's attributes |
  | 12, 13 | the word `CA8C` | the engine speed (PID 0C) |
  | 14 | `D279` | the road speed (PID 0D) |
  | 15 | | the slot's place when it was made, bit 7 once its fault is confirmed |

  Each source is the cell mode 01 reads for the same PID (the table at `0x0E1A`), so a
  slot is the generic reader's live data, frozen.
- **The filing.** `0x03137`, called at the end of the routine that makes a new record
  (`0x035B8`), makes a slot **only for an entry with bit 1 of `775B[entry]` set: 53 of
  the 109** — every misfire code (P0300 to P0304 and P1300, both sets), P0171 and
  P1128, the probes' and their heaters', the catalyst's, the tank's venting, the
  secondary air, the throttle's — and with the table full only where bit 0 is set as
  well, **which the misfires alone have**: then the first slot whose own entry lacks
  that bit is written over (*read in outline*). `0x03221` marks the slot when the fault
  is confirmed and brings it to the front, a misfire's ahead of another's; `0x0300E`
  takes a slot out with its fault and closes the gap; the clearing fills them all with
  `FF` (*How the fault memory is cleared*).
- **The retrieval.** **VCDS's reading does not touch the table** (bank B's
  `0x2C1AD`–`0x2C2E6` reads the list alone), which is all that "no freeze frame"
  meant: the owner's observation of 3/11/2026, by VCDS. **The generic OBD reader's mode
  02 reads it** (bank 5, `0x14ED6`, the table of its PIDs at `0x0EFC`–`0x0F0E`): frame 0
  alone, **slot 0 alone**, and only while slot 0's fault has bit 4 of its record's byte 2
  set (the generic reader's "confirmed"; `0x032B5`) — until then PID 00 answers that
  only PID 02 is there, and PID 02 reads `0000`. With it: PID 02 the fault's P-code,
  03, 04, 05, 06, 07, 0C and 0D from the slot (08 and 09 are in the table and not in
  the list PID 00 gives). **Slots 1 to 9 no reader of this image takes** (every reference to
  `C046` was looked at: the writer's, the clearing's, mode 02's with index nought, and
  the two below).
- **The first slot outlives the battery.** The ECU's copy of its EEPROM is at `C328`,
  sixteen blocks of 16 bytes (*The throttle body's adaptation*); **blocks C, D and E,
  `C3E8`–`C417`**, hold a count, up to fifteen confirmed faults as words (entry, byte
  2), **slot 0's first fifteen bytes at `C408`** and the readiness bits (`C417`).
  `0x2AFA6` makes that block anew from the list and slot 0 (`C438`–`C467`) and
  `0x2B125` holds it to the EEPROM's copy; at a start with the list empty `0x2B030`
  puts the faults back as records and, with slot 0 empty, the fifteen bytes back
  (`0x2B0F7`). *Not followed*: the write itself, and when it is made. **A write of
  the flash leaves the EEPROM alone**, so these outlive it as well.

**What it is worth.** A confirmed fault's first conditions — engine speed, load,
coolant, road speed, both trims — are in the ECU, and to release 13 nothing this
project has reads them: not VCDS, not the fault page (0x6B6's page 6 sent the list's
records, with the two cells each keeps of its own). **From release 14 the fault page
shows every slot the ECU holds** (*the owner*, 27/12/2026: it was
`../docs/proposals.md` C64's second way; *Release 14*, below; `frames.md`, page 6), and
`tools/ecuframe.py --faults` puts each into words. The other way, a generic OBD-II
reader's mode 02, was not taken. **What it cannot give**: anything about a puff, a dip
or a single count that files no fault; and a slot only for the 53 kinds that get one.

**Run whole at the desk** (27/12/2026, on release 14's image, the ECU's own program
from its reset on `m59ecu.py`, nothing of the filing called by hand): in 6.7 s of the
desk's bare board the ECU filed seven records by itself and four slots (`C0E6` = 4);
at the idle three were left — one taken out with its fault, the gap closed — and the
page gave the three byte for byte as they stood in the memory (one of them: entry `69`,
the air 40, the coolant 84 °C, 998 rpm, the road speed 0, its place 2). **Not yet
filed on the car**: the plan has an injector unplugged for it (*the owner*, 27/12;
`docs/engine-health/plan.md`, *Release 14*).

### The fault memory cleared over CAN — built into `…-tel3` 19/12/2026 at the desk; run on the car once, 19/12 evening (`93`): cleared

*The owner's* word (19/12: into this image, before its write — a write
fewer if it works; if it does not, the car will not say why). **A
frame on the bus, with the ignition on and the engine not turning,
runs the ECU's own clearing — VCDS's 05, the adaptations and the
readiness with it — and the fault page says that it ran.** **From release 13
the frame is the key only as eight received bytes** (*Release 13*, below);
to release 12 its length was not looked at.

- **The frame**: identifier **0x6B8**, eight bytes, **`43 4C 52 46 41
  55 4C 54`** ("CLRFAULT"). Nothing on this bus sends 0x6B8 (canfuel's
  [`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md):
  the engine's, the instruments', the brakes' and the converter's
  0x600–0x607 are all elsewhere), and its low three bits are 0, as in
  every identifier the ECU sets up itself — the arbitration bytes are
  `D7 00`, and nothing rests on the datasheet's reading of the low
  bits. The 82527's global mask stays `FF E0`: all eleven bits must
  match.
- **Where it is taken**: **message object 12** (`E8C0`–`E8CE`; no
  instruction of the original names it), set up to receive as the ECU
  sets up its own four — the row of its table for 0x440: configuration
  `80`, control 1 `55`, control 0 `95` — whenever the ECU's set-up has
  cleared it, as objects 9 and 11 are. **The code stands in bank 5
  alone**, behind the second frame's (`0x17DCD`–`0x17E9C`: 208 bytes,
  56 instructions), **so the object is looked at only in the loop
  before the start** — the ignition on, the engine not turning: the
  loop the generic OBD reader's own clearing runs in — once for each
  burst of the two frames. The running engine's pass holds none of it.
- **What it does** (`m59tel._clear()`): a frame come since the last
  look is taken as the ECU takes its own (`0x15CB8`: `55` to control
  1, the data read, control 1 read again); **eight bytes that are the
  key run the generic reader's own six instructions** (`0x15367`: the
  pointer `C30E` back to `C12E`, then `0x032EF`, `0x02FF4`, `0x03880`
  and `0x06B0B` — *How the fault memory is cleared*), anything else is
  dropped. Then **the count in `E8A9`** (object 10's third data byte,
  zeroed when object 12 is set up) goes up by one:

```
17DCD FDCD  B3 01 C0 E8 F7     LDB F7,E8C0[00]        object 12 valid? (the ECU's set-up clears 9-15 at each ignition on)
17DD2 FDD2  3F F7 37           JBS F7,7,17E0C
17DD5 FDD5  B1 D7 F7           LDB F7,#D7             no: the identifier's eight high bits, 0x6B8 >> 3 ...
17DD8 FDD8  C7 01 C2 E8 F7     STB F7,E8C2[00]
17DDD FDDD  C7 01 C3 E8 00     STB 00,E8C3[00]        ... and its low three, 0, as in every row of the ECU's own table
17DE2 FDE2  C7 01 C4 E8 00     STB 00,E8C4[00]
17DE7 FDE7  C7 01 C5 E8 00     STB 00,E8C5[00]
17DEC FDEC  B1 80 F7           LDB F7,#80             configuration: eight bytes, receive (the table's row for 0x440)
17DEF FDEF  C7 01 C6 E8 F7     STB F7,E8C6[00]
17DF4 FDF4  C7 01 A9 E8 00     STB 00,E8A9[00]        the clearings' count starts at nought
17DF9 FDF9  B1 55 F7           LDB F7,#55             control 1: nothing new, nothing asked for
17DFC FDFC  C7 01 C1 E8 F7     STB F7,E8C1[00]
17E01 FE01  B1 95 F7           LDB F7,#95             control 0: valid, no interrupt
17E04 FE04  C7 01 C0 E8 F7     STB F7,E8C0[00]
17E09 FE09  E7 D5 6A           LJMP 068E1             out: what the wait called
17E0C FE0C  B3 01 C1 E8 F7     LDB F7,E8C1[00]        a frame come since the last look? (NewDat, control 1 bit 1)
17E11 FE11  31 F7 F5           JBC F7,1,17E09         no
17E14 FE14  B1 55 F7           LDB F7,#55             taken: NewDat cleared, as the ECU's own receive does (0x15CB8)
17E17 FE17  C7 01 C1 E8 F7     STB F7,E8C1[00]
17E1C FE1C  B3 01 C7 E8 F7     LDB F7,E8C7[00]        its eight bytes against the key: 'C'
17E21 FE21  99 43 F7           CMPB F7,#43
17E24 FE24  D7 E3              JNE 17E09
17E26 FE26  B3 01 C8 E8 F7     LDB F7,E8C8[00]        'L'
17E2B FE2B  99 4C F7           CMPB F7,#4C
17E2E FE2E  D7 D9              JNE 17E09
17E30 FE30  B3 01 C9 E8 F7     LDB F7,E8C9[00]        'R'
17E35 FE35  99 52 F7           CMPB F7,#52
17E38 FE38  D7 CF              JNE 17E09
17E3A FE3A  B3 01 CA E8 F7     LDB F7,E8CA[00]        'F'
17E3F FE3F  99 46 F7           CMPB F7,#46
17E42 FE42  D7 C5              JNE 17E09
17E44 FE44  B3 01 CB E8 F7     LDB F7,E8CB[00]        'A'
17E49 FE49  99 41 F7           CMPB F7,#41
17E4C FE4C  D7 BB              JNE 17E09
17E4E FE4E  B3 01 CC E8 F7     LDB F7,E8CC[00]        'U'
17E53 FE53  99 55 F7           CMPB F7,#55
17E56 FE56  D7 B1              JNE 17E09
17E58 FE58  B3 01 CD E8 F7     LDB F7,E8CD[00]        'L'
17E5D FE5D  99 4C F7           CMPB F7,#4C
17E60 FE60  D7 A7              JNE 17E09
17E62 FE62  B3 01 CE E8 F7     LDB F7,E8CE[00]        'T'
17E67 FE67  99 54 F7           CMPB F7,#54
17E6A FE6A  D7 9D              JNE 17E09
17E6C FE6C  B3 01 C1 E8 F7     LDB F7,E8C1[00]        another frame come while these were read?
17E71 FE71  39 F7 95           JBS F7,1,17E09         then these eight are nobody's: leave it for the next look
17E74 FE74  C7 01 C7 E8 00     STB 00,E8C7[00]        the key is used up: what leaves the data bytes standing is no key
17E79 FE79  A1 2E C1 F0        LD F0,#C12E            the ECU's own clearing, the generic reader's six instructions (0x15367):
17E7D FE7D  C3 01 0E C3 F0     ST F0,C30E[00]         the list's end back to its start
17E82 FE82  EF 6A 34           LCALL 032EF            the list
17E85 FE85  EF 6C 31           LCALL 02FF4            the freeze frames
17E88 FE88  EF F5 39           LCALL 03880            C108-C127 from the image
17E8B FE8B  EF 7D 6C           LCALL 06B0B            the diagnoses, the misfire counters, readiness, the adaptations (bank B)
17E8E FE8E  B3 01 A9 E8 F0     LDB F0,E8A9[00]        they came back: one clearing more ...
17E93 FE93  17 F0              INCB F0
17E95 FE95  C7 01 A9 E8 F0     STB F0,E8A9[00]        ... on the empty fault page, b3
17E9A FE9A  E7 44 6A           LJMP 068E1             and what the wait called
```

- **The acknowledgement**: the fault page with no record carries that
  count in b3. **A memory read empty with the count one more than
  before is a clearing that ran to its end**; the count unchanged is a
  frame the ECU never took in, or took for no key — whatever the
  memory held. 0x6B0 shows the rest at once: 032's two cells at 0.
- **What it clears is everything VCDS's 05 does** — the fault list,
  the freeze frames, the misfire counters, readiness (`C51D` back to
  `6D`: every test to run again) **and the lambda adaptations, 032 to
  0 / 0**; the running time stays. `ecuclear.py`
  prints both cells before it sends; nothing is read off the MFD for it.
- **What the desk checked** (`python m59tel.py --image ORIGINAL`,
  `checks_clear()`): the 208 bytes read back as the 56 instructions
  written, each of its 13 opcodes standing in bank 5's own code; **on
  the interpreter from the wait's hook**: object 12 valid and nothing
  new — nothing written, no call; not valid — set up (`D7 00`, `80`,
  the count at 0, `55`, `95`, in that order) and nothing cleared in
  that pass; **the key — control 1 back to `55`, the key's first byte
  zeroed, `C30E` = `C12E`, the four routines called in that order
  with the way back on the stack, the count one more, and on to what
  the wait called with the stack as it was**; the same frame not taken
  twice; **68 other frames** — the key with each of its 64 bits turned
  in turn, eight noughts, the key backwards, the key with its first
  byte or its last at 0 — taken and dropped, nothing else written; another frame come while the key is
  read — nothing cleared, left for the next look; no burst — the
  object not looked at; the pass's code naming neither the object nor
  a call. The six instructions are the generic reader's own byte for
  byte but the calls' distances, and VCDS's clearing (`0x2C2E8`) calls
  the same four in the same order.
- **What it could not show.** **The four routines were stood in for**:
  the simulator holds that they are called, in order, with the pointer
  set and the stack right — not what they do, which is the ECU's own
  and runs from this same loop when a generic reader asks (`0x14B51`,
  called at `0x145BA`). That reader keeps one register across them,
  `FB` — its own working copy of `D2DE`, which the adaptations' reset
  overwrites (`0x03E2B` counts in the word `FA`) — and every task of
  the loop that uses `FB` loads it first (`0x143A4`, `0x1472C`,
  `0x14B5F`); the wait itself holds `36` and `32`, which none of the
  routines' instructions names. **That the 82527 takes the frame in**
  is the datasheet's and the ECU's own set-up copied, not a run: the
  simulator has no controller. *Not read*: whether a frame sent with
  the engine running is still in the object, and taken, when the
  engine stops with the ignition on (the tool refuses to send with the
  engine turning); whether the ECU's set-up runs again without the
  ignition going off (the count would start again at 0).
- **What it adds before the start**: five instructions a burst for the
  look at the object (60 to 72 with the two frames where they took 55
  to 67), the set-up once; nothing with the engine running.
- **What sends it**: `tools/ecuclear.py`, over the USBtin — it listens
  first (0x6B1 there, the engine not turning, the fault page's records
  and count, 032 from 0x6B0), **sends only with `--confirm`** — and not
  while a record the page counts has not been read, unless told
  (`--unread`; 27/12) —, then
  reads the page again and says which of the three it was: cleared,
  not taken in, or no answer. **Claude runs it only on the owner's
  word, each time** (`CLAUDE.md`); VCDS's clearing stays his, by hand —
  the two his choice by what is plugged in (*the owner*, 20/12).
- **How sure** (*reasoned*): **that the image starts and runs as it
  would without it: the second frame's own figure** — with the engine
  running this code is never reached, and before the start it reads
  two bytes of an object the ECU does not use. **That a clearing works
  at the first try: about three in four** — the set-up is the ECU's
  own row and the routines are the ECU's own, but no receive of ours
  has run on this controller yet. A clearing that does not come costs
  nothing: VCDS's 05 is where it was.

### The idle's spark is fired by time — what 003.4 shows at a standing idle (read 19/12/2026 night)

*The owner's* question (19/12 night: the second frame's spark is not
VCDS's at the idle — can that be put right?). Read in the original
image; what was built of it is the next section.

- **What VCDS shows**: 003.4's handler (`0x2D973`) loads `7F` and,
  while bit 7 of `8D` stands, `D348` in its place. One instruction
  writes `D348`, one sets that bit and one clears it, all three in the
  ignition's own routine (bank 3, `0x0F3C0`–`0x0F501`), run for each
  spark.
- **What that routine does.** With bit 0 of `D346` set and the last
  tooth's period at 2,000 counts or under (two stamps of the buffer
  `016C` points into) it sets bit 7 of `8D`, takes **the time
  `CEE0`**, holds it between 8 and 14 of that tooth's periods and
  **asks for the spark that time after the reference** (`5E` = `CD5C`
  + the time; `CD5C` is the time of the segment's mark: 24/12, *The idle's
  spark stabiliser and its air regulator, as they are*, above).
  **`D348` is that time × 8 over the tooth's
  period**: the ignition byte the timed spark comes to at the crank's
  present speed, in `7F`'s unit — 0.75° a count from 72° BTDC, an
  eighth of a 6° tooth, so the hold is 48 to 84° behind the reference
  (a spark between 24° before and 12° after TDC) and the 2,000 counts
  500 rpm. With bit 0 of `D346` clear, or under 500 rpm, bit 7 of `8D`
  is cleared (`0x0F501`) and the spark is `7F`'s, by angle.
- **Where the time comes from** (bank 8, `0x213D0`–`0x214A3`): 12,500
  over `5D` — the microseconds 0.75° of crank takes **at the idle
  speed asked for** — times `7E`, the common ignition byte (`D2B9`,
  the knock control's mean stored retard, added to it while bit 7 of
  `88` stands), times a factor
  over 128 from a curve on register `C0`, breakpoints 0, 1, 2, 4, 8
  and 16:

  | | the curve | 0 | 1 | 2 | 4 | 8 | 16 |
  |---|---|---|---|---|---|---|---|
  | bit 6 of `91` clear | `0xA9E3` | 128 | 125 | 122 | 119 | 115 | 108 |
  | set, `D347` 0 | `0xA9D5` | 128 | 130 | 133 | 137 | 141 | 143 |
  | set, `D347` 0, bit 0 of `D22B` set | `0xA9F1` | 128 | 130 | 133 | 140 | 141 | 145 |
  | set, `D347` not 0 | — | 128 | | | | | |

  The state is `D346`'s: bit 2 on while the idle's conditions hold
  (read one by one 24/12, the section named above), bit 0 once the
  time is made.
- **So the idle's spark stabiliser is a spark fired at a time.** The
  angle asked for is turned into the time it takes at the *target*
  speed; an engine turning slower has turned fewer degrees by then and
  gets its spark earlier, a faster one later — 0.75 × `7E` over the
  target, 0.08° a rpm at `7E` 79 and 780 rpm, with no map in it — and
  the curve adds to it either side: later still above the target,
  earlier still under it. `7F` is not what fires then; `7E` is what
  the time is made from.
- **Held to `94`** (19/12 night; a scratch script, not kept): VCDS's
  003.4 at 500–1,000 rpm, 1,233 samples, against `7E` × n over the
  target × the curve — n the nearest 0x280's engine speed, the target
  0x6B1's `5D`, bit 6 of `91` taken as "above the target" and `C0` as
  the distance from it in 10 rpm (*reasoned* from the fit: at 5 and at
  2.5 rpm a count the median stands 2.0 and 3.4° off). **The factor
  VCDS's values imply is the curve's**: 115 at 80 rpm under the target
  (the curve 115), 131 at 10–20 rpm over (130–133), 133 at 20–30
  (133–135), 137 at 60–80 (139–141). **The median difference is
  +0.4°, but only 52 % of the samples stand within 1.5° and 82 %
  within 3°**: the one tooth's period is not the half turn's mean that
  0x280 carries, a sample and a frame are never of one instant, and
  216 of VCDS's samples are the frame's `7F` itself (the bit clear at
  that read, or the timed spark at the same value). **The frame as it
  is gives a warm stop's mean advance to about half a degree and no
  single sample** — and no gain against engine speed that is not the
  law's own.
- **The gain `captures.csv` reads on the original's maps** (−0.21 to
  −0.22° a rpm; *What `70` was*, above) is of this size (*reasoned*,
  arithmetic and no fit): the time's 0.08 and the curve's first step —
  0.09 above the target, 0.14 under it (2 and 3 / 128 of 79 counts in
  10 rpm) — 0.17 to 0.22 before any slope of the idle rows' own.
- **What carrying it takes — prototyped at the desk that night, then
  built as `…-tel4`** (*The idle's spark on the second frame*, below). b6
  of pages 0 and 4 filled as VCDS's handler fills 003.4 — `7F`, or
  `D348` while bit 7 of `8D` stands: four instructions for one (`LDBZE
  F0,7F`, `JBC 8D,7`, `LDB F0,D348`, `STB F0,E8BD`), **11 bytes more
  in each bank** (808 for 797; the clearing's code 11 bytes further
  on; 344 and 200 bytes stay erased), no cell moved and no hook
  touched — the byte becomes "003.4 as VCDS shows it". In a scratch
  copy of `m59tel.py`, on the interpreter: pages 0 and 4 from both
  hooks, the bit clear and set, the other bits of `8D` set or not —
  b6 `7F` or `D348`, every other byte of the frame, `8D`, `7F` and
  `D348` as before, two or three instructions more a frame of those
  pages. **What is given up**: `7F` while the stabiliser fires by
  time, when no spark is `7F`'s; the angle asked for stays in b7
  (`7E`). **What reads it unchanged**: the converter's 4.0 takes b6 as
  it comes (canfuel's `decode.c`), so the display's Spark would show
  the timed spark — restless at an idle, as VCDS's is. A read that
  falls between the bit's set and `D348`'s store, a dozen instructions
  on, shows the spark before's value; VCDS's own handler can do the
  same. *Not checked*: the cell against 003 on a capture, as every
  cell of the frame was.

### The idle's spark on the second frame — `…-tel4`, built and written 19/12/2026 night

*The owner's* word (19/12 night: yes to building it, the write to
follow on the laptop). **Written 19/12 late night** (23:30–23:46,
`--slow`, the first try, the ECU's checksum matched) **and read on
`96`: the engine started and idled as on `…-tel3`, and 003.4 agrees at
the idle** (*The second frame, read on the car*, above). **The recipe
`fuel34b-adv8-swing6-throttle-gate-wot4-tel4`: `…-wot4-tel3` as it is
but for b6 of the second frame's pages 0 and 4, which becomes 003.4
as VCDS shows it** — the ignition byte `7F`, or `D348` while the ECU
fires the spark by time (*The idle's spark is fired by time*, above).

- **What is changed.** Where each part of the second frame's code
  stored `7F` in the frame (`STB 7F,E8BD[00]`) four instructions
  stand, the choice VCDS's own handler makes at `0x2D973`:

```
17B27 FB27  AC 7F F0           LDBZE F0,7F        the ignition byte (F1 goes to nought with it: scratch here)
17B2A FB2A  37 8D 05           JBC 8D,7,17B32     a spark by angle: that byte
17B2D FB2D  B3 01 48 D3 F0     LDB F0,D348[00]        a spark by time: the angle it comes to
17B32 FB32  C7 01 BD E8 F0     STB F0,E8BD[00]        b6 of pages 0 and 4
```

  and the same in bank 6, for the running engine's pass:

```
1BC87 FC87  AC 7F F0           LDBZE F0,7F
1BC8A FC8A  37 8D 05           JBC 8D,7,1BC92
1BC8D FC8D  B3 01 48 D3 F0     LDB F0,D348[00]
1BC92 FC92  C7 01 BD E8 F0     STB F0,E8BD[00]
```

  **11 bytes more in each bank** (808 for 797). Every relative jump
  across them reaches 11 bytes further, and bank 5's clearing code
  stands 11 bytes further on (`0x17DD8`–`0x17EA7`; bank 6's part ends
  at `0x1BF37`); 344 and 200 bytes of the two banks stay erased. **No
  hook, neither jump into the code, no cell of `LAYOUT2` and no byte
  of the calibration is touched** but the balance block.
- **What the frame says then**: b6 is the last cylinder's ignition
  byte while the spark goes by angle — everywhere off the idle, as on
  `…-tel3` — and the timed spark's own byte while bit 7 of `8D`
  stands; both read 0.75 × (96 − v) °BTDC. b7, `7E`, is the angle
  asked for either way. **Nothing that reads the frame changes**:
  `m59tel.decode2` and `tools/ecuframe.py` take b6 as `spark`, held
  to 003.4 under `--vcds` as before; the converter's 4.0 puts it on
  0x60B as it comes.
- **What the desk checked** (`python m59tel.py --image ORIGINAL`,
  the second half of its output): **every one of `…-tel3`'s 54 checks
  run again on this code** — each page from both hooks, the fault
  page with none, one and thirty records, the clearing's key and its
  four calls at the new place, the ECU's own dispatcher into the
  pass, the stack and every register but `F0` / `F1`, each opcode in
  the ECU's own code — **and eight of its own**: the code is
  `…-tel3`'s instruction for instruction but those four, every jump
  to the place it went to; the clearing's 56 instructions the same,
  11 bytes on; pages 0 and 4 from both hooks with the bit clear and
  set and the other bits of `8D` clear and set — b6 `7F` or `D348`,
  every other byte `…-tel3`'s, two or three instructions more; every
  other page byte for byte and instruction for instruction; nothing
  else written, `8D`, `7F` and `D348` read and left, 0x6B0's frame
  the same; VCDS's handler making the same choice; `D348` written in
  one place of the original, the bit set in one and cleared in one;
  erased flash where every part goes.
- **What it could not**: that the two, read at the pass's start, are
  VCDS's 003.4 sample for sample at a standing idle — the first
  capture with 003 beside it said yes (`96`, 95.1 % of 1,256 samples;
  *The second frame, read on the car*). A read that falls between the bit's set and
  `D348`'s store shows the spark before's value. The clearing over
  CAN ran on the car at its old place (`93`) and, on 20/12, at its
  new one: the converter's pedal gesture cleared a fault made on
  purpose (injector 4's connector off), *the owner*.
- **The build**: **SHA-256 `12c9196b…f1a5`**
  (`12c9196bbf0b5e7d4e771a8ff8cb3902e9404ade8bd7b283f49f96fea3b2f1a5`),
  built from the owner's original in the session's scratchpad,
  `m59img.py verify` OK, deleted; `…-wot4-tel3` built beside it from
  the same original gave the `ae64df76…5789` that was in the car
  until this one's write.
  Against that image it differs in the three blocks and the balance
  block. The bytes are fixed in `m59img.py` (`TELEMETRY4_PATCH`,
  `TELEMETRY4_PASS_PATCH`, `TELEMETRY4_CLEAR_PATCH`; the jumps are
  `TELEMETRY3_JUMPS`) and held to `m59tel.py`'s — the builders inside
  `tel4()` — and to this listing by `test_m59tel.py`.
- **How sure** (*reasoned*): **that the engine starts and runs as on
  `…-tel3`: about forty-nine in fifty** — that code has run since
  19/12 evening, and what is added is a register's load, a bit's test
  and a cell's load, each of a kind it runs a hundred times a second;
  **that b6 then reads VCDS's 003.4 at a standing idle: about nine in
  ten** — the cell and the bit are the handler's own, but the frame
  takes them at the pass's start and VCDS in its own task. A wrong
  byte costs that one field at the idle; `…-wot4-tel3` goes back in
  if anything else is seen.

### The idle's four bytes chosen over CAN — `…-tel5`: built 20/12/2026 at the desk, never written; `…-tel6` in its place

*The owner's* word (20/12: the audit looked at and everything taken in,
**the new flash prepared** — the audit's A012.5 and its design
`docs/audit/engine-health/A012-CAN.md`). **With the ignition on and the
engine not yet started, the four idle bytes of the factor of each
cylinder (*A factor for each cylinder*, above) can be chosen over CAN
and read back, with no write of the flash; once the crank turns they
hold until the ignition goes off, and then the image's own come back.**
The recipe `cyl2860-adv8-swing6-throttle-gate-wot4-tel5` is
`cyl2860-…-tel4`, the image in the car then, with the selection beside it and
nothing else: its maps are `cyl2860`'s, and with no request it reads
them as `…-tel4` does at every engine speed and load.

- **What the ECU reads**: each cylinder's map **as if its rows of 800
  and 1,000 rpm held the byte chosen**, every column — the rows
  `cylfuel.py --idle` sets — and from 1,480 rpm the map itself.
  Between 1,000 and 1,480 rpm the line from the byte to the map's row
  of 1,480 rpm, every division the ECU's own lookup's: **the bytes `X`
  chosen give at every input what an image with `--idle X` written
  would** (checked at all 65,536, below). The audit's reference formula
  (A012-CAN §2) is that, and its figure at 1,040 rpm and A6 30 —
  129 / 128 / 135 / 133 on 1 / 2 / 3 / 4 — is `cyl2860`'s.
- **The request** — on **0x6B8**, the clearing's own identifier and
  message object (*The fault memory cleared over CAN*), told apart by
  its first byte: `F` (`0x46`) here, `C` there; `CLRFAULT` still clears
  as before and nothing else does:

| byte | request on 0x6B8 | status on 0x6B2 |
| --- | --- | --- |
| 0 | `46` (`F`) | `5x`: the version 5; bit 0 a request accepted and its four in use, bit 3 the request taken last refused |
| 1 | `01` SET, `02` RESTORE (the image's own) | the number of the request taken last |
| 2–5 | the four bytes, cylinders 1, 3, 4, 2 (the firing order; nought for RESTORE) | the four the maps' idle rows hold from the start — the request's or the image's own — 1, 3, 4, 2 |
| 6 | the request's number, 1–255 | the number of the request accepted last (0: none) |
| 7 | not read | `FF` less the sum of bytes 2–5 |

- **What is taken**: a SET only if **every byte is 124 to 140**
  (`cylfuel.py`'s own bounds without `--beyond`), else none of them
  (refused, bit 3); a RESTORE gives the image's own back, not active;
  the number accepted last, sent again, changes nothing; number 0 or
  another operation is refused. The status goes out **at once after a
  request and every 16th burst** (160 ms) besides, **before the start
  alone**. Object 13's data bytes are the state itself: what 0x6B2
  says is what the maps read — no second copy to drift from it.
- **The lock is the loop**: the code stands in bank 5 behind the
  clearing, in the loop before the start; once the crank turns the
  ECU never comes back to that loop but through a reset, so **no
  request is looked at and no status sent with the engine running**,
  after a stall included. At the next ignition on the ECU's set-up
  clears object 13, and the first pass writes the image's own four,
  not active, both numbers nought.
- **Where the factor reads it**: the loop of *A factor for each
  cylinder* calls the wrapper in bank 7 in place of the lookup (the
  `LCALL` at `0x1F0A2`, two bytes: `27 4C` → `B7 0D`); **only while the
  state holds an accepted request, its sum right and the cylinder's byte
  in range**, does it give that byte under 1,000 rpm (`A4` ≤ 25) and the
  line to the row of 1,480 rpm under it (`A4` 26–36: the ECU's lookup on
  a table of the four rows of 1,480 rpm, then the lookup's own
  `MULU`/`DIVU` from the byte); else, and from 1,480 rpm, it jumps into
  the lookup as the loop did. A state written half-way fails the sum
  and reads the maps; before the crank turns nothing is injected
  either way.

```
17E14 FE14  E7 94 00           LJMP 17EAB
17E17 FE17  E7 ED 00           LJMP 17F07
...
17EAB FEAB  B3 01 D0 E8 F7     LDB F7,E8D0[00]
17EB0 FEB0  3F F7 3F           JBS F7,7,17EF2
17EB3 FEB3  B1 D6 F7           LDB F7,#D6
17EB6 FEB6  C7 01 D2 E8 F7     STB F7,E8D2[00]
17EBB FEBB  B1 40 F7           LDB F7,#40
17EBE FEBE  C7 01 D3 E8 F7     STB F7,E8D3[00]
17EC3 FEC3  C7 01 D4 E8 00     STB 00,E8D4[00]
17EC8 FEC8  C7 01 D5 E8 00     STB 00,E8D5[00]
17ECD FECD  B1 88 F7           LDB F7,#88
17ED0 FED0  C7 01 D6 E8 F7     STB F7,E8D6[00]
17ED5 FED5  B1 55 F7           LDB F7,#55
17ED8 FED8  C7 01 D1 E8 F7     STB F7,E8D1[00]
17EDD FEDD  EF C6 00           LCALL 17FA6
17EE0 FEE0  C7 01 D8 E8 00     STB 00,E8D8[00]
17EE5 FEE5  C7 01 DD E8 00     STB 00,E8DD[00]
17EEA FEEA  B1 95 F7           LDB F7,#95
17EED FEED  C7 01 D0 E8 F7     STB F7,E8D0[00]
17EF2 FEF2  B3 01 DE D0 F7     LDB F7,D0DE[00]
17EF7 FEF7  71 0F F7           ANDB F7,#0F
17EFA FEFA  D7 08              JNE 17F04
17EFC FEFC  B1 E6 F7           LDB F7,#E6
17EFF FEFF  C7 01 D1 E8 F7     STB F7,E8D1[00]
17F04 FF04  E7 DA 69           LJMP 068E1
17F07 FF07  B3 01 C7 E8 F7     LDB F7,E8C7[00]
17F0C FF0C  99 46 F7           CMPB F7,#46
17F0F FF0F  D7 E1              JNE 17EF2
17F11 FF11  B3 01 C8 E8 F6     LDB F6,E8C8[00]
17F16 FF16  AD 05 F0           LDBZE F0,#05
17F19 FF19  B3 F1 C8 E8 F7     LDB F7,E8C8[F0]
17F1E FF1E  C7 F1 A9 E8 F7     STB F7,E8A9[F0]
17F23 FF23  E0 F0 F3           DJNZ F0,17F19
17F26 FF26  B3 01 C1 E8 F7     LDB F7,E8C1[00]
17F2B FF2B  39 F7 C4           JBS F7,1,17EF2
17F2E FF2E  B1 FB F7           LDB F7,#FB
17F31 FF31  C7 01 D1 E8 F7     STB F7,E8D1[00]
17F36 FF36  B3 01 AE E8 F7     LDB F7,E8AE[00]
17F3B FF3B  C7 01 D8 E8 F7     STB F7,E8D8[00]
17F40 FF40  98 00 F7           CMPB F7,00
17F43 FF43  DF 52              JE 17F97
17F45 FF45  9B 01 DD E8 F7     CMPB F7,E8DD[00]
17F4A FF4A  DF B0              JE 17EFC
17F4C FF4C  99 02 F6           CMPB F6,#02
17F4F FF4F  DF 37              JE 17F88
17F51 FF51  99 01 F6           CMPB F6,#01
17F54 FF54  D7 41              JNE 17F97
17F56 FF56  AD 04 F0           LDBZE F0,#04
17F59 FF59  B3 F1 A9 E8 F7     LDB F7,E8A9[F0]
17F5E FF5E  99 7C F7           CMPB F7,#7C
17F61 FF61  D3 34              JNC 17F97
17F63 FF63  99 8D F7           CMPB F7,#8D
17F66 FF66  DB 2F              JC 17F97
17F68 FF68  E0 F0 EE           DJNZ F0,17F59
17F6B FF6B  AD 04 F0           LDBZE F0,#04
17F6E FF6E  B3 F1 A9 E8 F7     LDB F7,E8A9[F0]
17F73 FF73  C7 F1 D8 E8 F7     STB F7,E8D8[F0]
17F78 FF78  E0 F0 F3           DJNZ F0,17F6E
17F7B FF7B  B1 51 F7           LDB F7,#51
17F7E FF7E  C7 01 D7 E8 F7     STB F7,E8D7[00]
17F83 FF83  EF 42 00           LCALL 17FC8
17F86 FF86  20 03              SJMP 17F8B
17F88 FF88  EF 1B 00           LCALL 17FA6
17F8B FF8B  B3 01 AE E8 F7     LDB F7,E8AE[00]
17F90 FF90  C7 01 DD E8 F7     STB F7,E8DD[00]
17F95 FF95  27 65              SJMP 17EFC
17F97 FF97  B3 01 D7 E8 F7     LDB F7,E8D7[00]
17F9C FF9C  91 08 F7           ORB F7,#08
17F9F FF9F  C7 01 D7 E8 F7     STB F7,E8D7[00]
17FA4 FFA4  27 56              SJMP 17EFC
17FA6 FFA6  AD 04 F0           LDBZE F0,#04
17FA9 FFA9  AC F0 F6           LDBZE F6,F0
17FAC FFAC  64 F6 F6           ADD F6,F6
17FAF FFAF  A3 F7 00 BE F6     LD F6,BE00[F6]
17FB4 FFB4  B3 F6 1A F7        LDB F7,+1A[F6]
17FB8 FFB8  C7 F1 D8 E8 F7     STB F7,E8D8[F0]
17FBD FFBD  E0 F0 E9           DJNZ F0,17FA9
17FC0 FFC0  B1 50 F7           LDB F7,#50
17FC3 FFC3  C7 01 D7 E8 F7     STB F7,E8D7[00]
17FC8 FFC8  B1 FF F7           LDB F7,#FF
17FCB FFCB  7B 01 D9 E8 F7     SUBB F7,E8D9[00]
17FD0 FFD0  7B 01 DA E8 F7     SUBB F7,E8DA[00]
17FD5 FFD5  7B 01 DB E8 F7     SUBB F7,E8DB[00]
17FDA FFDA  7B 01 DC E8 F7     SUBB F7,E8DC[00]
17FDF FFDF  C7 01 DE E8 F7     STB F7,E8DE[00]
17FE4 FFE4  F0                 RET
```

```
1FE5C FE5C  B3 01 D7 E8 F1     LDB F1,E8D7[00]
1FE61 FE61  71 F7 F1           ANDB F1,#F7
1FE64 FE64  99 51 F1           CMPB F1,#51
1FE67 FE67  D7 3E              JNE 1FEA7
1FE69 FE69  B3 01 DE E8 F1     LDB F1,E8DE[00]
1FE6E FE6E  77 01 D9 E8 F1     ADDB F1,E8D9[00]
1FE73 FE73  77 01 DA E8 F1     ADDB F1,E8DA[00]
1FE78 FE78  77 01 DB E8 F1     ADDB F1,E8DB[00]
1FE7D FE7D  77 01 DC E8 F1     ADDB F1,E8DC[00]
1FE82 FE82  99 FF F1           CMPB F1,#FF
1FE85 FE85  D7 20              JNE 1FEA7
1FE87 FE87  B3 F9 D9 E8 F1     LDB F1,E8D9[F8]
1FE8C FE8C  99 7C F1           CMPB F1,#7C
1FE8F FE8F  D3 16              JNC 1FEA7
1FE91 FE91  99 8D F1           CMPB F1,#8D
1FE94 FE94  DB 11              JC 1FEA7
1FE96 FE96  B0 A4 F0           LDB F0,A4
1FE99 FE99  99 25 F0           CMPB F0,#25
1FE9C FE9C  DB 09              JC 1FEA7
1FE9E FE9E  99 1A F0           CMPB F0,#1A
1FEA1 FEA1  DB 07              JC 1FEAA
1FEA3 FEA3  B0 F1 1D           LDB 1D,F1
1FEA6 FEA6  F0                 RET
1FEA7 FEA7  E7 22 3E           LJMP 03CCC
1FEAA FEAA  A1 D0 BE E0        LD E0,#BED0
1FEAE FEAE  A1 E0 00 1A        LD 1A,#00E0
1FEB2 FEB2  EF 17 3E           LCALL 03CCC
1FEB5 FEB5  B0 F1 E3           LDB E3,F1
1FEB8 FEB8  11 E2              CLRB E2
1FEBA FEBA  AC F0 E4           LDBZE E4,F0
1FEBD FEBD  69 19 00 E4        SUB E4,#0019
1FEC1 FEC1  A1 0C 00 E6        LD E6,#000C
1FEC5 FEC5  68 E2 1C           SUB 1C,E2
1FEC8 FEC8  D3 0A              JNC 1FED4
1FECA FECA  6C E4 1C           MULU 1C,E4
1FECD FECD  8C E6 1C           DIVU 1C,E6
1FED0 FED0  64 E2 1C           ADD 1C,E2
1FED3 FED3  F0                 RET
1FED4 FED4  03 1C              NEG 1C
1FED6 FED6  6C E4 1C           MULU 1C,E4
1FED9 FED9  8C E6 1C           DIVU 1C,E6
1FEDC FEDC  48 1C E2 1C        SUB 1C,E2,1C
1FEE0 FEE0  F0                 RET
```

- **Where it is**: bank 5, the clearing's 208 bytes grown to **525 at
  `0x17DD8`–`0x17FE4`** (its two ways out, the request's and the
  frame's, now into this; 27 bytes of the bank stay erased); bank 7,
  **133 bytes at `0x1FE5C`–`0x1FEE0`** (287 stay erased); **the table of
  the four rows of 1,480 rpm, 48 bytes at `0x0BED0`–`0x0BEFF`**, behind
  the four maps, inside the sums the balance block keeps. **0x6B2**
  sends from **message object 13** (`E8D0`–`E8DE`; no instruction of the
  original names it, and the ECU sets up no 0x6B2), the staging bytes
  are object 10's (`E8AA`–`E8AE`, never valid). Registers `F0`, `F1`,
  `F6`, `F7`, as the wait and the factor's loop let them.
- **The host**: `tools/ecufuel.py` — listens and prints the four by
  cylinder and whose they are; `--set 1=V 2=V 3=V 4=V --confirm` or
  `--restore --confirm` sends one request, numbered one more than the
  one accepted last, only with no engine speed on 0x280 and 0x6B2 on
  the bus, and says accepted (the last two statuses alike and carrying
  the four), refused, not taken in or no answer; listening alone,
  `--expect own|set 1=V 2=V 3=V 4=V` exits 1 unless the last two
  statuses carry those four, active or not as said (the audit's
  A013.4: a listen's nought alone says nothing of the four). **It
  writes to the bus, so it is run on the owner's word, each time**
  (CLAUDE.md), as `ecuclear.py --confirm` is. A capture from this
  image keeps 0x6B2 (`|6B0|6B1|6B2`), and `cylfuel.py stops` and
  `tools/ecuframe.py` (`selection()`, its report) read the four the ECU
  used from it, never from the recipe — **and only when the statuses
  before the start settle them** (A013.1): the start seen, two or more
  before it, the last two alike, one start in the capture; a status
  after the start labels nothing, and an unsettled capture is refused.
- **What the desk checked** (`python m59tel.py --image ORIGINAL`, its
  last part, 17 checks; `python cylfuel.py code --image ORIGINAL
  --recipe cyl2860-adv8-swing6-throttle-gate-wot4-tel5 --against
  cyl2860-adv8-swing6-throttle-gate-wot4-tel4`): **a SET taken in 154
  instructions, the status every 16th burst in 75, 19 refusals tried**
  (number 0, operations 0 and 3, each byte at 123, 141, 0 and 255: the
  four and the number accepted stay), the range's ends taken, the
  number accepted last again changing nothing, RESTORE, a frame come
  meanwhile left for the next pass, a frame neither `C` nor `F`
  dropped, `CLRFAULT` still clearing and leaving the selection as it
  was; `…-tel4`'s clearing standing instruction for instruction in
  this one; 0x6B2 among none of the ECU's identifiers, object 13 named
  by none of its code, nor by the running engine's pass; each opcode
  one of bank 5's own, or bank 7's or the lookup's.
  **The wrapper on the ECU's own lookup, all 65,536 engine speeds and
  loads in each of ten states** — no state, the image's own four active
  and not, four others, the range's ends, a refused request beside an
  accepted one, four others not active, the sum one off, a byte at 141
  and at 123 — **against `cylfuel.ecu_lookup` on the maps with those
  rows, and against `cyl2860-…-tel4` itself or with the four written
  into its maps' rows: every one held.**
- **The build**: **SHA-256 `31da0f44…ca3e`**
  (`31da0f4436161b47a7e6c2fd44d4797f9f5942cf9ddd5be4bb1318c2a9feca3e`),
  built from the owner's original in the session's scratchpad,
  `m59img.py verify` OK. Against `cyl2860-…-tel4` (`8f975bc1…4f33`) it
  differs in 704 bytes: 452 of bank 5, 132 of the wrapper (its one
  `FF` stood there), the call's 2, the table's 48 and 70 of the balance
  block (206 of its 257 now used). The bytes are fixed in `m59img.py`
  (`TELEMETRY5_CLEAR_PATCH`, `FUELSEL_WRAP`, `FUELSEL_CALL`, the table
  built from the recipe's maps) and held to `m59tel.py`'s (`tel5()`) and
  to this listing by `test_m59tel.py`.
- **Not checked, and not known**: **nothing of it has run in the
  car.** That the 82527 lets the processor read an object's data bytes
  while it sends them is the datasheet's, not seen here; a reset of the
  processor with the engine running (the watchdog's) would pass the
  loop before the start once with the crank turning — whether object 13
  keeps the request then or the image's own come back is *not known*,
  either is one of the two states the desk ran. **The audit's design
  (A012-CAN) is followed but in what the response gives with its
  reasons** (`docs/engine-health/audit-responses.md`, A012.5): no
  session tag and no CRC-8 (CAN's own CRC, the status's sum and the
  number), one identifier and object for both requests (the one free
  receiving object is the clearing's), and — the audit's bench-only
  writes aside — the owner's word for each request at the car.
- **How sure** (*reasoned*): **that the engine starts and runs as on
  `…-tel4` with no request: about forty-nine in fifty** — the only path
  the running engine takes that is new is the wrapper's first five
  instructions and its jump into the lookup, which the desk ran at every
  input; **that a request is taken and read back: about nine in ten** —
  object 13 is the first object this project has the ECU send from that
  the ECU does not set up itself. `cyl2860-…-tel4` goes back in the same
  way if anything is seen.

### The idle's four bytes saved — `…-tel6`: release 1 written 20/12/2026 evening, its status silent; release 2 written over it 20–21/12 night

*The owner's* word (20/12: the ECU's part of the audit's tel6 brief,
`docs/audit/engine-health/AQY-tel6-CylConfig.md`; the converter's
`CylConfig` and the MFD left for later). **The four idle bytes of
`…-tel5` (above) chosen over CAN before the start as before — for this
key cycle (SET), or kept in the ECU's retained RAM for every later start
(SAVE) until deleted (RESTORE) — and the selection in force, its source,
the lock and the image's release reported on 0x6B2 before the start and
with the engine running.** The recipe
`cyl2860-adv8-swing6-throttle-gate-wot4-tel6` is `cyl2860-…-tel4` with
this beside it and nothing else, **release 2**:
its maps are `cyl2860`'s, and with nothing set and nothing saved it reads
them as `…-tel4` does at every engine speed and load. It is built from
the original as every recipe is; `…-tel5` is not needed first.
**Release 2 was in the car from 20 to 21/12/2026** (written that night,
23:06–23:22, over release 1, which was written 20/12, 21:37, and whose
status did not come: twice at most after the key, then never —
*Release 1: two statuses after the key*, below). Release 2 is release 1
with the status's schedule before the start put right — bank 5's part,
116 bytes of it, and nothing else of the code; *the owner's* word
(20/12 night): the recipe keeps its name and was written over release 1.
**On the car** (captures `98`–`101`, *the owner's* requests each on his
word; `docs/engine-health/idle-log.md`, 20–21/12): the status before
the start and with the engine running, IMAGE at the first key-on after
the write, a SET taken and gone at the key cycle, a SAVE kept over key
cycles, a RESTORE back to IMAGE; **set B (128 / 138 / 134 / 128 on
1 / 3 / 4 / 2) stays SAVED** (*the owner*, 21/12).

| what is done | in force now | at the next key-on |
| --- | --- | --- |
| nothing kept (a clean install, the kept RAM zeroed) | IMAGE | IMAGE |
| SET X | TEMP X | the SAVED four, if any, else IMAGE |
| SAVE X, its record written and read back | SAVED X | SAVED X |
| RESTORE, its record written and read back | IMAGE | IMAGE |
| a request refused | as before | as before |
| a record at the boot the code cannot vouch for | FALLBACK: the image's four | FALLBACK, until a SAVE or RESTORE replaces it |

- **What the factor reads** is `…-tel5`'s, through the same wrapper
  in bank 7 rewritten for the new status: the four while the status's
  source is **TEMP or SAVED** (`b0 & F3` is `61` or `62`: the lock and
  the refused bits do not matter) and the cylinder's byte is 124 to
  140; else the maps as they stand. IMAGE and FALLBACK report the
  image's own four, which the maps hold. The wrapper reads no CRC:
  object 13 is the ECU's own RAM, written only by this code, and the
  CRC is the bus's.
- **The request** — on **0x6B8** as before, `F` first; `CLRFAULT` still
  clears and nothing else does. **Every format 6 request carries a
  CRC-8** (SMBUS: polynomial `07`, start 0, no reflection, no final
  XOR; `123456789` gives `F4`); **the status's layout changed, and so
  did its operations** (`61`–`63`, where `…-tel5` had `01` and `02`), so
  that a tool or a converter of the old format can neither read the
  new status as its own nor make a persistent change by mistake:

| byte | request on 0x6B8 | status on 0x6B2 |
| --- | --- | --- |
| 0 | `46` (`F`) | `6x`: the format 6; bits 1–0 the source — IMAGE 0, TEMP 1, SAVED 2, FALLBACK 3; bit 2 locked (nothing is judged); bit 3 the request processed last refused |
| 1 | `61` SET, `62` SAVE, `63` RESTORE | the image's release, 1–255 (`TEL6_DATA` in the image: 2 for `cyl2860-…-tel6`; 1 for the release written 20/12/2026) |
| 2–5 | the four, cylinders 1, 3, 4, 2 (the firing order); noughts for RESTORE | the four in force, 1, 3, 4, 2 — IMAGE and FALLBACK the image's own |
| 6 | its number, 1–255 | the number of the request processed last, accepted or refused; 0 before any since the reset |
| 7 | CRC-8 over bytes 0–6 | CRC-8 over bytes 0–6 |

- **How a request is judged**, in this order: **dropped unanswered** —
  its CRC wrong, the number 0, another frame come into the object while
  it was copied, `b0` neither `C` nor `F`; **the status sent again and
  nothing judged** — the number processed last (a retry has the same
  outcome); **refused** (its number in b6, bit 3 set, the selection and
  the records as they were) — locked, an operation not `61`–`63`, a SET
  or SAVE with a byte outside 124–140 **or the four together outside
  496–544** (a mean of 124 to 136: *the audit's brief asks for limits on
  the four together; this one is the project's*, `ecufuel.py` checks it
  before sending), a RESTORE with a byte not nought, a SAVE or RESTORE
  whose record does not read back; **accepted** (bit 3 clear) — SET:
  TEMP and its four; SAVE: its record committed, SAVED and its four;
  RESTORE: its record committed, IMAGE and the image's four. The status
  goes out **at once after every request answered**, and the source a
  request gives is the one the next start uses: nothing reaches the
  lookup but through object 13, written whole by one pass.
- **The lock**: a request is judged only **before the start, in the
  loop that runs from the ECU's reset until the crank turns**, and only
  while the status is not locked. **Locked** = the kept memory was not
  ours at the boot (below), or the crank turns (`8C` bit 3, set at
  `0x14218` once enough teeth are counted in a window, cleared by the
  boot), or **the mark** (`C720` = `A5`) stands. The mark is set as soon
  as the loop sees the crank turn and at every pass of the running
  engine; the loop clears it after **200 bursts (2 s) of a still crank**.
  So a stall, a restart, a crank that turns and stops, and the first
  2 s of every key-on after a drive are locked; **a reset the ECU logged
  itself** (the ring at `0x0C1C4`: its software watchdog writes 25 to
  `C594` and resets) **locks the whole boot that follows**, crank or
  not. The running engine never judges: its pass only sets the lock
  bit, once, and keeps sending.
- **Where the records are kept — the ECU's retained RAM.** The
  start-up at `0x0C204` keeps RAM when the markers `CCCC` at `C000`,
  `C4FE`, `C8C2` and `C9D2` stand and the fault list is sane (its end
  `C30E` within `C12E`–`C30E`, on a record's boundary, noughts behind
  it); **otherwise** (`0x0C273`, the battery off) **its RAM test
  `0x0FC49` writes and reads back every word of `C000`–`CA21` and
  leaves it nought**, and the cold set-up follows. **One more path
  zeroes it**: `0x2CFF5` (bank B, behind a check against a table at
  `0x0C82`; *what asks for it not traced* — a tester's re-initialisation,
  perhaps VCDS's coding) empties the fault list and marks `89` bit 6,
  and the pass at `0x2D6CA` then calls `0x066E6`, which zeroes
  `C000`–`C595` and `C59C`–`CA21` (`0x0C29A`) and runs the cold set-up.
  **VCDS's 05 and the clearing over CAN do neither** (*How the fault
  memory is cleared*). **The window `C700`–`C77F`** lies inside the RAM
  the start-up keeps, where 032 (`C824`–`C82C`) is kept across key
  cycles too, and **no instruction of the original names any address
  of it** — direct, long-indexed, as an index's base or as a 16-bit
  immediate, in every bank and the common area (`window_named`; `C500`–
  `C5F2` gives 883 hits, so the sweep sees what is there; `C5F2` is
  named once, as a loop's bound at `0x2521D`). Two records of ten
  bytes, `C700` and `C710`, and the mark at `C720`; **every other byte
  of the window must stay nought**, the mark `00` or `A5`, each record's
  first byte `00` or `6A`: **anything else is foreign** — then the
  boot reports FALLBACK, never writes there (the running engine's mark
  included) and refuses every request, so the code never overwrites
  what something else of the ECU might keep there.
- **A record**: `6A`, the compatibility (two bytes), its generation
  (1–255, never 0), the kind (1 SAVE, 2 RESTORE), the four (noughts for
  RESTORE), its CRC-8 over the nine. **The compatibility** is the first
  two bytes of the SHA-256 of `aqyecu tel6`, the wrapper's meaning (1),
  the table of the rows of 1,480 rpm and the four maps' 48 cells in the
  firing order (`m59tel.compat_of`), written into the image beside its
  release (`TEL6_DATA`, `0x06CC8`–`0x06CCA`): an image with other maps
  reads every record made under these as not whole. **A whole record**
  holds all of that, a SAVE's four within the limits, a RESTORE's
  noughts. At the boot: no record whole and none begun — IMAGE; **a
  record begun (`6A`) and not whole — FALLBACK**; both whole, of one
  generation or 128 apart — FALLBACK; else the newer (the generation
  ahead by 1 to 127, mod 256): a SAVE gives SAVED and its four, a
  RESTORE IMAGE. Nothing of a record not whole is ever read as four
  bytes.
- **A SAVE or RESTORE is committed** into the record that is not the
  newer (the first if none), with the next generation (255 → 1): its
  first byte nought, the other nine, **its first byte `6A` last**; then
  the window is evaluated again and **only if the new record is the
  newer and says what was asked** is the request accepted (else its
  first byte back to nought, refused). From FALLBACK both records are
  first put out of use and the new one is generation 1. Broken off
  after any write, the next boot finds the state before or the state
  after, never a third: a RESTORE broken off leaves the SAVE before it
  in force, a SAVE broken off after a RESTORE leaves IMAGE.
- **The status's timing**: before the start **every 16th burst** (160
  ms) **and once after a request, the boot and a change of the lock**.
  **A status is due** (one byte, `E8AD`) when bank 8 says so, and when
  the pair's chain — bank 5's part behind the clearing, run once a
  burst right behind 0x6B0 and 0x6B1 — has just sent burst 15's pair:
  the status of every 16 goes on burst 0. **A status due is sent
  once**: from patch A's way out, at the wait's first turn in a window
  of its own — 10 to 20 counts of 256 µs after the send routine's call,
  behind the ECU's own frames and 2.5 ms ahead of 0x6B0 and 0x6B1, so
  that the three are not asked for in one burst; **and where a burst
  has no such window** — the loop's own work behind the call (seven
  routines of banks 9, 6 and A through `0x14483`–`0x14495`, three more
  to `0x145BA`; *not timed*) still
  running at 20 counts — **by that burst's chain, right behind the
  pair**. **The car's loop by 0x6B0's own clock** (page 0's time in
  the pass; release 1's 60 s with the engine stopped, 1,256 frames of
  bursts 0, 4, 8 and 12): **on burst 0, the status's, the pair went as
  the count turned to 20 in 341 of 341** (8.70–9.02 ms into the pass),
  on bursts 8 and 12 alike (338, 346); **on burst 4 never** (231 of 231
  at 9.66–9.98 ms: that burst's work runs past it). The wait is
  turning on burst 0 when the pair falls due, and any turn of it in the
  2.5 ms before is the window; how early it begins is *not shown*, and
  the status does not hang on it. What bank 8 sets due in a burst's
  chain waits for the next burst, whichever it is — on burst 4 behind
  the pair. With the engine running **on burst 8 of 16** from the
  dispatcher's jump into bank 8, between the pairs. Object 13 is set up
  by this code (the ECU's own set-up clears it); if the running
  engine's set-up clears it, it is set up again with its data as they
  stood when they are a whole format 6 status, else left alone and
  nothing sent (**`…-tel8` from release 6 takes it back as FALLBACK
  instead**, the audit's A017.1: left alone, a TEMP's or a SAVED's
  changed byte is still what this image's wrapper reads — *The idle's
  bytes trimmed by the ECU*, *What the audit changed again*).
- **Where it is**: bank 5, the clearing's 208 bytes grown to **343 at
  `0x17DD8`–`0x17F2E`** (its way out and the request's first byte now
  into bank 8; 209 bytes of the bank stay erased; release 1: 326), and
  patch A's way out (two bytes at `0x1791D`) turned to the status's
  window behind it; **a trampoline of 29 bytes at `0x06CD0`** in the common area's
  erased flash, which calls bank 8 as `0x066E6` calls bank 3; **bank 8,
  1,605 bytes at `0x22900`–`0x22F44`** (erased in the original from
  `0x2286C`; 4,283 stay erased); **the dispatcher's jump into bank 8**
  (`0x0230E`, `E7 EF 9C` → `E7 42 C8`: to `run`, which ends in the jump
  it stood for); bank 7, **the wrapper's 108 bytes at
  `0x1FE5C`–`0x1FEC7`** (312 stay erased) and the loop's call to it
  (`0x1F0A2`, as `…-tel5`'s); **the table of the rows of 1,480 rpm** at
  `0x0BED0` as `…-tel5`'s; **the compatibility and the release, three
  bytes at `0x06CC8`**. Message object 13 sends, object 15's RAM (never
  valid) holds the request's copy, object 10's spare bytes `E8AA`–`E8AE`
  the notes (ours, the quiet count, a byte nothing writes — release 1's
  burst of the status sent last —, a status due, a frame come). Bank 8
  keeps `F2`, `F4` and `F5` on the stack.

```
17EAB FEAB  B1 01 F7           LDB F7,#01
17EAE FEAE  20 02              SJMP 17EB2
17EB0 FEB0  11 F7              CLRB F7
17EB2 FEB2  C7 01 AE E8 F7     STB F7,E8AE[00]
17EB7 FEB7  B3 01 D0 E8 F7     LDB F7,E8D0[00]
17EBC FEBC  37 F7 2C           JBC F7,7,17EEB
17EBF FEBF  B3 01 AD E8 F7     LDB F7,E8AD[00]
17EC4 FEC4  99 00 F7           CMPB F7,#00
17EC7 FEC7  DF 0D              JE 17ED6
17EC9 FEC9  C7 01 AD E8 00     STB 00,E8AD[00]
17ECE FECE  B1 E6 F7           LDB F7,#E6
17ED1 FED1  C7 01 D1 E8 F7     STB F7,E8D1[00]
17ED6 FED6  B3 01 DE D0 F7     LDB F7,D0DE[00]
17EDB FEDB  71 0F F7           ANDB F7,#0F
17EDE FEDE  99 0F F7           CMPB F7,#0F
17EE1 FEE1  D7 08              JNE 17EEB
17EE3 FEE3  B1 01 F7           LDB F7,#01
17EE6 FEE6  C7 01 AD E8 F7     STB F7,E8AD[00]
17EEB FEEB  EF E2 6D           LCALL 06CD0
17EEE FEEE  E7 F0 69           LJMP 068E1
17EF1 FEF1  B3 01 D0 E8 F7     LDB F7,E8D0[00]
17EF6 FEF6  3F F7 08           JBS F7,7,17F01
17EF9 FEF9  C7 01 AE E8 00     STB 00,E8AE[00]
17EFE FEFE  EF CF 6D           LCALL 06CD0
17F01 FF01  B3 01 AD E8 F7     LDB F7,E8AD[00]
17F06 FF06  99 00 F7           CMPB F7,#00
17F09 FF09  DF 21              JE 17F2C
17F0B FF0B  A3 01 9A 1F F0     LD F0,1F9A[00]
17F10 FF10  7B 01 A7 E8 F1     SUBB F1,E8A7[00]
17F15 FF15  99 0A F1           CMPB F1,#0A
17F18 FF18  D3 12              JNC 17F2C
17F1A FF1A  99 14 F1           CMPB F1,#14
17F1D FF1D  DB 0D              JC 17F2C
17F1F FF1F  C7 01 AD E8 00     STB 00,E8AD[00]
17F24 FF24  B1 E6 F7           LDB F7,#E6
17F27 FF27  C7 01 D1 E8 F7     STB F7,E8D1[00]
17F2C FF2C  E7 B2 69           LJMP 068E1

06CD0 6CD0  B3 01 41 E0 F6     LDB F6,E041[00]
06CD5 6CD5  C8 F6              PUSH F6
06CD7 6CD7  71 F0 F6           ANDB F6,#F0
06CDA 6CDA  91 08 F6           ORB F6,#08
06CDD 6CDD  C7 01 40 E0 F6     STB F6,E040[00]
06CE2 6CE2  EF 1B 7C           LCALL 0E900
06CE5 6CE5  CC F6              POP F6
06CE7 6CE7  C7 01 40 E0 F6     STB F6,E040[00]
06CEC 6CEC  F0                 RET

1FE5C FE5C  B3 01 D7 E8 F1     LDB F1,E8D7[00]
1FE61 FE61  71 F3 F1           ANDB F1,#F3
1FE64 FE64  99 61 F1           CMPB F1,#61
1FE67 FE67  DF 05              JE 1FE6E
1FE69 FE69  99 62 F1           CMPB F1,#62
1FE6C FE6C  D7 20              JNE 1FE8E
1FE6E FE6E  B3 F9 D9 E8 F1     LDB F1,E8D9[F8]
1FE73 FE73  99 7C F1           CMPB F1,#7C
1FE76 FE76  D3 16              JNC 1FE8E
1FE78 FE78  99 8D F1           CMPB F1,#8D
1FE7B FE7B  DB 11              JC 1FE8E
1FE7D FE7D  B0 A4 F0           LDB F0,A4
1FE80 FE80  99 25 F0           CMPB F0,#25
1FE83 FE83  DB 09              JC 1FE8E
1FE85 FE85  99 1A F0           CMPB F0,#1A
1FE88 FE88  DB 07              JC 1FE91
1FE8A FE8A  B0 F1 1D           LDB 1D,F1
1FE8D FE8D  F0                 RET
1FE8E FE8E  E7 3B 3E           LJMP 03CCC
1FE91 FE91  A1 D0 BE E0        LD E0,#BED0
1FE95 FE95  A1 E0 00 1A        LD 1A,#00E0
1FE99 FE99  EF 30 3E           LCALL 03CCC
1FE9C FE9C  B0 F1 E3           LDB E3,F1
1FE9F FE9F  11 E2              CLRB E2
1FEA1 FEA1  AC F0 E4           LDBZE E4,F0
1FEA4 FEA4  69 19 00 E4        SUB E4,#0019
1FEA8 FEA8  A1 0C 00 E6        LD E6,#000C
1FEAC FEAC  68 E2 1C           SUB 1C,E2
1FEAF FEAF  D3 0A              JNC 1FEBB
1FEB1 FEB1  6C E4 1C           MULU 1C,E4
1FEB4 FEB4  8C E6 1C           DIVU 1C,E6
1FEB7 FEB7  64 E2 1C           ADD 1C,E2
1FEBA FEBA  F0                 RET
1FEBB FEBB  03 1C              NEG 1C
1FEBD FEBD  6C E4 1C           MULU 1C,E4
1FEC0 FEC0  8C E6 1C           DIVU 1C,E6
1FEC3 FEC3  48 1C E2 1C        SUB 1C,E2,1C
1FEC7 FEC7  F0                 RET
```

  Bank 8's 489 instructions are printed by `python m59tel.py` and held
  byte for byte by `test_m59tel.py`; its parts, by where they begin:
  `0x22900` the entry from the trampoline (to the boot while object 13
  is not valid — the ECU's set-up clears it at every reset — else to
  every burst), `0x2290F` **the boot** (object 13 set up and written
  once: the window read, `OURS` set only when nothing in it is foreign,
  the ECU's own reset log read for the lock), `0x229C9` every burst
  (the mark, the quiet count, the lock bit), `0x22A49` **a request** (its
  eight bytes copied to object 15, then judged), `0x22B53` **the running
  engine's pass** (`run`: the lock bit once, the mark, the status on
  burst 8; then the jump to `0xC000` it stands for), `0x22C03` **the
  records' evaluation**, `0x22D9A` **the commit** (the write, then the
  evaluation again), `0x22E9E` the status written whole, `0x22F2B` the
  CRC-8.

- **The host**: `tools/ecufuel.py` tells the format by the status and
  answers each in its own way. On format 6: listens (the four by
  cylinder, the source, the lock, the release, the display's number);
  `--set C=V ×4 --confirm`, `--save C=V ×4 --confirm --persistent`,
  `--restore --confirm --persistent` — **SAVE and RESTORE need
  `--persistent` besides `--confirm`**, nothing is sent while 0x6B2
  says locked, with an engine speed on 0x280, or with the four outside
  the limits; a set the display cannot show (a byte more than
  four steps from B's since the converter's 6.0; to its 5.0 a byte not
  128, 130 … 140) needs `--unshown`. **Accepted only on two fresh statuses alike
  after the request, carrying its number, not refused, the source the
  operation gives, the release heard before and the four sent**; else
  refused, not taken in, no answer or unknown, as it is, never retried.
  A SET says whether a SAVED four come back at the next key-on, a
  RESTORE that it changes every later start. `--expect image|fallback`
  or `--expect temp|saved C=V ×4` listening alone. **It writes to the
  bus, so it is run on the owner's word, each time** (CLAUDE.md).
  `tools/ecuframe.py` reads both formats (`status_of`): with format 6 a
  status heard after the start is read and shown — the display and the
  log may use it — **but the four a run used are still only those of
  two statuses alike before a witnessed start** (`selection()`; the
  lock, the refused bit and the number may change between them), and
  **a status after the start that says other four, another source or
  another release** (a reset of the ECU while running drops a SET; a
  release changed is a rewrite) **unsettles the run**; **a status whose
  CRC is not whole is no evidence either way** — it neither settles a
  run nor bears out a later start, and the report counts it (the
  audit's A015.3).
  `cylfuel.py stops` refuses a capture whose status is of the other
  format than its recipe's. A capture from this image keeps 0x6B2
  (`|6B0|6B1|6B2`).
- **What the desk checked** (`python m59tel.py --image ORIGINAL`, its
  last part, 44 checks, 39 without the image in `test_m59tel.py`;
  `python cylfuel.py code --image ORIGINAL --recipe
  cyl2860-adv8-swing6-throttle-gate-wot4-tel6 --against
  cyl2860-adv8-swing6-throttle-gate-wot4-tel4`): **the brief's six
  frames, byte for byte, from the code itself** on the interpreter
  (boot on the image `60 2A 82 88 86 80 00 D0`, SAVE A `62 … 09 B8`, A
  locked `66 … 09 CD`, the next boot `66 … 00 F2` then `62 … 00 87`
  after 2 s, TEMP F `61 2A 82 80 82 80 0A 22`); **the status's cadence,
  the loop run pass by pass and every turn of its wait in the order of
  its time** (`Ecu6.cycle`; release 2's six checks): 100 passes with the
  wait turning ahead of the pair — the boot's status in the first
  pass's window, then one on each burst 0, six of them, each at 10
  counts, none behind the pair, none twice; the same with no window
  ahead of the pair — each by its burst's chain, behind the pair; the
  two kinds of pass mixed; a request's answer at the next burst, once;
  the window's ends (nothing at 9 counts, sent at 10 and at 19, nothing
  by the wait's turns behind the pair); nothing kept from one status to
  the next but the byte that says one is due; CRC-8 by the code's own
  routine `F4`; TEMP lasting to the key and the SAVED four back; RESTORE
  while TEMP masks a SAVE; the image's own four saved, told by its
  source; four kinds of frame dropped, the number processed last
  re-answered, **31 refusals** (the four, the source and the records
  untouched); the limits' ends taken; the lock through the crank, the
  mark's 200 bursts, an ECU-logged reset (25, the watchdog) and the
  init's own log; the running hook (the lock once, the CRC sealed again,
  `F2`–`F7` and the stack as they came, burst 8 of 16, object 13 set up
  again after a bus-off and left alone when its data are not whole);
  **a foreign window** (FALLBACK, every request refused, nothing written,
  the mark included); **every one of a SAVE record's 80 bits changed**
  (FALLBACK, never the record, never IMAGE); another calibration's
  record; generations equal, 128 apart and across every wrap; **124
  cuts, after every write of a SAVE and a RESTORE from five starting
  windows: each next boot the state before or after**; the write order
  (11 writes, `6A` last) and every byte written (the window, objects 9
  to 13 and 15, object 10's spare bytes, the latch — nothing of the
  ECU's own); `CLRFAULT` clearing as before and leaving the selection;
  `…-tel4`'s clearing and patch A standing in this; each opcode in the
  ECU's own code; the places erased, the hook's bytes; **the window
  named by no instruction of the original**. **The wrapper on the ECU's
  own lookup, all 65,536 engine speeds and loads in each of fifteen
  states** — no state; IMAGE with the image's own four and with others;
  TEMP with its own and with others; SAVED; the range's ends; SAVED
  locked; TEMP refused, of another release, with its CRC one off;
  FALLBACK with four others; `…-tel5`'s status active; a byte at 141 and
  at 123 — **against `cylfuel.ecu_lookup` on the maps with those rows,
  and against `cyl2860-…-tel4` itself or with the four written into its
  maps' rows: every one held.**
- **The build**: **release 2, SHA-256 `bc6e786f…09e2`**
  (`bc6e786f5d9e75bbba36d2564566b33ec21dc22861e238fbe261bd5beb6209e2`),
  built from the owner's original in the session's scratchpad,
  `m59img.py verify` OK; its compatibility `75 D5` (release 1's: the
  maps are the same, so a record made under either is the other's),
  release 2. Against
  `cyl2860-…-tel4` (`8f975bc1…4f33`) it differs in 2,101 bytes: the
  hook's 2, the compatibility and release 3, the trampoline 29, the
  table 48, patch A's 2, bank 5's 271, the wrapper's 108, the call's 2,
  bank 8's 1,602 and 34 of the balance block (170 of its 257 now used).
  **Against release 1** (`8a09da68…ef0af`,
  `8a09da68be7e45e235c023d4c366e57f3a44a17b1b433fee9d343629a49ef0af`,
  written 20/12 evening, built again from the original at `bd204f0` and
  the same) **in 124**: bank 5's part from `0x17EB7` (116), patch A's
  jump (1), the release (1) and 6 of the balance block; bank 8, the
  trampoline, the wrapper and the hook are release 1's byte for byte.
  The bytes are fixed in `m59img.py` (`TELEMETRY6_CODE`; the table and
  `TEL6_DATA` from the recipe's maps and its `save`) and held to
  `m59tel.py`'s (`tel6()`) and to this listing by `test_m59tel.py`.
  `ecu/tel_releases.json` keeps each release's recipe, the commit it was
  built at and its image's SHA-256, a superseded release with what
  superseded it. **The rollback is `cyl2860-…-tel4`**, written as every
  image is.
- **Not checked, and not known** (*written before release 2 ran; since
  20–21/12 night the car has shown it*: the status 160 ms apart before
  the start and with the engine running, IMAGE at the first key-on, SET,
  SAVE and RESTORE taken and read back, a SAVE kept over key cycles, four
  drives and nothing filed — `98`–`101`, *On the car* above; what follows
  stands as it was written): **release 2 had not run in the car;
  of release 1 the car had shown the loop before the start alone**
  (60 s of it, 20/12 evening: 0x6B0 and 0x6B1 at their rates and times,
  so the chain's call of bank 8 through the trampoline came back 6,000
  times and no reset fell in it) — **no request, no record, no status
  read, and the engine was not started on it.** **That the RAM keeps the
  window from one key cycle to the next**
  rests on the start-up's own keeping of it and on 032 kept in the same
  RAM; what of the ECU might use the window through a pointer the sweep
  cannot see is *not known* — **the first key-on after the write must say
  IMAGE** (a clean window), and FALLBACK there says something else uses
  it; a SAVE is shown kept only by a key-on with nothing sent
  (`ecufuel.py --expect saved …`), overnight. A write of the flash
  resets 032 (CLAUDE.md, *the ECU write session*); whether it zeroes
  the window as well is *not known* — a `…-tel6` image of the same maps
  would read a record kept across it as its own, one of other maps as
  FALLBACK (RESTORE first, if a SAVE should not outlive a write). **A
  reset the ECU does not log** (none was found that it does not), with
  the ignition on and the engine still, unlocks after 2 s like a key-on:
  no key-off is seen by the ECU's code (*not found*). A bus-off in the
  loop before the start re-runs its set-up, and a TEMP is lost with it
  (IMAGE or SAVED again, said by the status). **The brief's independent
  authorisation** is, here, the owner's word at the car for each request
  and `--confirm` (and `--persistent`), and on the ECU's side the lock,
  the limits and the CRC — no gesture on the car itself asks for a write.
  That the 82527 sends from object 13 while the running pass writes its
  data is the datasheet's (the pass writes only on burst 8, the send
  asked for behind it).
- **How sure** (*reasoned*): **that the engine starts and runs as on
  `…-tel4` with nothing sent and nothing saved: about nineteen in
  twenty** — new on the running engine's path are the wrapper's first
  instructions (run at every input) and bank 8's `run` on every pass
  (run on the desk with the registers and the stack kept); **that
  release 2's status comes before the start, 160 ms apart: about nine
  in ten** — the loop is now run in its own order with and without the
  window, and what is left is what no desk shows: no status of this
  code has yet been seen on a bus, object 13 has never sent in the car;
  **that a request is taken and read back: about nine in ten** of
  that, as `…-tel5`'s;
  **that a SAVE is still there the next morning: about five in six** —
  the window is RAM the start-up keeps and nothing of the ECU's names,
  but its use by something else is ruled out on the car alone (the
  first key-on's IMAGE). `cyl2860-…-tel4` goes back in the same way if
  anything is seen.

#### Release 1: two statuses after the key — found on the car 20/12/2026 evening, put right the same night

**What the car showed** (the laptop's session, `7cfe82b`; the capture
`2026-12-20_usbcheck-gnd-tel6_unfiltered` of the `raw-captures`
release): release 1 written at 21:37 (`write SUCCEEDED`, the sum
matched); at about 22:05, the ignition on and the engine stopped, 60 s
of the bus — 5,260 frames of 0x6B0 and 4,104 of 0x6B1, 5 ms behind
0x280 as on `…-tel4`, no gap, **and not one 0x6B2**; `ecufuel.py
--expect image`, listening, heard none either. The capture's first line
is a 0x6B0: **the ignition was on before it began.**

**Why** (read at the desk the same night, *the owner's* word: look at
it and put it right). Bank 5's part kept, in `E8AC`, the burst of the
status it sent last, so as to send once in a window the wait passes
many times, and sent the status of every 16 only on burst 0 **and**
with that burst other than the one kept. The burst counter runs 0 to
15: **after the first status sent on burst 0 the byte held 0 at every
burst 0 that followed, and the rule never held again.** What went out
was the boot's status and the first burst 0's — within 160 ms of the
key — and then nothing until a request, which `ecufuel.py` does not
send with no 0x6B2 on the bus. A capture begun with the ignition on
holds none, as the car's did.

**Why the desk passed it.** `checks_tel6()` ran a burst's chain and
then one turn of the wait "in the window", with the pair already sent —
an order the loop does not have (the window is *ahead* of the pair) —
and never a second burst 0: the boot's status came, and no check asked
for the next. **Release 1's own image, built again from the original
(`8a09da68…ef0af`, the car's), on the desk's loop as it is now run —
every turn of the wait, 100 passes — sends two statuses with the wait
turning ahead of the pair and none at all without**; release 2's sends
seven either way. The engine's own part (`run`, burst 8 of 16) has no
such note and was right: sending the status with the engine running
too — *the owner's* first guess that night — is not what broke it.

**What release 2 changes**: nothing is kept from one status to the
next. A status is due or it is not (*The status's timing*, above); the
chain behind burst 15's pair says so once in 16, and the one due is
sent once, in the window or behind the next pair. `E8AC` is written by
nothing. **And the window is no longer the only way out**: where a
burst leaves none ahead of the pair — burst 4's by the capture above,
burst 0's not, as far as 0x6B0's clock shows — release 1 would have
sent nothing, the boot's status included, and release 2 sends behind
the pair, three frames together (the audit's brief asks for no
three-frame burst; this is the case where the other choice is no
status, and the adapter, with two receive buffers, may lose the third:
canfuel's [`docs/firmware/timing.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/timing.md)).

### The front probe at every conversion — `…-tel7`: built 21/12/2026 at the desk, written the same day

**Asked by the owner** (21/12/2026: "start on C15" —
`docs/proposals.md`'s C15 until then, *the front probe latched once a
stroke in the ECU's frame*; its use is `tools/probecyl.py`'s, the
mixture by cylinder from the probe's ripple, which reads 0x6B0's page 2
today: one sample in 40 ms, 3.75 an engine cycle at the idle).

- **Where the code reads the probe, and how often.** The A/D converter
  is run by one routine, `0x01C77`, entered from the timer (it moves
  its own next time on by 1,000 counts, `ADD EA,#03E8`: **every
  millisecond** — *reasoned*, a count taken as a microsecond; the car
  will say it, below). Each
  run converts the air mass meter (command `18`, to `0180`) and **one
  entry of a table of thirty** at `0x05A2`–`0x0619` — four bytes an
  entry, the converter's command and where the result goes — through
  the pointer in register `2C`, turned back at the table's end
  (`0x01D21`). **The front probe's cell `C816` is the destination of
  entries 1, 11 and 21 and of no other** (the rear probe's `C817` of 6,
  16 and 26): the ECU converts the front probe **once in ten runs, 100
  times a second**, tied to its timer and not to the crank. The
  results of the two probes are scaled on the way (`0x01D46`–`0x01D66`:
  less `037B`, times `03C2`), every other entry's top byte is stored
  as it comes.

  ```
  01CF8  LD F2,[2C]+          ; the entry's command
  01D03  STB F2,1FAC[00]      ; start the conversion
  01D1E  LD F2,[2C]+          ; where its result goes
  01D21  CMP 2C,#0618 / JNC 01D2E / LD 2C,#05A2    ; the table's end
  01D2E  CMP F2,#C816 / JE 01D46  ...              ; the probes: scaled
  01D66  STB F6,[F2]          ; the result, into its cell
  ```
- **Why not "once a stroke".** C15 asked whether the segment's routine
  could keep the probe at each stroke. It could, but a byte latched at
  the stroke is the conversion before it, up to 10 ms old and of no
  known age, and at the idle a stroke is 37 ms: four bytes a cycle.
  **Every conversion is more, and costs less**: 100 a second are 15 an
  engine cycle at the idle and 2 at 6,000 rpm, the stroke each belongs
  to is the mark's (`cylscan.py`) as for every other frame, and nothing
  of the segment's timing is touched.
- **The design.** A third frame, **0x6B3**, from **message object 14**
  (`E8E0`; of the fifteen, the original's own code names it in bank 9
  alone, the other program's 18 instructions at `0x2491B`–`0x2499B`,
  and its set-up leaves it not valid). `…-tel6`'s code stays byte for
  byte; **the dispatcher's jump into bank 8 (`0x0230E`) is turned from
  `…-tel6`'s `run` to 199 bytes behind bank 8's part (`0x23000`), which
  end in a jump to that `run`**. At every pass of the running engine —
  every 10 ms, the pass that sends 0x6B0 — they
  1. set the object up if the ECU's own set-up has cleared it (0x6B3,
     eight bytes, to send; valid last);
  2. hold it (`FB`: the controller sends nothing of it half moved),
     move its data bytes 2–5 down to 1–4 and put **`C816` into byte 6**
     — the ring is the object's own data, no RAM is taken;
  3. **on the pass of every burst 2 of four** (`D0DE`, the same pass
     that sends 0x6B0's page 2, and never burst 8 of 16, 0x6B2's own):
     the burst counter into b0, the scan's place with the cylinder
     counter into b7, and the frame is asked for (`E6`); on every other
     pass the hold is let go with nothing asked (`F7`). A burst counter
     that has not stepped since the frame before asks for none.
  Only `F7` is used, and it is put back: the ring saves `F6` and `F7`
  on the stack and restores them before `run`, which keeps the pair
  itself — `F2`–`F7` and the stack leave as they came.
- **The frame, 0x6B3** — once in 40 ms, the engine running:

  | byte | what |
  |---|---|
  | b0 | the burst counter `D0DE`, the whole byte — **which counts 0 to 15** (*measured*, `102`, `103`: 2, 6, 10 and 14 alone), so it is 0x6B0's b0 again, one count in sixteen bursts |
  | b1–b6 | the front probe `C816` at the last six passes, **the oldest first**, b6 this pass's; `m59tel.scaled("front", …)` V as on page 2 |
  | b7 | bits 7–2: the A/D scan's place, the entry converted next, 0–29 (`(2C − 05A2) / 4`); bits 1–0: the cylinder counter `3E` |

  **Two samples are shared by one frame and the next** (b1, b2 are the
  frame before's b5, b6): a frame the adapter loses costs two passes
  and not six, and the shared bytes say whether a pass came twice or
  was skipped. **The place dates the last sample**: the probe's entries
  are 1, 11 and 21, so at place 2, 12 or 22 it was converted within the
  millisecond and at 1, 11 or 21 nine runs earlier
  (`m59tel.probe_age`); a pass that keeps one place is locked to the
  scan. `tools/ecuframe.py --probe` reads it: the frames that follow
  each other, the samples a second, the place and the age, and b6
  against page 2 of the same burst.
- **The listing** (`m59tel.listing_tel7()`):

  ```
  0230E  E7 42 C8 -> E7 EF CC     LJMP 0EB53 -> LJMP 0F000

  23000 F000  C8 F6              PUSH F6
  23002 F002  B3 01 E0 E8 F7     LDB F7,E8E0[00]
  23007 F007  3F F7 32           JBS F7,7,2303C
  2300A F00A  B1 D6 F7           LDB F7,#D6
  2300D F00D  C7 01 E2 E8 F7     STB F7,E8E2[00]
  23012 F012  B1 60 F7           LDB F7,#60
  23015 F015  C7 01 E3 E8 F7     STB F7,E8E3[00]
  2301A F01A  C7 01 E4 E8 00     STB 00,E8E4[00]
  2301F F01F  C7 01 E5 E8 00     STB 00,E8E5[00]
  23024 F024  B1 88 F7           LDB F7,#88
  23027 F027  C7 01 E6 E8 F7     STB F7,E8E6[00]
  2302C F02C  B1 55 F7           LDB F7,#55
  2302F F02F  C7 01 E1 E8 F7     STB F7,E8E1[00]
  23034 F034  B1 95 F7           LDB F7,#95
  23037 F037  C7 01 E0 E8 F7     STB F7,E8E0[00]
  2303C F03C  B1 FB F7           LDB F7,#FB
  2303F F03F  C7 01 E1 E8 F7     STB F7,E8E1[00]
  23044 F044  B3 01 E9 E8 F7     LDB F7,E8E9[00]
  23049 F049  C7 01 E8 E8 F7     STB F7,E8E8[00]
  2304E F04E  B3 01 EA E8 F7     LDB F7,E8EA[00]
  23053 F053  C7 01 E9 E8 F7     STB F7,E8E9[00]
  23058 F058  B3 01 EB E8 F7     LDB F7,E8EB[00]
  2305D F05D  C7 01 EA E8 F7     STB F7,E8EA[00]
  23062 F062  B3 01 EC E8 F7     LDB F7,E8EC[00]
  23067 F067  C7 01 EB E8 F7     STB F7,E8EB[00]
  2306C F06C  B3 01 ED E8 F7     LDB F7,E8ED[00]
  23071 F071  C7 01 EC E8 F7     STB F7,E8EC[00]
  23076 F076  B3 01 16 C8 F7     LDB F7,C816[00]
  2307B F07B  C7 01 ED E8 F7     STB F7,E8ED[00]
  23080 F080  B3 01 DE D0 F7     LDB F7,D0DE[00]
  23085 F085  9B 01 E7 E8 F7     CMPB F7,E8E7[00]
  2308A F08A  DF 2E              JE 230BA
  2308C F08C  71 03 F7           ANDB F7,#03
  2308F F08F  99 02 F7           CMPB F7,#02
  23092 F092  D7 26              JNE 230BA
  23094 F094  B3 01 DE D0 F7     LDB F7,D0DE[00]
  23099 F099  C7 01 E7 E8 F7     STB F7,E8E7[00]
  2309E F09E  B0 2C F7           LDB F7,2C
  230A1 F0A1  79 A2 F7           SUBB F7,#A2
  230A4 F0A4  71 FC F7           ANDB F7,#FC
  230A7 F0A7  90 3E F7           ORB F7,3E
  230AA F0AA  C7 01 EE E8 F7     STB F7,E8EE[00]
  230AF F0AF  B1 E6 F7           LDB F7,#E6
  230B2 F0B2  C7 01 E1 E8 F7     STB F7,E8E1[00]
  230B7 F0B7  E7 08 00           LJMP 230C2
  230BA F0BA  B1 F7 F7           LDB F7,#F7
  230BD F0BD  C7 01 E1 E8 F7     STB F7,E8E1[00]
  230C2 F0C2  CC F6              POP F6
  230C4 F0C4  E7 8C FA           LJMP 22B53
  ```
- **Checked at the desk** (`m59tel.checks_tel7()`, on the interpreter
  that runs `…-tel6`'s checks; `test_m59tel.py`, `test_cylfuel.py`):
  the image is `…-tel6`'s byte for byte but the jump's two bytes and
  the 199; object 14 found not valid is set up and held, a pass that
  sends nothing keeps the probe and lets go; **every other write of a
  pass is `…-tel6`'s own, in its order** (the lock, the seal, the mark,
  the status on burst 8 of 16); twenty passes ask for a frame on bursts
  2, 6, 10 and 14 with b0–b7 as above and the two shared samples; a
  burst counter standing still asks for none; the object cleared is set
  up again with its six as they stood; on the original: the 199 bytes'
  place erased, the table's thirty entries with `C816` at 1, 11 and 21
  alone, the scan's own bytes at the table's end, object 14 named by
  bank 9 alone.
- **The build**: recipe **`cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7`**,
  **release 3** (`cylfuel.py recipe … --save 3 --probe`; `"probe":
  true` in `cyl_recipes.json`, `TELEMETRY7_CODE` in `m59img.py`), on
  `fuel34b-…-wot4-air-tel4` — `wot4`'s spark with the intake-air map's
  row at 5,000 rpm (*The spark by the intake air*) — with cyl2860's
  four maps: **SHA-256 `d4e431f1…85d9`**
  (`d4e431f1562ec5cd3116720b605d5ca9d707d2b8f7ae3ea267dbeca4f1a585d9`),
  built from the owner's original in the session's scratchpad,
  `m59img.py verify` OK. **Against release 2** (`bc6e786f…09e2`) it
  differs in 272 bytes: the jump's 2, the release (1), the intake-air
  map's 6 cells, the ring's 199 and 64 of the balance block. Its
  compatibility is release 2's `75 D5` (the maps are the same): a
  record saved under release 2 reads whole under this one. **The
  rollback is release 2**, written as every image is.
- **Read on the car** (21/12/2026, written about 11:00–11:30 over
  release 2; `102`, `103`): **the kept RAM did not outlive the write**
  — 0x6B2 said IMAGE before the first start, and set B was saved again
  over CAN. **0x6B3 came from the first pass of the running engine**,
  **94–95 samples a second of the 100 converted** (the adapter's catch:
  a frame following the one before in 90–91 %, its two shared samples
  never apart, two passes lost with every frame lost), **its last sample
  page 2's front probe** of the same burst in 99.7 % (`102`) and 95.9 %
  (`103`). (Read the same day as 104–106 samples a second and 68 %
  following: b0 was taken for an eight-bit count where `D0DE` counts 0
  to 15, so every turn of it — one frame in four — was read as a break
  and gave two passes twice. `ecuframe.probe_ring()` numbers the passes
  by the count modulo 16 and the adapter's clock; corrected 21/12.) **At the idle the pass is locked to the scan**:
  the front probe is entries 1, 11 and 21, so the place read modulo ten
  is its phase — 5 in 81 % of `102`'s idle frames (the probe 3 ms old in
  72 %), 4 and 5 in 88 % of `103`'s. **Above 3,000 rpm it is not**
  (`103`: the place spread over all ten, 17 % at most): the pass comes
  at another moment of the scan each time, so some passes repeat a
  conversion and some skip one, and the samples are dated one by one by
  the place each frame carries. (Read 21/12 first as "three places, not
  locked", the probe's three entries missed; corrected the same day.) The catch of 0x6B0 at the idle as before (92–102 %
  a minute), some 7–10 points lower above 3,000 rpm than `101`'s.
  **The intake-air row** (*The spark by the intake air*): the spark at
  the pulls is the main map's sum less its steps, within a step in 98 %
  (`engine-health/refuted.md` D21, *Release 3 read*).
- **What was not known before the car, and what the car said**
  (21/12, `102`, `103`). *That the scan runs every millisecond and the
  pass every ten of them*: **held at the idle** — the place modulo ten
  one value or two neighbours, each pass a new conversion, the probe 2
  ms old at the pass on `103`'s warm stop and 3 ms on `102`'s cold one
  — **and not above 3,000 rpm** (*Read on the car*). *Whether the
  adapter takes 25 more frames a second*: it takes nine in ten of
  them, the catch of 0x6B0 unchanged at the idle. *That object 14 is
  free on the car*: the frame comes, nothing else changed.
- **What the ring is worth — read 21/12 at the desk** (was
  `docs/proposals.md`'s F7; `tools/probecyl.py`, `tools/ecuframe.py
  --lambda`; `docs/engine-health/evidence.md` S1, *The probe at every
  conversion*):
  - **the ripple once a cycle is page 2's own, at half its error**:
    `103`'s warm stop 71.9 mV at −62.7° on the ring for 70.4 at −62.9
    on page 2 (standard error 0.4 for 0.9 mV), `102`'s cold stop 50.9
    at −56.9 for 51.8 at −56.6 — the ring dated by page 2's frame of
    the same burst, which 0x6B3 follows by a millisecond, so that
    `probecyl.GAIN`, fitted on page 2, holds for both. **The
    calibration stays on page 2** (every capture with 0x6B0 has it,
    two have the ring), the ring printed beside it;
  - **the ripple is the probe's turn**: with the cycle's own mean of
    the probe under 0.185 V or over 0.61 V — the plateaux, half the
    time — the first harmonic is 24 mV; in the turn's middle third
    (0.335–0.485 V, the threshold in it) 183 mV, most of the probe's
    swing. What a stop's figure in millivolts measures is mostly **how
    much of the time the probe stood in its turn**;
  - **the second harmonic is the first one's distortion, not a pair
    against the other**: 20 to 32 mV on either side of the threshold,
    at twice the first's angle below it (−21°) and against it above
    (+171°) — the sign of the curve's bend — and 2 mV left of the two
    over the whole swing;
  - **the lambda controller's hold, read to a pass**: the jump down 11
    ms after the probe's conversion reads rich, the jump up 101 ms
    after it reads lean (*The lambda controller*, *The rear loop and
    the bias*).

### The idle's bytes trimmed by the ECU — `…-tel8`: release 6 written 21/12/2026, read on `104`–`114`

**Asked by the owner** (21/12/2026: `docs/proposals.md`'s C18 taken up
before C17 and before C14's evening — the spark series left cylinder 3
where it was, `docs/engine-health/refuted.md` C37, and the fuel moves
it; **and, the same day, his own shape for it: the ECU learns by
itself, all the time, keeps what it learnt in its retained RAM and
reports the four in force on 0x6B2 as it does today; the requests over
CAN stay, so that the learning can be switched off over CAN; the
converter is thought through after**). **Built the same evening, on
his word** (*Built*, below): the request the converter's gesture will
send fixes the image's four, the reach is 4 steps, a SET is taken with
the engine running too (`docs/proposals.md`'s C16, in the same image),
**and the auditor sees it when it is finished, not before** (his; C18
had asked for the design first). **The auditor's review of it, A016,
said no-go the same night, and the image was built again as release 5
with its four findings answered** (*What the audit changed*, below;
`docs/engine-health/audit-responses.md`, A016) — release 4 was never
written. **His review of release 5, A017, held the write once more**
— an object the ECU's own set-up clears after a bus-off, together with
a status that is not whole, left the engine fed by a changed byte with
nothing said on 0x6B2 — **and the image was built again as release 6**
(*What the audit changed again*, below; `audit-responses.md`, A017);
release 5 was never written either. **Release 6 was cleared by the
audit's A018 for a controlled first write and written the same night**
(21/12/2026, over release 3). `python cylfuel.py trim` replays
its rule over the captures, and every figure of *What the replay says*
is that tool's.

**From release 11 its centre and its step are others** (*Release 11 — what was
found by driving, in the maps*): the image's own four 131 / 127 / 136 / 134,
two steps at once from 0.9 of a unit; what stands below is release 6's to 10's.

**Read on the car** (*measured*, `104`–`114`, 21–22/12;
`docs/engine-health/evidence.md` S1, *The trim on the car*):
- **It boots IMAGE, release 6, B, and it trims**: eleven steps of one
  byte up and one down in 41 minutes of a warm standing stop (`108`), to
  129 / 134 / 138 / 127, none past four from B, the sum 528 at each; the
  ECU's roughness of the four from 0.8–0.9 apart to 0.06–0.4. **3 stood
  at its reach for the last 15½ minutes.**
- **The learnt four came back** after the ignition off and after every
  SET, until a RESTORE forgot them.
- **SET, FIX and RESTORE on the stopped engine, SET at the standing idle
  with the engine running: every one accepted**, the number one up each
  time; the trim still while a SET held. No FALLBACK, no status lost.
- **What a pass costs, on the bus**: the burst's period at the idle a
  mean of 10.63 ms, 95 in a thousand of 13 ms and over, as on release 3
  (10.59; 95); round the eleven steps the longest burst a median of 13
  ms and 20 at most, against 18 and 22 half way between steps. *Not
  measured*: the interrupt's stack, a loss of power in a step, a status
  with its CRC broken — no fault came to read them on.

**What it is.** The four idle bytes of *A factor for each cylinder* are
fixed for a start, and what they answer moves: two stops on one set
stand ±3 points of level apart, and cylinder 2 sinks 4 to 8 points
through a warm stop (`docs/engine-health/evidence.md` S1). The ECU has each
cylinder's roughness at every evaluation. **At a warm standing idle the
running engine's pass sums it, and every 256 evaluations moves one step
of fuel from the smoothest cylinder to the roughest** — inside limits,
the four's sum kept, the four in force on 0x6B2 after every step.

**The signal** (*measured*: `cylfuel.py trim --signal` on `97`–`101`
and `103`, 26 pieces of five minutes of six warm stops on four sets of
bytes). The signed words `CBF0`–`CBF6` (*The misfire code's cells*;
0x6B0 carries them) sum to nought over the four in every piece, and **a
cylinder's mean is its level with the sign turned**: level by the
camshaft's mark = **−9.9 × its mean roughness** + an offset of the
cylinder's own — 1 +0.6, 3 −1.0, 4 +1.8, 2 −1.3 points — a piece ±1.0
point off its line. **Four cylinders level by the ECU stand within 2
points of level by the mark**, less than two stops on one set differ
by. Which of the two is nearer the engine is *not known*: the mark's
levels are rebuilt from 0x280's engine speed, the ECU's roughness from
its own tooth times.

**The rule** (`cylfuel.trim_step`, `trim_replay`; the figures are
`TRIM_…` in `cylfuel.py`):

| | | why this |
| --- | --- | --- |
| a window | 256 evaluations of each cylinder — 256 batches, 39 s at 780 rpm | at 64 the replay makes five times the steps (473 for 89) for a spread of 3.8 points for 4.0: it chases the noise; at 512 (52 steps, 4.5) a short stop is over first — `103`'s eight minutes 7.4 for 4.0 |
| a step | +1 on the roughest cylinder's byte, −1 on the smoothest's, one a window at most | **the four idle bytes' sum never moves**: at the idle's own cells the lambda loop and 032 see the fuel they saw. Between the cells, low speeds and light loads, each cylinder's map is read and floored by itself, and the sum fed stands from three counts under to one over, of some 528 (0.6 % at most; the audit's E06.1, every legal four over the blend) |
| the dead band | the two 0.3 units of roughness apart (1,229 in the sums' unit: a count is a 16th of a unit, 256 of them) | a step moves the two 0.34 to 0.43 towards each other (the fit's slopes): one made at the band's edge leaves them inside it, one made on noise is taken back |
| the reach | 4 steps either side of the image's own four — **all four held to it at every step and at the boot** (`near`), the two that do not move as well, and the four together the image's four together | 3.1 % of a cylinder's fuel: what the trim may hide is bounded, and a byte that stands at its reach says so on 0x6B2 |
| the range | 124–140 a byte | a request's own (*The idle's four bytes saved*), and the wrapper's. **It ends cylinder 3's way up before the reach does**: from set B's 138 it has two steps to 140 |
| one evaluation | counts for 8 units at most, either way (a count of 1 to 255, 128 for none) | a freak value (+128 at a start) is not a window's mean; the misfires counted at the idle read 4 to 7 and pass whole; 256 counts never wrap a sum's word |
| settling | the first 32 batches (5 s) of a standing idle are not summed | the governor's catch after a stop; *not in the replay* |

**From release 13 the window, the dead band, the step and the reach are others** —
64 evaluations, 0.5 of a unit, one to three steps by how far apart the two stand,
6 steps either side (`m59tel.RULE_13`; *Release 13*, below). The table is the rule
of releases 6 to 12, release 11's step of two beside it (*Release 11*);
`m59tel.trim_rule(RELEASE)` gives each image's own, and the tools take it by the
release 0x6B2 says.

- **When an evaluation is summed** (*When it learns*, below, has the
  cells and why these): a new batch (`CBAD` stepped), the lambda loop
  closed, the crank wheel's band learnt, the ECU's own misfire
  detection counting, the car standing, the engine at 1,200 rpm at
  most — **at any coolant** (the owner, 21/12: no warm-engine
  condition). **Otherwise the sums wait** — they are not cleared: short
  stops add up to a window, and the 32 batches of settling start anew.
- **Where it runs**: behind bank 8's `run`, which the dispatcher
  enters on every pass of the running engine (*The idle's four bytes
  saved*, *Where it is*). A step is written as a record first and into
  object 13 after — the four and the CRC in one pass, object 13 held
  invalid while they change, the status due at once. **The wrapper's
  test of the source widens by one** (it takes the four from object 13
  for the ECU's own source too, where `…-tel7` reads the image's);
  the factor's loop rewrites `048A`–`048D` from it on its next pass, a
  byte at a time, so for one pass two cylinders may stand a step apart
  from the set — one injection each (*reasoned*).

**The states — the owner's, 21/12: his shape, the requests kept, the
learning switched off over CAN**:

| what is kept | in force at the start | the trim |
| --- | --- | --- |
| nothing (after a write, the battery off) | the ECU's own: the image's four — **set B baked in** (128 / 128 / 138 / 134 on 1 / 2 / 3 / 4), so an emptied RAM starts level | runs, from them |
| the trim's own record | the ECU's own: its four, within the reach of the image's | runs, from them; **each step is committed as a SAVE is** (two records, generations, CRC, read back: *The idle's four bytes saved*) — the retained RAM is RAM, nothing wears |
| SET X (a request; **with the engine running too, standing at the idle**) | TEMP X for this key cycle | **off** — a fixed set for one run: the instrument (C14's sets, a stop held on B beside a trimmed one) |
| SAVE X (a request) | SAVED X at every start | **off** — today's meaning unchanged: **the switch that takes the learning out over CAN**, for good |
| FIX (a request, no bytes) | SAVED, the image's own four, at every start | **off** — back to B whatever was learnt: the converter's gesture |
| RESTORE (a request) | the ECU's own: the image's four | **on again**, what it had learnt forgotten |
| a record the code cannot vouch for | FALLBACK: the image's four | off, nothing written — as today |
| **a status the code cannot vouch for, the engine running** (release 5; **release 6: also when the ECU's own set-up has cleared the status's object, a bus-off**) | FALLBACK, locked, the image's four, from that pass to the key's end; the kept record as it was — **the next start reads it again** | off for the key cycle |

- **The switch over CAN** (his condition for keeping the requests):
  **off** is a SAVE — of B, of the four the trim stands on, of any four
  — or a FIX, and holds over every start; **off for one key cycle** is
  a SET; **on** is a RESTORE. From the laptop that is
  `tools/ecufuel.py` (`--save`, `--fix`, `--set`, `--restore`), on his
  word each time; before the start, the engine stopped — **and a SET
  with the engine running, standing at the idle** (`--set … --running`):
  the running engine judges that one request and refuses every other
  (*The requests with the engine running*, below).
  **The converter's gesture for it is in the car since 22/12/2026**
  (canfuel's 6.0: the brake three times, a FIX while the ECU trims, a
  RESTORE while it is saved off), **and what it sends the owner decided**
  (21/12): **FIX** —
  operation `64`, four noughts — **which saves the image's own four**:
  back to B whatever was learnt, the trim off. The learning is switched
  off when it is not trusted, and then what it learnt is not wanted
  either. The converter needs no four for it and reads none.
- **His first thought — the requests over CAN taken out, the ECU alone
  owning the four — he dropped the same day** on these grounds
  (*reasoned*):
  **program memory is not short** (bank 8 holds some 4,080 erased
  bytes — 4,283 beside `…-tel6`'s 1,605, less `…-tel7`'s 199 — bank 7
  312, bank 5 209); **most of that
  code is the records** (commit, generations, CRC, the boot's
  evaluation), which a trim that keeps its bytes needs whoever writes
  them; **a SAVE is the only way to take a trim out without a write of
  the flash**, and a SET the only way to run a fixed set — a stop held
  on B beside a trimmed one, and C14's evening; and it is code the car
  has run on `98`–`103`. It can be taken out in a later image once the
  trim has run for weeks; the other order cannot be undone at the car.
- **The factor's own code stays either way**: the 27 bytes and the
  wrapper are what give each cylinder a byte at all — the factory's
  path has one value for the cylinders of its mask (*A factor for each
  cylinder*).
- **0x6B2 as today** (his: the ECU sends it already, nothing changes on
  the wire): format 6, the four in force after every step, the CRC,
  the release — a new one, which tells a tool the image trims. **The
  source's two bits keep their four values, and say whether the trim
  runs**: 0, today's IMAGE, is *the ECU's own* — the image's four as
  the trim has moved them, the trim running; 1 TEMP and 2 SAVED a
  request's, the trim off; 3 FALLBACK, off. In the records that is
  today's two kinds: a SAVE's, and a RESTORE's with the four the trim
  has reached in it. **Two things follow, for the auditor's eye**: the
  wrapper takes object 13's four for source 0 as well (today it reads
  them for TEMP and SAVED alone; with nothing learnt they are the
  image's own, as now), and *source 0 carries the image's own four* —
  his contract's words (`docs/audit/engine-health/AQY-tel6-CylConfig.md`)
  — holds on this release only until the first step.
- **The converter's number** (his: thought through on the converter,
  after): CylConfig has a digit for an even byte from 128 to 140 and
  none for an odd one or one under 128 (canfuel's `frames.md`,
  *CylConfig*), and a trim that steps by one and takes from the
  smoothest stands on such bytes most of the time — the replay's sets
  end at 129 / 136 / 132 / 131 and the like. **So to the converter's
  5.0; from 6.0, in the car since 22/12/2026, each digit is the
  cylinder's step from B** (5555 is B) and every set the trim can reach
  has a number. The trim is not bent to the number: steps
  of one byte.

**What the replay says** (`python cylfuel.py trim CAPTURES --centre
1=128 3=138 4=134 2=128 [--carry]`: the six stops, each read as if on
B, held there and trimmed within 4 steps of it; **on the fit's line,
not the engine** — a step is taken to move its cylinder as the 37
stops of `cylinder-fuel.csv` say, at once):

| 26 pieces of five minutes | held on B | trimmed, each stop from B | trimmed, each stop from where the last ended |
| --- | --- | --- | --- |
| the four's spread, the highest level less the lowest, points | 8.5 | 4.0 | 4.1 |
| weak strokes a thousand | 2.8 | 2.6 | 2.6 |
| steps made, six stops, 142 minutes | — | 89 | 89 |

- **The levels' spread halves; the weak strokes do not move** — they
  follow each cylinder's own fuel (`cylfuel.py model`), and the trim
  only moves a step or two between cylinders that B already feeds.
  **What B bought is not bought again**: this is the last few points,
  on long stops.
- **It follows cylinder 2's fall**: on `97` 2 is given two steps by
  the stop's twentieth minute and four by its end (128 → 132), and
  stands at −1.4 % in minutes 20–25 where it was driven to −5.3 %.
- **From the factory's split it walks towards B by itself**
  (`cylfuel.py trim` on `100` alone, the reach counted from F's own
  bytes: 3 from 128 to 132, its reach, within the first five minutes,
  and from −9 % to −1 to −2.5 % by the mark after them).
- **Keeping the bytes from stop to stop neither gains nor loses** on
  these stops: 4.1 for 4.0. What a long stop ends on — 2 fed for its
  fall — is not what the next one starts on (`98`'s first five minutes
  6.2 points carried, 1.1 from B; `100`'s 3.8 carried, 8.7 from B).
  The short stops of a drive, where a kept trim would earn its keep,
  are not in the replay.

**What it would not do, and what it risks.**
- **It is the fuel's mask made to follow the fault** (C18's own
  words): a cylinder whose fault grows shows as a byte walking to its
  reach, so **the bytes are read after every capture as 3's level is
  now** — 0x6B2 carries each step with its time.
- **A cylinder that does not answer fuel is fed to its reach and no
  further**: 2's fall through `99`'s stop did not answer two steps
  (`evidence.md` S1); the replay's line says it does. The car will say
  which; a SAVE of B takes the trim out.
- **A fault that is not the mixture's** — a coil, an injector — reads
  rough and is fed four steps, 3 % of that cylinder's fuel at the
  idle's rows and nowhere else; the ECU's own misfire handling is not
  touched.
- **A leaking exhaust valve stays one** whatever the idle feels like
  (`docs/proposals.md`, *What no image can do*).
- **The seat is not in it**: the rule levels what the ECU measures.

**Decided by the owner, 21/12**: always learning, the learnt four kept
in the retained RAM; the requests kept, the learning switched off over
CAN; 0x6B2 as it is today; the converter after; **and, the same
evening**: the gesture's request fixes the image's four (FIX), the
reach is 4 steps, a SET is taken with the engine running in the same
image, the auditor sees it when it is finished, **no warm-engine
condition — the lambda loop closed is enough for him** — and his wish
to learn while crawling in a queue too, under 20 km/h (*When it
learns*: built for standing, the speed a byte of data).

#### Built — `cylb-adv8-swing6-throttle-gate-wot4-air-tel8`, release 6

`python cylfuel.py recipe cylb-adv8-swing6-throttle-gate-wot4-air-tel8
ORIG --from cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7 --idle 1=128
3=138 4=134 2=128 --save 6 --probe --trim --why ".." --write`
(`--trim-speed KMH`, `--trim-rpm RPM`, `--trim-coolant C` for other
limits than standing, 1,200 rpm, any coolant). **SHA-256
`5a8fdb09de692d6ccf32e1e256406f857f5af3a4b7ab4b8f9cb8f047fb7830f8`**,
`m59img.py verify` OK, built from the owner's original at the desk;
**written 21/12/2026** (the black cable, the checksum matched). Release 6 on 0x6B2's b1 (`tel_releases.json`): a tool
knows by it that the image trims (`tools/ecuframe.py`, `trims()`).
**Release 4** (`7fff1d4aabbc6fda392515919f13f31877d9da9000c72a7d49e3422262245afc`)
**and release 5** (`5c9daf899f32fd1c5fb161e092f9d3d41d407c51440b0bdd4a3341ca902d268c`),
both built the same evening, **were never written and are not to be**:
the audit's A016 and A017 (*What the audit changed*, *What the audit
changed again*, below); `tel_releases.json` keeps them, superseded.

- **What it is made of**: `…-air-tel7`'s spark, frames, clearing and
  ring (release 3), and **2,769 bytes from it** — set B at
  the idle's rows of the four maps (32: 128 / 138 / 134 / 128 on 1 / 3
  / 4 / 2, so that an emptied RAM starts where the saved set stood —
  the name's `cylb`), the wrapper (5 bytes of its 108), bank 8's part
  (1,772 bytes for 1,605, 1,520 of them other), the ring's last jump
  (1), the trim (1,182 new bytes at `0x23100`, 338 instructions), the
  compatibility, the release and the trim's three limits (6, at
  `0x06CC8`–`0x06CCD`) and the balance block (23). **Bank 5's part and
  the trampoline are release 3's byte for byte.** 6,689 bytes from the
  original. Left erased: 2,658 bytes of bank 8 behind the trim.
  **From release 5: 1,059 bytes** — 13 instructions in `run` for 11
  (four bytes more: bank 8's part behind them moved, 1,047 bytes
  other), the trim's eight calls into it (8), the release (1), the
  balance (3); the wrapper, the ring, the maps and the trim's own
  instructions are release 5's.
- **A record of release 3 is not read**: the compatibility binds the
  wrapper's meaning too (`SEMANTICS` 2), and a record now means
  another thing — the kind a RESTORE wrote empty carries the trim's
  four. The first key-on after the write reports IMAGE with the
  image's four (B) and the trim runs from them; the write empties the
  retained RAM anyway (*The front probe at every conversion*, *Read on
  the car*).
- **The wrapper** (`FUELSEL8_WRAP`, the length of `…-tel6`'s): `ANDB
  F1,#F3; CMPB F1,#63; JC image; CMPB F1,#60; JNC image` — object 13's
  four for the sources 0, 1 and 2 (the ECU's own, TEMP, SAVED), the
  image's maps for FALLBACK, for any other first byte and for a byte
  out of 124–140, as before. Run at the desk on the built image, the
  ECU's own lookup, every engine speed and load, 19 states
  (`cylfuel.py code --image ORIG --recipe …-tel8`: all as the maps
  with the four the state should give, 8½ minutes).
- **Bank 8's part** (`TEL8_SEL`; `m59tel.build_sel` inside `tel8()`):
  every burst before the start clears the window's count and the
  settling; **a RESTORE writes a record of the trim's kind with the
  image's own four** (`own4` reads them from the maps: each
  cylinder's pointer at `BE02`, the idle's cell behind its head); **FIX** (`64`, four noughts) is a
  SAVE of those four; the boot takes a record of the trim's kind as
  the ECU's own **only while its four are the trim's to have written**
  (`near`: each 124–140 and within 4 steps of the image's, the four
  together the image's four together — else FALLBACK; a SAVE's four
  keep a request's limits); **every seal of the status is preceded by a
  check of the one before** (`sound`, below); a request is eight
  received bytes or none; **`run` takes object 13 back, in the pass
  that finds it cleared, whatever its data** (release 6, *What the
  audit changed again*); `run` ends in `LJMP 23100`.
- **The trim's part** (`TEL8_TRIM`, `m59tel.build_trim`), each pass of
  the running engine: object 12 polled for a request (*The requests
  with the engine running*); the conditions (*When it learns*); the
  four roughness words `CBF0`–`CBF6` summed; at 256 the roughest and
  the smoothest found — of equals the first in the firing order — and,
  1,229 apart, **the status first held to its CRC** (`sound`) **and the
  four with the step in them held to the limits, all four** (`near`), a
  step: **`commit`, bank 8's own routine that a SAVE uses, writes the
  record first** (the other slot, the generation one up, the CRC, read
  back), then object 13's four from the record, the CRC sealed, the
  status due. A commit that does not read back leaves the four as they
  were. It saves `F0`, `F2`, `F4` and `F6` on the stack and gives them
  back.
- **A status the code cannot vouch for** (`sound`, 46 bytes at the
  trim's end; the audit's A016.2): the status in object 13 is the one
  copy of the four the wrapper feeds by, and its CRC is its only
  witness. **The code holds the CRC to the seven bytes before it ever
  seals them again** — before a step, before the lock bit goes in
  (before the start and at the running engine's first pass), before a
  request's verdict — **and at every send with the engine running**
  (the status's burst, one pass in 16: every 160 ms). One that fails is
  not repaired: **the status becomes FALLBACK, locked, the image's own
  four, the release from the image, the number 0, sealed** — the
  wrapper reads the maps from that pass on, the trim is off for the
  key cycle, **nothing is written to the kept window**, and the next
  start reads the last whole record as any start does. Before the
  start a request is still judged after it (a SET takes its own four);
  a broken status is never the base of a record. **Nor is an object
  the controller has lost a way past it** (release 6; the audit's
  A017.1): the ECU's own set-up after a bus-off (`0x163D4`) writes
  `55` to control 0 of objects 9 to 15 and leaves their data, and the
  wrapper reads those data whether the object is valid or not — so
  `run` holds the status to its CRC there too and sets the object up
  again at once, with the status as it stood or with the fault's.
- **Where its figures are kept** — eleven bytes at the end of the kept
  window, `C770`–`C77A` (`WORK`): **the four sums as words at
  `C770`–`C776`, even addresses**, the window's count at `C778`, the
  batch seen last at `C779`, the settling at `C77A`. They are RAM the
  boot already owns and reads (*The idle's four bytes saved*), behind
  the two records (`C700`, `C710`) and the mark
  (`C720`); **the boot's test of a foreign window leaves these eleven
  out and holds every other byte to nought as before**, the burst
  before the start clears the count and the settling (a window begins
  at the start, settled first; what a battery-kept RAM held in the
  sums is cleared with the window's first evaluation), and in a window
  found foreign they are never written. **Nothing of the trim's is in
  the CAN controller any more** — release 4 kept the sums in the
  request's copy at `E8F7`–`E8FE`, words at odd addresses, and the
  count, the batch and the settling in `E8AC`, `E8F3` and `E8F4`
  (the audit's A016.1 and A016.3); `E8F2`, which `…-tel6`'s part keeps
  in object 15 and the car has run on since release 1, is as it was. **A
  request no longer ends a window**: the sums are not its copy.

#### What the audit changed — release 5 (A016, 21/12/2026 night)

The auditor's review of release 4 (`docs/audit/engine-health/A016-tel8.md`)
ended in **no-go** on four findings; each was run again here on the
project's own interpreter and the built images before anything was
changed (`docs/engine-health/audit-responses.md`, A016: all four
accepted). What release 5 does about each:

| | release 4 | release 5 |
| --- | --- | --- |
| **A016.1** words at odd addresses | the four sums as words at `E8F7`, `E8F9`, `E8FB`, `E8FD`: 16 `LD`/`ST` the processor's manual does not promise | the sums at `C770`–`C776`; **no word instruction of ours names an odd address** (`m59tel.odd_words`), `m96asm.Asm` refuses to assemble one and `Cpu` stops at one (`OddWord`) — every desk check of every image runs under it, so none of `…-tel` to `…-tel7` ever had one; nor has the factory's code (a read of the whole image: 2,633 word instructions on a named address, none odd) |
| **A016.2** a changed status stepped on and kept | a step read the four from the live status, wrote the two that moved, sealed and saved — a flipped bit in a byte became a whole record of the ECU's own, outside the reach, for every later start | `sound` before every seal and at every send; `near` on all four before a step and on a record of the ECU's own four at the boot (above) |
| **A016.3** counters in an invalid object's arbitration bytes | the batch seen last and the settling in `E8F3`, `E8F4` — bytes that carry extended-identifier bits, which the 82527 is described as clearing in an object of the standard format | all of the trim's cells in the kept window (above); not settled here either way what the controller does with those bits, and no longer asked |
| **A016.4** the requests | a frame of any length taken as a request; a SET taken at any speed with the engine running; the release left to the host | **a request is eight received bytes** (the object's configuration `8x`, as the factory's own table sets its eight-byte objects: *What the image says*), before the start and running; **a SET with the engine running only standing at the idle** (the trim's own limits of road speed and engine speed, the same three bytes), else refused; `tools/ecufuel.py --release N` sends nothing to another release and holds `--expect` to it |

- **What it cost**: 104 bytes of bank 8's part and 208 of the trim (two
  routines of 178 and 46 bytes at its end, `near` and `sound`, which
  bank 8's part calls there: it has no room before the ring), a status
  burst's pass of 322 instructions for 72 (*What a pass costs*).
- **What it does not settle** — the review's own list, and it stands:
  the instruction timing is an estimate, nothing of this has run on
  the processor, and the 82527's behaviour is taken from the factory's
  own use of it. **The first capture is read for a step seen** (below,
  *Reading its captures*): a status that stays on B says the image
  boots, not that the trim runs.

#### What the audit changed again — release 6 (A017, 21/12/2026 late night)

The review of release 5 (`docs/audit/engine-health/A017-tel8.md`) found
A016's four reproductions passing on it and **held the write on one
path** — run again here on the built image before anything was changed
(`docs/engine-health/audit-responses.md`, A017: accepted):

- **What release 5 did** (A017.1). With the engine running, `run` set
  object 13 up again after the ECU's own set-up had cleared it **only
  when its data were a whole format 6 status**, and otherwise left the
  object alone — `…-tel6`'s rule, from when the wrapper took the four
  only for a request's sources. The periodic check of the CRC (`sound`)
  stands behind that test, so it never ran; the trim skips an object
  that is not valid; **and the wrapper in bank 7 asks neither**: it
  read the source and a byte in range and fed by them. A bus-off's
  set-up and one changed bit of the status together — from set B, bit 3
  of cylinder 3's byte: 138 read as 130 — **fed the engine that byte to
  the key's end, and 0x6B2 was never sent again**. On the built image:
  each of the status's 64 bits with the object cleared, 64 of 64 silent
  from the ECU's own four, a TEMP and a SAVED alike, a changed four fed
  in 14, 32 and 32 of them; the kept records untouched and the next
  boot right, as the review says.
- **What release 6 does.** `run` **takes the object back in the pass
  that finds it cleared, whatever its data**: the status held to its
  CRC (`sound`) — whole: set up again as it stood, the ECU's own four,
  a TEMP or a SAVED, the trim going on; **not whole: the fault's state
  first** (FALLBACK, locked, the image's own four, the release, the
  number 0, sealed) — or, where the first byte is no format 6 status
  at all, the fault's state by `fault`, `sound` entered past its test.
  Then the object is set up and valid, and the status goes out on its
  next burst. **From that pass on the wrapper feeds by the maps**, the
  trim is off for the run, nothing is written to the kept window, and the
  next start reads the last whole record. What is left is bounded, not
  nought (*reasoned*): a lookup that comes between the controller's
  set-up and the next `run`, one pass of some 10 ms, still reads the
  byte as it stands; and a byte changed in a **valid** object stands to
  the next send, 160 ms, as in release 5. **The wrapper is not changed**: a
  test of the object's validity there would act one pass sooner at the
  most, on every lookup of every cylinder for good, where a changed
  byte in a valid object is caught at the next send anyway (160 ms;
  *A status the code cannot vouch for*).
- **What it cost**: four bytes of bank 8's part (13 instructions in
  `run` for 11; 20 bytes left before the ring), no byte of the trim's
  (one label); a pass that takes the object back runs 342 to 357
  instructions, once after a bus-off (*What a pass costs*). The plain
  pass, the status's burst and a step are release 5's to the
  instruction.
- **What it does not reach**: `…-tel6` and `…-tel7` — **release 3, in
  the car** — keep the old rule: an object lost with a changed byte is
  left alone there, and under TEMP or SAVED the wrapper goes on reading
  the status (on the built release 3: a changed four fed in 24 of the
  64 bits, 0x6B2 silent; on its own source, IMAGE, the wrapper reads
  the maps and nothing is fed wrong). It takes two faults at once — a
  bus-off and a changed bit in the CAN controller's RAM — is bounded by
  the wrapper's range (124–140) and ends with the key; a status silent
  with the engine running is what a tool now says (`tools/ecuframe.py`;
  *Reading its captures*). And the review's list stands: nothing of
  this has run on the processor.

#### When it learns — standing, to 1,200 rpm, any coolant; the limits are data

```
22C85 EC85  E7 78 04           LJMP 23100

23226 F226  B3 01 D0 E8 F7     LDB F7,E8D0[00]
2322B F22B  37 F7 74           JBC F7,7,232A2
2322E F22E  B3 01 D7 E8 F7     LDB F7,E8D7[00]
23233 F233  71 F7 F7           ANDB F7,#F7
23236 F236  99 64 F7           CMPB F7,#64
23239 F239  D7 67              JNE 232A2
2323B F23B  B3 01 AA E8 F7     LDB F7,E8AA[00]
23240 F240  99 5A F7           CMPB F7,#5A
23243 F243  D7 5D              JNE 232A2
23245 F245  B3 01 AD CB F7     LDB F7,CBAD[00]
2324A F24A  71 38 F7           ANDB F7,#38
2324D F24D  9B 01 79 C7 F7     CMPB F7,C779[00]
23252 F252  DF 4E              JE 232A2
23254 F254  C7 01 79 C7 F7     STB F7,C779[00]
23259 F259  B3 01 04 C8 F7     LDB F7,C804[00]
2325E F25E  32 F7 44           JBC F7,2,232A5
23261 F261  B3 01 12 C0 F7     LDB F7,C012[00]
23266 F266  30 F7 3C           JBC F7,0,232A5
23269 F269  B3 01 F8 CB F7     LDB F7,CBF8[00]
2326E F26E  3F F7 34           JBS F7,7,232A5
23271 F271  B0 A4 F7           LDB F7,A4
23274 F274  9B 01 CC 6C F7     CMPB F7,6CCC[00]
23279 F279  D9 2A              JH 232A5
2327B F27B  B3 01 33 D2 F7     LDB F7,D233[00]
23280 F280  9B 01 CB 6C F7     CMPB F7,6CCB[00]
23285 F285  D9 1E              JH 232A5
23287 F287  B0 9B F7           LDB F7,9B
2328A F28A  9B 01 CD 6C F7     CMPB F7,6CCD[00]
2328F F28F  D3 14              JNC 232A5
23291 F291  B3 01 7A C7 F7     LDB F7,C77A[00]
23296 F296  99 20 F7           CMPB F7,#20
23299 F299  DB 11              JC 232AC
2329B F29B  17 F7              INCB F7
2329D F29D  C7 01 7A C7 F7     STB F7,C77A[00]
232A2 F2A2  E7 0E 02           LJMP 234B3
232A5 F2A5  C7 01 7A C7 00     STB 00,C77A[00]
232AA F2AA  27 F6              SJMP 232A2
```

- **In the code's order**: object 13 set up; the status the ECU's own
  and locked (`64` with the refused bit masked — never under a SET, a
  SAVE or FALLBACK); the boot's key in `E8AA`; **a new batch** (`CBAD`
  and `38` against `C779`); then, each failing one sending the settling
  back to nought: **the front loop closed** (`C804` bit 2: 030.1's
  last digit, VCDS's handler at `0x2DA95`); **the crank wheel's band 1
  learnt** (`C012` bit 0: kept over key cycles, lost by a write and a
  clearing); **the misfire detection counting** (`CBF8` bit 7 clear:
  the ECU's own word that the roughness is one it would judge by);
  **the engine speed** (register `A4`, 40 rpm a unit) at `0x06CCC`'s
  byte at most; **the road speed** (`D233`, 1.28 km/h a unit: VCDS's
  handler at `0x2DA43` shows it with factor `80` of type 7) at
  `0x06CCB`'s at most; **the coolant** (register `9B`) at `0x06CCD`'s at
  least. Then 32 batches of settling, then the sums.
- **The three limits are bytes of the recipe, not code**
  (`"trim": {"speed": 0, "rpm": 1200, "coolant": null}` →
  `00 1E 00`): another speed, engine speed or coolant is a recipe
  built again, no instruction moved. 1,200 rpm holds the cold idle
  (the idle-speed curve: 950 rpm at 0 °C, 1,170 at −30) and stays
  under the maps' row of 1,480 rpm, from which the idle's byte no
  longer acts (`trim_data` refuses 1,480 and more).
- **`D233` nought is the factory's own word for standing**: four of
  its diagnoses run only at a closed throttle with `D233` zero (*The
  altitude factor*, *Who else reads it*) — the trim asks the same.
- **Why the engine need not be warm** (the owner, 21/12: "the lambda
  loop running is enough") — *measured* on `94`–`103`, the roughness
  by state: from a coolant of about 65 °C the four's pattern is the
  warm one; below it the only closed-loop minute in the captures
  (`98`, 30–50 °C, 0.8 min) has cylinder 4 the rougher, and **every
  cold stretch in them was driven straight after a write, the crank
  wheel's band not learnt** — which the trim waits for anyway. What a
  cold idle teaches is bounded by the reach and trimmed back warm;
  *not measured* on a cold engine with the band learnt.
- **Why the band's bit stays**: with the band not learnt the roughness
  carries an offset between the pairs — 1 and 4 against 2 and 3 — of
  0.27 to 0.73 units (`94`–`103`), up to twice the dead band: a trim
  on it would move fuel between cylinders for the crank wheel's teeth.
- **Why standing, and not the crawl of a queue yet** (his wish: to
  1,200 rpm under 20 km/h) — *measured* on the same captures, creeping
  (above nought, under 20 km/h) against standing in the same capture:
  **cylinder 2 reads 0.43 units smoother and 1 and 4 some 0.2 rougher
  (+0.19 / +0.06 / +0.15 / −0.43 on 1 / 3 / 4 / 2), whatever the
  bytes, the same sign in 7 captures of 8** — more than the dead band,
  so a trim that summed the crawl would feed 1 and 4 from 2 for the
  driveline's sake; the ECU's own detection counts only 65 to 96 % of
  the time there; and it is six minutes of data in all. **A queue is
  covered all the same**: the sums wait through the crawl and every
  standing stretch adds to the window. *His to decide before the
  write*: `--trim-speed 20` builds the other image (15 units, 19.2
  km/h).

#### The trim's target — a cylinder's own: release 8 built 22/12/2026, the base of releases 7 and 9

**Asked by the owner** (22/12/2026 night: the trim takes fuel off
cylinder 3 and its weak strokes rise — shift the learning without
losing what the trim catches on 2 and 4; `docs/proposals.md`'s C31,
taken up the same night and built straight into release 7). **Why the
rule that runs takes from 3** (`docs/engine-health/evidence.md` S1, *Why
the trim takes from 3*): on set B cylinder 3 is the calmest of the
four by the mean roughness, the rule levels the means, and with the
means level 1 and 3 still carry two to four times 4's weak strokes —
the mean does not show a cylinder's tail.

**The rule is as it was; what it levels is each cylinder's mean
roughness less a target of that cylinder's own.** At a window's end,
before the roughest and the smoothest are found, a word of the image
is added to each cylinder's sum: **1,229 for cylinders 1 and 3 — 0.3
units of mean roughness, the dead band's own figure — and nought for 2
and 4**. The two then read 0.3 units rougher than they are, and are
fed until their means stand 0.3 units under the others'. The dead
band, the reach of four steps, the range 124–140, the four's sum and
every condition are release 6's.

**In the ECU** — the one call at the window's end turned from `sound`
to `t_goal`, and `t_goal` behind everything else of the trim, so that
not a byte before it moves (`m59tel.py`, `target()`;
`listing_target()`):

```
233A2 F3A2  EF F9 01           LCALL 2359E

2359E F59E  A3 01 70 C7 F2     LD F2,C770[00]
235A3 F5A3  A3 01 C0 6C F6     LD F6,6CC0[00]
235A8 F5A8  64 F6 F2           ADD F2,F6
235AB F5AB  D3 04              JNC 235B1
235AD F5AD  A1 FF FF F2        LD F2,#FFFF
235B1 F5B1  C3 01 70 C7 F2     ST F2,C770[00]
235B6 F5B6  A3 01 72 C7 F2     LD F2,C772[00]
235BB F5BB  A3 01 C2 6C F6     LD F6,6CC2[00]
235C0 F5C0  64 F6 F2           ADD F2,F6
235C3 F5C3  D3 04              JNC 235C9
235C5 F5C5  A1 FF FF F2        LD F2,#FFFF
235C9 F5C9  C3 01 72 C7 F2     ST F2,C772[00]
235CE F5CE  A3 01 74 C7 F2     LD F2,C774[00]
235D3 F5D3  A3 01 C4 6C F6     LD F6,6CC4[00]
235D8 F5D8  64 F6 F2           ADD F2,F6
235DB F5DB  D3 04              JNC 235E1
235DD F5DD  A1 FF FF F2        LD F2,#FFFF
235E1 F5E1  C3 01 74 C7 F2     ST F2,C774[00]
235E6 F5E6  A3 01 76 C7 F2     LD F2,C776[00]
235EB F5EB  A3 01 C6 6C F6     LD F6,6CC6[00]
235F0 F5F0  64 F6 F2           ADD F2,F6
235F3 F5F3  D3 04              JNC 235F9
235F5 F5F5  A1 FF FF F2        LD F2,#FFFF
235F9 F5F9  C3 01 76 C7 F2     ST F2,C776[00]
235FE F5FE  E7 6F FF           LJMP 23570
```

Each sum is held at `FFFF`: a window's 256 counts alone reach 65,280
at the most, and with a target on top a cylinder at the count's top
for a whole window — one that does not fire — would wrap round to the
smoothest and be starved. It then goes on into `sound`, whose answer
is the caller's, as if the call had been to it. **The four words are
data, at `0x06CC0`–`0x06CC7`** — the firing order, an even address
under the release's bytes (`m59tel.target_data`: the cylinder with the
lowest target gets the most, the highest nought; targets more than
1.0 unit apart are refused). `C770`–`C776` hold the sums with the
targets in them from a window's end until the next window clears them.

**What it leaves alone**: the roughness the ECU makes and sends (202,
0x6B0's four words, the display's page 3 — where **1 and 3 then rest
about 0.3 under 2 and 4, by design**), 0x6B2 and every request, the
records and their compatibility, the wrapper and the maps. **What a
pass costs**: nothing but at a window's end, once in 256 evaluations
of four (39 s at 780 rpm) — 21 instructions more in that pass.

**Replayed** (`cylfuel.py trim CAPTURE... --centre 1=128 2=128 3=138
4=134 [--target 1=-0.3 3=-0.3]`; `97`–`99`, `101`, `103`, `107`–`109`,
`114`: nine warm stops, 35 pieces of five minutes, the fit's line as
the plant), weak strokes a thousand of each cylinder's own, 1 / 2 / 3 /
4: **5.3 / 1.7 / 2.5 / 2.2 held on B, 4.2 / 1.7 / 3.5 / 1.7 by release
6's rule, 3.5 / 2.2 / 2.8 / 2.1 with the target**; the four's weak
strokes 2.9, 2.7 and 2.6 a thousand, the spread of the four's levels
6.4, 3.8 and 5.5 points — the levels are left further apart on
purpose, the weak strokes nearer. (The tool reads `108`, a stop the
ECU trimmed, as if it had been held on the four its 0x6B2 began with;
the replay the proposal stood on put each evaluation back to B first
and gave 5.8 / 1.4 / 2.0 / 2.5, 4.2 / 1.7 / 3.4 / 1.7 and 3.5 / 2.1 /
2.7 / 2.2 — `docs/engine-health/evidence.md` S1, *Why the trim takes from
3*.)

```
python cylfuel.py trim CAPTURE... --centre 1=128 2=128 3=138 4=134 --target 1=-0.3 3=-0.3
python cylfuel.py recipe NEW original.bin --from BASE --save RELEASE --probe --trim --trim-target 1=-0.3 3=-0.3 --why "..." --write
python m59tel.py --image original.bin     # the listing and every desk check, the target's last
```

`--trim-target C=UNITS` stands beside `--trim`; a recipe made from one
with targets keeps to `--trim-target`, and the same maps with other
targets are a recipe of their own. **A recipe without it is the trim
as it was, byte for byte** — `…-air-tel8`, release 6, builds to its
hash as before.

**At the desk** (`m59tel.checks_target`, on the interpreter against
`Trim8` with `start`; `test_m59tel.py`, `Target`): the code read back
as written, one byte of the trim other and 99 behind it, bank 8's
part, the ring and the rest of `…-tel8` as they were; **with every
target nought it is the trim without one** — 1,568 evaluations of
random roughness on both images, the four, the status and the whole
kept window alike after every one — and all 82 checks `…-tel8`
stands (`checks_all_tel8`, with the original image) pass on its code
so; four cylinders level and targets of −0.3
for 1 and 3: the first of the two gains a step from the first of the
others, and with 1 and 3 0.3 units under 2 and 4 nothing moves; the
dead band on a target alone (a word of 1,228 moves nothing, 1,229
does); a sum held at `FFFF` with the cylinder still the roughest;
3,072 random evaluations with four unlike targets, the four and the
sums as `Trim8` has them after every one, F0–F7 and the stack as they
came; the places erased in the original.

**Built — `cylb-adv8-swing6-throttle-gate-wot4-air-target-tel8`,
release 8**: release 6 (`…-air-tel8`) with the target, 1 and 3 at
−0.3. **SHA-256
`7afbdac2c09be59d77e93bcd5ce9841fce5d3c4e05b7d032952d2c8a3e89108a`**,
`m59img.py verify` OK, built from the owner's original at the desk.
**142 bytes from release 6**: the call (1), `t_goal` (90 of its 99;
nine are the erased flash's `FF`), the targets (8), the release (1),
the balance (42). **Never written by itself**: it is the base
release 7 stands on (*The table brought to the main map*) — numbered
after it because release 7 was named first — and the way back from
release 7's spark table that keeps the target.

**Read on the car, in release 7** (`115`, 22/12 night, a warm stop of
26½ minutes; `docs/engine-health/evidence.md` S1, *The trim with its
target*): from the fifth minute the ECU's mean roughness stood at −0.13
/ +0.16 / −0.15 / +0.14 of a unit on 1 / 2 / 3 / 4 — **1 and 3 0.28 to
0.30 under 2 and 4, the target met** — in eighteen steps, the four's sum
528 throughout.

#### The requests with the engine running — a SET alone, standing at the idle (C16)

Each pass polls object 12, the clearing's, as the loop before the start
does (set up again if the controller dropped it; `E8A9`, the clearing's
count, not touched). A frame that is not a request's (`F`) — the
clearing's `C` included: **nothing is cleared with the engine running**
— is taken off and dropped. **A frame that was not received as eight
data bytes is no request** (the object's configuration byte, `E8C6`,
must read `8x`: release 5, the audit's A016.4 — the 82527 leaves the
bytes past a shorter frame's length as they stood, so a frame of seven
could have borrowed its eighth from the request before; the same test
stands in the loop before the start). A request with the number 0, a
wrong CRC or the number processed last is dropped unanswered, as before
the start; one overtaken by another frame while it was copied is
dropped. **A SET whose four are each 124–140, with the car standing and
the engine at the trim's speed at most** (`D233` and register `A4`
against the limits' first two bytes: 0 and 1,200 rpm) **becomes TEMP,
locked, in that pass** — the trim off for the key cycle; **a SET
otherwise, and every other operation, is refused** (the refused bit,
its number): SAVE, FIX and RESTORE stay the stopped engine's. **No
request touches the trim's window**: its sums are not the request's
copy any more.

- **What it is for**: the sets alternated inside one stop (C14's
  evening in a quarter of the time: no key cycle between two sets, the
  engine's state the same), and a stop held on B beside a trimmed one
  — both made standing.
- **Why standing at the idle only** (release 5; the audit's A016.4
  asked whether it should be, *reasoned* and **the owner's to
  overturn**): the four act only at the idle's rows, under 1,480 rpm,
  so a SET taken at speed changes nothing until the next stop and then
  all at once, unseen; every use it was built for is a standing one;
  and a frame on the bus that a tool did not mean is refused through
  most of a drive. The limits are the trim's own two bytes: an image
  built with `--trim-speed 20` takes a SET in a crawl too. **It does
  not wait for the lambda loop, the band or the coolant** — a SET is a
  fixed set for an instrument, wanted on a cold engine as well.
- **What it risks** (*reasoned*): the four change under the running
  engine within a pass, a byte at a time — one injection a cylinder
  may be a step apart from the set; a request's range and no other
  bounds what a frame on the bus can ask for (124–140 a byte: ±6 % of
  a cylinder's fuel at the idle's rows, nothing above 1,480 rpm).
  `tools/ecufuel.py` sends it only with `--running` besides
  `--confirm`, on his word for that one request; a refusal comes back
  as REFUSED with its number, and the same four can be sent again
  under the next number once the car stands.

#### At the desk

`python m59tel.py --image ORIG` (the `...-tel8` part; `checks_all_tel8`): **82
checks with the owner's original, all passing** — `…-tel6`'s 44 on this
code without the ring (the boot's states, the records, every request
before the start, the status's schedule), `…-tel7`'s 8 on the ring in
it, and 30 of its own (72 without the original: 39, 6 and 27), among
them:

- **the trim on the interpreter against the rule in Python**
  (`Trim8`): 3,072 evaluations of random roughness, the conditions
  falling out now and then, the same four after every one; a step moves the roughest up and the smoothest down, of
  equals the first in the firing order; nothing moves inside the dead
  band, at the reach or at the range's end;
- **a step's pass broken off after every one of its writes to the kept
  window**, the working cells' among them (66 cuts): each next boot
  comes up on the four before the step or the four after, the ECU's
  own source, never a third;
- **no word at an odd address** (A016.1): the scan of our code, the
  assembler's refusal, the interpreter's stop; the sums as words — a
  window's first evaluation alone in them, the carry into the high
  byte, 65,280 beside 256 compared as they stand;
- **a status the code cannot vouch for** (A016.2): each of the
  status's 64 bits changed just before the evaluation that ends a
  window with a step due — no step, no record, FALLBACK with the
  image's four, the next boot on the four learnt before; the same at
  a send; the same before each seal (the lock before the start, a
  request, the lock at the first pass); **a record of the ECU's own
  four outside the trim's limits is FALLBACK at the boot**, the same
  bytes as a SAVE's stand;
- **the object lost and the status not whole, together** (A017.1):
  the ECU's set-up after a bus-off — `55` to control 0 of objects 9 to
  15, their data left — from the ECU's own four in the pass that ends
  a window with a step due, from a TEMP and from a SAVED. The status
  whole: object 13 set up again with it as it stood, `F0`–`F5` and the
  stack as they came, sent on its burst. **Each of its 64 bits changed,
  from each of the three (192 cases): FALLBACK, locked, the image's
  four, whole, the object valid, in that pass** — no step, no record,
  the kept window as it was, sent on the next burst, the trim off for
  the run, the next boot the four kept before; a first byte that is no
  format 6 status, its CRC right, the same;
- **the working cells** (A016.3): in the kept window, not foreign at
  the boot, cleared before the start, never written in a foreign
  window;
- each condition alone holds the sums; a SET, a SAVE and FALLBACK
  stop the trim; a RESTORE starts it again from the image's four; FIX
  saves them; the next boot holds what was learnt;
- the requests with the engine running (A016.4): a SET taken standing
  at the idle and refused moving or above the trim's speed, a SAVE, a
  FIX, a RESTORE and an unknown operation refused, a wrong CRC, the
  number 0, a number seen and **a frame of seven bytes with a right
  eighth left in the object** dropped — before the start too —, the
  clearing's frame dropped with nothing cleared, the trim's window
  counted on through all of them;
- the registers and the stack as they were after every pass; and,
  **with the original image**, each of the trim's 45 opcodes found in
  the ECU's own code, its places erased, and the three cells read by
  the original's own instructions as above (`TRIM_READ`).

`test_m59tel.py` (`Tel8`) holds the assembler to the fixed bytes in
`m59img.py` and runs the checks; `test_cylfuel.py` (`ATrim`) builds
the image on the synthetic original **and runs bank 8's recovery and
bank 7's wrapper together on it** (A017.1's acceptance: the object
lost and each of the status's 64 bits, from the three sources — the
four the wrapper feeds are the maps' in that pass, at 800 rpm, and as
before at 1,480). **The reviews' own scripts**
(`docs/audit/engine-health/A016-replay.py`, `A017-replay.py`) pin
release 4 and release 5 by their digests and reproduce their findings
on them; their scenarios run here on the release that followed are in
`docs/engine-health/audit-responses.md`, A016 and A017.

#### What a pass costs — the hardware's limits (the owner, 21/12: confirmed in outline)

**Our code, instruction by instruction** (the interpreter's count from
the dispatcher's jump to bank 8's own first instruction; the states by
the 8xC196 family's table, *from memory of the manual — an estimate*;
125 ns a state at 16 MHz, **the CAN controller's clock by the image's
own bit timing** — `E802` `40`, `E83F` `00`, `E84F` `C9`: 16 quanta a
bit at half the crystal, 500 kbit/s — *that the processor shares it is
reasoned, the crystal not read off the board*):

| a pass of the running engine | instructions | states | at 16 MHz | how often |
| --- | --- | --- | --- | --- |
| `…-tel7` | 44 | 304 | 38 µs | every 10 ms |
| `…-tel8`, no new evaluation | 70 | 490 | 61 µs | every 10 ms |
| **the status's burst, its CRC held to it** (release 5) | 322 | 2,100 | **0.26 ms** | one pass in 16: every 160 ms |
| an evaluation summed | 141 (145 a window's first) | 895 | 0.11 ms | once a batch, about 150 ms at the idle |
| a window's end, nothing moved | 405 | 2,600 | 0.33 ms | once in 39 s |
| a SET taken | 881 | 5,700 | 0.7 ms | on a request |
| object 13 taken back after the ECU's set-up cleared it (release 6) | 342 to 357 | 2,300 | 0.3 ms | once after a bus-off |
| **a step and its record** | 2,107 to 3,293 | 13,300 to 20,600 | **1.7 to 2.6 ms** | a window's end at most, 39 s apart; none once level |

- **Every 10 ms it adds 26 instructions, some 23 µs — 0.2 % of the
  pass**; above the idle the conditions fail at their first tests and
  it is the same. **Every 160 ms the status's CRC is held to its bytes
  before the frame is asked for** (release 5: 250 instructions more in
  that pass, some 0.2 ms; release 4's was 72 instructions) — at every
  engine speed, the one cost of release 5 that the pulls carry too.
  The one long pass is a step's: its record is written and read back
  in it, as a SAVE's is before the start, and from release 5 the
  status is checked before it and the four against the limits (0.3 ms
  of it). The rows from the status's burst down are release 5's,
  counted on the interpreter and put into states by the same table.
- **The stack** (the interpreter's deepest, bytes below the
  dispatcher's own): 8 in a plain pass, 14 on the status's burst and
  with a SET taken, 20 in a step; `…-tel7` 2 with the
  engine running; 24 for a SAVE before the start on every image since
  release 1. *Not measured*: the headroom under the interrupts with
  the engine running.
- **The factory's own program, read off the bus** (`python
  tools/bursttime.py CAPTURE...`: the period of the ECU's burst,
  0x280, by engine speed): **the same on the factory's code and on
  every image of ours so far** —

  | capture, image | idle: mean, 13 ms and more a 1000 | 4,000–5,200 rpm | above 5,200 rpm: mean |
  | --- | --- | --- | --- |
  | `66`, `75` (maps alone, no code of ours) | 10.63 ms, 98 and 102 | 109 and 109 | 11.48 and 11.26 ms |
  | `91` (`-tel2`) | 10.59, 95 | 105 | 11.49 |
  | `97` (`-tel4`, a factor for each cylinder) | 10.62, 96 | 102 | 11.43 |
  | `101` (`-tel6`) | 10.65, 102 | 114 | 11.54 |
  | `103` (`-tel7`) | 10.59, 95 | 110 | 11.49 |

  ⚠ **Corrected 23/12/2026: at the idle that is the adapter, not the
  ECU.** It misses about 6 % of 0x280, and each miss reads as one period
  of two passes. By any frame of the burst (`alt2`, `tel7a`, unfiltered)
  the mean is **10.00 ms** at the idle and 9.99 at 4,000–5,200 rpm, with
  about 40 and 77 in a thousand of 13 ms and over and none, or one, of 17;
  only above 5,200 rpm does the pass itself run long, 10.9 ms (`alt2`, 418
  passes). The comparison between images stands, the adapter being the same
  in all of them. As it was read then: **one burst in ten comes 13 ms and
  more after the one before on the factory's code already**, at every engine speed, and above 5,200 rpm
  the mean period is 11.3 to 11.5 ms on every image, the factory's
  among them: the loop that our code rides in is not a strict 10 ms
  one, and nothing we added up to `…-tel7` shows in it. A step's 2 to
  2½ ms, once in 39 s at the most, is inside what that loop does by
  itself ten times a second, and so is the status's quarter of a
  millisecond. Injection and spark are not in it: they are the
  interrupts', whose handlers stack the whole state and switch the
  register window (`PUSHA`, `LDB 14,…`; the vectors at `0x2000` and
  `0x2030`).
- **Program memory**: bank 8 has 3,037 erased bytes left (2,658 in one
  piece behind the trim, 20 between its part and the ring), bank 7 537,
  bank 5 490.
- **Not known until the car**: the states of a data access to the CAN
  controller or a fetch from the flash (wait states are not in the
  table); whether a step's pass shows on the bus at all. **Its first
  capture is held to the table above** (`bursttime.py`) **and its
  steps to the bursts round them** (`bursttime.py --steps`: the
  longest period within 50 ms of each change of 0x6B2's four, against
  the same idle half way between two changes).

#### Reading its captures

- **0x6B2's four move with the engine running**, and a SET may come
  there too: `ecuframe.selection()` lists each change (`steps`), and
  its report prints them with their times. **A stop is read on the
  four it was held on**: `cylfuel.py stops` cuts each warm stop where
  the four change and makes a row of every piece of four minutes and
  more (`ecuframe.held_spans`), what is shorter left out and counted;
  `probecyl.py` takes its bytes from the factor's table then, **each
  stop's and each piece's by its own time**: one that holds more than
  one set is read by the probe alone and is no row of its table (the
  audit's A017.3).
- **A run's four are known only while 0x6B2 is heard** (the audit's
  A017.2): one is sent every 160 ms, and more than 5 s of the engine
  running without a whole one (`ecuframe.STATUS_LOST_S`) is LOST — the
  run not settled, the stretch in no span; a trimming image needs one
  from the running engine too. A key cycle's gap is not a loss. On
  `98`–`103` the longest was 0.64–0.80 s, but for one of 1.92 s on `98`
  (release 2; the other frames heard through it, its cause *not known*).
  **Three statuses and more in a row are missing** 19 times in `108`'s 41
  minutes and 7 times in `109`'s 25, the other frames heard through each:
  over 500 ms the converter shows CylConfig −1. *Measured* at a standing
  idle (`108`, 300–700 s) the adapter catches the same share of each of
  the ECU's frames — 92.7 % of 0x6B0, 92.4 % of 0x6B3, 93.8 % of the
  statuses — so one missing alone is the adapter's; **five to seven in a
  row with 0x6B0 caught as ever** (`108`, 717–722 s) is more than that
  loss makes by chance, and whether the ECU sent them is *not known*. The
  converter's count of frames lost reads 0 (the display, 22/12), which a
  status never sent would not move. **To be told at the car** with the
  converter's version after 6.0: a −1 is then a status missing, no longer
  a step of the trim.
- **CylConfig on the display** reads a number only for even bytes from
  128 to the converter's 5.0; from 6.0 the steps from B, 5555 is B; from
  7.3 the steps from the image's own four, which release 11 sends
  (canfuel's `frames.md`).
- **A status that stays on B says the image boots, not that the trim
  runs** (the audit's A016.3: a counter that never advanced would look
  the same). **The first capture is read for a step**: a change of
  0x6B2's four by one byte up and one down, IMAGE, after 256 summed
  evaluations of a standing idle — and a stop held under TEMP proves
  nothing of the trim, which is off there. **Seen on `108`**,
  eleven times (22/12).
- **FALLBACK, locked, with the engine running** is the image's word
  that it found its status's CRC broken (*A status the code cannot
  vouch for*) — from release 6 also in an object the ECU's set-up had
  cleared: `ecuframe.selection()` names it and leaves the run
  unsettled from that second; the four from there are the image's (B),
  and the next start is the last record's again.
- **The filter of a capture is `…-tel7`'s** (`|6B0|6B1|6B2|6B3`).

## The frames made anew and the tuning over CAN — `…-tel9`: release 10, written 23/12/2026

*The owner*, 23/12/2026: the frames designed clean, the ECU's raw values,
nothing sent twice, the converter and the MFD changed with them; and the
spark and the fuel moved from the seat, so that the next steps need no
write. **One image, one number and one write with the load's cap.**

**`cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-cap-tel9`,
release 10**, SHA-256
`3a341476d08fddb87d2a56b04749221f8cf66d2b18f8457c4eab07de6402a590`, stands on
release 9's recipe and keeps everything it feeds and sparks: the maps, the
trim with its target, the overrun's cut, the kept records' compatibility.
What is new:

- **The load's cap** (*The load's cap at the top row*, above).
- **Three frames in the place of three**: 0x6B4 on every pass, 0x6B5 a
  cylinder a pass, 0x6B6 every other pass by pages
  ([`frames.md`](frames.md) has every byte). **0x6B0, 0x6B1 and 0x6B3 are
  gone**; 0x6B2 (the idle's four bytes) and 0x6B8 (the requests) stay.
- **The correction beside the maps** (`m59tune.py`): 22 cells, a step each
  way at a time over 0x6B8, on 0x6B6's pages 7 and 8. **At nought from the
  start: release 9's spark and fuel until something is asked of it.** What
  the cells are and their limits: below.
- **One numbered set in the flash, set 1** — the four cylinders fed alike
  from 1,480 rpm, in whole steps of the fuel factor: at part throttle +1 /
  +2 / −1 / −2 on cylinders 1 / 2 / 3 / 4, at full throttle from 4,000 rpm
  +4 / +4 / 0 / 0. Over the 32 minutes `tools/probedrive.py` reads on
  `102`–`116` it leaves 1 less 4 off by 1.3 steps for 3.5 and 2 less 3 by
  0.9 for 2.9, and the four's mean where it was. *Driven, it left 1 less 4 off
  by 3.7*: the reading it was made from had one gain of the probe for both
  contrasts (below, *What it is used for*).

### The correction, its cells and its limits

**One correction added to the maps, not second maps** (worked out 23/12 at
the owner's request; `docs/proposals.md` had it as C32 until the search with
it entered `plan.md` the same day):

| | the cells | a step | held to |
|---|---|---|---|
| spark, full throttle | six: 3,000 / 4,000 / 4,600 / 5,000 / 5,600 / 6,200 rpm and over | 0.75 °CA | −8 to +7 off the image's own |
| spark, part throttle | four: 2,000 / 3,000 / 4,000 / 5,000 rpm and over | the same | the same |
| fuel, each cylinder | three: part throttle; full throttle to 3,000 rpm; full throttle from 4,000 | 1/128, 0.78 % | part −4 to +7, full 0 to +7 — never under the image's own there —, and 124–140 a byte |

**From release 16 the fuel's cell at full throttle to 3,000 rpm is each cylinder's own
spark instead** (`cyl 1` to `cyl 4`, a step 0.75 °CA, −8 to +7; *Release 16*): never
moved since release 10, where every cylinder's stood at nought through the search and
after it. `m59tune.cell_names(release)` names a cell by the image, and the tools at the
car refuse a name the release in the ECU does not have.

Twenty-two cells of four bits, eleven bytes. **The spark's +7 is the most
the four bits carry**: it was +4 at first, for caution alone, and the owner
asked for more the same day, before the image had been in the car (one byte of
the code). It reaches the ECU's own best spark at 4,000 rpm and stands one
short of it at 4,600 and 5,000 (*How far the spark stands from the ECU's own
best*). Between them it runs in a line,
by engine speed and by the load: **the fuel's from `A6` 70 to 102, the spark's
from 110 to 138** (`SPARK_FROM`, `SPARK_SPAN`); under the first row it
fades out, by 1,480 rpm at part throttle and 2,600 at full: nothing of it
reaches the idle.
- **Why the spark's is the higher** (23/12, an audit of the plan before the
  write, asked for by the owner and re-derived): with one load for both, seven
  steps stood whole from `A6` 102, where the main map is at the ECU's own best
  already — up to nine steps past it at 100 to 120, at a pedal short of the
  floor, which no pull reads. `sparkmap.py best` shows it by the load; now
  seven on all three rows pass the best by two at the most. Two bytes of the
  code.
- **The spark goes in at `0x20FE5`** (bank 8), where the main map's sum is
  made with the plate open (`SUB F0,#001E`: a call and a NOP) — behind the
  ECU's mixing of its two maps, ahead of the intake air's term, of its own
  hold to 0–255 and of each cylinder's knock retard, which go on as they
  are. **So it does not know the intake air**: a step is the same step in
  July. **Until the evening of 23/12 it went in at `0x21065`**, taken from
  the listing for the place where the main map and the intake air's come
  together; run whole at the desk the ECU comes past it only with the pedal
  released, so a step at full throttle was accepted, shown on 0x6B6 and
  never reached a coil (*The gate before a write*). Release 10 was built
  anew with it, and written 23/12/2026.
- **The fuel goes in the lookup's wrapper** this project already has (bank 7).
- **The record lives in the kept RAM**, `C730`–`C74F`: the one in force and
  the copy a KEEP makes.

**Kept how long.** A step or a set: until the ignition goes off. KEEP: every
later start, until a battery off or a write of the flash. **For good: an
image's maps**, or a numbered set as its default. The ECU's serial
EEPROM is left alone: no routine of the ECU's that writes one is identified,
the immobiliser's data are there (*general*), and the gain is one request
after a battery off.

**Its guards**: a request taken standing at the idle or with the engine still,
one step a request; more spark than the image's own by a step alone; the ECU
drops every added step by itself, to the key's end, once a cylinder's knock
retard reaches 6 °CA while spark is being added — a retard the knock control
had stored and puts back trips it like a fresh one, and what is stored
outlives the key —; a record not whole is
nought.

**What it is used for**: the fuel and the spark found by driving, a step at a
time, each step
read on the laptop at once by `tools/tunestep.py`. **Done in one night,
23–24/12/2026** (`120`–`130`, 29 requests, every one taken;
`docs/engine-health/refuted.md` D21, *Found by driving, and what it corrects*, *The
spark over CAN*): the fuel at part throttle **+3 / +2 / −1 / −4 on 1 / 2 / 3 /
4, kept**, the probe's ripple once a cycle from 10.0 mV to 0.5; the spark +2 /
+2 / +1 at 4,000 / 4,600 / 5,000 rpm clean in cold air and not in warm, back at
nought. The guard never fell in. Both are in release 11's maps (below).
**Release 11 does not add it a second time**: the record's CRC is begun
from the image's release number, so it finds release 10's not whole and
starts from nought.

### How the image is made

The code is assembled once and kept by version
in `tel9_code.json` (`m59bus.py --freeze N`; version 1, release 10's, 6,649
bytes, version 2, release 11's, 6,740, the call in the
loop over the cylinders beside them), and a recipe in `tune_recipes.json`
names the version: an image that is in the car is built again from the
bytes kept, whatever the source has become. `test_m59tune.py` holds the
last version to the source, and the same way of taking the code to
`…-tel8`'s bytes in `m59img.py`. **`--freeze` keeps no code that is not in
its place** (26/12/2026, after release 13's second build): it refuses code
at or past its bank's bound (`m59bus.bound()`: bank 8's `END`, the last
eight bytes of any other) and two parts on one byte — a part grown into
the next one's place, which was written over without a word until then.

```
python3 ecu/m59tune.py recipe NEW ORIG --from cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8
    --release N --code 1 --set "WHY: fuel 1 part=1, full 4000=-1" --why ".." --write
python3 ecu/m59tune.py image ORIG --recipe NEW
```

Cells of the maps that the same image moves go in the recipe's `maps`
(`--maps`), in `spark_recipes.json`'s form and by its rules (`sparkmap.py
cap`, `closed`, `cut` and `air` with `--recipe` run their checks on them):
one image that goes to the car is one recipe and one release. **A correction
found by driving goes into the maps the same way**, by `--fold "CELL=N, ..."`
(the cells' names as `--set`'s), with `--idle C=V` for the image's own idle
bytes and `--air RPM:C=VALUE` for the spark's intake-air map (*Release 11*,
below).

**Checked at the desk on the very image** (`m59tune.py image`; the original
in the scratchpad): every byte of the code is the source's; the first start
on an empty RAM says release 10, set B and set 0; at nought the spark's
hook adds nothing at any speed and load; each set loaded gives the rule's
fuel through the ECU's own lookup and the rule's spark, and a kept one
stands after the key; 0x6B6 goes through its nine pages. `cylfuel.py code`
finds the maps' four bytes at every one of 65,536 points, and
`sparkmap.py`'s `closed`, `cut` and `air` read as on release 9.
`m59img.py verify`: OK, 8,402 bytes from release 9 besides the balance.

**Read a second time before the write** (23/12, by a session that had not
written the code, asked only to find what is wrong; the image's bytes run on
its own model of the ECU: 60,000 cases of the spark's hook, 150,000 of the
fuel's, 118,000 passes with requests good and bad, 207,000 beside the old
image with the same inputs, a KEEP broken off at every write). Nothing in it
stops the engine or feeds or sparks wrongly. **Two things were put right in
this release**:
- **the knock guard and the record's check stood still with the ECU off the
  bus.** They ran in the pass that sends, which the factory leaves out while
  the CAN controller is off (`0x15978`–`0x15988` go round the burst's
  counter), so spark added over CAN — up to 5.25 °CA — would have stayed
  with a cylinder knocking. Both now run on every pass, by a count of their
  own (`C73F`);
- **a kept record's cells were not held to their limits at a start**, only
  its CRC was: other bytes with a CRC that happens to be right were taken (6
  of 4,000 at random). Every cell is now held to its limits there too.

Left as they are, none of them felt: with the ECU off the bus before a start
an unkept correction is gone; 0x6B6's *step last given* keeps its last value
where the factory goes round the hook; a request is ready one pass later than
on release 9; the fuel byte sent is cut down to a whole step.
**Not read by it**: what a pass takes in time, the stack under the ECU's
interrupts, the controller sending while an object is filled — the first
capture's to show.

**What a pass costs** (release 10; `tools/bursttime.py`, `120` and `129`): 10.6 to 10.7 ms at
the idle, as release 7's; over 5,200 rpm 11.89 and 11.71 for its 11.62, the
factory's code 11.26 (`75`). *Before it ran*: at the desk some 210
instructions on the mean for `…-tel8`'s 148, with every cell set some 630
more at full throttle — under a millisecond of the pass's ten
(*reasoned*).
**The tools read the new frames** (`tools/busframes.py`: an old drive's
cells sent again in them give the old figures), and `tools/ecutune.py`
sends a request on the owner's word. **The converter reads them** from
its 7.1 (canfuel's `changelog.md`; the MFD's file stays) and goes in
the same day. **After the write, before the first start**: every frame and
every request checked with the ignition alone (`tools/firstlook.py`;
the plan of that day,
[15309f1](https://github.com/PoJD/aqyecu/blob/15309f1/docs/engine-health/plan.md),
*The check before the first start*) — the
owner, 23/12: anything not right, no drive. No audit before the write, the
auditor's credits having run out. **Rollback: release 9 and the
converter's 7.0, both**; release 9 reads the tuning's bytes in the kept RAM
as foreign and would feed the image's own four with every request refused,
so `ecufuel.py --release 9 --expect image` after that write says whether the
write emptied it, as every one so far did; if not, the battery off for a
minute.

### Release 11 — what was found by driving, in the maps; written 24/12/2026

*The owner*, 24/12/2026: the night's fuel and spark fixed in the maps, the
knock in warm air answered by the intake-air map, the trim's centre and its
step of two, and the image's own four sent, so that the display's 5555 is
always the image's own. **`cylg-adv8-swing6-throttle-gate-wot5-air2-target-closed-cut-cap-tel9`**,
**release 11**, SHA-256
`829d277f1c4bcb57d52c4a0cb252c73bee8c87ce94419eddbd61d61e0c1071b1`,
stands on release 10's recipe; the correction over CAN stays in it, **at
nought, with no numbered set but the nought** (release 10's set 1 would feed
on top of the maps). Made in one line:

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_10 --release 11 --code 2
    --fold "fuel 1 part=3, fuel 2 part=2, fuel 3 part=-1, fuel 4 part=-4, fuel 1 high=4,
            fuel 2 high=4, full 4000=2, full 4600=2, full 5000=1"
    --idle 1=131 2=127 3=136 4=134 --air 4000:20=27 4000:40=27 ... --why ".." --write
```

- **The fuel**: `--fold` puts into every cell of the four maps from 2,000 rpm
  what the correction gave there. The maps' rows stand at the correction's own
  corners (1,480, 2,000, 3,000, 4,000 rpm); by the load it is the part
  throttle's to `A6` 70 and full throttle's from 110, and at 90, between the
  two, whole steps whose sum over the four is the exact one's. The row at
  1,480 rpm is untouched.
- **The spark**: likewise in the main map, each cell the correction's figure
  to the nearest step: 3,800, 4,000 and 4,600 rpm +2 from a load of 140 and +1
  at 120 and 130, 5,000 and 3,600 rpm +1 from 130; 3,200 rounds to none. Over 3,000–5,800 rpm and loads of 100–170 the map
  gives what was driven in 86 of 100 points and a step beside it in the rest,
  as often under it as over (*at the desk*).
- **The spark in warm intake air** (`sparkmap.py air`): the row at 4,000 rpm
  from 30 / 30 / 28 / 27 / 26 / 25 at 20 / 40 / 50 / 60 / 75 / 90 °C to 27 / 27 /
  25 / 24 / 23 / 22, the row at 5,000 one lower from 20 °C on. **From 20 °C the
  spark at full throttle is release 10's again**, within a step, from 3,700 to
  5,000 rpm; under 10 °C the whole of what was found stands, between the two it
  goes over. **That map knows no load**, so the part throttle in warm air
  stands up to three steps later about 4,000 rpm — where the main map stood
  two to five steps *before* the ECU's own best at `A6` 60 to 80 (`sparkmap.py
  best`), so nothing is lost there by the ECU's own curve; at the lightest
  loads and about 4,600 rpm it costs about one per cent of torque at the most.
- **The idle's own four**: 131 / 127 / 136 / 134 on 1 / 2 / 3 / 4 for 128 / 128 /
  138 / 134; the sum stays 528, so the mean fuel and 032 do. The trim's reach
  is counted from them (*The idle's bytes trimmed by the ECU*).
- **The trim's step of two**: where the roughest stands **0.9 of a unit or
  more** from the smoothest (each less its target) and both have two steps to
  go, the two move by two; else by one from 0.3, as before (`TRIM_DOUBLE`,
  `trim_steps()`). Replayed on 34 warm stops (`docs/engine-health/evidence.md` S1,
  *The trim on release 10*) with the new centre: the four's distance from their
  targets 0.58 of a unit for 0.65 on the night of 23–24/12, 0.77 for 0.86 at its
  stops' beginnings, 0.36 for 0.39 over all 34. `cylfuel.py trim … --double 0.9` replays it.
- **0x6B6's page 9** ([`frames.md`](frames.md)): the image's own four from its
  maps and the A/D scan's place. The slow cells come every 360 ms for 320. **A
  converter to 7.2 passes the page over** and counts CylConfig from set B: on
  this image it then reads 8435 at the image's own four; from 7.3 it reads
  5555.
- **Code version 2** (`tel9_code.json`): the frames' part 1,471 bytes and the
  own four's reader 47 at `0x23010`, the trim 1,319 at `0x230D0` (it moved down
  for its step of two); everything else is version 1's, byte for byte.

**A write empties the kept memory**, and a record of release 10's would not be
taken by release 11 if one did not (its CRC begins from the release number;
the trim's by the maps' own two bytes): the correction starts at nought, the
trim on the image's own four. **Rollback: release 10**, with the converter as
it is (7.1 and later read both); its fuel over CAN then has to be asked for
again.

### The idle's settings, tried against each other — release 12, written 25/12/2026

Built for the owner's question what could still calm the idle, and for his word to
try it at the desk first; that the new law is in force by itself is his wish (24/12,
late evening). **Written 25/12/2026, about 03:14, over release 11** (his word, the law
in force from the first start), and read the same night: *Read on the car*, below.
**`cylg-adv8-swing6-throttle-gate-wot5-air2-target-closed-cut-cap-tooth-vent-tel9`**,
**release 12**, SHA-256
`1adba47d3248e893cbc3d7d43b5484fa47598bbbca4eecc579705bdf45f7be3f`,
is release 11 with four things:

- **a second law for the idle's timed spark**, the crank's last tooth taken into it,
  **in force by itself** (why, and what the desk said of it: *The last tooth — why*,
  at this section's end);
- **two settings of the idle set against each other within one stop** (C43);
- **the repair of the coils' interrupt** (*A hole in the coils' interrupt*, above),
  always on;
- **a gentler curve in the venting valve's test** (C44), always on.

**Which setting an image runs by itself is one byte of its flash**, `0x06CBD`, out of
its recipe's `stands`: here `tooth48`, 1. It is in force after a write, with the battery
back after it was off, and whenever nothing else is kept. **Setting 0 is release 11's
idle**, asked for over CAN and then kept for every later start like any other
(`tools/ecutry.py --stand 0`): the way back without a write. `m59try.py` has the code,
the same rules in Python and the desk's checks of it; `tools/ecutry.py` asks for a
setting, `tools/abtest.py` reads what it did. Made in one line:

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_11 --release 12 --code 3
    --stands tooth48 --maps '{"vent": [[31, 24], [64, 36], [156, 80], [254, 178]]}'
    --why ".." --write
```

**The setting is one byte**, 0 to 63 on release 12 and 0 to 127 from release 13
(`trial_now` on 0x6B6's page 9):

| bits | | 0 | |
|---|---|---|---|
| 1–0 | **the last tooth in the timed spark**, µs a rpm | none | 1: **48** (`tooth48`, the image's own); 2: 32; 3: 64 |
| 2 | the stabiliser's curves halved round 128 (`half`) | as they are | an option to try, **not a candidate**: beside the tooth it brings nothing in the steps and a larger slow swing, and rolling with the pedal released it moves the spark 1 to 3° earlier |
| 5–3 | the end of the injection earlier, standing at the idle alone (`early`) | as it is | 3, 5, 10, 15, 20, 30, 40 teeth of 6° |
| 6 | **release 13 on**: the voltage from which the lambda controller takes the front probe for rich, standing at the idle alone (`rich500`, `rich550`) | the image's, 435 mV | 500 mV; with bit 2 beside it 550 mV — **bit 2 is then no longer `half`**, which goes only without bit 6 (*Release 13*, below) |

**The law of the last tooth.** The stabiliser fires `CEE0` µs after the mark, a
time made of the speed of the half turn before (above). The mark's interrupt now
adds

> 48 µs × (the last tooth's speed − `CA8E` − the wheel's own error), at most ± 20 rpm of it

and holds the sum to 8–14 teeth as the ECU does: an engine faster at the mark
than the time was made for gets its spark later on this very stroke, a slower
one earlier, some 0.23° a rpm.

- **The tooth** is the mark's edge less the one before it, off the two cells the
  mark's interrupt copies aside (`0448`, `0446`; `0x016B1`, `0x018A2`) — not `F8`,
  the ring's two newest edges: rolling at the car's pace that is already the tooth
  *behind* the mark, which has not the wheel's error (C42).
- **From 1,024 rpm up it adds nothing** (`TOP`): the wheel's error is a share of
  the speed, and the constants right at the idle alone.
- **The wheel's own error** (`WHEEL`): the tooth before the mark of 1 and 4 is the
  first whole one behind the wheel's gap and reads 23.75 rpm quick, the one before 2
  and 3 reads 4 slow. *Measured* on 36 warm stops: +23.6 and −3.8, half a rpm from
  stop to stop, 2 more with the A/C on. **The two are this car's own, its wheel's and
  its sensor's.** What can really move them: **the crank's sensor, G28** — another one, or
  the same one taken out and put back, by its magnet and its gap to the teeth — **and the
  sender wheel on the crankshaft. Before work on either the setting is put at 0
  (`--stand 0`), and they are read anew after it.** That wheel is bolted to the crank
  inside the block on this family of engines and is no part of the flywheel (*general*,
  the 06A blocks; nobody has looked at this car's: a photograph or the manual outranks
  it). **The flywheel and the clutch have no part in the wheel's error**; only ones of
  another mass could shift both figures, a little and alike, by the crank's own swing
  within a turn (*reasoned*, not measured): after such a job one `abtest.py --wheel` on
  a warm idle is enough, no setting 0 before it. A tooth 3 % off the
  constant (24 rpm) at every stroke makes the steps from stroke to stroke 39 % larger
  than release 11's instead of smaller, 1 % takes half the gain (*modelled*).
  `tools/abtest.py CAPTURE --wheel` reads both off a warm idle at any setting, on
  every image from release 10 on, and says when the wheel is not the built-in one: on
  the twelve captures of `120` to `132` it is right on every one, +23.3 to +24.3 and
  −3.2 to −4.6 rpm.
- **A tooth that cannot be** is held to ± 20 rpm, that is 0.96 ms or 4.6°, and not
  thrown away: the strokes farthest off are the weak ones, for which the law is there.
  A signal lost or false puts the ECU itself back to the spark by angle, and the new
  code is not run there.
- **A stroke the coil has no time for is release 11's own.** At a very low supply the
  coil's charge (`CEDE`) asks for more time than the law would leave between the mark
  and the spark: at an idle under some 7.5 V. That stroke is then left to the ECU,
  its spark and its charge as release 11 has them. The image as first built had not
  that rule: the ECU's code reckons the beginning of such a charge by `CEE0`
  (`0x0F426`), which with a spark put earlier falls before the mark, the channel is
  armed for a moment gone by, the coil left on and the spark lost (*found at the
  desk*, 24/12, by the reading of the code a second time).

**The order.** One request, TRY, names two settings, a block's length and an
even number of blocks. The ECU goes through them by itself: block *n* has B
where *n* has an odd number of ones in binary, A where even (A B B A B A A B …:
no drift of the engine and no fan that comes every 75 to 110 s keeps step with
it). It ends when it is through, on a request, **as soon as the car no longer
stands at the idle with the pedal let go**, or when one of its cells is not whole
(a check over its figures and the block's number, looked at on every pass), and goes
back to the kept setting, or the image's own; with the ignition off it is gone. **STAND
keeps one setting for every later start, 0 like any other**: the kept byte has bit 7 on
it, so that a 0 asked for stands against the image's own, and behind it a check that
begins with the release. A pair that does not fit is gone, the image's own in force,
and 0x6B6 says so at every key until the next STAND: a 0 that was kept and is damaged
brings the law back, as a battery taken off does. It is left so because the law is
bounded and the loss is shown, and both readers of the image read it as it is.
**RESTORE, from release 13, drops the kept setting** (`m59try.OP_RESTORE`, `76`, four
noughts behind it; *the owner*, 26/12/2026: "anything, so that the converter is not
rebuilt at every change of a default"): the two kept bytes are noughts again, which
is "nothing kept", and the image's own setting is in force at once and at every later
start — whichever that image's is, so who asks need not know it. It is to the idle's
setting what the fuel's RESTORE is to the idle's four. It ends an order like a STAND,
takes the mark of a damaged kept one with it, and is refused with a byte behind it,
with the car moving, and by release 12, which has none (`tools/ecutry.py --restore`
sends nothing there and names that release's own for a `--stand`). Cut off between
its two writes it leaves a check that fits no setting: the image's own at the next
start as well. **One
turned bit in a byte of the kept window where nothing of ours stands** makes the whole
window foreign, as on every release since 2: the idle then runs at 0, the image's own
four are fed, and no request is taken, STAND among them, at that start and every later
one, until the battery has been off or an image is written; `tools/firstlook.py` and
`tools/ecutry.py` show it, and the display from the converter's 9.0: Learn's last digit
is 1 while no gain on the last tooth is in force. **The same 9.0 asks for STAND without
a laptop**: the parking brake pulled three times, the ignition on and the engine
stopped (canfuel's `frames.md`, *0x6B8 … the parking brake*; in the car since
25/12/2026) — a STAND of 0 with the law in force and of 1, `tooth48`, without it;
**from its 9.1 the way back on is a RESTORE on release 13 and later**, so that no
image's own setting stands in the converter but release 12's. Requests are the tuning's
(`frames.md`): numbered, held to a CRC, taken standing at the idle or with the engine
stopped (an order at the idle alone), refused otherwise. 0x6B6 says at every moment
which setting is in force, the block, what is left of it, why the last order ended,
and what is kept. The idle's trim holds still while an order runs.

**What is compared, and what is not.** `IdleHealth` and the crank's falls, by
`tools/abtest.py`, A against B in one stop. **The misfires the ECU counts before and
after `tooth48` are not one yardstick**, nor is the display's DrvMisfIdle — **and not
the way this said until the car was read**: the desk had a weak stroke read less
rough and fewer counted; on the car the roughness scatters a fifth more and no fewer
are counted (*Read on the car*, next).

**Read on the car** (25/12/2026, `133`–`135`; `docs/engine-health/evidence.md` S1, *The
last tooth read on the car*, and S3, *The roughness under the last tooth's law*).
*Measured*:
- **The order, 64 blocks of 23 s in one warm stop, `tooth48` less 0** (`abtest.py`, 32
  pairs, ± 95 %): the steps from stroke to stroke 3.02 → 2.56 rpm, **−15.2 ± 2.5 %**;
  `IdleHealth` 38.8 → 28.7; the falls over 8 rpm 12.5 → 4.5 a thousand strokes, over
  10 rpm 4.6 → 1.4; the slow swing 3.41 → 2.64 rpm; the speed and the mean spark
  where they were (799 rpm, 8.8°). Every pair but one calmer on the law. **The
  desk's four ways had said −10 to −14 %, the grade −20 to −27, the falls −39 to
  −80**: the car is at their better end, and `tools/idletwin.py`'s hour (−14, −27,
  −13, −42) nearest.
- **The spark fired is the formula's**: with the tooth in it −0.1° on cylinders 1 and
  4 and +0.3° on 2 and 3 of what `m59try.py` makes of the tooth on the bus.
- **The wheel's two constants**: +25.2 and −2.5 rpm on `134` (5,991 sparks a half),
  +23.7 and −3.3 on `135` (29,389), for the +23.75 and −4.0 built in.
- **What the crank does under it**: a fall no longer runs on into the next stroke —
  the steps' correlation with the step before +0.40 on the old law, +0.12 on the new,
  with the one two before −0.05 and −0.19 — so the speed's scatter about its level is
  6.2 → 5.1 rpm, but **the turn from one step to the next is no smaller** (the second
  difference 3.22 → 3.34 rpm).
- **And that turn is what the ECU's roughness is made of** (*Misfire detection*,
  above: differences over seven segment times): its scatter on the four cylinders
  0.85 / 0.89 / 0.78 / 0.80 units on the old law, 0.97 / 1.09 / 0.93 / 0.95 on the new,
  **+19 %**, the four level or not. A cylinder that runs weak reads weaker and the one
  that fires after it, which gets the earlier spark each time, smoother: 2, lean
  while the trim waited, +0.39 → +0.71 of a unit, 1 behind it +0.22 → −0.18.
  **Misfires counted**: 8 in 546 s on the old law and 16 in 551 s on the new, 15 of
  them on 2; with the trim running again and the four level, 14 in 1,158 s — 0.88,
  1.74 and 0.73 a minute. **The replay that foretold fewer** (C42, 480,000 strokes)
  moved the spark and let the recorded strokes stand; it could not show the stroke
  after answering.
- **The way back**, before the first start: `--stand 0` taken and kept over a key
  cycle, `--stand tooth48` taken and kept over the next.

**The repair** changes 33 bytes in place from `0x028A9`. At the car's pace no spark is
lost there today: it is margin, not a cure.

**The venting valve's curve**: `0x098F5`–`0x098F8` `1F 40 9C FE` → `18 24 50 B2`, 24 / 36 /
80 / 178 of 256 at 6.5 / 7.5 / 11 / 14 s and full opening at 17, the curve's own last
point (*The venting valve's own test*, above; a recipe's `vent`). *At the desk*, the
whole ECU at the car's pace, the loop closed with the valve's air at the car's 0.32 %
a % and 0.55 s to the probe: the mixture answers 9.7–10.3 s after the opening for
8.7–9.9, the valve then at 67–73 of 256 for 103–129. How lean the cylinders run
meanwhile is *modelled* (C44).

**A sound valve must not be filed as a stuck one**, so the weakest answer each image
still passes was looked for at the desk, by halves to 4 %, at the car's pace:

| the weakest that passes | release 11 | release 12 |
|---|---|---|
| the mixture leaned, % a % of the valve (three places of the loop's swing) | 0.074 / 0.074 / 0.081 | 0.072 / 0.074 / 0.074 |
| the idle's air, counts a % (the test wants 1,229), no lag in it | 15.5 | 14.9 |
| the same 1.5 s behind the valve | 18.7 | 17.6 |
| the same 3 s behind it | 23.8 | 21.8 |

On the car the mixture answered with the valve at 103 to 142 of 256, about 0.32 and at
its weakest some 0.16 % a %, twice what either image needs; the air had fallen by 3 to
20 counts a % by then, 8 in the middle, and would seldom do alone in either. **A stuck
valve is filed 17 s after the opening for 14.** The test broken off after 9 to 15 s by
the pedal or by the car rolling files nothing, and at the next stand it runs again and
is answered. **The fourth byte is there for the weak answer**: with 254 at 14 s as before,
as the image was first built on 24/12, the valve made up its gentle start in the last
three seconds, 58 of 256 a second for 33, and an answer of 0.08 % a %, which release
11 passes, was filed as P0440. A recipe whose curve ends steeper than the original's
is refused (`m59img.vent_cells`).

**Left out**: the learnt idle air's step (`0x0716F`, C45) — one odd idle would teach
it five times as far wrong, and on a car that is no longer written it gives
nothing.

**The bytes.** 4,997 from release 11 besides the balance, code version 3
(`tel9_code.json`). New: the last tooth `0x0FCB0`–`0x0FD6B` (188 bytes, called from
`0x0F3E2`), the injection's end `0x13D30`–`0x13D80` (81, from `0x106C6`), the flags and
the curves `0x22870`–`0x228B9` (74, from `0x213D0` and `0x2146C`), the order
`0x25A40`–`0x25C62` (547) with its way into bank 9 `0x06CA0`–`0x06CBC` (29), the
gains, the wheel and the teeth `0x06C90`–`0x06C9F` (16), and the image's own setting
`0x06CBD`. The rest of the difference is
release 11's own code, moved to make room, and the calls into it. New cells:
`E8A3`, `E8A4`, `E8A6` (message object 10, never a valid object: the setting in force,
its complement, the block), `C750`–`C756` (the order), `C74E` and `C74F` (the kept
setting and its check), and bits 5–7 of `D346`, the stabiliser's flags. The original
reads and writes none of them — by the listing, and by a watch over a start, a drive
and the key off — but in the test of the RAM at a first start; with the three bits all
0 and all 1 its sparks, injections and frames are the same to the microsecond.

**The way back is release 11.** It leaves `C74E` and `C74F` alone. The order's cells it
wants at nought, as everything in the window it does not know; so they are but after
a key-off in the middle of an order, and release 12's next start clears them. Were
release 11 itself the first to start on such a memory, it would feed the image's own
four and refuse every request until the battery had been off for a minute (*seen at
the desk*); a write empties that memory anyway.

**At the desk**, the whole ECU on the very image, each of these both at the desk's
quick pace and at the car's (`Ecu.pace()`) unless it says otherwise.

- **Setting 0, asked for, is release 11.** One and the same drive given to both images
  eight times over: the warm idle, on the teeth of `132` as well and at `A6` 36; rolling at
  900–1,300 rpm with the pedal released; a pull-away to 2,500 rpm and back; a warm
  start and a cold one; part load and full throttle held from 2,000 to 6,000 rpm. As
  many sparks and injections, every one at its own coil and cylinder. At the idle the
  sparks lie 0.01–0.04° apart in the mean, where a point is held under 0.12°, as far as
  release 11 lies from itself with its passes begun 3.7 ms elsewhere. In a pull-away a
  single spark may part by more, 2° at the car's pace and 19 at the quick one: there it
  hangs on where the ECU's slow loop stands, and release 11 parts from itself as far.
- **`tooth48` gives the spark of the formula**, to 9 µs at every mark, one spark to a
  mark, none lost and none twice: at the idle, and rolling through 1,024 rpm 27 times
  up and 27 down, with the tooth at every mark under it and with nothing over it. (Only
  a time held at its limit of eight teeth is fired up to half a millisecond later, at
  the eighth tooth itself: the ECU's own way, the same in release 11.) In force
  from before the start through the same eight drives, it changes the sparks of the
  idle alone: from 1,060 rpm on, under load and in both starts they are release 11's.
  Sixteen of the settings at `A6` 30 and 36, and three at 1,000, 1,060 and 1,500 rpm,
  the same at a pace of 0.4; two of them at 2, half as slow again as the car. The
  mark's interrupt takes 1.45 ms at the most (at 0.4).
- **The setting changed at every place of the crank**, 80 times in 24 s round the
  720°, 0 against `tooth48` and against `tooth48+early40`: the same, and every
  cylinder's injections one to a cycle.
- **An order** goes through by the rule, ends on a request, at the pedal, with the car
  rolling, at a stall (the ECU resets itself as the crank stops, as the original does),
  at the key, and within 30 ms of one of its cells turned (what is left of the block is
  held to the block's length alone) — every time back on the kept setting; a bus-off it
  outlives. **Every request that is not one is refused**: `python3
  ecu/m59try.py` asks each of the 256 values of every byte, every bit of a frame
  turned, a number again, the car rolling.
- **The kept memory** of release 11 with a SAVE and a KEEP in it: the saved four taken
  over (their maps are the same), the tuning not, `tooth48` in force; and release 11 on
  release 12's.
- **With none kept `tooth48` runs, a 0 kept stands**: a start on a RAM of `00`, of `FF` and
  of noise, the request before the very first start, the key again, an order over
  each, one bit of the kept two turned — then the image's own again, and said so.
- **Every supply from 5.5 to 16 V**, sixteen of them, with `tooth48`: held at 797, 700
  and 1,000 rpm, dipping to it every 0.4 s, in a warm and a cold start, and with it low
  under the starter alone; at the car's pace, and half of them at 0.2. A spark for every
  half turn from the first one on, never two and never the other cylinder's, its time
  the formula's. Under 7.5 V a stroke whose charge asks for more than its time is
  release 11's, at 7 V two of three. The image as first built lost 41 of 111 sparks at
  1,000 rpm and 7 V, a coil on for 282 ms.
- **What it costs**, at the car's pace: the 10 ms pass at the idle 7.57 ms in the mean
  and 9.33 at the most, with an order running 7.65 and 9.39 — release 11's 7.53 and
  9.15, the original's 7.23 and 8.90. At full throttle a pass comes every 10.75 ms at
  5,250 rpm and 11.84 at 6,150 (release 11 10.68 and 11.76, the original 10.16 and
  11.23).

**What the desk does not show** is the engine: what the law is worth was *modelled*
(below) — the steps from stroke to stroke 10 to 14 % smaller, `IdleHealth` 20 to 25 %
lower, the falls over 10 rpm to about a half — **and then measured** (*Read on the car*,
above: 15, 26 and to less than a third).

**Its known limits.** Over the warm idle the constant of 1 and 4 falls short: at
830–870 rpm the car's own strokes have +28.5 rpm (386 on eight captures), at 840–900
six to seven more than the 23.75, so in a cold or raised idle those two fire up to
1.7° late. Taken as a share of the speed it would be 25.3 there, a third of the way,
so it is left a number of rpm; a warm car stands there for one stroke in a hundred. A
tooth signal with 5 rpm of jitter would cost a third of the gain; today's is clean
(no false tooth in 94,940 half turns). With the two constants on the wrong halves
nothing would be gained and the spark would stand 9° apart between them: `IdleHealth`
need not show it, `D348` does, which is why the tool looks at it first.

**The last tooth — why, and what the desk said of it** (`docs/proposals.md` C42 until it was driven, 25/12).

*New 24/12 (the owner: what in the ECU could still calm the idle — the misfires,
the cylinders' unrest, `IdleHealth`), rewritten the same day: the halved curves
and the smaller lambda swing that stood here do not carry it.* The stabiliser as
it is: *The idle's spark stabiliser and its air regulator*.

- **The limit is the age of the speed, not the gain.** 98.5 % of the sparks go by
  a speed one stroke old (*measured*). On that speed no law, of any shape, takes
  more than 5 % off the stroke-to-stroke steps without giving the slow swing back
  (*modelled*: the best linear law on the fitted engine). **The curves halved**, 15
  bytes, are such a trade: steps −3 to −7 %, the grade −6 to −14, the slow swing +20
  to +47 — and the twenty images the car has had speak for the worse end: their swing
  goes with the stabiliser's gain by the power −1.22 ± 0.09 (*measured*, 47 captures).
- **The ECU holds a fresher one**: the last tooth's time, which its spark
  interrupt divides by anyway and which the bus has carried all along (`D348`).
  It already knows 40 % of what the next frame's speed will miss its forecast by,
  and nearly all of a deep fall (*measured*, 95,967 strokes of `119`–`132`). Why the
  factory did not use it: the same section — chiefly the wheel's
  own error in that tooth, which on this one car is measured.
- **The law**: today's curves, and 0.23° for every rpm the last tooth stands off
  the half turn's mean, the wheel's own error taken out, held to ± 20 rpm. The
  tooth is **the mark's own two edges**, `0448` less `0446`, and **from 1,024 rpm up
  nothing is added**: every spark there is release 11's. 176 bytes in the interrupt
  with its switch (113 alone), no RAM, 45 µs a stroke at the car's pace. Against
  release 11:

  | | steps | the grade | slow swing | falls over 10 rpm |
  |---|---|---|---|---|
  | the recorded stops run again, by the stop | −12 to −14 % | −20 to −24 | −16 | −73 to −80 |
  | the ECU's whole program closing the loop, six recorded blocks | −11 | −25 | | |
  | a second engine, built apart (*An engine on its crank*): the whole program on it at the car's pace, three times 75 s | −11 | −23 | −11 | −39 |
  | the same engine under the rules alone, `tools/idletwin.py`, an hour | −14 | −27 | −13 | −42 |
  | **a reader who had not seen any of this**, the question alone: a replay of their own on 16 stops, and on 20 older ones | −10 | −25 | −13 | −46 |

  All *modelled*; what the desk cannot show is the engine. The spark's lever taken
  for half to two and a half times what was measured, it stays 9 to 19 % better; at
  four times it would be worse than today's. **The deep falls go to about a half, not
  to a quarter**: a deep fall is the burn before, done already as the spark is set, and
  the replay lets an earlier spark mend it. The figure hangs on the measure too — against
  a mean of two seconds −46 %, against one of 0.6 s −72 (the first line's).
- **What the reader's check adds** (24/12, *measured* unless marked): the last tooth
  explains 21 % of what the past leaves unsaid of the next half turn, over half with
  the byte's rounding taken off, and nothing when shuffled or made up; the wheel's
  own error is +23.6 rpm before 1 and 4 and −3.8 before 2 and 3, the same to half a rpm
  from stop to stop, two more with the A/C on, and six to seven more on 1 and 4 at
  840–900 rpm — **a cold or a fast idle would have those two fire up to 1.7° late**.
  A tooth read with 5 rpm of jitter would cost a third of the gain; today's is clean
  (no false one in 94,940 half turns). As the clutch takes hold it changes next to
  nothing (*modelled*, seven of them). On the wrong half of the wheel the gain is lost
  and the halves fire 9° apart, which only `D348` shows.
- **Will the ECU keep up** (*the owner*, the same evening: simulate it at the car's
  pace too, in case the factory had a reason): yes. The candidate's image, 1,589
  strokes of the warm idle: the spark is set 0.98 ms after the mark for 0.93, 7.6 ms
  before the coil has to be charged; nothing is lost and nothing else waits longer.
  Slowed further, the ECU gives way at the same places with the term and without it,
  the spark last, at more than four times slower. Why the factory's way is as it is,
  and the tables: the same section.
- **What that check found, and mended.** The law as first written divided the
  ring's *newest* tooth, as the ECU's own limits do. That is the tooth before the mark
  at the idle, by some 0.15 ms; from about 1,000 rpm it is the one after, without the
  wheel's error, **and cylinders 1 and 4 would have fired 8 to 14° before 2 and 3 at
  1,200–2,100 rpm with the pedal released**, where this spark runs on the car too. No
  run at the idle, at either pace, had shown it. Mended, the image's sparks from 1,024
  to 2,400 rpm are release 11's to half a degree in the mean, both pairs alike; at the
  idle the two forms are one (the same two minutes −8.6 and −9.0 % of the steps, the
  curves halved beside both), and the table above holds.
- **A tooth read wrong** (the loop closed at the desk; one stroke in eleven): 10 %
  off moves the next strokes by 3 to 6 rpm, where it is 1 or 2 in release 11; at half
  and at one and a half times its length the ECU's own limits fire the stroke 10 to
  13° off in every image. On the car none of 122,837 steady strokes was 10 % off, 48
  more than 5 (*measured*). Noise of 1 % on every tooth, ten times today's, takes the
  whole gain; 3 % makes the steps 17 % larger than release 11's. **An error of the
  wheel's that has moved is the one to fear**: every tooth 1 % longer (8 rpm) takes half
  the gain, 3 % makes the steps 39 % larger than release 11's. So **after anything done to
  the crank's sensor, G28, or its sender wheel on the crankshaft the two constants are
  read anew**, off one captured idle (`D348` against the time), the setting at nought
  until then. Not for the flywheel or the clutch: they have no part in the wheel's error,
  and one look at a warm idle after one of another mass is enough (*Its known
  limits*, above).
- **"The ECU will count fewer misfires at the idle"** (*modelled*, 480,000 strokes of
  `94`–`132` run again: its roughness over 4 units 0.12 times in a thousand strokes
  for 0.71, its mean where it stood, so the trim would see nothing) — **not so on the
  car** (*Read on the car*, above): the scatter of the roughness a fifth larger, no
  fewer counted, the means moved and the trim with them. The replay changed the spark
  and kept the recorded strokes. **`DrvMisfIdle` before it and after is not the same
  yardstick** stands, for the other reason.
- **With the curves halved beside it** the replay has a little more in the steps
  (−15 to −18), the second engine nothing, the reader a point, and all three give the
  slow swing back (−5, +20 and +1 %); and off the idle, rolling with the pedal
  released at 1,000–2,400 rpm, they move the spark 1 to 3° earlier (the desk), which
  the term does not: **the last tooth alone**.
- **The lambda swing is out of it**: with none at all the slow swing would lose 14 %
  and `IdleHealth` 0.8 (C51 then; `docs/engine-health/plan.md`, *Release 13*, 8).
- **How it would show**: by C43, two minutes against two in one stop, where the same
  setting against itself differs by 1.9 %. The spark fired is on the bus, so a wheel's
  error put on the wrong half shows within a second.

**Taken into the plan by the owner, 25/12, and built into release 12** with the order
of blocks, **in force by itself** (his wish, 24/12) **and at setting 0 release 11's
idle, switched over CAN**. Two readers who had no part in it read the image from its
bytes and ran it on their own: one found that the law lost sparks at a supply under
7.5 V, which is mended; of the image as it stands both said that it may be written,
and it passed the gate, 53 checks of 53. **What only the car could show, it has
shown** (*Read on the car*, above): the idle is calmer by what the desk said; the
trim's four moved otherwise than *modelled* (about a step more for 3, two thirds of
one less for 1 and 2); the ECU counts no fewer misfires.

**Two settings against each other in one stop — why** (C43 until then).

*New 24/12.* The injection's end (*When the fuel is injected*) and the last tooth's like are a few per cent each, and two drives differ by
about that: the burn's scatter by 6 % from drive to drive, the steps by 4. **In
one 20-minute stop, one minute against the next with nothing changed, the two
halves differ by 2.3 and 2.6 %** (22 pieces of ten captures; `IdleHealth` itself by
5 to 7 % in ten minutes, 3 to 4 in twenty-five). So the ECU would
change between A and B by itself every two minutes and say which on the bus: the
stabiliser's law, the injection's end, the swing. A difference of
5 % shows in one stop, 3 % in three. *What it takes*: our code behind the
lookups and cells in the tuning's record, all at nought until asked for;
the design first, the gate as ever. **It is also what the idle's twin lacks**
(`tools/idletwin.py`): changes made on purpose. **Built into release
12**: `tools/ecutry.py` asks for it, `tools/abtest.py` reads
it; **its first order, 25/12, knew the steps' difference to ± 2.5 % in 24.6 minutes**
(95 %; `135`). **The radiator fan is to be read off the
supply and its windows kept apart**: at 13.7 points it is larger than anything the
ECU could change (`docs/proposals.md` A8).

**The venting valve's test opened more gently — why** (C44 until then).

*New 24/12.* Once in every drive, 18 to 26 s into its first long warm stand, the
ECU opens the tank's venting valve faster than its lambda loop can follow
(*The venting valve's own test*): the cylinders run 5–6 % lean for
two to three seconds, and `IdleHealth` stands 7.4 ± 1.7 points higher over the
fifteen seconds about it (*measured*, 14 runs), at 60 and more in 8 of the 14.

- **The change**: four bytes of the curve `0x98E8`, `0x98F5`–`0x98F8` `1F 40 9C FE` →
  `18 24 50 B2`. The answer comes half a second later and the leanest is 2.3 % for 4.9
  to 6.4 (*modelled* on the loop's own rule; the curve run on the ECU's code).
- **Not the first three alone**, as this was first written and built: with full opening
  still at 14 s the valve makes up its gentle start at the end, and a sound valve's
  weak answer, a quarter of the car's usual one, is filed as P0440 where release 11
  passes it (*the desk*, 24/12). The fourth byte moves full opening to 17 s; the
  weakest answer that passes is then release 11's or a little weaker, and a stuck valve
  is filed after 17 s for 14 (*The venting valve's curve*, above).
- The test itself stays as it is — its answer, its limits, P0440. *The other way*,
  the answer taken at 6 counts for 10 (`0x7CF3`), weakens it.
- **What it gives**: most of those seven points, once a drive. **In release 12**;
  it was worth a place on the next image, not an image.
  Read on 070 and the fifteen seconds in every drive's first long stop; **its first
  run on the car**, `134`: the valve to 30 %, the answer 12 s after it began to open,
  no P0440, the idle no rougher through it.

### Release 13 — what release 12's drives asked for; written 26/12/2026

*The owner*, 26/12/2026, on `136`–`138` read: the trim's centre and room, a quicker
trim, the step at 5,000 rpm back, a little fuel for cylinder 4, the idle's injection
ended thirty teeth earlier by itself, and with them the clearing's length, the lambda
loop's jump and the probe's threshold as a setting to try
(`docs/engine-health/plan.md`, *Release 13*: the nine, why each, and what is
predicted). **`cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target-closed-cut-cap-tooth-early-vent-tel9`**,
**release 13**, SHA-256
`19f75bf9dfdf72603f5d745ed1429bb5dbb40d5d10ccacd63a50d120b1743ce9`, stands on
release 12's recipe; 2,385 bytes from release 12's image. **Built at the desk and
through the gate, written over release 12 the same evening (20:35–20:52) and the image
in the ECU; what its first drive and two orders said is `changelog.md`, *Release 13*, and
`docs/engine-health/evidence.md` S1, *Release 13's stop*.** (Built three times that night
under the one number, as an image not yet in the car is: the first, `b829ab3c…`, had
no RESTORE of the idle's setting; the second, `4582e5b0…`, had it with the tuning's
part of bank 8 five bytes over its bound, `m59tune.END`, which `test_m59tune.py` caught
and the gate had passed — from its format 8 the gate holds an image's bytes to their
places, and `m59bus.py --freeze` refuses such code; *The gate before a write*.) Made in
one line:

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_12 --release 13 --code 4
    --stands tooth48+early30
    --maps '{"fuel": {"1": {"idle": [131, 128], "2000": {"36": [131, 129], "43": [131, 130]}, ...}, ...},
             "spark": {"5000": {"130": [60, 60], "140": [58, 58], "150": [57, 57], "160": [55, 55], "180": [52, 52]}},
             "jump": [35, 8]}'
    --why ".." --write
```

**The maps.**

- **The idle's own four**: 128 / 131 / 137 / 132 on 1 / 2 / 3 / 4 for 131 / 127 / 136 /
  134, the sum 528 as it was. From 0x6B2 the car's own trim stood on exactly that four
  for the whole of `137`'s 26-minute stop and the second half of `136`'s second, cylinder
  2 at its reach of four from 127 (`evidence.md` S1, *What the four ask for since release
  12*). The trim's reach is counted from them, and 5555 on the display is them.
- **The spark**: the main map's row at 5,000 rpm at the loads 130, 140, 150, 160 and
  180 is 60 58 57 55 52 again, the original's and release 10's, for release 11's 61 59
  58 56 53 (a recipe's `spark` cell is [the original's, the new one]). The rows at
  4,000 and 4,600 rpm keep release 11's steps. **The spark by the intake air is
  release 11's**, whose row at 5,000 rpm stands a step lower from 20 °C on than
  release 10's: in such air the spark at 5,000 rpm is now a step later than release
  10's was, which nobody asked for and which costs 0.3 to 0.5 % of torque there. Left
  so: release 11 took that step for the knock in warm air at 4,572 rpm, which is
  weighed between the rows at 4,000 and 5,000 (*Release 11*, above), and a step
  later in warm air is the cautious side.
- **The fuel off the idle**: in the rows at 2,000, 3,000 and 4,000 rpm, at the load
  columns 36 and 43, cylinder 4 has +2 and +1 and cylinder 1 −2 and −1 (a `fuel` cell
  is [the byte in `from`'s map, the new one]). Between 43 and the column at 50 the
  ECU's own interpolation fades it out; from 50 up, where 5th at 65 to 85 km/h runs
  and `probedrive.py` read the mixture level, nothing moves. The row at 1,480 rpm is
  the idle's side and untouched. The four's sum is the same in every cell.
- **`jump`**, new in a recipe's `maps` (`m59img.jump_cells`): the lambda loop's jump in
  the two cells the warm idle runs between, `0xA5E7`–`0xA5E8`, [the original's 35, the
  new one] — here 8 for `swing6`'s 20, the ramp's two left at 6 (*The lambda
  controller*). An even 4 to 34: the code keeps 2 × ⌊raw / 2⌋, and a jump of nought is
  a loop that only ramps.

**The image's own setting** is `tooth48+early30`, 49 in `0x06CBD` for 1: the last
tooth's law as on release 12 and the injection ended thirty teeth earlier, standing at
the idle with the pedal let go (*The injection's end*, above). Nothing of the code
moves for it. `--stand tooth48` is release 12's idle, `--stand 0` release 11's.

**The code**, version 4 of `tel9_code.json` (7,940 bytes in 26 runs; versions 1 to 3,
releases 10 to 12, are what they were, byte for byte):

- **The trim's rule** (`m59tel.RULE_13`; the routine now at `0x230A0`: with its
  three steps and its count by fours it is fifteen bytes more than stand free
  before bank 8's frames, where it was):

  | | release 12 | release 13 | |
  |---|---|---|---|
  | a window | 256 evaluations, 39 s | **64, some 10 s** | the count of evaluations goes up by four, and an evaluation is summed in 64ths of a unit for 16ths: a window's sum for the same mean roughness is the same number, so the targets' four words and every threshold keep their unit (4,096 a unit) |
  | the dead band | 0.3 of a unit | **0.5** (2,048) | a quarter of the evaluations is twice the noise in a mean |
  | a step | 1, or 2 from 0.9 apart | **1, 2 from 0.9, 3 from 1.3** (3,687, 5,325) | one more for each passed, and the most that leaves both inside the reach and the range |
  | the reach | 4 steps | **6** | the range stays 124–140: from 137 cylinder 3 has three up |

  Everything else is as it was: the roughest less its target fed and the smoothest
  leaned, the four's sum unmoved, every step kept as a SAVE is, the targets (1 and 3
  at −0.3), the limits of speed, the settling, the requests that switch it off.
  **Replayed** (`cylfuel.py trim CAPTURE... --release 13 --centre 1=128 2=131 3=137
  4=132 --target 1=-0.3 3=-0.3`) on the 29 warm stops of `115`–`138`: the four 0.093
  of a unit from their targets for 0.145 with release 12's centre and rule, 0.147 for
  0.231 over a stop's first three minutes, twice the steps an hour (75 for 38).
  *The table above said of a window of 64 that it chases the noise*: that was at a
  dead band of 0.3, five times the steps for nothing; at 0.5 it is twice the steps
  and a third of the distance gone.
- **The clearing's frame** (`CLRFAULT` on 0x6B8, bank 5): before the key's first byte
  is compared, the object's configuration has to say eight received bytes (`8x`), as
  every request of the fuel's, the tuning's and the trial's is held (the audit's
  A016.4, `docs/proposals.md`'s C21). A frame of seven could else pass on a last `T`
  left in the object by a clearing before it. **Run on the whole image at the desk**
  (the gate's requests): frames of 7, 8, 7 and 3 bytes of the key, a wrong key and 8
  again clear 0, 1, 1, 1, 1 and 2 times on release 13 — **and 0, 1, 2, 3, 3 and 4 on
  release 12**: behind one whole clearing every frame that brings the key's first
  bytes passes there, the object holding the rest. Nothing on this bus sends 0x6B8
  but the tools and the converter's gesture, which send eight.
- **The front probe's threshold as a setting** (`m59try.py`, bit 6). The lambda
  controller compares the probe's byte with `0x71A9` (125, 435 mV) at `0x4C71`; that
  compare is now a call into the common area's last nineteen bytes (`0x06CED`), which
  runs the very instruction where the setting in force has no bit 6, and else goes
  on into bank 9: **138 (500 mV), or 148 (550 mV) with bit 2, while the car stands at
  the idle with the pedal let go and the trial's cells are whole; 125 everywhere
  else.** The flags come back as the compare leaves them, and of the registers only
  those the controller loads anew before it reads them are used. Higher, rich is seen
  later and lean sooner: the mean mixture goes richer, the loop's turn no longer.
  **Off by itself**: no recipe's own setting has the bit. An image before release 13
  refuses a request with it, and `tools/ecutry.py` does not send one there.
  **The image on the desk's engine** (`m59loop.py`, the lambda loop closed, burns
  without scatter, 30 s a setting): lambda 0.9993 with the image's own setting,
  **0.21 % richer from 500 mV and 0.42 % from 550 mV**, the loop's turn 2.06, 2.10
  and 2.10 s, the idle within a rpm. *What this probe makes of it only the car
  says* (`plan.md`, *Release 13*, 9); `tools/abtest.py` prints the controller's
  mean under each setting of an order and the shift between them.
- **The kept setting dropped by a request** (`m59try.OP_RESTORE`; *The order*, above):
  nine instructions in bank 9's part, 28 bytes; the tuning's dispatch in bank 8, which
  fills its room to the byte, takes TRY, STAND and RESTORE as one range of operations
  in the ten bytes the first two took. **Why**: release 13 is the first image whose own setting is not
  release 12's, and the converter's parking-brake gesture asked for "the law on" by
  the value 1; with a RESTORE it asks for "the image's own" and every later default
  — another injection end, another threshold — needs no new converter.

**What reads it**: `m59tel.trim_rule(13)` in `tools/livepage.py` (the window's 64, the
dead band, the track's six steps) and in `cylfuel.py trim --release 13`;
`tools/firstlook.py --release 13` expects 49 in force and none kept;
`tools/ecufuel.py`, `ecutune.py` and `ecutry.py` take `--release 13`, and
`ecutry.py --restore` sends the new request. **The converter needs its 9.1 with
it** (canfuel's `changelog.md`; flashed after this image's write and its drive,
*the owner's* order — `docs/engine-health/plan.md`): 7.x to 9.0 show "not known"
for a byte five or six steps out, where 9.1 shows a 1 or a 9, and 9.0's parking
brake asks for `tooth48` alone, where 9.1 sends the RESTORE — a gesture not made
on this image before 9.1 (tried on it 27/12, *the owner*: in order).
**A 1 or a 9 is "four steps and more", so a number need not name its four**
(27/12/2026, the audit's A020 K01.1): of the 1,045 fours the trim may stand on —
each byte within six of the image's own and inside 124 to 140, the four's sum kept —
648 have a number of their own and 397 share one; 798 numbers in all, 9911 and 9119
standing for nineteen fours each. A number with one digit at most at 1 or 9 names its
four (the others give that byte, the sum being kept); of the 270 with two and more,
150 stand for several — and the digits' sum does not say which: it is 19, 20 or 21 of
those (A021.2). `m59tel.display_fours(number, own, reach)` lists the fours a number can
stand for, and a photographed CylConfig is put into bytes only where `display_four()`
gives one (8158, 27/12: 131 / 125 / 137 / 135) **and the four are the trim's own**,
nothing saved or set over CAN. Whether a four has a byte past its digit is the other
question, `display_unclipped()`, which `tools/ecufuel.py` asks before it sends one. On a capture the four are 0x6B2's, exact.

### Release 14 — the centre for the earlier injection, the spark back in warm air and at a light load, the freeze frames on the bus; built 27/12/2026

*The owner*, 27/12/2026, on the open proposals for the ECU read one by one: C47, C49,
C60, C62, C63 and C64 of `docs/proposals.md` into one image, at once; C52, C53, C57,
C58 and C66 not, C65 not yet, closed since (`docs/engine-health/plan.md`, *Release 14*: why each, and
what is predicted). **`cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target-closed-cut-cap-tooth-early-vent-warm-light-tel9`**,
**release 14**, SHA-256
`3c219aa27503281a3564a8085e6b4c0798d42be705212c21774a5a7f6db47c3e`, stands on
release 13's recipe; 2,681 bytes from release 13's image. **Built at the desk and
through the gate; written 27/12/2026, 21:28, in the ECU to 28/12, 00:55, read on `143`–`145`**
(`changelog.md`). **Built anew the evening of 27/12/2026** (*the owner*,
on the audit's A023.3 — *The flag's step above 4,000 rpm*, below): the first build,
`afbe1dae…0d85`, never ran — its one write stopped at 20 %, 27/12, 20:29 — and its
verdict is taken out of `preflash.json`. Made in one line:

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_13 --release 14 --code 5
    --stands tooth48+early30 --idle 1=129 2=127 3=138 4=130
    --maps '{"spark": {"1800": {"30": [61, 69]}, "2000": {"30": [63, 71]}, "2600": {"30": [65, 73]},
                       "3000": {"30": [65, 73]}, "3200": {"30": [65, 72]}, "3600": {"30": [67, 70]},
                       "3800": {"30": [67, 68]}},
             "closed_load": [22, 26, 30, 44],
             "closed": {"1800": {"26": [45, 66], "30": [46, 69]}, "3000": {"26": [51, 72], "30": [53, 75]},
                        "4000": {"26": [53, 68], "30": [57, 69]}},
             "warm": [[26, 30], [22, 26]]}'
    --why ".." --write
```

**The maps.**

- **The idle's own four, the trim's centre: 129 / 127 / 138 / 130** on 1 / 2 / 3 / 4
  for 128 / 131 / 137 / 132 (C60, its way (a): the earlier injection kept, the centre
  moved to where the four rest with it). Under `early30` cylinder 1 reads rougher and 2
  smoother, and release 13's trim stood 130–131 / 127–128 / 139–140 / 129–131 through
  `141` and `142`, **cylinder 3 on the ceiling of 140** through the whole of `142`'s
  order (the audit's A022.3). **The centre is that four with every byte one step
  lower** — 130 / 128 / 139 / 131 less one: the differences between the cylinders are
  the measured ones, cylinder 3 has two steps to 140 for one and cylinder 2 three to
  124, and all that `140`–`142` showed lies inside. **The four's sum is 524 for 528**:
  0.8 % of fuel at the idle the lambda loop puts back, some +0.8 % in the idle's
  adaptation by that alone (`docs/engine-health/lambda-adaptation.md`). The limits stay
  124 to 140 (`m59tel.FUEL_LOW`, `FUEL_HIGH`: the SET's, the kept records' and the
  tuning's too) and the reach six steps. 5555 on the display is the new four.
- **The released pedal's spark by the intake air** (C47): the curve at `0x0BB36` 30 /
  30 / 26 for 30 / 26 / 22 — the idle's spark as in cool air up to 60 °C of intake,
  3° later for 6° from 80 °C (*The released pedal's spark by the intake air*). Under
  40 °C nothing changes.
- **The spark at a light load** (C49): the main map's column of the load 30 eight steps
  (6°) earlier at 1,800 to 3,000 rpm, **fading to nothing at 4,000** — 69 71 73 73 72
  70 68 67 for 61 63 65 65 65 67 67 67 at 1,800 / 2,000 / 2,600 / 3,000 / 3,200 / 3,600
  / 3,800 / 4,000 rpm — and to nothing at the loads 20 and 40. By C49's reading the
  spark stood 5 to 12° under the ECU's own best there; after it nowhere over it. **The
  released pedal's table brought along to its row at 3,000 rpm**: its load axis 22 / 26
  / 30 / 44 for 22 / 26 / 36 / 44, its cells at the loads 26 and 30 — 66 69 and 72 75 at
  1,800 and 3,000 rpm, **and 68 69 at 4,000 rpm, release 13's row put on the new axis**
  (68 at 26 and 70 at 36 there). The closed-throttle flag's turn then steps the spark,
  by the maps (`sparkmap.py closed`), −1.25 to +2.5° at 1,800 to 4,000 rpm and the
  loads 26 to 44 (release 13: −0.5 to +3.25), **and above 4,000 rpm what release 13
  steps, to a step of the map** (*The flag's step above 4,000 rpm*, below).

**The code — version 5** (`tel9_code.json`; version 4 is release 13's, byte for byte).

- **The freeze frames on the fault page** (C64): 0x6B6's page 6 is made in bank 9 now
  (`m59try.build_order`'s `page`, called through the trampoline with `PAGE_CALL`; the
  records' three parts are `m59tel.fault_record_code`, the code they always were), and
  behind the last record it sends each slot the ECU holds in four frames (`frames.md`,
  page 6). **All ten slots, not slot 0 alone**: a second fault's conditions cost
  nothing more. It reads the table and writes nothing of the ECU's. Bank 8's frames
  are 312 bytes shorter for it (`235F8`–`23A85`).
- **The trim's window held to a check** (C62, the audit's R6 E02.1 and A022.6): the
  four sums and the count the next step is made from are in the kept RAM
  (`C770`–`C778`), which nothing held. At every evaluation the nine bytes are held to
  a byte made at the one before — `FF` less every byte of them, bit by bit
  (`m59tel.sums_check()`), in `E8F3`, a byte of message object 15's that outlives no
  key — and **a window that does not fit is thrown away whole**: no step, the four as
  they were, the evaluation the first of a new window, and a count of such windows
  since the start (`E8F4`, to 255) on the fault page. At the desk each of the 72 bits
  of the sums and the count and the 8 of the check turned in turn after 63 evaluations:
  none steps, each is counted once; with no bit turned the step is made as on release
  13 (`m59tel.checks_tel8`, *the window is held to a check of its own*). On release 13
  the same run moved the four at 22 of 64 bits. **The count is of mismatches found, not
  of every window lost** (the audit's A023.5): a changed bit that turns the count itself
  to nought — possible where 1, 2, 4, 8, 16 or 32 evaluations stood in it, never at 63 —
  begins a new window before the check is asked. The four stay as safe; the event goes
  uncounted, so a count of nought does not prove that no window was lost.
- **The trim's half-made window dropped where the idle's setting changes** (C63, the
  audit's A022.4): a request that really changes the setting in force — a STAND, a
  RESTORE, an order's start, each pass of an order and its end, by a STOP, by itself or
  by lost figures — empties the window and begins the settling anew (`T_N`,
  `T_SETTLE`); a request refused or one that changes nothing leaves the trim alone; the
  four are kept in every case. At the desk over all 64 fillings of the window
  (`m59try._order_checks`).

**The flag's step above 4,000 rpm — why the image was built twice** (the audit's
A023.3, 27/12/2026). The released pedal's table ends at its row of 4,000 rpm, and
that row stands for every speed above it; the main map goes on, to rows at 4,600,
5,000 and on. The first build (`afbe1dae…0d85`) raised the main map's cell at 4,000
rpm and a load of 30 with the others (75 for 67) and the table's row with it (73 76
for 68 and 70): right at 4,000 rpm, and above it the table stood 6° over release 13's
where the main map came back to release 13's by 4,600 rpm. **By the maps** the flag's
turn stepped −3.5° at 4,600 rpm and a load of 30 (the table over the main map; +2.5
on release 13), which the audit reckoned. **On the car it is more**: the intake-air
map (*The spark by the intake air*) acts with the pedal held alone — the sum jumps
over it with the pedal released (`0x20F45`) — and from 4,000 rpm it takes spark off
from 10 °C of intake (`air2`). **Read on the whole ECU at the desk** (`preflash`'s
engine, the pedal held and released at one load, the two images side by side; the
released spark less the held one, a load of 30):

| | 10 °C | 20 °C | 40 °C | 60 °C |
|---|---|---|---|---|
| 4,300 rpm, release 13 | +1.5 | −0.75 | −1.5 | 0 |
| 4,300 rpm, the first build | −0.75 | −3.1 | −3.75 | −5.25 |
| 4,600 rpm, release 13 | +2.9 | 0 | −0.75 | +0.7 |
| 4,600 rpm, the first build | −3.1 | **−6.0** | −6.75 | −8.35 |
| 5,000 rpm, release 13 | +3.75 | +0.75 | −1.5 | 0 |
| 5,000 rpm, the first build | −2.3 | −5.25 | −7.5 | **−9.0** |
| **the image as it is**: 4,300 rpm | | −1.5 | | |
| 4,600 rpm | | **−0.7** | | −3.1 |
| 5,000 rpm | | | −2.3 | |

(negative: the spark earlier with the pedal released; at 2,000 to 4,000 rpm the two
images step alike to 40 °C, and at 60 °C the first build 3° earlier, C47's — which is
what is left of it in the image as it is, beside a step of the map.) **No risk
to the engine** — the released pedal's spark there was no earlier than the factory's
own main map gives at a load of 40 at the same speed — and **a corner seldom met**: on
seven drives (`115`, `116`, `120`, `132`, `136`, `137`, `140`: 176 minutes moving,
5,818 turns of the flag) eight turns with the spark on both sides at 4,000 rpm and over
at a load of 24 to 44, all at 4,166 to 4,451 rpm, −1.5 to +4.5°. **But a step of 6 to 9°
at a pedal held on the switch is what release 7 was made to take away**, and the plan
held release 14 to "within 4°" — so *the owner* had it built anew before the next
write: the raise ends at 4,000 rpm in the main map, running out from 3,000, and the
table's last row is release 13's. **`sparkmap.py closed` reads its step to the table's
last row alone**: what holds above it is read on the gate's engine, as here.

**What it costs**: bank 9's part `25A40`–`25F6D`, 1,325 bytes (656 on release 13), 8,336
left in the bank; bank 8 as full as it was, the trim `230A0`–`235B1` and the frames
shorter, the tuning unmoved. No new kept cell: 71 of the window's 128 in use as before.
Two calls into bank 9 an evaluation of the roughness and one a fault page; the gate's
processor and bus figures are in the repository's README (*What it costs the ECU*).

**What reads it**: `tools/ecuframe.py --faults` (the slots in words, the thrown windows),
`tools/livepage.py` (a fault's tile with its freeze frame, in the temperatures' place
while the memory holds one),
`tools/firstlook.py --release 14` (the image's own four, the thrown windows at nought,
the slots read whole where any are held), `sparkmap.py warm`; `tools/ecufuel.py`,
`ecutune.py` and `ecutry.py` take `--release 14`. **The converter stays 9.1**: it takes a
fault page only where b2 names the record it waits for, so a slot's frames pass it by
(a code on the display may take a round of the slots longer to change), and it counts
CylConfig from page 9's four.


### Release 15 — the trim's target by the counts; built 27/12/2026, written 28/12/2026

*The owner*, 27/12/2026 night, on release 14's first stops read (was C67 of
`docs/proposals.md`; `docs/engine-health/plan.md`, *Release 15*: why these figures, and
what is predicted): **the trim's target alone**, built on his word the same night.
**`cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-tel9`**,
**release 15**, SHA-256
`14a6bda0a99a547525ed977d671ee402686b6459540b994f2cb5c46c10881395`, stands on
release 14's recipe; 7 bytes from release 14's image — six of the four words at
`0x06CC0` (*The trim's target*, above: `66 06 9A 01 00 00 33 03` for `CD 04 CD 04 00 00
00 00`, cylinders 1, 3, 4, 2) and the release's number at `0x06CCA`. **Built at the desk
and through the gate; written 28/12/2026, about 01:10, in the ECU to 28/12, 20:36, read on
`146`** (`changelog.md`: the target met on both warm stops). Made in one line:

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_14 --release 15 --code 5
    --stands tooth48+early30 --target 1=-0.4 2=-0.2 3=-0.1 --why ".." --write
```

**A `...-tel9` recipe's `target`** (`tune_recipes.json`; `m59tune.py recipe --target
C=UNITS ...`, new with this release) gives the trim its targets anew, whole, in the
place of those its `from` has — a cylinder left out stands at nought, not at what the
image before gave it; a recipe without the field keeps its `from`'s, byte for byte
(release 14 builds to its own SHA-256 as before). `m59tel.target_data` holds the words
and refuses targets more than a unit apart; `tools/livepage.py` reads a release's
target from its own recipe first. **The code is version 5, as release 14's**: the rule
adds the four words to the cylinders' sums at a window's end, whatever they hold.

**What stays as release 14's**: the centre 129 / 127 / 138 / 130, the reach of six
steps and the range 124 to 140, the rule (64 evaluations, the dead band 0.5 of a unit,
steps of one, two from 0.9 and three from 1.3), the idle's own setting
`tooth48+early30`, every map and every frame, and the compatibility the kept records
are bound to. `tools/firstlook.py --release 15` expects the image's own four and 49 in
force, none kept; `tools/ecufuel.py`, `ecutune.py` and `ecutry.py` take `--release 15`.
`cylfuel.py trim CAPTURE... --release 15 --centre 1=129 2=127 3=138 4=130 --target
1=-0.4 2=-0.2 3=-0.1 --carry` replays it.

### Release 16 — the controller held at full load, a spark of each cylinder's own, the converter's test on a page; built and written 28/12/2026

*The owner*, 28/12/2026 (`docs/engine-health/plan.md`, *Release 16*: why each, and what
is predicted): release 15 and four things, **built at the desk, through the gate and
written the same day**.
**`cylh-adv8-swing6-jump8-throttle-gate-wot7-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each-tel9`**,
**release 16**, SHA-256
`133934aa83c4f9aba529064257309a22c955e20a3e0ae9a473f8a713377e4428`; 3,048 bytes from
release 15's image — our code laid out anew, 8,690 bytes of it for 8,256, and 75 of
the checksum's balance —, 9,400 from the original. **The code is version 6** of `tel9_code.json`.
**Built anew 28/12/2026, evening, on the audit's A027.1** (the guard, below; the first
build, `75a8b327…7d2c`, was never written and is not to be: `preflash.json` has no
verdict of it any more). Made in one line:

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_15 --release 16 --code 6
    --stands tooth48+early30 --fold "full 4000=1, full 4600=1" --why ".." --write
```

- **The lambda controller held at nought while the full-load flag stands** (C71, variant
  B; `m59try.FULL_STUB`, `FULL_HOOK`). The 10 ms update tests "the controller alive"
  (`0x04BF7`: `JBC FC,4,0x4C11`, the hold of `C802` at nought); the three bytes are a
  jump to twelve of ours at `0x06C80`, which make the same test and take the same hold
  with `88` bit 0 set: `JBC FC,4,rest; JBS 88,0,rest; LJMP 0x4BFA; rest: LJMP 0x4C11`.
  No cell of ours, no state: the factory's own hold, taken in one more case. **Where it
  acts**: at any engine speed from a hundred seconds behind the start on, before that from
  4,200 rpm or after ten seconds of an open plate (*Who closes the loop, and when*). **What it leaves**: the loop's
  verdict, the adaptations' gates (they stand on `88` bit 0 already), the overrun's
  cut, the loop at any held pedal. `146`'s lift on the desk: 0 of 40 moments carried
  into the pull, by the controller's own seconds (*The ECU at the desk driven by a
  recording*).
- **A spark of each cylinder's own** (C72; *A spark of each cylinder's own*).
  `0x0F0D0`'s `JBC 8B,2` becomes three NOPs (`m59tune.CYL_SWITCH`), so the factory's
  sum always adds the slot's byte `D3CD` + slot, and **our code writes the four every
  pass** (`m59tune.CYL_TERM`): four `00` straight from bank 8 while the four cells
  stand at nought, else through bank 9's `cyl` (`m59try.CYL_CALL`). **The rule**
  (`m59tune.cyl_step`, the byte its negative: a larger sum is a later spark): a cell's
  steps times two fades, the engine speed's from 3,000 to 4,000 rpm (`A4` 75 to 100)
  and the load's from `A6` 110 to 138 — the common spark's own —, rounded; whole from
  4,000 rpm at full load, **nought under 3,000 rpm and under a load of 110**, so
  neither the idle nor part throttle sees it. **The guard is the tuning's own**: with
  any cylinder's cell earlier than nought it watches the four retards, and at 6 °CA of
  any of them drops every step earlier — the common ones and the cylinders' — to the
  key's end; a step later stands. **The routine reads the four retards itself, once,
  before it writes a byte** (the audit's A027.1: as first built it wrote the four from
  the record's flag as the pass found it, `step` read the retards behind it, and a step
  earlier stood in `D3CD`–`D3D0` for the one pass that found the guard fallen — the
  ignition read it in one run of four on the whole board): with the guard fallen or any
  retard at 6 °CA a step earlier is written as nought, and the routine's answer
  (`m59tune.CYL_FALLS`) has `step` seal the guard in the same pass where a step earlier
  was wanted, its own or the common one last given. **The common step's own hook still
  adds before `step` reads** — one computation of the spark, in every image since
  release 10; read first from release 17 (*Release 17*, below). **The cells** are `cyl 1` to `cyl 4`, numbers 11, 14,
  17 and 20 of the record (`m59tune.CYL_FROM` 16), −8 to +7, asked for with
  `tools/ecutune.py --cell "cyl 4=1"` like any other, kept by a KEEP. **As written the
  four are nought and the image fires as its maps say.** The knock control goes on over
  each cylinder as it does.
- **What a cylinder's step moves in what is read**: 0x280's b1 and 0x6B4's spark carry
  the computed cylinder's own figure, b4 does not — `tools/knockbus.py` says so first
  where a cell stood off nought and leaves the reading to `ecuframe.py --knocks`, the
  frames' four retards; the converter's PullRetard, DrvRetard and Knocks are those four
  retards already (0x6B5) and stay right. `lab/pulls.py` has each cylinder's step in
  its rows (`own1`–`own4`), `tools/tunestep.py` judges each cylinder's search, the live
  page's tuning view shows the cell.
- **The common spark one step earlier at 4,000 and 4,600 rpm at full load**: `--fold`,
  as release 11 folded what was found by driving — the main map's rows of 3,600 to
  4,600 rpm from a load of 130, 19 cells, by the tuning's own weights (a whole step
  from 140 at the two rows, their share at 3,600 and 3,800 rpm and at 130); the knock
  as a rate on release 15's maps has that stretch clean
  (`docs/engine-health/refuted.md` D21, *The knock as a rate, by cylinder*). Release
  11's step of two there was taken back to the maps' own in warm air: this is one.
- **The converter's test on 0x6B6's page 10** (C70; *The converter's diagnosis*;
  `m59bus.REST_PAGES[10]`, `CAT_PAGE`, `frames.md`): six cells read and sent. **The
  frame goes through eleven pages for ten: 400 ms a round for 360**
  (`m59bus.page_ms(release)`), every page a ninth less often; the converter counts pages for its idle-air digit and
  the fault code's walk, which run a ninth slower (22, 11 and 67 s for 20, 10 and 60).
- **What stays as release 15's**: the idle whole — its setting `tooth48+early30`, the
  trim, its target 1 = −0.4, 2 = −0.2, 3 = −0.1, its centre 129 / 127 / 138 / 130 —,
  the fuel's maps, the spark outside the 19 cells, 0x6B2, 0x6B4, 0x6B5 and pages 0 to 9.
  The tuning's record is bound to the release, so nothing of release 15's is taken over
  (and a write empties the kept RAM).
- **Not in it**: C73 (the overrun's bar of the loop whatever the load, one byte: the
  same lift cured, but a released pedal above 1,160 rpm loses its loop at every load —
  the hold does the pull's part alone; declined 29/12 once none of 41 reopenings was
  carried lean, `docs/proposals.md`) and C68 (the trim waiting
  out an arrival: replayed at the desk it brought nothing; declined there).
- **At the desk**: `m59tune.py --image`, `m59try.py --image`, `m59bus.py --image` and
  `m59tune.py image ORIG --recipe NAME` whole; the gate's three checks for it (*The gate
  before a write*, formats 11 and 12); `tools/firstlook.py --release 16` wants page 10 and the
  four cells at nought before the first start. **Written 28/12/2026, 20:36–20:53, in the ECU to 29/12, 02:12: `tools/ecufuel.py`,
  `ecutune.py` and `ecutry.py` take `--release 16`, and every line at the car
  carries it.** Read on `147` to `154`; the spark found over CAN the same night is
  kept in it (`docs/engine-health/plan.md`, *Between the sessions*) and goes into
  release 17's own (*Release 17* there).

### Release 17 — the spark found over CAN the image's own; built 29/12/2026

*The owner*, 29/12/2026 (`docs/engine-health/plan.md`, *Release 17*: why, on what
seconds each value stands, and what is predicted): release 16 with the spark found
over CAN the night of 28–29/12 hardwired, **built at the desk, through the gate, and written
29/12/2026, 02:12–02:29, in the ECU to 04:28**.
**`cylh-adv8-swing6-jump8-throttle-gate-wot8-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each2-tel9`**,
**release 17**, SHA-256
`0c3e085885ab08f37901c7b56571900ec44a97bcc78959522d1f60112c2a3b32`; 1,679 bytes from
release 16's image — 19 cells of the main spark map, 14 of the tuning's set and the
release, our code laid out anew, 8,870 bytes of it for 8,690, and 100 of the checksum's
balance —, 9,484 from the original. **The code is version 7** of `tel9_code.json`.
Cylinders 1 / 2 / 3 / 4 below, a step 0.75 °CA.

- **The common spark, folded** (`m59tune.py recipe … --fold "full 4000=1, full
  5000=1"`): the main spark map one step earlier at full load at 3,600 rpm from a load
  of 140, at 3,800 and 4,000 rpm from 130 and at 5,000 rpm from 130 — 19 cells; 4,600
  rpm as release 16 has it. The two cells over CAN are at nought again.
- **Each cylinder's own spark is a set of the image's, and its default**
  (`--set "…: cyl 1=3, cyl 2=-2, cyl 3=-1, cyl 4=2" --default 1`; *The correction, its
  cells and its limits*): +3 / −2 / −1 / +2 steps. The tuning's record begins on set 1
  wherever it begins by itself — a write, the battery off, a record that does not
  check —, kind DEFAULT, set 1 named in its first byte; set 0 stays nought, one request
  away (`tools/ecutune.py --load 0`), and `--load 1` is the way back. A cell over CAN
  moves from the set's own value (one step a request, −8 to +7 as ever: cylinder 1 has
  four steps earlier left, 4 five). `m59img.own_tune(release)` gives a tool the set a
  release begins on; `tools/firstlook.py`, `tunestep.py`, `ecutune.py --expect own` and
  the live page read it there.
- **The guard read before the common step is added** (was `docs/proposals.md`'s C74).
  The spark's hook — bank 8's part, entered from the ECU's own sum of the spark — had
  added a step earlier by the record alone since release 10, and `step`, once a pass,
  read the four retards behind it. **From version 7 the hook reads the record's guard
  bit and the four retards (`CDF7` + 2 × slot) itself before it adds a step earlier**:
  with the guard fallen nothing is added; with a retard at 6 °CA nothing is added and
  `APPLIED` (`C73E`, 0x6B6's page 0, b7) is left at `m59tune.WITHHELD`, 0x40, which
  tells the pass's `step` to seal the guard — the cylinders' routine takes it as a
  retard at the guard for its own four bytes too, and puts `APPLIED` back to nought.
  A step later is added whatever the retards. (`GUARD_FIRST` 17 is the first release
  the gate holds to it.)
- **The cylinders' four bytes in one pass of four** (`m59tune.CYL_EVERY`). Version 6
  called bank 9's routine in every pass once a cell stood off nought: two weights, a
  multiplication and a division, four more multiplications — some 950 states, 0.12 ms
  of the processor, which at full throttle above 5,000 rpm, where the interrupts leave
  the main loop little over half, stretched a pass by 0.6 to 0.9 ms. **The gate had
  weighed release 16 with its cells at nought, as it was written; with the found four
  kept over CAN it ran over the gate's own limit** — at the desk 11.40 ms a pass at
  5,250 rpm (10.96 allowed) and 12.87 at 6,150 rpm (12.03), and on the car the burst
  of 0x280 every 11.88 ms on `147` and every 12.28 ms on `154` at 5,200 to 7,000 rpm
  (`tools/bursttime.py`). The limit is the gate's own margin over the original's pass
  (*What an image costs*). **Version 7**: `step` reads `APPLIED` and
  the four retards in every pass (fourteen instructions) and calls the routine in one
  pass of four by its own count of the passes — **and at once in any pass that finds a
  retard at 6 °CA or the hook's `WITHHELD`**, so a step earlier still leaves the four
  bytes in the very pass that reads the retard (the audit's A027.1 stands as mended);
  the routine reads the guard first whatever the engine speed and the load, judges the
  common step's guard too (to version 6 `step` did), and **where both weights are
  whole — from 4,000 rpm at a load of 138, where a pass is shortest of time — writes
  each byte from its cell with nothing multiplied**. The weights are 40 ms old at the
  most: at 2,000 rpm a second, a pull in 2nd, 80 rpm of the 1,000 the engine speed's
  weight rises over. **At the gate 10.79 ms at 5,250 rpm and 12.01 at 6,150** (release
  16 at nought: 10.75 and 11.91). The older check of the trim (`m59tel.checks_tel8`)
  lets the bank's latch be written and put back in such a pass.
- **Bank 8** has 30 bytes left under its bound (2 in release 16: the quick way past
  the routine with the four at nought is gone, the image never has them so), bank 9
  7,855, bank 7 19.
- **What stays as release 16's**: the idle whole, the trim, the fuel, the lambda
  controller's hold at full load, every frame, page and rate; the converter (9.1)
  reads nothing this image moves.
- **At the desk**: `m59tune.py --image` (24 checks of the tuning: the guard before
  the common step in 24 cases, the pass of four and the pass with a retard),
  `m59try.py --image`, `m59bus.py --image`, `m59tune.py image ORIG --recipe NAME`;
  **the gate, format 13, 62 of 62** (*The gate before a write*: the image read by
  itself on its set, the maps with the tuning at nought, the common step and the
  guard). `tools/firstlook.py --release 17` wants the record on set 1 with the four and
  every other cell at nought, kind DEFAULT, before the first start.

**What one pass of four leaves open** (the audit's A028, 29/12/2026, after the write;
`docs/engine-health/audit-responses.md`). A byte of the four is up to three passes old
when the ignition reads it. **After a fall from full load** the ignition reads up to
three bytes that still hold a step earlier with the load already under the cells' foot
(A6 110): at 4,600 rpm over 26 to 32 ms, at 5,600 rpm over 11 — two sparks of cylinder
1 at 2.25° earlier and one or two of cylinder 4 at 1.5° earlier than the maps say there
(the gate's engine with the side file, the load let fall at eight moments of a pass).
**A retard that reaches 6 °CA in those passes** clears the four at once and does not
seal the guard: the verdict reads what is wanted now, which is nothing. **With a retard
held at the guard a pass costs more than the gate allows**: 12.20 ms at 6,150 rpm and
10.98 at 5,250, 1.00 and 0.84 over the original's for 0.80 — `step` calls bank 9 in
every such pass, the guard fallen or not. None of the three was held by a check of
format 13; none is mended in release 17, which was in the car when the review came.
Release 18, next, mends the three.

### Release 18 — the cylinders' spark at its edges, the learnt idle air's reset word, cylinder 1 a step back; built 29/12/2026

*The owner*, 29/12/2026 (`docs/engine-health/plan.md`, *Release 18*: why, and what is
predicted): release 17 with the audit's A028.1 to A028.3 mended, the learnt idle air
begun at −1.1 g/s behind a write, and cylinder 1 at +2. **Built at the desk and through
the gate, written 29/12, 04:28–04:45, read on `158` to `161`.** **`cylh-adv8-swing6-jump8-throttle-gate-wot8-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each3-idleair-tel9`**,
**release 18**, SHA-256
`b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7`; 1,300 bytes from
release 17's image, 9,836 from the original. **The code is version 8** of
`tel9_code.json`, 8,935 bytes of it for 8,870; only the tuning's two parts differ from
version 7. Cylinders 1 / 2 / 3 / 4 below, a step 0.75 °CA.

- **`LIVE`, a byte of state** (`m59tune.LIVE`, `E8F5`, the one byte object 15 of the CAN
  controller leaves unused behind our status; not kept, nought at a start): the load
  the ECU's four bytes were made at less `CYL_SLACK` (4 of `A6`), **while a step earlier
  stands among them**, else nought. Bank 9's routine writes it with the bytes.
- **When `step` calls that routine**, pass by pass: at once where the spark's hook held
  its step back (`WITHHELD`); **at once where `A6` has fallen under `LIVE`** — a lift
  from full throttle is met in the pass that finds it (A028.1); at once where a retard
  stands at 6 °CA **and there is something to take away**, a step earlier in the four
  or the common one given (A028.3: version 7 called in every such pass, whatever stood);
  else in one pass of four, as before. The rise of the load still waits for the pass of
  four: a step that comes 40 ms late is a spark on the maps.
- **The guard's verdict takes what stands** (A028.2): a retard at 6 °CA found while a
  step earlier is wanted **or is still in the bytes** (`LIVE` off nought) seals the
  guard, to the key's end. With neither, nothing falls: a retard of the engine's own at
  a light load is none of the tuning's doing, as ever.
- **What is left, and why**: the ECU makes its load, then sums its spark map, and our
  code comes behind both in the same pass. An ignition between the two reads the byte
  of the pass before: **one pass, no more** — at the desk 6.5 ms behind the load at the
  most at 4,600 rpm and 10.8 at 5,600, one read or two under a load of 110 for a fall
  from full throttle. To close that too the spark's own hook would have to clear the
  bytes, and bank 8 has 9 bytes left. The knock control reads those sparks as every
  other.
- **What a pass costs** (the side file, ms over the original's own pass, 0.80 allowed):

| | release 17, its four | release 17, set 0 | release 18, its four | release 18, set 0 |
|---|---|---|---|---|
| 6,150 rpm, no retard | 0.78 | 0.79 | 0.76 | 0.72 |
| 6,150 rpm, a retard held at 6 °CA | **1.00** | **0.95** | 0.76 | 0.75 |
| 6,150 rpm, a retard held at 15 °CA | **0.92** | **0.97** | 0.79 | 0.70 |
| 5,250 rpm, no retard | 0.63 | 0.77 | 0.69 | 0.67 |
| 5,250 rpm, a retard held at 6 °CA | **0.84** | **0.87** | 0.66 | 0.70 |
| 5,250 rpm, a retard held at 15 °CA | 0.79 | **0.86** | 0.62 | 0.66 |

- **The learnt idle air's reset word** (`m59img.py`, the recipe's `idle_air`
  `[128, 120]`: the high byte of the A/C's cells and of the others): the 54 bytes of the
  start-up at `0x0C40E` that put `8000` into seven cells are written anew in the same
  room — the A/C's two kept cells still `8000`, the working word, where an idle began
  and the two kept cells of the A/C off `7800`, the four remainders nought (*The learnt
  idle air*: why there, and what was looked for against it). `m59img.own_air(release)` gives a tool the word a write
  leaves.
- **On a fall of the engine speed at a standing load** the four bytes still wait for the
  pass of four (the audit's A029.3): in the speed's fade, about 3,300 and 3,800 rpm, one step
  earlier than the cells give for one or two reads, seen to 26 ms behind the lower speed (by
  which clock, and at how many moments: `docs/proposals.md` C79).
- **Bank 8** has 9 bytes left under its bound (30 in release 17), bank 9 7,811, bank 7
  19.
- **What stays as release 17's**: every map, the idle's setting, the trim, the fuel, the
  lambda controller's hold, every frame, page and rate.
- **At the desk**: `m59tune.py`'s checks, three of them new (the load fallen between two
  passes of four, 33 cases; a retard in a pass that wants no step any more; a retard
  held with nothing to take away) — with the first two mends taken out of the code the
  first two fail —; the gate, format 14, 68 of 68.

### Release 19 — the spark kept over CAN the image's own, the knock's decisions counted, the camshaft's edge, the crank's teeth on the fuel cut; built and written 30/12/2026

*The owner*, 30/12/2026 (`docs/engine-health/plan.md`, *Release 19*; was
`docs/proposals.md` C81): release 18 with the full-throttle spark that stood in its kept
RAM alone — `full 4000` −2, `full 4600` −1, `full 5000` −1, cylinders 1 / 2 / 3 / 4 at
0 / −2 / −2 / 0 — in its maps and its set. **`cylh-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each4-idleair-tel9`**,
**release 19**, SHA-256
`7396aec8c4ac9746b6887a511041fb5e298db0e9f843e34c4ccac6bbf7ef5987`; 10,620 bytes from the original. **Built anew three times the same day under the same number**
(the first build, `2287b827…9905`, release 18's code byte for byte, the second, `9aff03cc…075f`, without the crank's teeth, and the third,
`5588b504…a582`, held by the audit's A035.2, were never written): **the
code is version 9** — the knock control's decisions counted by cylinder and the camshaft's
edge on a new page (were C83 and C84), a pass relieved to pay for them (C75), the gate a
check for the cylinders' spark on a fall of the engine speed (C79), **and the crank's
teeth round each dead centre summed on the overrun's fuel cut** (was C82; *The crank's teeth
on the fuel cut*). Cylinders 1 / 2 / 3 / 4
below, a step 0.75 °CA.

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_18 --release 19 --code 9
    --fold "full 4000=-2, full 4600=-1, full 5000=-1"
    --set "…: cyl 1=0, cyl 2=-2, cyl 3=-2, cyl 4=0" --default 1 --stands tooth48+early30
```

- **The common spark, folded**: 27 cells of the main spark map, each by the correction's
  own figure there to the nearest step — 3,600 rpm a step later from a load of 130 (five
  cells), 3,800 and 4,000 rpm a step later at 120 and 130 and two from 140 (twelve),
  4,600 and 5,000 rpm a step later from 130 (ten). The cells over CAN are at nought again.
- **Each cylinder's own spark**: set 1 and the default, 0 / −2 / −2 / 0. Nothing in it is
  a step earlier, so the guard has nothing of the image's own to take away; a cell asked
  over CAN moves from these (−8 to +7 as ever).
- **At the map's cells the fold is exact, between them it is a step off at some inputs**
  (the audit's A034.3; `m59tune.fold_between()`, `test_m59tune.py`). The code beside the
  map floors the map's lookup and adds the correction rounded to a whole step; a folded
  map carries the correction into the lookup, which floors the two together. Release 19's
  map less release 18's with the kept correction, by the project's own lookup:

| inputs | a step later | the same | a step earlier |
|---|---|---|---|
| the map's 256 cells | 0 | 256 | 0 |
| 3,000–6,200 rpm by 40, loads 110–150 by 1 | 198 | 2,883 | 240 |

  The steps earlier lie in every stretch from 3,200 to 5,400 rpm, 37 of them at 5,000 to
  5,400 where 2 and 3 knock first. **A step either way at a seventh of the inputs is what
  a fold costs**; the other way, the set carrying the common rows as well, would have kept
  the car's spark to the step and the correction's rounding with it. *The owner* chose the
  fold. On `162` and `164` the pages caught at full throttle stand 645 and 588 times a
  step later and 704 and 886 a step earlier by the nearest speed (of 11,877 and 8,911):
  what is driven will differ by that, and the knock is read on the drive behind the write.
- **What it is not: release 15's map.** The same at 4,600 and 5,000 rpm; at 3,600 rpm a
  step later than release 15's at a load of 130 and a step earlier from 140, at 3,800 and
  4,000 rpm a step later at 120 and a step earlier at 130 — nine cells, what release 17's fold of `full 4000 +1`
  and the kept `full 4000 −2` leave together at the cells between the correction's own
  points.
- **The knock control's decisions counted, the camshaft's edge** (*Knock control*, *The
  knock control's decisions counted*; *The camshaft's edge on the crank wheel*): 0x6B6's
  page 11, a cylinder's counts each time it comes; with page 12 a page every 480 ms for 400. Fifteen
  bytes of kept RAM at `C6F1`–`C6FF`; 75 bytes in bank 3 and a jump of eighteen, 31 in
  bank 8 and a call of five, the page's 50 in bank 9.
- **A pass relieved** (was C75; `m59tel.build_crc()`, `build_trim()`): where the time of
  ours goes at 6,150 rpm and full throttle was counted instruction by instruction —
  some 2,660 states a pass of 97,400, the frames 1,100 of them, the status's CRC 250,
  the trim's part 300, bank 9's 270. Three things were taken:
  - **the status's CRC a half byte at a time**, 60 bytes in bank 8's gap at `0x23050`
    (`FAST_CRC`) for the loop over eight bits; no table — **a bank's flash is read as
    code alone, a table in it reads as RAM** — the polynomial's two shifts folded
    (`crc8_halves()`, held to `crc8()` on every byte);
  - **the trim's part out at once** where the status's object holds no request and the
    batch is not at its end;
  - the tuning's tests with the one that ends most passes first.
  **What it gave** (the gate's own figures of this build; the audit's A035.7 found three
  builds' mixed here): the processor's share at the idle 2.8 % for release 18's 3.0; a pass
  11.22 ms at 4,500 rpm and a light load (11.35 allowed); at full throttle 10.87 ms at
  5,250 rpm, 11.96 at 6,150, 12.69 at 6,200, and with a retard held 0.68 to 0.74 ms over
  the original's (0.80 allowed). **One run of the desk reads a pass up to 0.08 ms either side
  of its mean, by the moment it began at**: the points at full throttle and with a retard held
  are the mean of four runs of each image from format 18 on, the runs of one point parting by
  up to 0.15 ms. The nearest point is 5,250 rpm, full throttle, a retard held at 15.00 deg on cylinder 3, its own tuning:
  10.86 ms of the 10.92 allowed. At full throttle no room was won: the counts took
  what was saved. The tuning's
  cells made only where a pass needs them — C75's first idea — was not done: the guard
  reads them every pass. Bank 8's gaps between the modules are what the new code went
  into; **its last nine bytes are the teeth's call, and it is full**.
- **The crank's teeth on the fuel cut** (*The crank's teeth on the fuel cut*; was C82):
  0x6B6's page 12, a pair of cylinders a frame; 22 bytes of RAM at `D600`, over the
  factory's own; 240 bytes in bank 9.
- **What stays as release 18's**: the idle's setting, the trim's rule, the fuel, the learnt
  idle air's beginning, the lambda controller's hold, the requests and their states, 0x6B2,
  0x6B4, 0x6B5 and 0x6B6's pages 0 to 10 (each now every 480 ms), every other map.
- **At the desk**: `m59tune.py`'s, `m59bus.py`'s, `m59try.py`'s and `m59tel.py`'s checks,
  the fold held between the cells (`test_m59tune.py`), **the gate, format 18, 75 of 75**,
  with `--changes maps` against release 18: 37 of the 46 moved cells of the spark map stood
  on, each cylinder's spark within 0.25° of what the two images' maps say; by itself the
  image on its set 1; each of ours stepped with two interrupts behind it, nothing written
  outside our cells; the four new checks (*The gate before a write*, formats 16 to 18).
- **Not in it**: a fault of our own for a moved camshaft (release 20's).

### Release 20 — a fault for a jumped belt, cylinder 3's spark at the top, how loud a knock was; built 30/12/2026, written 31/12/2026

*The owner*, 30/12/2026, behind release 19's first drive (`docs/engine-health/plan.md`, *Release 20*).
**`cylh-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each5-idleair-belt-tel9`**,
**release 20**, SHA-256 `816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62`; 10,842 bytes from the
original. The code is version 10; no map differs from release 19's, and what the tuning, the idle and the learnt
idle air begin on are the same.

```
python3 ecu/m59tune.py recipe NEW ORIG --from RELEASE_19 --release 20 --code 10
    --set "…: cyl 1=0, cyl 2=-2, cyl 3=-2, cyl 4=0" --default 1 --stands tooth48+early30
```

- **The fault for a jumped belt**: *A fault for a moved camshaft*, above. One byte of RAM behind the teeth's
  (`D616`), bank 9, seven bytes in bank 7, six places of the fault table's.
- **Cylinder 3 at the top** (`m59tune.TOP_CYL`, `TOP_STEPS`, `TOP_FROM`): from 147 of the ECU's speed byte,
  5,880 rpm, cylinder 3's own step at full load, **where it is one later**, is two later still. The cells fade in
  from `A6` 110 to 138, and at full throttle over 5,900 rpm the engine draws 120 to 127 (`166`): the cell's −2 was
  given there as −1. Now −3; −4 from 138. A cell at nought or a step earlier is left as it is, so set 0 is the maps
  alone. In bank 3, where the four bytes are made. It takes some 0.1 % of the engine's torque there (*reasoned*, by
  `sparkmap.py best`'s curve). **A rule in the code, not a cell**: a cell of the map moves all four.
- **How loud each decided knock was**: the section of that name. Built into it the same evening, before any
  write; the first build, `d97a3ec6…f2d7`, was without it and never written.
- **At the desk**: `m59tune.py`'s, `m59bus.py`'s and `m59try.py`'s checks on the image, **the gate, format 20, 77 of 77**,
  with `--changes maps` against release 19.

### Release 21 — the dashpot's pace over CAN, cylinder 2's sound no knock, 4 richer at a light pedal; built 1/1/2027, written 1/1/2027

*The owner*, 1/1/2027 (`docs/engine-health/plan.md`, *Release 21*). **`cyli-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each6-idleair-belt-pace-knock6-tel9`**,
**release 21**, SHA-256 `44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0`; 11,176 bytes from the original; **built anew the same day**, before any write, on the audit's A037.1a and for the fuel's cut (*The dashpot's pace over CAN*); through the gate, 83 of 83, format 21 (1/1/2027 evening).

- **The pace and the sound**: *The dashpot's pace over CAN*, *Cylinder 2's sound at 2,000 to 3,000 rpm*, above.
- **Cylinder 4's fuel**: 2,000 rpm 133 / 132 / 129 at the loads 36 / 43 / 50 for 130 / 129 / 128, 3,000 rpm 131 / 130 / 127 for 128 / 127 /
  126, 4,000 rpm 133 / 130 / 127 for 130 / 127 / 126 (`docs/engine-health/refuted.md` D21, *Cylinder 4 at a light pedal*).
- **Cylinder 3 at the top** (`m59tune.TOP_ANY`): the two steps later from 5,880 rpm wherever its cell is a step later and the load 110 and
  over; to release 20 only where the cell rounded to one, from 117.
- **The fuel's four cells at full throttle are gone** (none was ever used past release 11): one is the pace, three act on nothing, and the
  wrapper of bank 7 is shorter by them.
- The code is version 11; what the tuning, the idle and the learnt idle air begin on are release 20's.

### Release 22 — release 21 with the pace of 1 its own; built 2/1/2027

*The owner*, the night of 1–2/1/2027 (`docs/engine-health/plan.md`, *Release 22*): the pace he kept, so that it outlives a battery taken off. **`cyli-adv8-swing6-jump8-throttle-gate-wot9-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-hold-each6-idleair-belt-pace1-knock6-tel9`**,
**release 22**, SHA-256 `90c96af827740506cf385dac4c290ea988c71e491dcd6901c10c1714532545ea`; 11,176 bytes from the original, three from release 21: `0x6C63`, the pace's cell of set 1, 0 → 1; `0x6CCA`, the sets' check;
`0xBDE0`, the balance of the image's sum. The gate, format 22, not finished: no verdict yet.

- **Where it begins**: as cylinders 2 and 3's steps do, from the recipe's set 1 and its default; a KEEP over CAN still goes before it, and a battery off comes back to it.
- **The gate asks the image's own pace with nothing sent**, from 2,500 rpm in 4th and 2,050 in 3rd, beside 0, 1 and 2 asked for: 12 and 11 of 256 a pass at the release's start, the cut at 1.48 and 1.54 s, 1.73 s the latest of all its runs.

## The whole ECU at the desk — `m96cpu.py`, `m59ecu.py`, built 23/12/2026

**Asked by the owner** (23/12/2026: an emulator of the ECU, used beside the
tests, with checks every image has to pass before it is written). Until then
the desk ran single routines on `m96asm.py`'s interpreter, from a memory each
test had filled in: it answers what a routine does when it is called, and
cannot say when it is.

- **The processor** (`m96cpu.py`): every instruction of the 8XC196KR's
  manual with its flags and its time in states, the interrupts by their
  priority and the transfers of the peripheral transaction server between
  them. `test_m96cpu.py` holds it to the manual's own words and examples,
  and runs the forms `m96asm.py` knows on both, on random operands: two
  readings of the same manual by this project, not a second maker's core. A
  word at an odd address, an instruction the manual does not have or a jump
  into erased flash stops it.
- **The board** (`m59ecu.py`): the bank latch and the flash behind it, the
  RAM kept over the key, both timers, the eight capture and compare channels
  and the four that only compare, the A/D converter with its multiplexer,
  the serial EEPROM's lines, the watchdog, the CAN controller's fifteen
  message objects with a bus that can go off, the crank wheel with its gap
  and the camshaft's mark turning at any speed, a tooth at a time, and the
  brake unit's and the cluster's frames, without which the program sets the
  controller up anew every half second.
- **What it has shown of itself**: the original and releases 9 to 11
  start from their reset, go through the checksum of the flash, send
  0x280, 0x288, 0x480 and 0x488 at 100 a second each and name the right
  engine speed from 250 to 6,200 rpm. At every half turn one coil fires and
  one injector opens, none left out at 795, 3,000 and 6,000 rpm. **Beside the
  car's own idle** (release 9 at 830 rpm against `116` between 780 and 880;
  read again 24/12/2026): 0x280, 0x288, 0x6B2 and 0x6B3 byte for byte in the
  range the car sent, the four of ours at the car's rates. Outside it stand the
  fuel counter on 0x480, which counts from the start, and a few cells of 0x6B0's
  and 0x6B1's pages.
- **It has to be led as the car is**: the released pedal's own spark table is
  taken only with the road speed over nought and a pedal that was held
  before; with either missing the desk showed release 7 and 6 alike, which
  differ there by 12°. A check that finds nothing is held to two images known
  to differ before it is believed.
- **What it found of the factory's**: with the ignition on and the crank
  coming to a stop the program ends in a reset of its own (`C594` = `72`),
  the original as ours; a first start on an empty RAM is logged as a reset,
  so our code takes no request until the next one. **A crank put on again within
  the same key may meet a second reset, `71`** (25/12/2026): the search for the
  wheel's gap (`0x013D9`–`0x01426`) takes a tooth whose edge falls within some 60 µs
  before the turn of the 65.5 ms timer for one a whole turn longer and gives the
  wheel up; the original, release 11 and release 12 alike, about one restart in a
  hundred, and the search begins anew. Whether the real processor counts so too the
  desk does not say.

**What it does not have**: an engine — the crank turns as it is told and the
sensors read what they are given (for the warm idle it has one since 24/12:
*An engine on its crank*, below); the air's pulsing, the meter reading the mean
the car has at that engine speed and load; the immobiliser, whose answer the
desk gives (`Ecu.key()`); the throttle body, whose faults are held as none
and whose idle switch goes by the plate; the EEPROM behind its two lines — a start
on a new RAM finds no block of it valid, files entry 0x5A and asks for the throttle
body's adaptation whole, which the car's ECU does not (*The throttle body's
adaptation, and what a write does to it*); the speedometer's pulses, whose speed
is given (`Ecu.drive()`); the flash's and the CAN controller's exact wait
states, for which one figure stands (*The car's pace*, below); the output stages
and everything electric; the write itself. What closes a loop in the car
(lambda, the wheel's learnt band) is set by hand where a check needs it.

**What was wrong with it until 24/12/2026.** Five faults, found that day while the
idle was gone through on it, each mended the same evening with a test of its own
(`test_m59ecu.py`, `test_preflash.py`):

| what was wrong | what it bent |
|---|---|
| the crank's angle (`Ecu.angle()`) was a whole turn out while the wheel stood in its last half tooth, 357 to 360° | the date of an injection or of a coil falling there, by 360°: the "1 and 4 a turn away in the cold" that *When the fuel is injected* had. No check of the gate, which reads a spark within its half turn |
| what the desk stands in for (`Ecu.key()`) was put right once a millisecond, and the program found it wrong in between | of a hundred, one to four injections and one spark left out (release 11, 795 and 3,000 rpm). The means of pulses and angles, which the gate compares, are the same without them |
| the supply read 9 V; the car's is 13.6 | a coil charged for 3.3 ms in the place of 1.9 and an injector held open 9 % longer at the same load; no angle, no load |
| the gate's air mass meter read right at one place of the multiplexer alone, the program reads it wherever that stands | the loads: `A6` 63 to 70 at the idle, where the car has 29 to 31, and 80 to 110 at full throttle from 3,000 rpm, where it has 130 to 148; and a load that wandered by itself, 1.2 to 3.3° of spark at a steady 800 rpm for 0.01 now |
| the gate's knock sensor stood at a knocking engine's reading | the spark 15° late on all four cylinders wherever the plate was open |

**So until 24/12/2026 both images of every verdict had been compared at loads the
car does not have.**

### The car's pace — `Ecu.pace()`

**The owner's** (23/12/2026: the desk slowed to the car's). From 24/12/2026 an `Ecu`
goes at the car's pace from its reset, and with it every check of the gate; the
desk's own quicker one has to be asked for (`Ecu(image, wait=0)`, `pace(0)`). A
second of the ECU's takes as long to work out at either.

The bus's width and wait states are in the processor's own memory and in no
image, so one figure stands for them, `CAR_WAIT`: **0.45 states more for every
byte of code**. It was chosen on the length of a pass at full throttle and the
car's own loads (`A6` 142 to 130), read two or three seconds after the start, as the
gate reads it:

| rpm | the original, the car (`66`, `75`; VCDS logging beside) | at the desk | release 10, the car (`120`, `128`–`130`) | at the desk |
|---|---|---|---|---|
| 5,250 | 10.37 ms | 10.19 | 10.69 | 10.65 |
| 5,750 | 11.05 | 10.89 | 11.20 | 11.42 |
| 6,150 | 11.53 | 11.32 | 11.71 | 11.80 |

It is held to the slow loop's turn, which was not used to choose it (release 9):

| rpm | 4,000 | 5,250 | 5,750 | 6,150 |
|---|---|---|---|---|
| the car (`94`–`116`) | about 0.16 s | 1.12 | 0.78 | 0.61–0.65 |
| at the desk | 0.29 | 0.98 | 0.76 | 0.70 |

**It also says why the loop is quicker again above 5,400 rpm**: there the pass runs
over its 10 ms, and the loop moves on by a call for each pass. *What it is not*:
the wait states themselves; data read over the bus costs nothing more. So one
figure is not right for every piece of code: at 4,000 rpm, where a pass just
fills its 10 ms, the desk's loop is the slower. **What our code costs**, a pass at
5,250 and 6,150 rpm: the original 10.16 and 11.23 ms, release 10 10.67 and 11.79,
release 11 10.68 and 11.76.

**An engine that has run longer has a longer pass**: after 25 s of warm idle the same
place takes about half a millisecond more (the original at 0.45, 5,250 / 5,750 /
6,150 rpm: 10.17 / 10.80 / 11.23 ms before it, 10.71 / 11.45 / 11.86
after), and there the car's figures are met at 0.38 to 0.41. So the code itself goes
at about 0.4, and 0.45 gives the gate's short runs passes as long as the car's; a long
run at the desk is slower than the car by 0.3 to 0.8 ms a pass, which is the safe side.
What our code costs is the same in both within 0.1 ms.

**It was 0.4 until the evening of 24/12**, fitted at the loads the gate had then; at
the car's a pass in the gate's short runs came out 3 to 6 % shorter than the car's.
*Time enough*, *A hole in the coils' interrupt* and the last tooth's law (C42 then) were run at
that, the code's own pace by what a long run shows.

### An engine on its crank — `m59loop.py`, and the idle's twin, `tools/idletwin.py`, built 24/12/2026

**A copy of this car's warm idle in the computer: the ECU with its real
program, and in the place of the engine a calculation of it fitted to the
recordings of this very car. A change of the ECU is tried on it first, and it
says by how much the idle would be calmer or rougher — and how far off it was
each time it was asked about a change the car has already driven.**

*The owner's*, 24/12/2026: something to ask how his car would answer a change
of the ECU. **It has learnt nothing by heart**: the ECU's part is the image
itself, or its rules written out; the engine's is mechanics with some forty
figures, most of them found in the recordings and the rest general. So it can be
asked what was never driven.

```
python tools/idletwin.py ask --curves 0.5             # what would the idle do? --help has every rule; no image needed
python tools/idletwin.py score                        # every image already driven, asked and set against the car
python tools/idletwin.py referee IMAGE                # its rules against the image's own program
python ecu/m59loop.py IMAGE [--seconds 30] [--out ROWS.csv]    # the program itself, holding this idle
```

`IMAGE` is the owner's, with the desk's side file beside it (`desk_extras.json`,
or where `M59_DESK_EXTRAS` says; *The gate before a write*): without it the desk
leaves injections and sparks out, so `m59loop.py` and `referee` refuse by name and
run no idle (`m59loop.owned()`).

- **The slow one, `ecu/m59loop.py`**: the whole program of an image on
  `m59ecu.py`, **at the car's pace** (`--quick`: the desk's), and its crank no
  longer told a speed but turned by an engine, three degrees at a time: the air
  the plate lets in, what each cylinder draws of it, the burn its spark and its
  fuel give, the friction, the moving masses; the air meter, the front probe and
  the wheel's teeth answer the program back. Some four seconds of the machine
  for one of idling. **Another engine can stand in its place** (26/12/2026):
  the work of a burn at the best spark, the friction, the spark's share and
  the work by the mixture are four methods of `m59loop.Engine` (`best()`,
  `drags()`, `turn()`, `rich()`), the figures' as they stand, and `idle(…,
  engine=CLASS)` runs the program on a class that says otherwise —
  `lab/desk.py`'s, whose burn off the idle a network learnt (`lab/README.md`,
  *Step 4*).
- **The quick one, `tools/idletwin.py`**: the same engine, and the warm idle's
  rules written out — the stabiliser, the map's spark, the lambda controller, the
  air regulator, each at its own pace and as late as the ECU is. An hour of
  idling in some five seconds. **Its burn scatters by one figure, whatever the
  mixture; `run()`'s `luck` lets a caller say otherwise burn by burn**
  (26/12/2026), which `lab/calm.py` does with a network taught on the warm
  stops' half turns, and `rules(threshold=…)` is the voltage the lambda
  controller takes the front probe for rich from, in no image other than 435 mV
  (`lab/README.md`, *Step 5*). Neither changes an answer of `ask`. **It reads its
  own crank as the ECU does** (27/12/2026): `run(…, steps=[])` keeps the time
  of every twelve degrees, `roughness()` makes the ECU's roughness of them by
  the listing's formula on the ECU's own segments (*Misfire detection*, *The
  roughness itself*), and `ask` ends with its scatter in the ECU's units and
  with the evaluations four units and more over a cylinder's mean, the four
  taken as level. Fitted to none of it, the twin stands at 0.69 of a unit and
  1.2 a thousand on release 11's rules for the car's 0.87 and 0.7 (`120`–`132`);
  **of the last tooth's law it says + 13 % of scatter and a quarter more four
  units over, where the car read + 19 % and nearly twice as many** (`135`–`137`:
  1.03 of a unit, 1.3 a thousand; `docs/engine-health/evidence.md` S3, *What is left
  at the idle on release 13*) — the right way, and short of the car. Until then
  the twin had only "the turn of the speed" from half turn to half turn for it,
  which said + 3 %: the half turns are cut at the mark, the ECU's segments 114°
  after it.
- **What comes by itself on the slow one, put in by nobody**: let go at 785 rpm,
  the stabiliser switches itself on within a second and fires every spark by time
  — the desk alone had never shown it —, the air regulator stands in its dead
  band, the lambda loop swings once in 1.3 to 1.4 s, the speed settles at 795 — on the
  car 1.4 s and 796.

**The engine's figures** (`CAR` in `ecu/m59loop.py`, each with where it is from).
What makes the idle uneven and how it answers is fitted to releases 7 to 11 alone
(`115`–`132`), so that every image before them is a question to it; only the worth
of the spark is from the older ones as well, from their air and from the experiment
the speed's rounding makes at every stroke, not from how they idled.

| what | from |
|---|---|
| the inertia | the steps round a stroke left out, six captures with an injector cut |
| the work by the charge and the spark | the idle's air at five sparks; what a degree is worth at twenty places from 13.3° to −4.4° |
| where in the turn a change acts | 0.46 of a degree's worth stands in the burn's own half turn; what the last tooth before a mark knows of the half turn after it |
| the burn's scatter, its slow parts, the burns that fall short, a torque that is no burn's | the speed's spectrum from 0.03 to 11 Hz, the percentiles of what no forecast has |
| **a cylinder's next burn answers the one before**: after a weak one it is stronger by a quarter of it | what the half turns four to six back foretell: plain with the spark at 10°, next to nothing at 5° and later; at 1,000 rpm cold as well, so it goes by strokes and not by time |
| the gas's way to the front probe and its mixing, the fuel on the port's wall | the lambda controller's swing and the speed's answer to it |
| the filling, the residual gas, the probe's own curve | *general* |

**A torque that is no burn's came out of the fit by itself**, two fifths of a
stroke's variance; on the car the radiator fan, coming on, takes a third of it away
(`docs/engine-health/evidence.md` S1, *The electrical load*). With as much taken out of
the engine its grade falls by 31 %, the car's by 35.

**How good it is** (`score`): the twenty images driven to a warm stop, 47
captures, 1.65 million half turns; the twin's miss against the car, rms, %.
*Blind*: the burn's own scatter too is what the other images' line gives, −2.0 %
a degree earlier, each image 9 % off it.

| | `IdleHealth` | steps | slow swing, 0.5–1.2 Hz | 2–4 Hz | under 0.5 Hz | falls over 10 rpm |
|---|---|---|---|---|---|---|
| the burn's scatter as the captures have it | 5 | 3 | 10 | 6 | 12 | 24 |
| blind | 10 | 5 | 11 | 7 | 13 | 36 |
| the *change* against release 10, the burn as it was | 7 | 4 | 6 | 7 | 16 | 42 |
| the change, blind | 11 | 6 | 7 | 8 | 16 | 65 |

**One change at a time** — two images of the car's that differ by it alone, %:

| | `IdleHealth`: the car | the twin | blind | steps: the car | the twin | blind | slow swing: the car | the twin | blind |
|---|---|---|---|---|---|---|---|---|---|
| the lambda swing 10 / 34 → 6 / 20 | **−8** | −7 | −2 | **−4** | −4 | −1 | **−19** | −19 | −19 |
| the spark 6° earlier | **−6** | −6 | −13 | **−2** | −3 | −8 | **+26** | +33 | +32 |
| 3° later | **−2** | −2 | +12 | **−1** | −1 | +6 | **−15** | −12 | −8 |
| 6° later | **+24** | +28 | +21 | **+12** | +15 | +11 | **−15** | −15 | −16 |
| 7.5° later | **+37** | +41 | +26 | **+18** | +21 | +14 | **−16** | −17 | −19 |
| the target 780 → 860 rpm | **−2** | −6 | −15 | **−1** | −3 | −8 | **−8** | 0 | −3 |
| the map's steep start | **+83** | +99 | +55 | **+37** | +43 | +24 | **−24** | −23 | −29 |

Two drives on one image differ by 4 % in the steps. So: **the rules' part it has;
what an image does to the burn itself, beyond the spark's line, it can only be
told** (the steep start: a third of what came). The slow swing it has a tenth too
small on every image, which a change does not feel; the deep falls a quarter off
either way.

**What it may be asked** is a change of those rules at a warm idle, standing, the
A/C off: the stabiliser's curves and what it listens to, the map's spark, the
target, the lambda loop's swing. **Every answer says where it stands** — *inside*
what this car has driven, *outside* it, or a rule it has *never run* — and
carries the miss above. **What it may not**: a cold engine, driving, knock, what a
valve does, the four cylinders' split (`cylfuel.py predict`), what a warmer day or
a leaner mixture does to a burn. The engine is the same in both, so **what it
does not carry is in neither**: a twist of the crank, errors of the wheel's other
teeth, the pulses of the valve gear, a cylinder's own steady part.

**The rules held to the program** (`referee`: 40 s of the image's own at the car's
pace, the rules on the same burns, each cylinder's steady part off): the speed of
every half turn 1.0 rpm apart on release 11 where it moves by 7.1 itself, 1.0 of
7.3 on the original, 0.9 of 6.5 on the image with the last tooth (C42), the
correlation 0.99 each time and the steps alike to 0.06 rpm. At the desk's own
quicker pace the program idles the same.

**What it has answered**, an hour of idling each, against release 11, %:

| | `IdleHealth` | steps | slow swing | 2–4 Hz | falls | |
|---|---|---|---|---|---|---|
| the last tooth heard (C42) | −27 | −14 | −13 | −33 | −42 | never run then; in release 12 |
| … and the curves halved | −30 | −16 | **+18** | −38 | −38 | never run |
| … and the lambda swing 6 / 4 | −27 | −14 | −20 | −33 | −42 | never run |
| … and the spark 3° earlier | −22 | −10 | **+67** | −31 | −23 | never run |
| … and the spark 3° later, the air 4 % more | −24 | −12 | −27 | −37 | −49 | never run |
| the curves at a quarter of their slope | −11 | −5 | **+76** | −20 | −10 | outside |
| at half | −8 | −4 | +29 | −12 | −9 | outside |
| half as steep again | +23 | +10 | −24 | +22 | +19 | outside |
| the lambda swing 6 / 4 for 6 / 20 | −1 | 0 | −6 | 0 | 0 | outside |
| 2 / 7 | −1 | 0 | −12 | 0 | 0 | outside |
| the target 820 rpm, the air 6 % more | −7 | −4 | +2 | −2 | −12 | inside |
| 740 rpm, 6 % less | +8 | +4 | +4 | +1 | +15 | outside |
| the spark 3° earlier | −7 | −3 | **+77** | −15 | −14 | outside |
| 3° later, the air 4 % more | +8 | +4 | −14 | +6 | +21 | inside |

**Within today's rules nothing calms the strokes by more than a few per cent, and
what does is paid for in the slow swing or in fuel**; the last tooth is the one that
does more, with the fan on as well (−32 % and −16). The image's whole program says
the same of it: the steps −11 %, the grade −23, the slow swing −11, the falls −39
(three times 75 s, one of them with the law as it was mended; two minutes more, in
C42's own check, −9 % of the steps).

**The twin held to the car** (25/12, release 12 driven; the law asked of it before
the write, the car's answer inside one stop, `135`):

| | the twin, asked | the car, `tooth48` less release 11's idle |
|---|---|---|
| the steps from stroke to stroke | −14 % | −15.2 ± 2.5 % |
| `IdleHealth` | −27 % | −26 % |
| the falls over 10 rpm | −42 % | −69 % |
| the slow swing | −13 % | −23 ± 16 % |
| a step with the one before it (correlation) | +0.42 → +0.18 | +0.40 → +0.12 |
| with the one two before | 0.00 → −0.16 | −0.05 → −0.19 |
| the speed about its level, rpm | 6.6 → 5.7 | 6.2 → 5.1 |
| the turn of the speed (the second difference), rpm | 3.32 → 3.41 | 3.22 → 3.34 |

- **Right in size and in how it comes about**: a fall no longer runs on into the
  next stroke. Release 12's own program against the twin's rules on the same burns
  (`referee --quick`): the steps 2.28 rpm by both, the speed's correlation 0.98.
- **The law's strength stands at the knee** (`ask`, 20 minutes, three seeds; the law
  at 32 / 48 / 64 / 80 / 96 / 125 µs a rpm, the cap moved with it): the steps −11 /
  −14 / −16 / −16 / −16 / −13 %, `IdleHealth` −21 / −27 / −30 / −31 / −31 / −26, a
  step's correlation with the one before +0.25 / +0.18 / +0.10 / +0.04 / −0.02 /
  −0.10. By that correlation the car stands between the twin's 48 and its 64. **The
  turn of the speed, which the ECU's roughness is made of, grows all the way**: +1 /
  +3 / +5 / +8 / +11 / +20 %. So `tooth64` would buy a point or two of the steps for
  a roughness that scatters more, `tooth32` give three back: neither is worth a stop
  (`docs/proposals.md`, *Declined*). The cap at twice its size, and the law's two
  halves weighed otherwise: nothing.
- **What is left is not the spark's**: with the law the twin's steps stand at 2.65
  rpm where what no forecast from the strokes before has is 2.4; the car's at 2.47
  with the trim running.
- **`135` is not measured into the twin's table**: half its stop ran on the old
  law and the trim moved after it. **The first whole warm stop on release 12 is
  `136`'s, in the table since 26/12**: the burn's own scatter 1.03 of the others', the
  grade 1.5 % under the car's with it and 8 % under without.

**What the slow one showed of the arrival** (off the warm idle its engine is
*reasoned*, the program is the real one): **the swing of an engine that hangs over
its target is the stabiliser's absence.** Armed at the target or over it, the
stabiliser waits until the speed has once been under it (the jump at `0x2140A`),
and until then the regulator's P is alone. **The car has it so** (`94`–`132`,
three seconds at a time at a standstill; whether it is on told by the spark, which
answers the speed only then), the swing between 0.4 and 1.6 Hz, ± rpm:

| over the target | 30–40 | 40–50 | 50–70 | 70–100 rpm |
|---|---|---|---|---|
| waiting (112 pieces, 13 captures) | 17.2 | **26.2** | **22.1** | 17.2 |
| on, after a dip under the target (127) | 8.1 | 8.0 | 7 | 5.9 |

What could be turned was `docs/proposals.md`'s C53, declined by the owner 27/12/2026 (its *Declined, settled or tried*).

**After a drive on an image that changes one of these rules**: the image's line in
`docs/engine-health/idle-twin.json` by hand (what of `rules()` is its own, how the
four are fuelled), `measure CAPTURE --image NAME --write`, then `fit --write` and
`score --write` (some four minutes); what it had foretold beside what came is the
drive's own reading of it.

### The engine past the warm idle — `tools/twinbeyond.py`, 28/12/2026

`docs/proposals.md`'s F14, as far as the recordings carry it warm and standing. The
engine of `m59loop.py` is fitted to the warm idle and to nothing else. **A dab at the
pedal with the car standing** takes it to 2,000 rpm and four times the charge and back
with nothing on the crank but itself; `134`, `140`, `144` and `146` hold eighteen (the
stand after a write is five of them), with the meter's air and the spark every 10 ms.

```
python3 tools/twinbeyond.py dabs CAPTURE... [--each]
python3 tools/twinbeyond.py fit CAPTURE... [--hold NN] [--write]
python3 tools/twinbeyond.py program CAPTURE --image IMAGE
```

- **The engine alone**, given the car's air and spark and left to turn: as the idle's
  figures have it 118 rpm off through a dab (rms), **falling too fast — 173 rpm low a
  second behind the peak**; with three figures fitted on `134`, `140` and `144`, 81 rpm
  over all eighteen, 32 low a second behind the peak, and **on `146`, held out, 104 →
  56 rpm**. The three (`docs/engine-health/twin-beyond.json`): the friction's slope
  0.004 Nm a rpm for the assumed 0.012, the work's slope by the charge 0.6 of the
  idle's under it and 0.65 over it. *They go together*: another manifold gave 0.014,
  0.3 and 1.03 at nearly the same error, so no one of them is a reading of the engine.
- **Two things of the idle's engine that a dab breaks**, found with an image's whole
  program on it. *Its law of the work by the mixture* gives no burn outside 0.75 to
  1.35 of richness, and the program's enrichment at the opening plate put every burn
  out: 469 rpm where the car turned 1,750. A full charge has a general law instead
  (`GENERAL`; *general*, not this car's). *Its manifold of 11 litres*, twice what one
  can hold, starves the cylinders for a quarter of a second: 5.5 here, chosen for what
  a manifold holds and not fitted. Both are `lab/README.md`'s findings of 25/12 too.
- **The throttle body lets the plate down by the engine speed**, whatever the idle
  regulator asks (*measured*, the same dabs): with the pedal let go the car draws 3.5
  to 3.7 g/s from 1,000 to 1,400 rpm for the idle's 2.8, the regulator at −0.76 g/s
  a second in (`146`). Without it the program on the desk fell under the car's lowest
  speed behind nine dabs of fourteen, to 658 rpm at the least; the car's was 785.
- **The whole program through the car's own dabs** (releases 13, 14 and 15 on `140`,
  `144` and `146`, fourteen dabs), the plate held as the car's: **the lowest speed
  behind the dab 12 rpm over the car's on the average (−49 to +72)**, the peak 80 low
  (−265 to +77), 124 rpm rms through the whole; with the regulator's air alone −40
  (−145 to +30), −152 and 157.
- **What it may be asked**: how a rule of the ECU's brings a warm, standing engine back
  to its idle — the stand after a write, an arrival's last seconds — one image beside
  another on the same dab, a difference under some 50 rpm not believed. **What not**:
  the idle's own figures (`idletwin.py`'s; this engine's swing is not the car's), how
  hard a dab pulls, **a start, a cold engine, the A/C, anything in gear** — no figure of
  it was fitted there, and it is not to be (*the owner*, 28/12: `docs/proposals.md`,
  *Declined, settled or tried*).

## The gate before a write — `preflash.py`, from 23/12/2026

**Behind it, with every new image from release 20 on, the image is driven beside the one
before it on a drive the car has made** (*the owner*, 30/12/2026): `lab/beside.py`, some 45
minutes in the cloud, its answer in `lab/beside.json` committed with the image
(`../lab/README.md`, *A new image beside the one before it*). The gate asks the points it
knows; that asks a whole drive whether anything else moved. It is no part of the gate: its
engine is a learnt one, and it alone refuses no write.

`flash_m59.py write` sends **no image but the original without a passed
verdict** for its SHA-256 in `preflash.json`. The verdict is the cloud's
work, made on the very image and committed with it; the laptop looks it up
and computes nothing.

```
python3 ecu/preflash.py IMAGE ORIG --before THE_IMAGE_IN_THE_CAR --recipe NAME --write
python3 ecu/preflash.py --verdict SHA256
```

**What it needs beside the images**: the desk's side file, `desk_extras.json`, the
owner's as they are and in no repository — cells `Ecu.key()` is to hold or set
beside its own. It lies in ORIG's folder, or where the environment's `M59_DESK_EXTRAS`
says. It is kept with the images in the owner's private artifact *Beetle AQY ECU
flashes*, as `files/desk_extras.json`; a cloud session saves it beside the original
before the gate. **Without it the gate refuses by name, runs no check and stores
nothing**: the desk then leaves injections and sparks out. With `M59_DESK_EXTRAS` set and
`original.bin` beside the file, `test_m59ecu.py` runs its one test on the image as well.

| the checks | what is run |
|---|---|
| the image's own bytes in their places (format 8) | **nothing is run**: the image is its recipe's byte for byte — no byte changed beside the cells and the code the recipe names, the sums and the identification as they have to be (`m59img.verify()`, what `flash_m59.py` holds before a write) — and in every bank of the flash none of its bytes differs from the original at or past the bank's bound, which the module that fills the bank gives (`m59bus.bound()`): the last eight bytes, which the processor may fetch ahead into and the original leaves erased, and in bank 8 `END`, sixteen; the verdict says how many bytes each bank has left under it |
| the start | the RAM all `00`, all `FF` and three times noise: no reset, the factory's frames at their rate, 0x6B2 whole with the image's four, and those four fed; from release 11 page 9 of 0x6B6 says the same four |
| the speeds | to 6,200 rpm and back to a stop, a light load and full throttle, the original run beside: no reset; a pass keeps its 10 ms wherever the original's does, and under 5,000 rpm takes 0.8 ms more than its own at the most where that does not; the factory's four frames with every pass, each of ours its share of them; the engine speed right on 0x280 |
| the interrupts | before the start with every request, at the idle, driving: each instruction of ours stepped by itself, two interrupts brought forward behind it; nothing written outside our cells, no byte of the kept window given a value where the layout has no cell (format 8), no register of ours changed under it, the stack's depth |
| the requests | good ones taken; out of range, a wrong CRC, a byte short not; a SAVE and a KEEP there at the next start; **the clearing's frame**: whole it clears, short it does not, and from release 13 not behind a whole one either |
| the kept RAM | every bit of the records turned, one at a time, between two starts: the saved four or the image's, never others |
| a SAVE, a KEEP and a STAND cut off | the ignition lost behind every write: the old or the new, nothing between; from release 13 a RESTORE of the idle's setting cut off the same: the kept one or the image's own |
| off the bus | the controller off and back, each bit of the status turned meanwhile: 0x6B2 back, whole, the image's four fed |
| the trim | a window run through on an uneven crank: one step, fed and kept (from release 11 of one or two bytes, from release 13 of one to three, the window the release's own) |
| the probe's threshold (an image that has it; from release 13) | the image whole with the desk's engine at its warm idle (`m59loop.py`), 30 s each of the lambda loop closed, counted from 100 strokes behind the controller's first move (format 9; to format 8 from the 200th stroke, the loop closed or not): its own setting, then 500 and 550 mV kept beside it — each richer than the one under it by 0.05 % of lambda at least, the higher by 1.5 % at most, the idle within 10 rpm, the loop's turn within 30 %, the probe over 435 mV in 25 to 80 % of the strokes, the setting in force, no reset |
| spark and fuel | at the coils and the injectors, 40 points of engine speed, load and plate — the pedal released on both sides of the overrun's cut, a light and a middling pedal, full throttle at the car's own loads, `A6` 130 to 148 from 2,500 rpm — beside the image in the car: 0.4° and 0.6 %, under one step of a spark map and one of a fuel map; where the two may differ is said by `--changes`: engine speeds, or `maps` — everywhere, by as much as the two images' own maps say at that point and no more |
| the moved cells | every cell the image moves in the main spark map, in the spark's by the intake air and in the four of the fuel, against the image in the car and against the original, stood on by both images side by side: the spark and each injection apart by what the maps say, the same 0.4° and 0.6 %. A cell the ECU does not go to is read as near as it goes and named with its share; one moved against the image in the car that `--changes` is quiet about fails |
| the released pedal's spark by the intake air (format 9) | beside the image in the car: the pedal released at 1,000 and 2,000 rpm, the intake air at eight temperatures from 0 to 90 °C, each cylinder's spark apart by what the two images' curves at `0x0BB36` say at the bytes the ECU read the air as, to 0.4° — the 40 points stand at 29 °C, under the curve's first point |
| the tuning | a step asked for over CAN measured at the coils and the injectors, where it should be and nowhere else; **the maps themselves — the 40 points, the moved cells, the released pedal's spark — are read with the tuning at nought: on an image whose record begins on a set of its own (release 17) set 0 is asked for first (format 13), and the set is the next row's** |
| each cylinder's own spark at the coils (an image that has it; format 11, from release 16) | each cylinder's cell two steps earlier, and cylinder 2's two later, at 4,600 rpm and full throttle: that cylinder's coil 1.5° off, the other three within 0.4°, the ECU's four bytes the rule's, its own sum by slot moved by the steps; nothing at 2,500 rpm and half throttle; the four bytes nought with the cells at nought; **an image whose tuning begins on a set of its own (format 13, from release 17): with nothing asked the record is that set, the default's, whole — and each cylinder's coil within 0.3° of its step at full throttle, nothing at half** |
| each cylinder's own spark and the guard (the same images; format 12, the audit's A027.1) | a cylinder's cell two steps earlier and another's two later at 4,600 rpm and full throttle, each cylinder, **every write to the ECU's four bytes and every read of them by the ignition itself (`0x0F0DB`) counted**: with a retard at 6 °CA from before the load, on that cylinder's slot and on another, the plate opened at three moments of the pass — no step earlier written, none read, the guard fallen in the record, the step later whole and read; with the retard rising under the acting step, at three moments — no step earlier written again from the first pass that can read it, none read more than a pass (12 ms) behind the rise; the passes with a burst of frames and those without in every run; **the common step (format 13, from the code's version 7): `full 4600` a step earlier beside the same engine with no step, a retard at 6 °CA from before the load on each slot, the plate opened at three moments of the pass — not once a step earlier added by the spark's own sum (every write of `m59tune.APPLIED` counted), the four coils where they stand with no step, the guard fallen in the record; at one count under the guard the step whole at all four coils; with the retard rising under the acting step none added more than a pass behind. The coils are read a second behind the turn: the ECU's own spark stands some 2° earlier at a load's rise and is back within a second and a half** |
| the lambda controller at full load (an image that holds it; format 11, from release 16) | the loop closed at 2,500 rpm and half throttle with the controller driven off nought, then the plate wide open at 4,600 rpm at three moments of the slow loop: the controller off nought no more than 12.5 ms behind the full-load flag, and the image before shown to carry it (1.5 s) |
| the idle's settings (an image that has them; from release 12) | every instruction of theirs with an interrupt behind it; each spark at the idle held to the formula by five settings, at two loads and at 7 V, one spark to a mark, and over 1,024 rpm to nothing; the image's own in force with none kept, another kept over the key and 0 as well, a kept one damaged; an order in its turns, its ends and its refusals; **from release 13 the probe's compare stepped by both of its thresholds among the instructions with an interrupt behind them, and the RESTORE: the kept setting dropped for the image's own at once and at the next start, in an order too, a damaged one's mark with it, refused with a byte behind it and rolling — and refused by release 12, which has none**; a start to a stall with `tooth48`, with the earlier injection beside it and at 7 V, **and with the setting the image runs by itself at both supplies**: as many sparks and injections as at 0. **An image is read beside another and by its maps at the setting it runs in the car**; 0 is asked for first only where that has a part in the spark, the pedal released under 1,024 rpm |
| each cylinder's own spark behind a fall of the load (format 14, the audit's A028.1; from the code's version 8) | full throttle at 4,600 and at 5,600 rpm, the image's own four acting, then the load let fall to 17, 60, 105, 115 and 125 at sixteen moments 3.1 ms apart, four passes and more: **every read of the four bytes by the ignition held to the ECU's load at that read** — a step earlier over what the cells give there (4 of slack) read no later than 12 ms, one pass, behind the load's fall; at the end no byte over the cells, the guard standing |
| each cylinder's own spark, a retard about the fall (format 14, A028.2; the same images) | a retard at 6 °CA for 40 ms begun 8 ms before to 40 ms behind such a fall, each slot, 48 runs: a step earlier still standing in the bytes as it rose — the guard fallen, sealed, and none back at full throttle; none standing — the guard stands and the bytes are again the cells'; no step earlier read more than a pass behind the rise; with the tuning at nought nothing but noughts written |
| a pass in time | 5,250 and 6,150 rpm at full throttle: a pass no more than 0.8 ms over the original's, no reset; **from the code's version 8 also with a retard held at 6 and at 15 °CA, on the image's own four and on set 0, the original with the same retard beside (format 14, A028.3), the three weighed on equal waits, the set in force read before the retard, on each cylinder's slot at 6,150 rpm (format 15); each the mean of four runs begun at as many moments of the ECU's 10 ms, the original's beside, the runs' spread kept (format 18, A035.7)** |
| each cylinder's own spark behind a fall of the engine speed (format 16, the audit's A029.3; from the code's version 8) | full throttle from 4,300 to 2,900 rpm at 400, 1,500 and 4,000 rpm a second, a cylinder's step earlier acting above the fade: every read of the four bytes by the ignition held to what the cells give at the ECU's own speed byte then — a byte over it by a step at the most, and no later than five passes (60 ms) behind the write of the speed's byte that made it so; at the end no step earlier, the guard standing |
| the knock control's decisions counted (an image that counts them; format 16, from release 19) | 5,000 rpm at full throttle, the knock sensor's level raised twice, a region left and entered again, and the same with the ECU's own bytes back in the two hooks: **the level raised at three moments, 0, 0.12 and 0.48 s apart (format 18, A035.1)**: the same decision at every ignition of each; from one ignition to the next the same retards wherever the ECU's own limits of them are the same; the sparks up to where the retards part; each count up by the slot it was decided for, the judged word by the ignitions; page 11 on the bus, a slot after the other |
| the camshaft's edge on its page (the same images; format 16) | the camshaft's pin 0, +5, −5 and +10 half teeth from its place at the start, and jumped five more at an 820 rpm idle: page 11's byte by one a half tooth, no fault filed — from release 20 none but our own (format 19) —, no reset, the sparks on |
| a camshaft out of its place filed (an image that files it; format 19, from release 20; what the bus says of it format 20) | the engine at the idle, at 2,600 and at 3,400 rpm, the camshaft's pin at the car's place and jumped there: +6, +5, −4 and −6 half teeth file P0016 once, of the right side, confirmed at once with the engine lamp on (its bulb test of 3.1 s waited out), within 2.4 s at the idle and 5.6 at 2,600 rpm, sporadic a second behind the way home; **the record read off 0x6B6's page 6, its three parts, is what the memory held as each part was sent, cell by cell, the count of the records with it** (bytes 3, 5 and 6 of a record never travel) — our code, the side, present or sporadic, filed once, the engine speed and the load of the filing, the same in all four readings — with the edge out, home again beside a page 11 in its place (one of the same round of pages), and after the ignition off and on with the memory kept from either (the audit's A036.2); +4 and −3 file nothing; over 3,000 rpm nothing until the engine is back under it; the belt out before the start: filed; the sender's level standing: the ECU's own P0341 alone; stopped and started with the belt right: nothing; no reset, the sparks on |
| cylinder 3's spark at the top (format 19, from release 20) | full throttle at 5,600, 6,000, 6,200 and 6,400 rpm at the loads the car has there: the ECU's four bytes the rule's, cylinder 3's two steps later than its cell gives over 5,880 rpm and as before under it, the other three's unmoved, the ignition reading them |
| the dashpot's pace at a release (format 21, from release 21; from 22 the image's own pace with nothing asked too) | the pedal let go in gear at 1,600 to 4,400 rpm, 2nd to 5th, at the paces asked for over CAN, the throttle body's adaptation given as done, **the load falling with the dashpot's air as on the car's captures** (to 1/1/2027 evening at once: it passed an image that would have cut at 2.13 s): the cell falls every pass by the rule's share, to the count; at 0 as the original's, at 4,400 rpm at 2 as well; the fuel's cut comes, by 2 s |
| how far one cylinder alone is held back at 2,200 / 2,700 / 3,030 / 3,400 rpm, a check each (format 21) | full throttle, an engine just started and one a hundred seconds old, **each of the four cylinders in turn** alone over its limit, every decision caught as it is made (`sounded()`): its retard comes to the image's own room over the four's mean and no further, the other three's stay at nought. **Which slot a stroke is, the original says**, by the one it holds back itself; another that answers, or fewer than eight knocks, fails it (the audit's A037.1b). The image before the same way beside it; what each was held at, its knocks, `A4`, the plate and the flag are kept in the verdict (`evidence`) |
| cylinder 2's sound at 2,000 to 3,000 rpm (format 21, from release 21) | the sensor's level led up and down over every cylinder's limit: half throttle and full at 2,500 and 3,030 rpm, **full throttle just started, the full-load flag still down, at both**, half throttle at 3,400: every decision the rule's by the registers it was entered with; within a quarter over the limit cylinder 2's none at the first two and every one at the others, the other three's every one everywhere; **each cylinder wants three levels within the quarter in every row**, its counts kept in the verdict |
| the crank's teeth on the fuel cut (an image that reads them; format 17, from release 19) | an overrun at 2,000 rpm with the fuel cut for four seconds, the crank uneven by cylinder (cylinder 3 slower behind its dead centre, 2 faster); the pedal let go at speed and pressed again; the idle, 2,000 rpm with the pedal held, the cut at 3,000 rpm; **the cut again (format 18, A035.2): once on the whole ECU, and 384 times on the routine by itself, 30 to 768 passes behind the last, on three speeds of an even ring, the cut away or the engine out of the speeds** | each figure added is what the ECU's own four stamps of that segment give, to the count, none twice, 85 % and more of the segments in; by the page's names 3 less 2 and 1 less 4 as given; page 12 a pair after the other; the first segment 0.3 s behind the cut's coming and none behind its end; a pass no more than 0.3 ms over the original's; the sums at nought everywhere else; no fault, no reset; the wait begun anew at every cut and no segment put together of two |
| the learnt idle air at its reset (format 14) | the 54 bytes at `0x0C40E` the factory's or a recipe's; a power on with the RAM all `00`, all `FF` and noise: the working word, where an idle began and the two kept cells of the A/C off on the image's word, the A/C's two on `8000`, the remainders nought, the original beside; half a minute of a warm idle: the word within one step of it, no fault the original does not file |
| the bus and the processor under their ceilings (format 8) | the image and the original each for two seconds at the warm idle, the trim's conditions met, and at 6,150 rpm and full throttle, half a second of each instruction by instruction: **the frames that are not the factory's four take no more than 8 % of the bus's bits** — every bit on the wire, the stuffed ones too, each frame at its own period — and **the processor spends no more than 4 % of its time in the image's own bytes**; no reset (*What an image costs*, below) |
| an upshift | **at a hundred moments of a second, the altitude factor the throttle model reads at its reset value and learnt** (format 10; to 9 at four, reset alone): 6,000 rpm, the plate shut 0.4 s, 4,600 rpm; how long the load is cut to an old cap is said, and fails where the image before was not cut; **and at how many the load ends on the throttle model's in the meter's place: five of a hundred at the most, and back within 2.6 s of the lift** (the original at 0 and 2; *An upshift at every moment*, below) — **a moment named by the guard's own bit at the window's end, `D0CC` bit 1, the duration and "for good" asked of every moment, and each moment with the guard clear held to a load of 130 by itself** (format 12, the audit's A027.2: to format 11 by the end load against the batch's highest, which a batch all alike on the model's load passed); the throttle body's two faults of the bare board held off |

**Every check runs at the car's own pace.** The 46 took 31 minutes of a
processor on release 10 and 28 on release 11: 19 and 26 by the clock, two at a
time on a machine others used too.

**The air is given as a load** (`e.load`, in `A6`'s units: 30 at the idle, `FULL` at
full throttle, both the car's) and turned into the meter's reading by its own
curve in the original (`0x07D1C`). A point then stands still, and two images that
do the same are apart by hundredths of a degree. Where they are not, the point is
run again at four places of the crank, and the two have to meet.

**A reading of the maps is one, or the check fails and says why** (24/12/2026):

- *The lambda controller is held at one.* The front probe stands still at the
  desk, so some ten seconds on the loop closed on it and ran its controller to the end,
  1.25, in each image at moments of its own: 18 to 20 % of injection between two
  images whose maps say none. Until the loop closes, not a byte of the RAM is
  changed by the holding.
- *The maps are those the ECU itself has in its sum.* With the pedal released
  that is the released pedal's table alone, under the overrun's fuel cut as well;
  the intake air's map has no part in it.
- *The place stands still first*: the load and the intake air through a whole turn
  of the slow loop, which looks the fuel's and the intake air's maps up and takes up to
  1.2 s, and those maps say one thing at every load seen in it. The load is the
  column's, or as near as the meter's 256 readings and the caps of both images let it: a
  reading is 1.8 to 2.6 % of load from the next, at a load of 70 and more and from
  1,480 rpm up. The crank goes to 6,420 rpm, the highest speed the limiter leaves every
  injection at; the rows above are read by their share in the lookup.
- *A pulse out of line is read again.* For a load's byte that goes a unit down the ECU
  takes 4.5 % out of one pulse (2,000 rpm, a load of 36), and that may fall into the
  reading of one image alone. Two readings that do not meet with such a pulse in them
  are taken again, three times at the most, and the check names the place; two that are
  apart in every pulse fail at once.
- *No run lasts until the ECU misses the engine.* With none to hear, it judges both
  knock sensors dead: at 5,000 rpm and full load release 11 after 95 s and the
  original after 112, firing 12° later on all four cylinders from then on; at
  3,000 rpm with the pedal released releases 7 and 9 after 16 and 19. A walk
  through the cells is over 20 s after the start, and a point run again starts from
  the same moment each time. **A reading in which the ECU has filed a
  fault, holds the spark back or left an injection out is refused**, by the fault's
  name.

**The gate is held to images known bad or known to differ** (23/12/2026),
and each was caught by the check that should: releases 4 and 5 off the bus
(what the audit's A016 and A017 found: 0x6B2 never came back); release 10 as
first built at the tuning's outputs, no step of the spark at the coils at
full throttle; release 7 beside 6 at the released pedal's spark, 12°; release
9 beside 7 at the fuel cut with the pedal held, and nowhere else; two rows of
the main map three steps up, 2.1°; cylinder 3's fuel map three steps up, 1.4 to 2 %. **Single bits of our
own code turned, two run and one caught**: `0x232AA` stopped the trim's step;
`0x23620`'s jump turned into one that is never taken went through all 17
checks run on it. A third stopped the processor before the checks began, which
since then counts as not passed. So a passed verdict is not a proof of every
byte: that the image is the recipe's is `m59img.py verify`'s to say.

**Held to them again on the evening of 24/12/2026**, at the car's pace and loads
(format 5), and caught by the same checks: release 10 as first built at the tuning,
release 7 beside 6 by 12.0° with the pedal released, release 9 beside 7 at the fuel
cut with the pedal held, two rows of the main map three steps up by 2.2° at full
throttle and each of their 32 cells named as unsaid, cylinder 3's fuel map three steps
up by 2.0 to 2.3 % and each of its 48 cells; the last two pass where `--changes maps`
says them. Off the bus, a check as it was in format 4, releases 4 and 5 failed and
release 6 passed.

**A passed verdict is not a drive**: `tools/firstlook.py` before the first
start and the drive by `plan.md` stay as they were. **When a check is added
or made harder, `FORMAT` goes up** and every image waiting is run again.
**Format 3** (24/12/2026): `--changes maps`, page 9 and the step of two. Two
things the comparison by the maps showed of the desk itself, on release 11's
first runs: **the four injector latches `0xE000`–`0xE006` are cylinders 1, 2, 3,
4**, not the firing order the ECU's own cells stand in (the idle's 131 / 136 /
134 / 127 at `048A` came out on latches 1, 3, 4 and 2) — nothing had compared
them by cylinder before; and
**with the overrun's fuel cut the intake air's map has no part in the spark**
(both images 67.5° at 5,000 rpm, their air steps −6 and −7): the released pedal's
table alone, its cells moved by eight steps moving it 6.0° (read again 24/12; it was
put down to an angle of the cut's own).
**Format 4** (24/12/2026, evening): every check at the car's pace, the car's loads and
supply, no knock, the moved cells, 0.4° and 0.6 % for 0.5° and 1.2 %. Its first runs
failed release 10 at three checks and release 11 at five, **each the gate's own
fault and none an image's**. **Format 5**, the same night, is without them: a
reading is one or is refused (above), and under 5,000 rpm a pass is held to the
original's own. **Format 6** (25/12/2026): the setting an image runs its idle at by
itself, over a start, a bus-off, an order, the key and a cut-off request, and the idle
and a start at 7 V, where the first image of release 12 lost sparks and format 5 did
not see it. Its first whole run failed release 12 in the four checks of the kept RAM
damaged: again the gate's own fault, which had forgotten that a foreign window ends at
0. Each turned bit is now held to the one setting the rule gives it, and three images
doctored for it are caught, two of which the first form let through.
**Format 7** (26/12/2026): the front probe's threshold as a setting — the first check
that runs the image with the desk's engine and its lambda loop closed — the trim's
window and step by the release's own rule, the raised threshold's code among the
instructions stepped with an interrupt behind each, the clearing's frame whole and
short among the requests, a start to a stall with the image's own setting, and the
RESTORE of the idle's setting in the order's check, under the interrupts and cut off
by the ignition.
**Format 8** (26/12/2026, *the owner*: `docs/proposals.md`'s F17 taken up the night it
was written): the first check that runs nothing — the image's own bytes in their places
(the table's first row). Every check before it runs the image and looks at what it does;
release 13's second build had the tuning's part of bank 8 five bytes over its bound,
inside the bank and before the eight bytes the processor fetches ahead into, ran without
a fault and passed 56 checks of 56, and `test_m59tune.py` caught it. The check fails that
build on the bound alone, whatever recipe is named. **A verdict is stored only with
`--recipe`**, which the image is held to. What it leaves to the builder: one part from
the next inside a bank (`m59bus.py --freeze`, *How the image is made*), and a part's
place being erased flash in the original (`m59img.shaped()` refuses it).

The same format has a second new check, **the bus and the processor under their
ceilings** (*the owner*, 26/12/2026: a summary of what an image costs that every release
has to change, with ceilings on the processor and the bus above all, held by the gate);
the traces hold our code's writes into the kept window to the cells the modules lay
out there; and **the checks that measure now hand their figures on**: they are stored
with the verdict as its `budget` (*What an image costs*, below).

**Format 9** (27/12/2026, with release 14): a check more and three put right — each of
the three a fault of the desk's check, found because an image stood on it, and none of
an image.
- **The released pedal's spark by the intake air** is new (the table's row): release 14
  is the first image to move the curve at `0x0BB36`, and nothing stood on it — the 40
  points run at 29 °C of intake, under its first point, and the moved cells' check
  knows the main map, the intake-air map and the fuel.
- **The probe's threshold measures the closed loop.** It ran 30 s from the start and
  left the first 200 strokes out; the desk's engine closes the lambda loop some 340
  strokes in, and with the threshold at 550 mV on release 14 — the idle's own four a
  step leaner — 565 strokes in, which left three turns of the loop to judge the share
  of strokes over 435 mV by: 80.4 % for a limit of 80, release 13's 75.1 % on eleven
  turns. Counted from 100 strokes behind the controller's first move, 30 s of it, the
  two images read alike: 76.4 % each, 0.40 and 0.42 % richer at 550 mV.
- **The upshift holds the throttle body's two faults of the bare board off** (`C0F4`
  bits 3 and 6, P1579 and P1565: the desk has no positioner, so its adaptation never
  runs). With P1565 the ECU takes the load itself for the load its throttle model
  gives (`0x18663`–`0x1867E`), and where a lift turns the load to the model's (`D0CC`
  bit 1; `0x0DF99`: the meter's own diagnosis, *An upshift at every moment*) it then
  stands where it stood, for good. **The original does it
  too**: over fifty moments of a second, at one (0.26 s; release 13 at 0.08 s, release
  14 at 0.92 s and at 0.25 s — one of the check's four, which is how it was found); with
  the two bits held at nought the original at none. The car has neither fault.
  At one moment of fifty (0.38 s) releases 13 and 14 alike end the 0.9 s after
  the lift on the model's load, 122 for the meter's 148; the check's four moments did
  not fall on it. **Followed 28/12/2026 at a hundred moments, the original beside**
  (*An upshift at every moment*, below): the original does it as often, 2.3 s each
  time, and the car has not.
- **The interrupts' check finds the RESTORE in the image itself** (`restore_at()`: its
  first instructions' bytes, once in bank 9's part). It took the address from the
  present code's labels, which was right while the newest image was the only one with
  a RESTORE; release 14's code (version 5) lays bank 9 out anew, and release 13, run
  again, was told its RESTORE had not run — it had, 39 bytes earlier.

**Format 10** (28/12/2026, `docs/proposals.md`'s F26): the upshift over a hundred
moments of a second in the place of four, once with the altitude factor `C00D` at the
value a write leaves and once with it learnt, on `m59shift.py`'s own run of it, and an
image failed for the throttle model's load as well as for an old cap.
- **The bound is a count by chance**: the original ends on the model's load at 0 and 2
  of a hundred, releases 13 to 15 at 1 or 2, 13 moments in the 800 together — which
  moments is only where an image's passes fall. "More than the original" would fail
  release 15 for 2 beside 0. Six and over of a hundred at that rate is one run in
  a hundred and fifty: five pass, six fail. And the model's load is the diagnosis's for
  twenty passes, 2.3 s: over 2.6 s behind the lift, or never back, is another thing
  and fails at one moment.
- **What it would catch**: a change of the plate's or the meter's reading, of that
  diagnosis, or of the timing of the passes at a lift.
- The original is not run beside each image: it does not change, and its figures are
  the table's (*An upshift at every moment*). The image in the car is, at the moments
  cut to an old cap, if there are any.

**What a verdict of format 3 did not cover** (releases 9, 10 and 11 had one): the
loads of full throttle from 3,000 rpm, `A6` over 110, and with them every cell from
120 on that releases 10 and 11 move; the maps' rows between the gate's eight engine
speeds; the spark of an engine that does not knock.
**Releases 11, 12, 13 and 14 have passed format 9**, 59 checks of 59 each (27/12/2026,
one after the other on the gate as it stands, its sources the same from the first to
the last: 13, the image in the car, then 12 and 11, the two a way back names, then
14; releases 10 to 13 had passed format 8 the day before, 58 of 58, and format 7
before it). Release 10's verdict is still of format 8 and release 9's of format 3, and
`flash_m59.py` refuses an image whose verdict is not of the present format.
**Release 15 has passed format 10**, 59 of 59 (28/12/2026, some half an hour on two
processors, others at work beside it): the model's load at 2 moments of a hundred at reset
and 2 learnt, back by 2.3 s behind the lift, no old cap. **No other image has a verdict of
it until its row in `preflash.json` says format 10**: an earlier release gone back to is run
again first.

**Format 11** (28/12/2026, with release 16): two checks for what that image adds —
each cylinder's own spark at the coils, and the lambda controller at full load (the
table) —, the four bytes `D3CD` to `D3D0` ours to write in an image that has the
cylinders' spark and in no other, and the driving trace run with two of those cells
off nought, an interrupt behind every instruction of bank 9's routine. **Release 16
passed it, 61 of 61, as first built** (17 minutes of four processors): the cylinders' coils 1.5°
off for two steps, the others within 0.4°; the controller at nought within 7.5 ms of
the full-load flag where release 15 held it 1.5 s; the model's load in the meter's
place at 2 and 3 of the hundred moments, no cut to an old cap. **Release 15, the way
back, was run anew on it the same day: 61 of 61** (the two new checks have nothing to
hold in an image without the switch and the hold, and say so). An earlier release
gone back to is run again first, as before.

**Format 18** (30/12/2026, release 19 built anew a third time; the audit's A035): three
checks made wider, none more, 75.
- **The knock's counts beside the image without them, at three moments.** With the sensor's
  level raised 0.48 s later the audit had retards part, 15 for 7.5°, the decisions alike. **It
  is the factory's limit, not ours**: the four retards are held to their mean and eight steps
  (`D2B7`, `D2B8`), and that mean is made anew in the program's background (`0x118E0` on) every
  0.2 to 1.2 s — at 3.89 s in one run and 3.80 in the other. A burst of knock astride such a
  moment is stopped at eight steps in the one and goes on in the other. So the check holds
  the decision at every ignition, and the four retards of the next ignition wherever the four
  and the limits stood alike before it; the sparks as far as the retards are the same.
- **A lone late spark is the original's too**: of some 9,150 at full throttle ten stand over
  1° off the same cylinder's neighbours in the original (to 1.30°) and ten in release 19 (to
  1.21°), a coil's event held off by the factory's own interrupts. The check lets two of a
  run's 500 stand to 1.6° off, each with that cylinder's next in its place again. *Set after a
  refusal*: at 1.2° the build as released failed on one of 1.44°, 48 µs, with not one byte of
  ours run in the 0.3 ms about it.
- **The cut again** (A035.2; *The crank's teeth on the fuel cut*): the third build fails it.
- **A pass is weighed at four moments of the ECU's 10 ms, by the mean of each image**
  (A035.7), its spread kept in the verdict. The limit is as it was. **This was made after a
  refusal**: a first mend of A035.2, `8a0ebb0d…621c`, never kept, stood at 10.94 ms for the
  10.90 allowed at 5,250 rpm with cylinder 3's retard held, 74 of 75. Six runs of each image
  there gave 10.80 to 10.87 for the third build, 10.82 to 10.94 for that one and 10.10 to
  10.19 for the original — means of 10.83, 10.88 and 10.14 —, one run of either able to pass
  or to fail by the moment it began at.

**Format 17** (30/12/2026, release 19 built anew a second time; was `docs/proposals.md`'s
C82): *the crank's teeth on the fuel cut*, the table's row; the gate's trace of our code
takes the cells at `D600` for ours, and the helper that reads the idle's setting off 0x6B6
waits a whole turn of twelve pages. **The knock's counts beside the image without them:
a spark is held to the same cylinder's in the other run within 0.08 s, where it was held
to two sparks either way** — at 5,000 rpm and full throttle the factory's program brings
five steps into the spark's sum some tenths of a second behind the plate, by a turn of its
slower loops (0.24 s on one image, 0.64 s on another, later still on the original), and
the first build with the teeth put that turn 50 ms apart in the two runs; and the sparks
are set side by side from where the engine stands at 5,000 rpm, not through the run up to
it, where the map moves under every spark; the decisions
and the retards at every ignition are held alike as before. Release 18 and release 19
were run again at it.

**Format 16** (30/12/2026, with release 19 built anew; were `docs/proposals.md`'s C79, C83,
C84): three checks more, 74.
- **The cylinders' spark on a fall of the engine speed** (the audit's A029.3). Format 14
  held a fall of the load; the cells fade out under 4,100 rpm as well, and the four bytes
  are made anew once in four passes. The check measures from the write of the speed's own
  byte (`4F`) and allows five passes. Release 19: 615 reads, 4 a step over, the latest
  12.0 ms behind the write.
- **The knock control's counts** against the image with the ECU's own eighteen and five
  bytes back in the hooks. **From format 19 the record begins between two decisions**, and a spark a map's step off
  behind a pass in which the engine speed's byte stood a unit off is that pass's: at a steady 5,000 rpm `A4` read 124
  for 125 for 10 ms in one run and not in the other, with no knock decided and none of ours run (30/12). **Two images cannot be set spark for spark across a change of
  the region**: over 5,000 rpm at full throttle the main loop is out of time and free of
  the crank, so an instruction more moves the pass that makes the next step against the
  ignitions. The decisions, which are the crank's, are held at every ignition; retards
  and sparks while the engine stands in one region.
- **The camshaft's pin moved** (`Ecu.CAM`): what the page shows, and that the program
  files nothing for it but our own fault, from release 20 on (*a camshaft out of its place
  filed*). The pin stands where this car's does from format 19 on.
- The tracer's own cells take `C6F1`–`C6FF` and the knock control's stored retards'
  `CDEF`–`CDF6` on an image that counts (`OURS_KNOCK`): a write to them from the two
  hooks is the hooks' work.
**Release 18, the image in the car, has passed it at format 18, 75 of 75** (30/12/2026; three checks have
nothing to run on, the counts, the page and the teeth being release 19's): on the fall of the engine
speed 5 reads of 614 a step over, the latest 29.9 ms behind the write, of the 60 allowed —
the audit's A029.3 with a bound. Releases 17 and 16 are run on it before either is written again.

**Format 15** (29/12/2026, `docs/proposals.md`'s F31, from the audit's A029 and A030.5):
**the pass with a retard held is weighed alike in all its runs**, three checks more, 71.
- The original, the image on its own tuning and the image with it at nought wait the same
  0.25 s before the ramp. Only the last had waited, for its request to be taken, and the
  difference moved the figures by up to 0.1 ms.
- What the tuning stands on is read behind the ramp, before the retard: a set asked for
  and not taken fails the check by name and is not weighed as something else.
- At 6,150 rpm, where a pass is nearest its limit, the retard is held on each cylinder in
  turn, 3 alone until then. **Release 18: 0.61 to 0.73 ms over the original's in the 20
  figures, 0.80 allowed**, the most with 2's retard at 6 °CA; no cylinder stands apart.
- A check with nothing to run on says so in a field of the verdict, `run` false
  (`nothing_for`); `--verdict` names those. Its words alone told it before.

**Releases 18, 17 and 16 have passed it, 71 of 71 each** (29/12/2026, one after the
other); on 17 and 16 eight checks have nothing to run on, the code's version 8 being
theirs. **An earlier release is run on it before it is written**: `flash_m59.py` refuses
a verdict of an older format.

**Format 14** (29/12/2026, with release 18): **the cylinders' spark at its edges** — the
three things the audit's A028 found in release 17 that no check of format 13 held —
**and the learnt idle air's reset**, six checks more (the table), 68. **Release 17 fails
the first three at the desk**, on which they were written: 47 and 63 reads more than a
pass behind the load in 80 falls at 4,600 and 5,600 rpm, the guard left standing on a
step it had cleared, and a pass 1.00 ms over; asked of an image before the code's
version 8 they say so and hold nothing, as the older parts do. **Release 18 has passed
it, 68 of 68.** *What the board does not do by itself*: `Ecu.back()` puts back the
ECU and not the load and the plate it is given — a check that lets the load fall in
every run gives them anew behind it, and says so by name where no step stood to fall
from.

**Format 13** (29/12/2026, with release 17): **an image whose tuning begins on a set
of its own**, and **the guard at the common step**. Release 17's record begins on its
set 1 — each cylinder's spark at full load —, which stands beside the maps: the checks
that read the maps ask for set 0 first and one check reads the set by itself (the
table); the requests, the damaged kept RAM and a KEEP cut off take the image's own set
for their start. The common step's check is new with the code's version 7, which reads
the guard before the step is added (*Release 17*). **Release 17 has passed it, 62 of
62; releases 16, 15 and 14, the ways back, were run anew on it the same day** (an
image of version 6 and before has no common step read first and no set of its own:
those parts say so and hold nothing).

**Format 12** (28/12/2026 evening, the independent audit's A027, on release 16 before
its write): **the cylinders' guard held at the ignition's own read** (the table: a
check more, 62) and **the upshift named by the guard's own bit**. The review found a
cylinder's step earlier standing in the ECU's four bytes for the pass that found the
guard fallen, which format 11's check of the coils could not see — it looks at a
steady step —, and an upshift's verdict that asked "for good" and the duration only
of the moments whose end load stood under the batch's highest, so that a hundred
moments all held on the model's load passed. **Release 16, built anew for the first,
has passed it, 62 of 62**: 24 runs of the guard's check and 2,404 reads by the
ignition with no step earlier written nor read where the guard was due — the first
build fails that check, a step written in every run and read in one of four —; the
upshift at 2 and 3 of the hundred moments by the guard's bit, the same moments the
load had named. **Release 15, the way back, was run anew on it the same evening: 62 of
62** (the upshift at 2 and 2 of the hundred; the cylinders' two checks have nothing to
hold in it, and say so), **and release 14 behind it, 62 of 62** (2 and 2). Releases 13
and older have no verdict of it: an earlier release gone back to is run again first,
as before.

**The desk's tests are run on a build before the gate is**, as CI runs them: the gate
is some fifteen minutes of four processors, the tests a minute and a half.
**What format 10 still leaves**: the cells the ECU does not come near enough to, read with
less than half their share, where a step too much in the map would stay under the limit
(of the 39 moved in release 11's main spark map nine: five at a load of 180, over the
cap, four of the row at 6,520 rpm, over the limiter); the other tables a recipe moves
(the released pedal's spark by speed and load, the idle's, the cap, the lambda gains,
the throttle model), which the 40 points and the upshift stand on, not cell by cell —
the released pedal's curve on the intake air is stood on at eight temperatures since
format 9; the upshift from other engine speeds and lifts than its one; the lambda loop
at work, but for the probe's threshold on the desk's engine; a cold engine; the air's
pulsing; and what the engine makes of it.

### An upshift at every moment — `m59shift.py`, 28/12/2026

`docs/proposals.md`'s F21, from release 14's gate: the gate's upshift stands at four
moments of a second, and at one of fifty an image ended its 0.9 s of full throttle on
the throttle model's load, 122 for the meter's 148. Run at a hundred, the original
beside, with the desk's meter and model brought together as the car's are:

```
python3 ecu/m59shift.py ORIGINAL IMAGE... [--factor reset learnt] [--each]
```

| the altitude factor the model reads | the original | release 13 | release 14 | release 15 |
|---|---|---|---|---|
| as a write leaves it, `C00D` 115 (0.90): the model 26.5 under the meter at 4,600 rpm | 0 of 100 | 1 (0.38 s) | 2 (0.09, 0.38 s) | 2 (0.22, 0.38 s) |
| learnt as the car's, 124 (0.97): 16.5 under | 2 (0.33, 0.40 s) | 2 (0.22, 0.38 s) | 2 (0.09, 0.97 s) | 2 (0.34, 0.38 s) |

The moments, of a hundred, whose 0.9 s behind the lift ended on the model's load: 122
for 148 at the factor's reset value, 132 for 148 with it learnt; the meter's load was
back 0.9 to 1.4 s later, some 2.3 s behind the lift, at every one of the thirteen,
each found by the diagnosis as air over the ceiling for the plate. **No image changes
it: the original does it as often**, and which moments is the timing of an image's
passes. None of the four images is cut to an old cap (the original, with its own cap,
for 0.79 s at the most). **Release 16** (as built anew, 28/12 evening): 2 of 100 with
the factor at its reset value (0.13, 0.40 s) and 3 learnt (0.13, 0.40, 0.49 s).

**A moment is named by the guard's own bit** (`m59shift.kept_model()`, from the gate's
format 12; the audit's A027.2): `D0CC` bit 1 as the 0.9 s end, how long it stood behind
them, and whether it never went back (`stuck`) — of every moment. The table above was
made by the end load against the batch's highest, which a batch all alike on the
model's load would have passed as none; **read again moment by moment, releases 15 and
16 at both factors, the bit names the same moments the load did**, none stuck, the bit
back 1.42 s behind the window at the latest, every other moment at a load of 148. The
load against the batch stays beside it as a diagnostic (`low_end()`): a moment with
the bit clear and the load low is something else, and fails the gate by itself.

- **What takes the model's load is the air mass meter's own diagnosis, not a collapsing
  reading.** `D0CC` bit 1 puts the model's load (`CA9A`) in the load's place
  (`0x0DF99`), and `0x18766`–`0x18777` set it on `C524` bit 4 or on bits 0 and 2
  together; bit 2 wants a load over `D0CD`, which stands at 254 (`0x1E482`), so in this
  calibration it is bit 4 alone. `C524` is the meter's diagnosis (`0x1AD9D`–`0x1AECF`,
  the fault's entry `0x47`, a pass about every 115 ms once the engine has run over 560
  rpm): the meter's air `CD6E`, or its slow filter `CC96` where that is lower, is held
  **under a ceiling by engine speed and throttle angle** (the map at `0x096CE`, × 32:
  15 to 19 at a plate under 20°, 480 to 610 of the meter's units, a load of 52 at 6,000
  rpm; 57 to 59 wide open from 5,000 rpm) and over a floor (40 with the plate past 25°,
  or the curve of `0x096BC` on the engine speed). **The first pass that finds it
  outside sets bit 4**, twenty passes inside clear it (`0x6F46`) — the 2.3 s — and a
  fault is filed only after twenty outside (`0x6F44`, `0x6F45`). Measured on the desk:
  a shut plate is "too high" from 523–564 units at 6,000 rpm, 466–493 at 3,000,
  440–448 at 2,000.
- **Why the desk is caught**: its lift is a step, the plate shut and the air down in
  the same 10 ms. A pass of the diagnosis that falls where the plate is already read
  shut and the air not yet finds the full-throttle air, 1,300, over a shut plate's
  ceiling — some 2 ms of the diagnosis's 115, one or two moments of a hundred.
- **How far the load then reads low is the altitude factor's.** The gate held the
  learnt factor in the cap's copy alone (`C00F` 124), and the model read `C00D` at its
  reset value, 115: the fifth between the desk's meter and model. `m59shift.py` holds
  both, `--factor` saying at which. **The car stands at 115 too, behind every write**:
  on thirteen first drives the factor first moved 174 to 640 s in and ended at 123 to
  127 (every drive of `94`–`146`: 122 to 128, the median 125), and none of the 259
  full-throttle runs of those captures was made at the reset value.
- **The car has not done it** (the captures with the ECU's frames, `92`–`146`). In the
  259 full-throttle runs of a second and more, 81 of them behind a lift, the load the
  maps read stands on the meter's own: their difference, a run's median from half a
  second in, is −3.9 to +5.6, the largest on `120` right behind an upshift's lift, 148
  at 4,900 rpm where the model's load would be 137. **The model's load is a whole
  number of units** (`CA98`), so a load standing on it is a row of whole values on
  0x6B6's page 0: in 12.6 hours of the `-tel9` frames (814,329 values, one every 41 ms)
  1.0 % are whole, as chance has it, and the only rows of four and more are the 160 of
  the first second behind a start. *Reasoned*, from the same frames' air and plate
  every 10 ms against the ceiling map: the air stands over the ceiling in 49 short
  stretches (1.2 s of 10.5 hours, the longest 69 ms), nearly all at a plate opening
  through its middle, where the diagnosis takes the slow filter's lower value and
  finds nothing; seven are within 0.6 s of full throttle.
- **The car's own lift is not caught**: `146`'s upshift, its plate and air as
  recorded, run at 23 moments of the diagnosis's period — none, release 15 and the
  original (*The ECU at the desk driven by a recording*, below). **The gate
  runs this since its format 10** (the same day): the hundred moments, the factor at reset
  and learnt (*The gate before a write*, *Format 10*).

### The ECU at the desk driven by a recording — `m59replay.py`, 28/12/2026

`docs/proposals.md`'s F11, the third part of the desk: a stretch of a captured drive
put on the board, and the ECU's answer held to what the car's sent at that moment.

```
python3 ecu/m59replay.py IMAGE CAPTURE --from S --to S [--lead 3] [--phases N] [--slow N] [--each] [--csv OUT]
```

- **What is put on the board**, from a `-tel9` capture's own frames, every 10 ms the
  adapter caught (a third of them: every 27 ms): the engine speed (0x280), the road
  speed (0x1A0), the plate, both probes and the intake air as the voltages at which
  this ECU reads the cells the car's sent (`B9`, `C816`, `C817`, `9A`; the plate's and
  the probes' found on the desk before the stretch), the air mass meter's voltage by
  the meter's own curve, trimmed until the ECU's `CD6E` reads the recording's, and
  **the throttle body's idle switch** as 0x280's throttle byte shows it
  (`closedflag.py`). The altitude factor and the two lambda adaptations are held where
  the frames have them, and the engine is long since started (`CD56`, since 30/12/2026:
  in `164`'s pull from 2,700 rpm the controller stood at −25 % without it, at nought
  with it as on the car). Twelve seconds at the stretch's first moment come first, the
  lambda controller held at the car's, then `--lead` seconds of the recording unread.
- **Three things the first tries taught**, each now in the tool: **the crank's speed,
  the plate and the air go on a line between two frames** — the speed in steps is a
  misfire to the ECU (P1300 filed in 3.5 s of a pull, and a faulted ECU's answers
  behind it), the plate stepped ahead of the air is the meter's diagnosis (*An
  upshift at every moment*); **the idle switch is an input of its own** — without it
  the released pedal's spark and the loop's closing in a lift are the main map's and
  0.7 s late; **the desk's plate stops at 202** for the car's 207 wide open, its
  sensor out of range past it. The tool names any fault the desk files in a stretch.
- **How true the desk is** (`146` on release 15, the image that drove it; the desk's
  cell less the car's, the mean and the mean of its size):

  | | part load on the loop, 2,700–2,718 s (640–1,850 rpm) | the upshift at full throttle, 2,756–2,762 s (5,600–5,700 rpm) |
  |---|---|---|
  | the air `CD6E` (input) | −0.1, 1.4 of 40–450 | +1, 31 of 1,100–1,300 |
  | the plate `B9` (input) | −1.1, 1.2 | −2.9, 4.7 (the stop at 202) |
  | **the load the maps read** | **+0.07, 0.32** | **+0.8, 2.3** of 145 |
  | **the cap on it** | **0.00, 0.01** | 150.1 and 172.6, the car's two values to the count, turned some 0.1 s apart |
  | **the spark** of 0x6B4, earlier | **−0.1°, 1.6°** | **−0.2°, 1.0°** |
  | **the lambda controller** | **−0.3 %, 1.4 %** | one moment of the slow loop's among many: below |

- **The controller carried lean through a lift, at forty moments of the slow loop**
  (`--slow 40`; S32, `docs/engine-health/evidence.md`; C71 of the plan;
  `docs/proposals.md`'s F27, 28/12/2026). At `146`'s felt upshift the car's idle switch
  closes at 2,757.98 s and the plate is wide open again 0.65 s later; its loop closes
  0.06 s behind the switch, the controller stands at −17.5 % as the plate opens, goes
  to −25 % and the loop opens 1.19 s into the pull. **The desk does the same — at some
  moments, and nothing at most**: whether the loop is closed is the slow loop's
  verdict, a turn of it 0.7 to 1.2 s there (*The lambda controller*, *Who closes the
  loop, and when*), so the same lift begun at forty moments 31 ms apart gives:

  | image | the loop not closed in the lift | closed, and not carried | **carried into the pull**: the controller at −10 % and under for 0.3 s and more behind the plate (the longest) | the loop's opening behind the plate, at the most | the controller's lowest | at −5 % and under behind the plate |
  |---|---|---|---|---|---|---|
  | the original | 34 of 40 | 0 | **6** (0.79 s) | 1.19 s | −25.0 % | up to 0.99 s, at 6 |
  | release 9 | 32 | 2 | **6** (0.68 s) | 1.07 s | −25.0 % | up to 0.89 s, at 8 |
  | release 15 | 29 | 8 | **3** (0.53 s) | 0.85 s | −25.0 % | up to 0.70 s, at 11 |
  | **release 16** (as built anew) | 30 | 10 | **0** (0.04 s) | 0.75 s | −16.6 %, back at nought within 0.04 s of the plate | up to 0.04 s, at 7 |

  **The measure is the controller's own seconds, on the stretch's own clock** (the
  audit's A027.5, 28/12 evening; all four run again). Until then "carried" was a loop
  called closed 0.3 s and more behind the plate with the controller at −10 % or under
  at any moment of it — 6, 6, 4 and, on the corrected clock, **1 for release 16**: one
  moment whose loop is still called closed 0.32 s into the pull with the controller
  at −15.7 % as the plate opens and at nought 0.04 s later. The hold leaves the loop's
  name alone and takes the controller, so the name is no measure of an image that has
  it; `--slow` prints that count beside the new one. The clock moved each time by
  0.02 s (the first frame caught in the stretch stood 20 ms behind the second asked
  for) and no other count. **With the engine long since started**
  (30/12/2026) release 15 again at forty: 3 carried, now up to 1.20 s, 32 not closed.

  **The car: 5 of its 68 reopenings in 3rd and up** on the `-tel9` captures
  (`tipinscan.py`) — the desk's order, and the original's as much as ours. The first
  replay stood at one of the 29, which was read as "the controller stands at nought";
  with the idle switch left open the turn fell elsewhere. No state of the ECU is
  missing on the desk (`C911` at nought throughout).
- **What undoes it, tried on that lift** (release 15 at sixteen moments, the cells
  written from outside the program, no image built): as it is, **7 of 16** run lean in
  the pull, to −25 %, for up to 0.70 s at −5 % and under. **The controller put to
  nought once as the full-load flag comes up: 3 of the 7 run lean again**, to −13,
  −17 and −19 % for 0.3 to 0.6 s — the loop is still closed and the probe still rich.
  **The controller held at nought while the full-load flag stands: none of the 16**,
  not for 10 ms. **The overrun's bar taken whatever the load** (`0x71F7` 22 → 255, one
  byte of the calibration): the loop closed at none of the 16, in the lift or the
  pull — what else a released pedal above 1,160 rpm then loses of the loop is *not
  read* (`docs/proposals.md`, C73). **So C71 B wants the hold, not one reset**; the
  build is held to this lift with `--slow`. **Release 16, built with the hold: 0 of
  40** (the table), the controller at −5 % and under behind the plate for 0.04 s at
  the most, at 7 of the 40, where release 15 has up to 0.70 s at 11 — `--slow` prints
  that line too, whatever the loop (`lean_for()`).
- **The car's own lift and the meter's diagnosis**: the same upshift begun at 23
  moments of the diagnosis's 115 ms (`--phases 23`): the model's load in the meter's
  place at none, release 15 and the original alike. (With the plate and the air put
  on the board in steps it was 2 of 12: the desk's step again, not the car's lift.)
- **What it costs**: some four seconds of a processor for one of the car's, a minute
  for the settling. **What it does not say**: what the engine would have done with
  another image's answer — the recording's air and speed are the old image's.

### What an image costs — the flash, the RAM, the processor, the bus

*The owner*, 26/12/2026: as canfuel states what its firmware costs its part, a summary
of what an image costs this ECU beside the original, which every release has to change,
and ceilings held by the gate, on the processor and the bus above all. **The table is in
the repository's [README](../README.md), *What it costs the ECU***, the newest three
releases beside the original; `python3 ecu/budgets.py --write` puts it there from the
verdicts' `budget`, and `test_budgets.py` is red in CI until the newest release of
`tel_releases.json` stands in it — so a release cannot be committed without having been
weighed. How each figure is come by:

| | how it is weighed | what holds it |
|---|---|---|
| **flash** | the image itself: its bytes that are `FF` in runs of sixteen and more are erased flash, the rest in use; the bytes that differ from the original; and by bank what is left between the last of ours and the bank's bound | `places`: the recipe's bytes and no other, none at or past a bound |
| **the kept RAM** | the bytes of the 128-byte window `C700`–`C77F` (`m59tel.KAM`: no instruction of the original names any address of it) that the modules lay out for our cells (`kept_cells()`): the two records of ten bytes and the mark, the trim's eleven working cells, the tuning's room of 39 with the idle's setting and its order in it — 71 in a `-tel9` image, 57 free. Beside the window our code writes the four cylinders' fuel factors in the processor's own RAM (`048A`–`048D`), the frames' message objects in the CAN controller and the bank latch | the traces: nothing written outside those, and **no byte of the window given a value where the layout has no cell** — the image's own code holds the rest at nought, and takes its records for another's where it is not (of the 71, 51 were given a value in release 13's checks) |
| **the stack** | its lowest in a plain run of the image and of the original, and under the traces with two interrupts brought forward behind each instruction of ours | the traces: sixteen bytes left over the factory's own variables, which end at `0x048D` — 99 bytes of stack at the most |
| **the processor** | half a second instruction by instruction at the warm idle with the trim at work and at 6,150 rpm and full throttle: the share of its time with the program counter in the image's own bytes, and the share the interrupts leave the main loop — every PTS cycle, every call of an interrupt's routine and all that runs until it has come back counted as theirs; and every pass of the main loop that is over 10 ms, in the two sweeps and at 5,250 and 6,150 rpm, beside the original's | **4 %** in our own bytes (`CPU_CEILING`); a pass no longer than it may be (below) |
| **the bus** | every frame the ECU sends in two seconds at the idle, each at its own period, with every bit it takes on the wire — the stuffed ones counted from the frame's own bytes — against the bus's 500 kbit/s; the factory's four apart from ours | **8 % for ours** (`BUS_CEILING`) |

**The processor is the budget nearest its limit**, and the two ceilings are set by what
was measured (26/12/2026, at the desk; *the owner's* to change):

- **What the main loop has.** The interrupts take 17 % of the processor at the idle and
  45 % at 6,150 rpm and full throttle — the crank's teeth, the faster the more — and
  leave the loop 83 % and 55 %, the same for the original and for release 13: **all of
  ours runs in the loop** (none of release 13's own bytes ran inside an interrupt's
  routine at 800, 4,500, 5,250 or 6,150 rpm). The loop starts a pass every 10 ms while
  it has the time: the original to about 5,000 rpm at full throttle (10.03 ms at 4,500,
  10.16 at 5,250, 11.23 at 6,150) and not quite to 4,500 at a light load (10.55).
  **Spark and injection are the interrupts'** and wait for no pass; what a longer pass
  slows is what the loop works out for them, and the frames.
- **Where the loop is out of time, a pass grows by our work over the loop's share.** At
  6,150 rpm release 13 spends 2.3 % of the time in its own bytes, 0.27 ms of a pass;
  over the loop's 55 % that is 0.50 ms of the clock, and the pass is 0.61 ms longer
  than the original's (11.84 for 11.23). The rest, some 0.06 ms of work, is spent in
  the factory's bytes — a routine of its own that ours call, or one that takes longer
  on what ours leave it; not told apart.
- **What a pass may be** (the limits were there before the table): at 5,250 and
  6,150 rpm and the car's own full throttle the original's and 0.8 ms (`in_time`); in
  the two sweeps under 5,000 rpm 10.64 ms where the original keeps its 10, else the
  original's and 0.8, and 13.89 ms from 5,000 rpm (`may()`). **Release 13 stands 0.16
  to 0.20 ms under them at its four nearest points** — 10.48 of 10.64 ms at 4,500 rpm
  and full throttle, 11.15 of 11.35 at 4,500 and a light load, 10.78 of 10.96 at 5,250,
  11.84 of 12.03 at 6,150 — which is about 0.1 ms of work in a pass, some hundred
  instructions. **Release 14 the same within 0.02 ms** (10.76 and 11.86 at the last
  two): what it adds runs once an evaluation of the roughness and once a fault page. More code that runs with every pass at speed meets the gate there
  first (where our time in a pass goes, and what could give some back:
  [`docs/proposals.md` at 5945b0a](https://github.com/PoJD/aqyecu/blob/5945b0a/docs/proposals.md), was C57, now C75 — not taken up for
  release 14, which adds nothing to a pass at speed). On the car a pass is read off the bursts by `tools/bursttime.py` (*What a
  pass costs*, above: release 10's 11.7 to 11.9 ms over 5,200 rpm for the factory's
  11.26).
- **The ceiling, 4 % of the processor's time in our own bytes** (releases 13 and 14:
  2.8 % at the idle, 2.3 at 6,150 rpm). At speed the passes' limits are reached before it, at
  about 3 %; it is the budget for what runs where no pass shows it — at the idle and
  to 3,500 rpm at the least, where the loop keeps its 10 ms whatever ours takes: the
  trim, the settings tried against each other, the frames. *Reasoned, not measured*: a
  pass's work is 6.2 ms in the original at 6,150 rpm (55 % of 11.23) and 6.5 in
  release 13; were it no more at the idle, where the loop has 8.3 ms of every 10, 2 ms
  of a pass would be free there in the original and 1.7 in release 13. The factory's
  loop does not wait in one place —
  in the time it has it sums the flash and the like — so the free time cannot be read
  off, and what is held at the idle is the share and that a pass keeps its 10 ms.
- **The bus, 8 % for our frames.** The factory's program sends its four frames back to
  back every 10 ms: 400 a second, **9.6 %** of the bus. The car's other units — the
  brakes', the steering angle's, the airbag's, the cluster's: ten identifiers — send 524
  a second, **12.2 %** (`134`'s unfiltered capture, 25/12/2026, each identifier at its
  median period: the adapter loses frames of a burst, so a count of what it caught is
  a floor — canfuel's `busload.py` reads 16 % for the car where this reads 22). Release
  13's own — 0x6B4 and 0x6B5 with every pass, 0x6B6 with every other, 0x6B2 every
  160 ms — are 256 a second, **6.1 %**: the bus stands at about 28 % for the factory's
  22. Eight keeps it under 30. **What that leaves**: 0x6B6 with every pass (1.2 %
  more), not a fourth frame with every pass (2.4 %). Our identifiers are above those of
  every frame the car's units send, and so ours are the last to get the bus; and every
  frame of ours is one more for the converter to take, whose own budget is canfuel's
  (`tools/cycles.py`).

**The flash is not short, but two banks are**: release 14 leaves 83,815 bytes erased of
the original's 92,391 (release 13 84,011), yet bank 8 is full to its bound and bank 7
has seven bytes. Bank 9 has 8,336 left behind the code of releases 12 to 14 there
(9,005 on release 13), and banks 12 to 15, 65,536 bytes, are erased whole and
untouched.

## The procedure

**Where pin 43 is**: a pin of the ECU's **harness connector**, not a point
on the board. With pin 43 at +12 V when the ECU powers up it starts in its
write session, the "OTP boot" (NefMoto, `docs/M5.9.2.md`): "In the car the
usual OBD pin is 13: bridging it to pin 16 (+12 V) selects that boot." VW
looms often wire OBD 13 to ECU 43; some leave it empty. **Nothing is
opened**: the bridge is a fused switch in the diagnostic socket. *OTP*
names the microcontroller's one-time-programmable memory: the loader lives
there, not in the flash a write erases (*reasoned* from the name and from
NefMoto's recovery, which is to power up in the same session and write
again), so an interrupted write is written again, not a dead ECU.

**What is needed**: a dumb K-line cable with a genuine FTDI or a CH340 chip
(the owner's two KKL cables ran the old VAG-COM; Ross-Tech HEX-V2 and
HEX-NET are not supported); NefMoto ECUFlasher (MSI, .NET 10 Desktop
Runtime, `ecuflash.exe` beside it); Python on the laptop; the bridge; a
multimeter; VCDS for the readings before and after.

**The bridge** sits between the car's socket and the K-line cable, which
uses only OBD 4, 5, 7 and 16, so pin 13 is free. Either an OBD breakout
box (male to the car, female for the cable, every pin on a jack) with two
banana leads through a fuse holder, or — the one preferred, since the
state is switched without touching wires — a male-to-female OBD
extension with a tap from 16 to 13:

```
 male (to the car)                         female (for the cable)
   16 (+12 V) ───────────┬────────────────── 16
                      [fuse 1 A]
                      [switch]   ON = ECU pin 43 at +12 V
   13 ───────────────────┴────────────────── 13
   (every other pin straight through)
```

A 1 A fuse against a short; the input itself draws next to nothing, so 0.5 A serves as well (the converter's spare, 11/12). What it guards: the added wire shorted to 4, 5 or 7 inside the plug, or a car whose OBD 13 is earthed or wired elsewhere — without it the current is limited only by the car's own fuse on OBD 16, sized for far more than a thin wire carries. **Without a fuse** (the owner's option): wire of 0.5 mm² or more, every joint sleeved, and step 2 on the bare socket first; a short then costs the car's OBD 16 fuse, not the plug. No
series resistor (decision: the input's load is not known, and a resistor
could pull the voltage down). A switch with a lamp shows the state.
**Cheap extensions often wire only 4, 5, 6, 7, 14, 15, 16**: check 13, 16,
7, 4 and 5 male to female with a meter before use.

**The owner's choice (11/12): no switch — one KKL cable bridged for good.**
He has two KKL cables and needs neither for VCDS (the Ross-Tech cable does
that), so one is given up: inside its OBD plug, a wire from pin 16 through
an in-line 0.5–1 A fuse (or none, below) to a contact in position 13. **The plain cable is
"switch OFF"** (the read, the read-back), **the bridged one "switch ON"**
(the probe, the writes, a failed write's retry); everything below that
says *switch* means which cable is in the socket, and the cable is changed
only with the ignition OFF. Decided here:
- **The chips, as `ecuflash usb` lists them** (the laptop, 11/12): the
  black cable a genuine FTDI FT232R (Windows' own driver); the blue one
  a CH340 (USB 1A86:7523), listed only once WCH's CH341SER driver was
  installed. One cable in at a time, each is index 0.
- **Which cable is bridged**: the black FTDI one, the better chip for the
  step that matters (the write); the blue one stays plain for the reads —
  **only once `ecu1` has read with both** (`check` lists each, `read` with
  each). If the blue one fails there, the bridge is a switch after all.
  **Settled at `ecu1`–`ecu2` (11–12/12)**: the blue one read the whole
  calibration, the black one wrote — two cables, no switch.
- **Both of the owner's plugs carry all sixteen contacts** (his
  photographs, 11/12; both shells open with screws): no contact is added.
  The plug opened, **13 is checked to be wired to nothing inside** (no
  lead, no track on the board), then a wire from the back of 16's contact
  (or its lead) to the back of 13's. A plug with no contact in 13 would
  need a loose male OBD terminal pushed in from behind. Position 13 is in the row of 9–16,
  directly under 5. Checked with a meter, plug off the car and the
  laptop: 13 to 16 under an ohm or two (the fuse); 13 to 7 and 13 to 4
  and 5 each the same reading as from 16 (the cable's own electronics:
  its K-line pull-up from 16 to 7, its supply to its earth), never near
  0 Ω. **The black one, made 11/12**: no fuse (the 9 mA it carries, the
  socket's 13 measured), 0.5 mm² FLRY soldered from the back of 16's
  contact to 13's on the plug's own small board, after 13 read open to
  every contact of both plugs, the header between the boards and both
  ICs; then 13–16 0.02 Ω, 13–4 about 19.6 kΩ and 13–7 about 1 kΩ, each
  as from 16. Its PVC tape under the wire stays (an insulator).
- **Step 2 with this cable** (OBD 13 safe to bridge) is measured before
  the bridge is made: on the car's bare socket, or on the back of the
  black cable's opened plug in the socket, its 13 seen wired to nothing
  — 13 to 4 not a short, 0 V on 13 with the ignition on (the owner
  chose the bare socket, 11/12). The socket's face: `obd-socket.svg`
  (SAE J1962's standard layout). From the back of the plug the rows are mirrored: find 16
  as the contact at battery voltage to 4 (ignition off); 13 is the
  fourth in 16's row counting from 16, under 5. The bridged cable goes
  in only after that.
- **The bridged cable is labelled** ("PIN 43 — FLASH ONLY"): left in the
  socket at a start it starts the ECU in its write session — the engine
  does not start, nothing is harmed, but it reads as a dead car.

### Before the day

- **The images on the laptop**, outside the repository: from the private
  artifacts, each with `python m59img.py unpack FILE.b64.txt OUT.bin --sha
  <the SHA-256 the artifact lists>`; then `python m59img.py info` on each
  (*NefMoto: writes the file unchanged*) and `python m59img.py verify
  original.bin stagez-4.bin --steps 4`: OK.
- **The laptop**: on mains; sleep and hibernation off; USB selective
  suspend off (Power Options); VCDS closed — one program on the cable.
- `python flash_m59.py check` — the tool's version, its layouts (29F200
  among them), the cable listed by `ecuflash usb`. A cable that is not
  listed is a driver question, settled before the car.
- **The ecuflash that reads** (the car, 11/12): the release v1.9.9.3 has
  no `kwp read cal` (its held read is `kwp read full --slow` with no
  layout) and wakes the ECU a second time at the start of the read,
  which this ECU does not answer. NefMoto's source after it (`git clone`
  of `NefMoto/NefMotoOpenSource`, `dotnet publish ecuflash/ecuflash.csproj
  -c Release -r win-x64 --self-contained false -o DIR`, the .NET 10
  SDK) continues the held greeting instead, and is what `flash_m59.py`
  runs: its only default, `C:\Cars\VW\ecuflash-f29\ecuflash.exe` (built by
  [`ecuflash-build.md`](ecuflash-build.md)),
  with no fallback (the car, 15/12: the release, run by mistake, asked
  for security up-front with a key the M5.9.2 refuses — InvalidKey — and
  each refused key started a lockout, `7F 27 37`, that switching off did
  not clear; half an hour waited). It also writes: it asks for the key
  only when the erase answers 0x33, by `FirstWakeFlash.Key`. Its connect still wakes twice — once for
  the ident, once to hold the session — and the ECU leaves the second
  wake unanswered more often than not, either cable; **decision**: the
  local copy raises `KWP2000SettingsDefaults.NumConnectionAttempts` from
  3 to 10 and `TimeBetweenSlowInitForKWP2000MS` from 1500 to 3000, more
  tries rather than a different protocol. The blue cable held the
  session at its second connect and read the whole calibration (13 min,
  every block answered first time). Reported to NefMoto with the writes
  and the held read's two windows: `NefMoto/NefMotoOpenSource#177`
  (the owner, 14/12). **Upstream's answer** (14/12 evening): the code is
  being rewritten from scratch, since it does not work well across
  other M5 ECUs; the owner agreed to test a release candidate on this
  car when one is ready. Until then the local copy stays as above.

### The count of writes — asked 29/12/2026

*The owner*, 29/12/2026, at release 17's write: does the ECU's count of its flash
writes have a limit? **Read in the original image, and the answer is not in it.**

- **What the ECU says** (the laptop's logs of `ecuflash`, kept with the images, not in
  the repository; KWP2000 request `1A 9C`, four bytes, by NefMoto's reading for VAG
  ECUs *flash consistency, attempts, successful attempts, programming preconditions* —
  the names are NefMoto's, not read in this ECU's code): `00 00 00 00` on 12/12/2026
  before the first write here, though the flash then held the tuner's 2018 remap;
  `00 01 01 00` after one write; `00 09 08 00` on 15/12, after nine writes that had
  reached the erase, eight of them whole — **an attempt is counted at the erase, a
  success at the end**; `40 09 08 00` the same night after tries that failed before
  the erase, the two counts not moved. Reckoned from the logs, not read: 36 and 34
  before release 17's write.
- **The code that answers `1A 9C`, counts and would refuse is not in the 256 KB the
  image holds** (`m96dis.py` and a search of every byte): no instruction compares a
  byte with a KWP2000 service's number in any cluster — of `1A`, `27`, `31`, `34`,
  `36`, `37`, `3E` not four within 768 bytes anywhere, and no table of them —; the
  serial line's code in bank B (`0x2C000`–`0x2F78A`) is KWP1281's, its blocks and its
  adaptation; **and nothing in the image holds the flash chip's command sequence**
  (the writes of `AA` and `55` to `5555` and `2AAA`, or `555` and `2AA`, that an
  Am29F200 wants before an erase or a byte): this program cannot write its own flash.
  That is the loader's, in the processor's one-time memory, started by pin 43 (*The
  procedure*, above) — **and that memory has never been read here.** So of the
  owner's five questions: where the counts are kept, what compares them and what
  happens at 255 are *not known*, and nothing is inferred.
- **What the image does say**: the running program has no routine that could move a
  count kept in the flash; where the counts live is not named by any instruction of
  it. Two places would fit and are *not shown*: the flash's own `0x000`–`0x1FF` and
  `0x400`–`0x4FF`, which the processor's registers and its internal RAM shadow, which
  the ECU's checksum leaves out (`0x2F241`–`0x2F26D`) and which ECUFlasher sends as
  `FF` — reachable only as bank 0 through the window —, and the serial EEPROM. A
  count that began at nought under a remap written in 2018 says only that that write
  did not count, or that the count was put back: by another tool, or on the chip
  itself.
- **Nothing of ours touches it** (*read*): every byte a recipe moves lies inside the
  checksummed image, none in the two ranges sent as `FF`; our code writes RAM and the
  CAN controller and calls none of the EEPROM's routines; the bank's window it only
  runs from.
- **What is known of a limit**: none documented was found (the laptop session's
  search, 29/12). A count of one byte ends at 255; at some 37 attempts in 17 days that
  is far and not near. The chip's own endurance is not the bound: the Am29F200's data
  sheets give 100,000 erase cycles (the A) or 1,000,000 (the B) a sector, and which is
  fitted is *not known*. **Bit 6 of the first byte**, seen after tries that failed
  before the erase, is not named by NefMoto and cannot be named from this image.
- **The count in the log of every write** (*the owner*, 29/12/2026;
  was `docs/proposals.md`'s F29, closed 30/12/2026). At every write `ecuflash` asks for `1A 95`, `1A 9B` and
  `1A 9C` and, as built to that day, logs the three requests and none of the answers
  (`Communication/FirstWakeFlash.cs`, `SendIdent()`, the reply taken under `case
  Step.Ident`). **[`ecuflash-ident-answers.patch`](ecuflash-ident-answers.patch)**, for
  NefMoto's source at `96e110b`, logs each reply as it came — `First wake flash: 0x1A
  0x9C answer: 9C 00 25 23 00 (flash status 00 25 23 00 (attempts 37, successful
  35)).` — a refused, empty or short one as that. One line printed where `requesting
  0x1A 0x..` already is; no request added, none moved, no wait changed. Built in the
  cloud (.NET SDK 10.0.405, Linux): the source's own 381 tests pass with it, the new
  one among them. **Release 19 written with it, 30/12/2026.**
- **`flash_m59.py` reads it** (`counts_of()`, `counts_report()`): at a `write`, before
  the verdict, the attempts and the successful ones the write began with — the answer
  comes before the erase —, beside the last reading and what this directory's record
  says was written since; **`COUNT MISMATCH` where they did not go up as they should**
  (an attempt for every write that reached the erase, a success for every whole one),
  a line where a count passes 240, and a line that says so where the tool logged no
  answer. Every reading is appended to `flash-counts.jsonl` beside the logs (the
  laptop's `--out`, in no repository). **Nothing of it reaches the verdict or the exit
  code**: a report that fails is said in one line and the write's verdict stands.
  **`probe` reads the count too, with the ecuflash already in use and no write**: `kwp
  info` in the write session has always printed `Flash status 1A 9C: …` — where the
  laptop's figures above came from.
- **The patched build is the one in use** (*the owner*, 30/12/2026): release 19 was
  written with it, the answers logged as designed, the checksum matched, and
  `flash_m59.py`'s default moved to `C:\Cars\VW\ecuflash-f29\ecuflash.exe`. How it is
  built anew: [`ecuflash-build.md`](ecuflash-build.md). The one before it,
  `C:\Cars\VW\ecuflash-master`, stays on the laptop, the way back.
- **Read 30/12/2026**: `81 28 25 00`, 40 attempts and 37 successful, by a `probe` and
  again at the write's start, behind a write stopped on purpose at 15 % that evening; the
  write that followed was accepted and whole. So the status's bits 0 and 7 (NefMoto's
  *cannot be programmed*, *inconsistent*) stood with the flash half written, and bit 0
  refused nothing.
- **The count is kept in `changelog.md`'s *Versions***, column *ECU's count*: what the
  write logged at its start and one more, attempts / successful; a write broken off
  behind the erase adds an attempt alone.
- The loader itself stays unread — it is not in anything `ecuflash` reads back, and a
  write session refuses a whole read (below).

### At the car — in this order

**Since the bridge is in the black cable** (14/12, *the owner*, fixed
for every write from `ecu8` on; `docs/engine-health/plan.md` Part 1
carries it step by step): steps 2–5 below were the first writes'
proof and are not repeated. A write session is: **the write**,
`python flash_m59.py write IMAGE --orig original.bin --out DIR --recipe
NAME --slow` (every write since `ecu8` used `--slow`; `ecu11`'s first try
without it failed at the wake, nothing erased), its
progress followed live (`flash_m59.py` passes ecuflash's output and
its log on as they arrive); before it only what `plan.md`'s protocol
names (the fault memory by VCDS — or, with the USBtin in, by
`tools/ecuclear.py` listening — before the black cable goes in; Adapt1
and Adapt2 off the MFD, asked for since 19/12, no longer: *the owner*,
30/12/2026),
**no read-back after** (the write verifies its own checksum; the
first three read-backs were all equal); **the ECU's count of its writes,
plus this one, into `changelog.md`'s *Versions*** (*the owner*, 30/12/2026); **the owner, by hand**, turns the
ignition off, takes the cable out at once and leaves the ignition off for at
least a minute, then on, **and at that first ignition-on
leaves the accelerator alone, the engine not started, until the positioner
has stopped buzzing, some 20 s; no 098** (*the owner*, 26/12/2026: the
adaptation's values are in the EEPROM, which a write leaves alone — *The
throttle body's adaptation, and what a write does to it*; after a
battery disconnect or a throttle body 098 stays a step,
`docs/engine-health/vcds.md`); the sporadic "no
communication" codes the write leaves in the cluster's memory
(sometimes the gateway's) **are left, and he is not asked about them**
(*the owner*, 26/12/2026: they bear on no reading; an option he was asked
about from 20/12 until then) — the engine's own codes
by VCDS, or over CAN on his word with the USBtin in; then the captured drive by `plan.md`'s protocol (no VCDS
log on an image from `…-tel3` on; on a `…-tel9` image `tools/firstlook.py`
says GO before the first start;
`docs/engine-health/vcds.md`, *What VCDS is still needed for*). No switch (the black cable carries the OBD 13 bridge) and no
charger.

The steps as the first writes ran them:

**In two sessions** (`docs/engine-health/plan.md`, `ecu1` and `ecu2`;
*the owner*, 11/12): the first runs *Before the day*, step 3 with each
cable and step 2 (OBD 13's two readings, before the bridge is made),
and writes nothing; the second runs 1 and 3–7, the bridge made.

Engine **cold** (no fan running on after the ignition), parked, the
battery charged, lights, blower, seat heaters and radio off.

1. **VCDS first**: the fault memory, then **032 and 055** (`vcds_log.py
   --groups 032 055 --seconds 20`, saved as
   `test/fixtures/vcds/vcds-<step>-adaptations-032-055.csv`): a write
   resets them, as the tuner's of 3/11 did. VCDS closed.
2. **Is OBD 13 safe to bridge?** Switch OFF, the bridge in the socket, no
   cable yet. Ignition OFF: OBD 13 to OBD 4 is not a short (above about
   1 kΩ; a short would only blow the fuse, but it means pin 13 is a
   ground). Ignition ON: OBD 13 reads **0 V**. A voltage of
   its own means something drives pin 13: **stop**, nothing is bridged.
   Switch ON (ignition off): OBD 13 reads battery voltage. Switch OFF.
   A socket with no contact in position 13 is not wired: stop.
3. **Read** (switch OFF, the cable in the bridge, ignition ON, engine off):
   `python flash_m59.py read --orig original.bin --out DIR`. Equal: the
   cable, the tool and the ECU's contents are as expected. Not equal, or
   no file: stop. Nothing has been written.
4. **Probe** (ignition OFF, wait a minute, **switch ON, then** ignition
   ON): `python flash_m59.py probe --out DIR` — `ecuflash kwp info`; the
   ECU answering in its write session shows OBD 13 reaches pin 43. Then
   ignition OFF, a minute. If it does not answer, OBD 13 is not wired to
   pin 43: a wire from OBD 13 to the harness connector's pin 43,
   back-probed with the ECU unplugged — still nothing opened (the numbers
   are moulded on the connectors; the ECU has two).
5. **Write the original** (switch ON, then ignition ON, engine off):
   `python flash_m59.py write original.bin --orig original.bin --out
   DIR`. It refuses any other file, asks for YES, runs `ecuflash kwp write
   full --layout 29F200 -f`, and reports the tool's verdict. Then ignition
   OFF, a minute, **switch OFF**, ignition ON, step 3 again: equal. This
   proves the whole path on a file known to run the car.
6. **Write Stage Z** the same way (`write stagez-4.bin ... --steps 4`;
   the series' images with their flags, e.g. `write advance-4-idle.bin
   ... --steps 4 --advance --idle-only`; a shaped image with its
   recipe, `write steep.bin ... --recipe steep`),
   then `read --expect` the same file: equal. **Switch OFF before the
   engine is started.** Start; idle; VCDS fault memory.
7. **The drive** by `plan.md`'s protocol (*The protocol after every
   change*), captured, with 003 at the warm stop.
8. **The way back** is step 5, at any time.

**If a write fails** (NefMoto, *troubleshooting*, "M5.9.2 write fails"):
ignition OFF, **the switch left ON**, a minute, ignition ON, the write
again — "Leaving the ECU powered does not clear a failed write." Do not
start the engine. A failed security key starts a lockout that switching off
does not clear: wait it out. If `ecuflash` still shows a prompt that `-f`
does not skip, `flash_m59.py` closes its input and the tool cancels before
erasing ("Cancelled. Nothing was erased."): run the same command by hand in
a terminal and press Enter.

**What is not known**, and what was decided:

- How long the ECU keeps itself powered after the ignition goes off:
  **a minute** is waited before each power-up (decision; a cold engine so
  no fan runs on). Too short shows as the next step finding the ECU in the
  wrong session.
- Whether "power" in "pin 43 at +12 V before power" is the ignition or the
  constant feed: the ignition is what is cycled (NefMoto's in-car use of
  OBD 13 implies it). If the probe never sees the write session, the next
  thing to try is the battery's negative off for a minute, switch ON, then
  the battery back — 032/055 reset either way.
- What `ecuflash kwp info` prints in each session: read from its output on
  the day.
- Whether `-f` skips the OTP write's own confirmation (`ConfirmOtpWrite`):
  above.
- **A whole read (`kwp read full`)**: settled 11/12 from
  NefMoto's source: it does not; the write session refuses it and the held
  session serves `0x0000`–`0xBFFF` alone. The calibration read covers every
  byte Stage Z changes (`0xB85F`–`0xBE00`) and the checksum word. NefMoto's
  `kwp write cal --slow` (calibration only, no pin 43) entered its code on
  8/12, after v1.9.9.3, and is not used here.
