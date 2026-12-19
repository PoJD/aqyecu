# Spec — "Inside the Beetle's ECU: what we changed, and how"

**Status: built and published** (19/12/2026), private to the owner as
*Beetle AQY ECU — what we changed* (find it with `list_artifacts`);
approved to build the same day (*the owner*, "Super"; the open
decisions taken as recommended below until he says otherwise). This
file stays the source the artifact is built from, and every change to
the artifact starts as a change here (*the owner*, 19/12/2026: "keep it in docs as a spec, so we
can tune it later, outside this session too").

## What it is

**A private claude.ai artifact, in English: one thorough technical
document about every change made to the engine ECU** — the maps, the
fuel, the lambda loop, the throttle model, misfire detection and the
code added to it (the hook and the telemetry frame 0x6B0) — with
figures, and with **Java-flavoured pseudocode** of how the ECU's code
works where we changed it, then of the whole program in one listing.

- **Reader**: the owner first; then, through the presentation
  (`beetle-story-deck.md`, which prints this document as a chapter of
  its own), IT colleagues who know code but not engines. Every engine
  term is explained once, where it first appears.
- **Scope**: the ECU alone. No idle investigation beyond the one
  paragraph each change needs for its *why*; no converter, no display.
- **Against the original only**: every figure compares an image with
  the factory original (`ORIGINAL_SHA256` in `ecu/m59img.py`). **The
  2018 remap is not compared** (*the owner*, 19/12/2026).
- **Nothing new is decoded for it.** Everything comes from what
  `ecu/README.md`, `ecu/m59img.py`, `ecu/m59tel.py`, `ecu/sparkmap.py`
  and the engine-health documents already say. Where those say *not
  known*, the document says *not known*.

## Which image it describes

**`fuel34b-adv8-swing6-throttle-gate-wot4-tel3`** — `wot4`'s spark map
and `tel3`'s second frame, 0x6B1 — **as the image in the ECU, written and
working** (*the owner*, 19/12/2026: "in the documents count that this map
is already in the car and everything works; we tune it on the car this
weekend — that is wot4 and tel3"). The header says it was written the
weekend of 19–20/12/2026. The recipe is `ecu/m59img.py`'s (built at the
desk, `059be42`; SHA-256 `f813716a…46cf`), and `figures.py` draws every
figure and counts every byte from it, 0x6B1's code among them; the
header and the footer give its SHA-256.
`wot3` (`72119708…b460`, in the ECU 17–19/12) is one step of the spark
map's history: a view of its difference, a dashed line in F5 and a row
of the appendix's chain.

## Format and delivery

- **A plain HTML page artifact** (one column, a contents list that
  stays at hand, light and dark), published with `publish_files`: the
  page, its SVG figures as files, and **a PDF of the same page**
  (`ecu-changes.pdf`, rendered by the container's headless Chromium,
  A4, figures and code kept whole across pages) linked at the top — for
  reading offline and on a phone. Title: *Beetle AQY ECU — what we
  changed*.
- **Why a page and not a Doc** (*a decision*): the spark map's figure
  is a 16 × 16 heat map that switches between *original*, *in the ECU*,
  *next* and *difference*, with each cell's value on hover; the code
  wants a monospaced, coloured listing that scrolls sideways on a phone.
  A Claude Doc would hold both only as static pictures. The cost: the
  page is not edited in place — a change goes through this spec.
- **Private**: it starts private and stays so; sharing it is the
  owner's act. It carries factory calibration values (the whole main
  spark map, the tables' cells), which never enter this public
  repository.
- **Footer of the artifact**: "Built from aqyecu `docs/artifacts/
  ecu-changes.md` at `<commit>`, image `<recipe>` `<sha prefix>`."

## Sources of truth

| what | where |
| --- | --- |
| every address, table, constant and routine | `ecu/README.md` |
| every changed cell, its original value, the recipe chain | `ecu/m59img.py` (`RECIPES`, `WOT*_STEPS`, `THROTTLE_REMAP`, `MISFIRE_GATE`, `TELEMETRY*`) and `ecu/spark_recipes.json` when one exists |
| the frame's layout and its code | `ecu/m59tel.py` (`LAYOUT`), the listings in `ecu/README.md` |
| what each change did on the car | `docs/engine-health/idle-log.md`, `open.md`, `plan.md` at `27bb6c3` |
| the measured lambda loop | `tools/ecuframe.py --lambda` on `91` (and `90`) |
| the factory image's cells for the figures | the private artifact *Beetle AQY ECU flashes*, fetched into the scratchpad, its SHA-256 checked, deleted after |

**Numbers in prose are generated or cited**: a figure the document
quotes is either printed by a tool at build time (cell counts, degrees,
SHA-256) or cited to the section of `ecu/README.md` that holds it.

## Conventions

### The three words of certainty

Kept from `ecu/README.md`, and shown as small tags beside a statement
or a line of pseudocode:

- **read** — the instructions say it (the listing of the original);
- **measured** — the car showed it (a capture, VCDS, the frame);
- **reasoned** — inferred, and how;
- **not known** — nobody has read or measured it.

### Pseudocode

- **Java-flavoured**, readable as Java, not compilable: classes for
  the ECU's parts (`SparkControl`, `FuelControl`, `LambdaController`,
  `ThrottleModel`, `MisfireDetector`, `KnockControl`, `CanBus`,
  `Telemetry`), methods for routines, fields for RAM cells.
- **Each routine says where it lives**: a Javadoc line with the
  address range, each field its RAM cell (`/* C802 */`), each table its
  address and axes. The reader can find every line in `ecu/README.md`.
- **The ECU's own arithmetic**: integers with their scale in a comment
  (128 = 1.0, 0.75 ° a step, 40 rpm a unit), saturating where the ECU
  saturates, `2 * (raw / 2)` where it keeps even values — no floating
  point that the ECU does not have.
- **Our changes are annotated**, not hidden in the body:
  `@Changed(recipe = "swing6", was = "11", now = "6")` on a constant or
  a table, `@Added(recipe = "tel2")` on code that is ours.
- **What is not read is said in the code**: `// not known: what sets
  bit 6 of 0x7B`; an order of calls the listing does not give is
  marked `// order illustrative`.
- **One snippet per section** — the part of the code that section
  changed, complete in itself; **the whole program comes last** and
  calls those methods by name (`lambda.update()`,
  `spark.advance(cyl)`), never repeating their bodies.

A sample of the style, for the approval (the real section is longer):

```java
/** Front lambda controller, one update per 10 ms pass. 0x4C49–0x4DC1, read. */
final class LambdaController {
    @Changed(recipe = "swing6", was = "10", now = "6")   // effective, map 0xA57F
    int ramp;                                            // counts of C802 per update
    @Changed(recipe = "swing6", was = "34", now = "20")  // effective, map 0xA5D3
    int jump;                                            // × 16 on a crossing
    int command = 0x8000;                                // C802, 0x8000 = λ factor 1.0
    int hold;                                            // C81B, updates left in the hold

    void update(int frontProbe /* C816, 5 mV a count */, int rpm, int load) {
        boolean rich;
        if (hold > 0) { hold--; rich = lastRich; }       // probe not read in the hold
        else {
            rich = frontProbe > 125;                     // 0x71A9: 435 mV, a switch point
            if (rich != lastRich) { crossing = true; hold = holdCurve(rpm); } // 0xA7FD
        }
        int step = crossing ? 16 * jump : ramp;          // the jump, else the ramp
        command = clamp(rich ? command - step : command + step, LOW, HIGH);
        lastRich = rich; crossing = false;
    }
}
```

## Structure

Each section: **what it is** (for someone who has never tuned an
engine), **what the factory does**, **what we changed and why**, **what
it did on the car** (measured), **its figure**, **its code**.

1. **Summary on one screen** — the image in the ECU, the date, and a
   table of every change: area, table or routine, cells or bytes, the
   change in plain words, the recipe that brought it, the capture that
   read it. Then three sentences: why an ECU from 2000 can be changed
   at all, that every change is a recipe applied to the factory image,
   and that every write was followed by a captured drive.
2. **The ECU in one picture** — Bosch Motronic M5.9.2, an Intel
   MCS-96 processor, 256 KB of flash in 16 KB banks behind a latch, the
   10 ms pass, the CAN controller and its four frames, the calibration
   below `0xC000` and the code above it. *Figure F1*. *Code*: the reset
   handler, the loop before the start, the dispatcher into the running
   engine's pass.
3. **How a change is made safely** — the recipe (`m59img.py shaped`),
   the original's value asked of every byte, the checksum kept by
   balancing in the erased block `0xBD00`–`0xBE00` (and that the ECU
   checks its own sum all the time), `verify`, the write over OBD with
   the boot pin, the way back. *Figure F2* (the flash as a strip: what
   is calibration, code, erased, where the balance and the hooks sit).
   *Code*: `buildImage(recipe)` and `verify(image)`.
4. **The idle's spark** — the two idle tables (`0x0B850`, `0x0B87B`),
   why a warm idle runs far behind the best spark on purpose, the
   series that found which rows the idle uses (Stage Z, `ecu3`–`ecu6`,
   the axes read one place off until 14/12), and what stays: **8 steps
   (6°) earlier** on every row up to 1,280 / 1,520 rpm, fading out by
   1,800 / 1,600. *Figure F3*. *Code*: `idleSparkBase(rpm, load)` and
   where the code picks one table or the other (bit 2 of `0xFF`, what
   sets it *not known*).
5. **The main spark map — where we added and where we took away** —
   the 16 × 16 map `0x0B72C`, the ECU's formula 0.75 × (map + curve −
   60) °BTDC, the knock control as the backstop; then the history in
   four steps: the corner at full throttle added (`gate-wot`), the top
   capped at 29° (`wot2`/`wot3`), the row at 5,000 rpm taken back two
   steps (`wot3`) and then to the original's cells (`wot4`, in the ECU); the
   owner's rule: "this car on this petrol is the yardstick, not the
   original map — no knock anywhere". *Figures F4, F5*. *Code*:
   `SparkControl.advance(cyl)` with the knock retard subtracted.
6. **The knock control** — unchanged, but what the telemetry reads
   and what decided the spark: a retard per cylinder in firing order
   (cylinders 1, 3, 4, 2), a step per knock and its decay; the knocks by
   gear that sent `wot4`. *Figure F6*. *Code*: `KnockControl.onKnock`
   and its decay.
7. **Fuel by cylinder** — the factory's own per-cylinder factor: a
   mask (`0x06D8C`) naming which cylinders take a factor from a map
   (`0x092CC`), **the factory's `05` feeding cylinders 1 and 4**, the
   ends; how that was found (the owner's question to **ChatGPT Astra**,
   which found the routine on 14/12; Claude read it again byte by byte and placed the mask's bits
   in firing order); the series `fuel3` → `fuel13` →
   `fuel34` → `fuel134` → `fuel134b` → `fuel34b` in two days, each a
   captured drive; what stays: **mask `06` (3 and 4), the 800 and 1,000
   rpm rows at 134** — after the lambda loop takes the mean back, 3 and
   4 about +2.3 %, 1 and 2 about −2.3 % (the figure from `open.md`, *Where
   it stands*); above 1,000 rpm 1 loses the factory's factor and 3 takes
   it. *Figures F7, F8*. *Code*: `FuelControl.injectionTime(cyl)` with
   the mask and the map; the run condition (bit 6 of `0x7B`, bit 2 of
   `0x88`) marked *not known*. A box: *A factor for each cylinder* — the
   code change designed and not built.
8. **The lambda loop — the ramp and the jump** — what a switching
   probe is, why the mixture saws up and down, the hold after a
   crossing, the jump back and the ramp on; the gas's time (*Td*) that
   sets the period; **6 / 20 where the factory has 10 / 34**, the ratio
   kept so the period stays and the swing is about 40 % lower; the
   measured cycle from the ECU's own frame on `91` (an update every
   10 ms, half cycles 0.63 / 0.68 s, *Td* 0.55 s). The bias map and the
   rear loop in a box: why a richer mean through them was not done.
   *Figures F9, F10*. *Code*: `LambdaController.update` (the sample
   above, whole), the gains read off their maps, the rear loop's PI in
   outline.
9. **The load, the throttle model and the altitude factor** — the
   throttle body fitted 2/10 let in less air at 15–40° than the model
   expects; the ECU learnt the difference as altitude, capped the load
   at a wide throttle and read the spark map two columns to the left;
   **five columns of the twin model maps re-read at the angle the body
   really behaves as** (35 → 33, 46 → 39, 69 → 48, 81 → 63, 92 → 88 in
   `B9`), the adaptation left working. *Figure F11*. *Code*:
   `ThrottleModel.predictedLoad`, `computeLoad()` with the cap, the
   adaptation step. A box: the altitude hold, built and not written.
10. **Misfire detection's load gate** — counting only above a load,
    the earlier idle spark taking the idle's load under the gate for a
    quarter of the time, **30 / 32 → 26** on the first two cells; the
    crank wheel's learning on the overrun and why a drive after a write
    reads misfires only once band 1 is learnt. *Figure F12*. *Code*:
    `MisfireDetector.evaluate(cyl)` with the gate, the threshold map and
    the unlearnt wheel's floor.
11. **The hook and the telemetry frames 0x6B0 and 0x6B1** — the centrepiece for
    an IT reader:
    - why: VCDS shows a few fields a second over a slow link; the ECU
      has the values every 10 ms and a CAN controller with seven unused
      message objects;
    - the frame: identifier 0x6B0, the lowest priority on the bus, one
      frame after each of the ECU's bursts, four pages by the burst
      counter (the layout table from `m59tel.LAYOUT`);
    - **the first attempt** (`…-tel`, 18/12): two calls in what was
      taken for the main loop — and the frame came only with the engine
      stopped: it was the loop before the start;
    - **the fix** (`…-tel2`, the next night): the dispatcher's one jump
      into the running engine's pass turned to 376 bytes of our code,
      which send the frame and jump on; registers and stack kept;
    - what was checked at the desk (an assembler and an interpreter of
      the 22 instruction forms used, the dispatcher run on the original
      and on the patched image) and on the car (every VCDS field
      agreeing; the cylinder counter against the camshaft's mark);
    - what it costs a pass (about 50 µs in 10 ms) and what the adapter
      catches.
    *Figures F13, F14*. *Code*: the patch in Java beside **the real
    MCS-96 listing** of `…-tel2`, line for line; `Telemetry.sendPage()`.
12. **The whole program** — one listing: reset, the loop before the
    start (with `…-tel`'s two calls), the crank, the dispatcher (with
    `…-tel2`'s jump), the running engine's pass as a sequence of calls
    — `telemetry.sendForLastBurst()`, `load = computeLoad()`,
    `throttleModel.update()`, `lambda.update(...)`,
    `fuel.injectionTime(cyl)`, `spark.advance(cyl)`, `knock.update()`,
    `misfire.evaluate(cyl)`, `can.sendBurst()`,
    `checksum.step()` — each marked *read* or `// order illustrative`.
    No body repeated from the sections.
13. **What comes next** — the weekend's tuning on the car (`wot4` and
    `tel3` written together, their first session read once with VCDS
    beside the new frame), the tools taken off VCDS's logs
    (`docs/proposals.md` F4), then VCDS for writes alone; and what the
    desk can do with no car (C3, C2). **0x6B1 itself is in the telemetry
    section** (item 11): why, its pages, read only, what it gives beyond
    VCDS, how the fault memory is read as VCDS reads it, what it costs,
    and its pseudocode as built (`ecu/README.md`, *A second frame,
    0x6B1*; *the owner*, 19/12/2026: count it in the car and working).
    Kept short.
14. **What was not changed, and what is not known** — the idle speed
    target (780 rpm), the cranking spark, 0x488, the bias map; the
    open *not knowns* that bear on the changes (what enables the fuel
    factor at idle, what selects the second idle table).
15. **Appendix: the recipe chain** — from the original to the image
    in the ECU, each step with its cells, its date, its SHA-256 prefix
    and the capture that read it (generated from `m59img.RECIPES` and
    `idle-log.md`).

## Figures

All SVG, drawn by `docs/artifacts/figures.py` (below), in one palette
with the presentation: **more spark / more fuel in blue, less in
orange** — told apart by lightness too, readable in grey.

| id | what | data |
| --- | --- | --- |
| F1 | the ECU's parts and the 10 ms pass; our code marked | `ecu/README.md` |
| F2 | the 256 KB flash as a strip: calibration, banks, erased runs, balance block, the hooks | `ecu/README.md`, `m59img.py` |
| F3 | the two idle tables: original, ours and the difference in degrees | original image, recipe |
| F4 | **the main spark map, 16 × 16**: original / in the ECU / next / difference; each cell's degrees on hover | original image, recipes |
| F5 | the spark along the full-throttle line (`sparkmap.FULL_LOAD`): original, in the ECU, next, with the knocks by row | `sparkmap.py line`, `S4` |
| F6 | the knocks by gear and by row at 4,800–5,300 rpm before and after | `open.md` S4 |
| F7 | the four cylinders' fuel: factory, ours, before and after the lambda loop's correction | `m59img.py`, `open.md` |
| F8 | the per-cylinder factor map: original and ours | original image, recipe |
| F9 | **the lambda ramp, measured**: the controller `C802` from `91`'s frames over ten seconds of the warm stop, the hold, the jump, the ramp and *Td* marked; beside it the factory's 10 / 34 as `lambdasim.py` models it | `tools/ecuframe.py --lambda`, `ecu/lambdasim.py` |
| F10 | the lambda loop as a block diagram: probe → switch point → hold → jump/ramp → × adaptation → injection | `ecu/README.md` |
| F11 | the throttle model's angle: as the model expects, as the body behaves | `THROTTLE_REMAP` |
| F12 | the misfire gate's curve, original and ours, with the idle's load band | `MISFIRE_GATE` |
| F13 | the program's flow: reset → loop before the start (`tel`) → crank → dispatcher → pass (`tel2`) | `ecu/README.md` |
| F14 | the frame 0x6B0's four pages, byte by byte | `m59tel.LAYOUT` |

## How it is built

1. The original image from the private artifact *Beetle AQY ECU
   flashes* into the scratchpad (`m59img.py unpack … --sha`); the
   image in the ECU built from it (`m59img.py shaped`, `verify`).
   `figures.py` checks it
   again against its recipe and builds `wot3` itself for the history.
2. The page's text is **`docs/artifacts/ecu-changes.html`**, a template
   holding only what the repository already says: every figure is a
   `<!--fig:NAME-->` marker, every generated number a
   `<!--num:KEY-->` marker, and the pseudocode and the listings are
   raw text in `<pre class="java">` and `<pre class="asm">`, escaped
   and highlighted by the builder. **A change to the document is made
   there and in this spec, never in the published page.**
3. `python docs/artifacts/figures.py --original O --image I
   --capture test/fixtures/91_wot3tel2b_z1.txt --out DIR --page
   docs/artifacts/ecu-changes.html --commit SHA` — standard library,
   SVG only, every number it draws computed from the images, the
   recipes, `docs/engine-health/captures.csv` and the capture. It
   writes the figures, `numbers.json` and `index.html` into DIR, which
   it refuses inside the repository, and stops if a marker is left.
   **No figure and no built page is committed** (they carry factory
   calibration values), and the images are deleted after.
4. The PDF rendered from the built page by Chromium's print (A4, the
   page's print styles: the absolute maps and both differences, every
   listing wrapped), as `ecu-changes.pdf` beside `index.html`;
   published as one artifact, private to the owner.
5. Looked at, desktop and phone width, light and dark, and the PDF
   page by page, before the link is handed over.

## Decisions

- The format: an HTML page with the PDF inside (the owner, 19/12/2026).
- The pseudocode's style as the sample above; section snippets of
  20–60 lines, the whole program about 80.
- `wot4` and `tel3` are the image in the ECU, written and working (*the
  owner*, 19/12/2026; *Which image it describes*).

## Revisions

- 19/12/2026 — first proposal; approved to build the same day, with
  *What comes next* added for the proposal of a VCDS-free recording.
- 19/12/2026 — built: the template and `figures.py` committed, the
  first version published.
- 19/12/2026 — the owner: `wot4` as the image in the ECU, rebuilt with
  the deck; the fuel factor's find credited to ChatGPT Astra by name.
- 19/12/2026 — *What comes next*: C8 the next step, the image with
  0x6B1 being built; the published page updated with the text alone.
- 19/12/2026 — the owner: `wot4` and `tel3` in the ECU and working;
  rebuilt so — no "next" view, `wot3` in the history, 0x6B1 in the
  telemetry section with its pages and its pseudocode as designed,
  *What comes next* moved on; figures from `…-wot4-tel2` until the
  `tel3` recipe exists.
- 19/12/2026 — the `tel3` recipe built at the desk (`059be42`): every
  figure and byte count from `…-wot4-tel3` itself; 0x6B1's section as
  built — its hook behind 0x6B0's two parts, pages 6 and 7 as built,
  the fault memory from VCDS's own table at `0x79EE`, the desk's checks
  and costs, the pseudocode as built.
