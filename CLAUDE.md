# aqyecu — the car's own engine and its ECU

Everything about one car's engine — a VW New Beetle, 2.0 AQY (85 kW), Bosch
Motronic M5.9.2: the idle investigation and its symptoms
(`docs/engine-health/`), the ECU's image tools and the flashing of it
(`ecu/`), the tools that record a drive and read it (`tools/`), the
recordings (`test/fixtures/`) and the independent auditor's reviews
(`docs/audit/`).

The **converter firmware** that puts consumption, torque and the idle figures
on the display is the sibling repository
[`canfuel`](https://github.com/PoJD/canfuel), which this repository was split
out of on 17/12/2026; its history before the split is there (up to
[`9eff23b`](https://github.com/PoJD/canfuel/commit/9eff23b)). A path of canfuel's named here (`docs/firmware/…`, `src/…`) is a
link into it in a document and "canfuel's …" in a comment; keep new ones so.

**The project rests since 2/1/2027** (*the maintainer*: "I consider it closed for
now"), release 22 in the ECU, read on the display that day. **No step is
waiting and a session proposes none**: nothing of `plan.md` Part 1 or of
`docs/proposals.md` is brought up or asked for until he takes it up again. What he
brings by himself — photographs of the display, a capture, a question — is
read by the rules below as ever.

## The sibling checkout — canfuel beside this repository, always pulled

**The tools this repository shares with the firmware exist once, in canfuel**
(*the maintainer*, 17/12/2026): `canlog.py`, `idledips.py`, `replay.py`,
`torquesim.py`, `usbtin_capture.py`, `coastscan.py`, `fixturesummary.py` and
`fixturecache.py`. Each has a two-line file of its name in `tools/` here that
becomes canfuel's module (`tools/sibling.py` says how), so `import canlog`
and `python tools/canlog.py --states FILE` work as they always did — **but
only with a checkout of canfuel at `../canfuel`** (or where `CANFUEL` points).

- **Every session starts by bringing canfuel to its `main`**, before any
  tool is run, on the laptop and in the cloud alike:
  `git -C ../canfuel pull --ff-only` (no checkout yet: `git clone
  https://github.com/PoJD/canfuel ../canfuel`; a cloud session attaches the
  repository first). Then this repository to its own `main`.
- **A shared tool is changed in canfuel, never here**, by canfuel's rules
  (its `CLAUDE.md`, its tests, its CI), and pushed there before the change
  here that needs it. The two-line files are never edited.
- `tools/test_canlog.py`, `test_coastscan.py` and `test_fixturesummary.py`
  run canfuel's modules over **this** corpus (`sibling.py` points their
  `FIXTURES` here); canfuel keeps reduced copies over the frozen set of
  captures it kept. `tools/test_idledips_cylscan.py` holds canfuel's
  cylinder oracle against `cylscan.py`.
- CI checks both repositories out side by side and takes canfuel's `main`.

---

## Language and address

**Everything in this repository is written in English** — code, identifiers,
comments, CLI help, documentation, commit messages, file names. Nothing
written to disk is ever in Czech.

**Every message to the maintainer is in Czech** — the final answer and
every short line between tool calls ("teď stahuju video…") alike, in every
session, from the first message on, whatever language the files, tools or
this file are in (*the maintainer*, 3/12/2026, after interim lines and once
a whole answer had slipped into English).

**The maintainer is a man and is addressed informally**: in Czech *tykání*
and masculine forms throughout (*udělal jsi*, *naměřil jsi*).

**Cylinders are named and listed 1, 2, 3, 4** (*the maintainer*,
22/12/2026) — in every message to him, every analysis, table and figure,
in what the tools print and in his private artifacts: four figures in a row
are cylinders 1 / 2 / 3 / 4. **The firing order, 1-3-4-2, does not change
and is written only where it is the subject** — the ECU's memory, a frame
on the bus, a VCDS field, a CSV's columns, the arithmetic — and then it is
said. **A bare row of four in this repository's text from before that day
stands in the firing order** (set B's 128 / 138 / 134 / 128) unless it
says otherwise, and is put in the natural order whenever it is quoted
(128 / 128 / 138 / 134).

---

## Where everything lives

```
ecu/              the engine ECU (M5.9.2): Stage Z's image tools; no image
                  ever committed. **`flash_m59.py` is run without `--exe`,
                  and its default ecuflash is never changed** (*the
                  maintainer*, 15/12: the release locks this ECU out;
                  `ecu/README.md`). **No image but the original is written
                  before it has passed `ecu/preflash.py`** (*the
                  maintainer*, 23/12/2026: an emulator of the ECU, its
                  checks before anything goes to the car): the image run
                  whole from its reset on `ecu/m59ecu.py`, the ECU at
                  the desk — **in the cloud, by the session that builds
                  the image, unasked**, `preflash.py IMAGE ORIG --before
                  THE_IMAGE_IN_THE_CAR --recipe NAME --write`
                  (some 30 minutes of a processor, up to four checks
                  at a time, in the background; every check at the
                  car's own pace, `Ecu.pace()`, and the car's loads,
                  every moved cell of the maps stood on, and first, with
                  nothing run, the image's bytes held to its recipe and
                  under each bank's bound, and what it takes of the bus and
                  of the processor held under their ceilings; **the desk's tests are run on a
                  build before the gate**; **beside ORIG it
                  needs the owner's side file `desk_extras.json`, in no
                  repository either, and refuses without it**), its verdict in
                  `ecu/preflash.json` committed with the image's
                  changelog section; `--changes maps` where the image moves
                  its maps (each point held to what the two images' maps
                  say); `flash_m59.py write` refuses an
                  image without one; `ecu/README.md`, *The whole ECU at
                  the desk*, *The gate before a write*. **Behind the gate the new
                  image is driven beside the one before it** (*the
                  maintainer*, 30/12/2026): the same recorded drive on the
                  learnt engine, `lab/beside.py run BEFORE AFTER NN
                  --expect ".." --write`, NN the newest capture with a
                  stand and pulls in it, **what the image moves written as
                  `--expect` before the run**, some 45 minutes in the
                  background, unasked, its answer in `lab/beside.json`
                  committed with the image and told him; **a band its rule B3
                  names is asked again before anything is said of the image**
                  (`lab/beside.py again`, ten minutes); a step beside the
                  gate and no part of it (a learnt engine; `numpy`): NOT
                  PASSED refuses no write by itself, it is looked into and
                  he decides; `lab/test_beside.py` is red until the newest
                  release has one; `lab/README.md`, *A new image beside the
                  one before it*. **The main spark map is read and
                  changed with `ecu/sparkmap.py`** (*the maintainer*,
                  19/12: it will be changed again, and is never to be
                  found with the disassembler anew) — `show`, `line`,
                  and `recipe NEW ORIG --from BASE --step RPM:LOAD=±N
                  --why ".." --write`, which stores the recipe in
                  `ecu/spark_recipes.json` for `m59img.py` and
                  `flash_m59.py --recipe`, no code written;
                  `ecu/README.md`, *The main spark map*. **The fuel
                  factor is a map for each cylinder with
                  `ecu/cylfuel.py`** (*the maintainer*, 20/12: the mask
                  and the one map dropped for a correction of each
                  cylinder's own, with a tool that moves each and says
                  what to expect) — `show`, `code` (the 27 bytes that
                  give each cylinder its map, run at the desk; `--image
                  ORIG` on the ECU's own lookup), `model` / `predict` /
                  `suggest` on the warm stops in
                  `docs/engine-health/cylinder-fuel.csv`, `stops
                  CAPTURE --recipe NAME --write` for each new capture's,
                  and `recipe NEW ORIG --from BASE --idle C=BYTE ...
                  --why ".." --write` into `ecu/cyl_recipes.json`;
                  its first image, `cyl2860-…`, taken into the plan
                  20/12; `ecu/README.md`, *A factor for each cylinder*.
                  **`recipe … --select` makes a `-tel5` image whose
                  four idle bytes are chosen over CAN before the
                  start** (*the maintainer*, 20/12: the new flash
                  prepared), with `tools/ecufuel.py` on his word;
                  `code --image ORIG --recipe NAME --against BASE`
                  runs it at the desk; `ecu/README.md`, *The idle's
                  four bytes chosen over CAN*. **`recipe … --save
                  RELEASE` makes a `-tel6` image** (the audit's tel6
                  brief, *the maintainer*, 20/12: built at the desk;
                  20/12 night: in the plan in `-tel5`'s place): a SET for the key cycle, a SAVE kept
                  in the ECU's kept RAM for every later start, a
                  RESTORE, judged before the start alone, the status
                  on 0x6B2 with the engine running too; `ecu/README.md`,
                  *The idle's four bytes saved*. **`recipe … --save
                  RELEASE --probe` makes a `-tel7` image** (*the
                  maintainer*, 21/12: `docs/proposals.md`'s C15 taken
                  up): `-tel6` and the front probe at every one of the
                  ECU's conversions, 100 a second, on a third frame,
                  0x6B3, the engine running; `ecu/README.md`, *The
                  front probe at every conversion*. **The spark by
                  the intake air is `sparkmap.py`'s too** (*the
                  maintainer*, 21/12: the knock held to the rule in
                  warm air): `air` shows the map, `recipe … --air
                  RPM:C=VALUE` moves its cells; `ecu/README.md`, *The
                  spark by the intake air*. **The spark with the
                  pedal released is `sparkmap.py`'s as well** (*the
                  maintainer*, 22/12: the closed-throttle flag's
                  turn at a light held pedal no longer to step the
                  spark; S12, closed 23/12): `closed` shows the
                  table and the step at the flag, `recipe … --closed
                  RPM:LOAD=VALUE` moves its cells from 1,800 rpm,
                  `--closed-load 22,L,L,44` its load axis's two
                  inner columns; **the overrun's fuel cut held to a
                  pedal let go too** (*the maintainer*, 23/12):
                  `cut` shows the rule and runs it, `recipe …
                  --cut-load A6` turns it, its first image
                  `…-air-target-closed-cut-tel8`, **release 9, written
                  23/12 night and read on `116`**; `ecu/README.md`, *The
                  overrun's fuel cut*; **the load's cap is
                  `sparkmap.py`'s as well** (*the maintainer*, 23/12:
                  the hesitation after an upshift, S32, closed 24/12;
                  again 28–29/12 for another cause): `cap` shows
                  its map and the cap by the ECU's own routine,
                  `recipe … --cap RPM:PLATE=VALUE` moves its cells in
                  both twins, in
                  **release 10** (below); `ecu/README.md`, *The
                  load's cap at the top row*,
                  **`--release N` gives an image on a released one
                  its own number on 0x6B2**; its first image,
                  `…-air-target-closed-tel8`, **release 7, written
                  22/12 night and read on `115`**;
                  `ecu/README.md`, *The closed throttle's flag, and
                  the spark it switches*. **`cylfuel.py trim
                  CAPTURE...` replays the idle's four bytes trimmed
                  by the ECU itself** (*the maintainer*, 21/12:
                  `docs/proposals.md`'s C18 taken up, its design
                  first — always learning, the learnt four kept, the
                  requests kept and switching it off, 0x6B2 as
                  today): a step from the smoothest cylinder to the
                  roughest by the ECU's own roughness, on the fuel
                  fit's line (`--signal`, `--centre`, `--carry`; `--double 0.9`
                  release 11's step of two).
                  **`recipe … --save RELEASE --probe --trim` makes a
                  `-tel8` image that does it** (*the maintainer*,
                  21/12 evening: built — the gesture's request FIX
                  saving the image's four, the reach 4 steps, a SET
                  with the engine running too, the auditor after;
                  **release 4 held by the audit's A016 the same
                  night and release 5 by its A017, release 6
                  built in their place — the trim's cells in the
                  kept RAM, the status held to its CRC, a running
                  SET only standing at the idle, the status's
                  object taken back after a bus-off whatever its
                  data — written 21/12 night after the
                  audit's A018 and read on `104`–`114`**): `-tel7` and the trim, its limits
                  three bytes of the recipe (`--trim-speed`,
                  `--trim-rpm`, `--trim-coolant`; standing, 1,200
                  rpm, any coolant), the release on 0x6B2 telling a
                  tool it trims (`ecuframe.trims`); `ecu/README.md`,
                  *The idle's bytes trimmed by the ECU*. **`recipe …
                  --trim --trim-target C=UNITS` gives the trim a
                  target of each cylinder's own** (*the maintainer*,
                  22/12 night: the trim took from 3 and its weak
                  strokes rose; `docs/proposals.md`'s C31 taken
                  straight into release 7): the rule levels each
                  cylinder's mean roughness less its target — 1 and
                  3 at −0.3 units, fed until they stand that far
                  under 2 and 4 — four words of the recipe, one call
                  of the trim turned; `cylfuel.py trim … --target`
                  replays it; a recipe without it is the trim as it
                  was, byte for byte (release 6); release 8,
                  `…-air-target-tel8`, is release 6 with it and the
                  base of release 7; `ecu/README.md`, *The trim's
                  target*. **A recipe ending in `-tel9` has the frames
                  made anew and the tuning over CAN** (*the maintainer*,
                  23/12: the frames designed clean, the ECU's raw
                  values, nothing sent twice):
                  `ecu/frames.md` has 0x6B4, 0x6B5 and 0x6B6 byte by
                  byte, `m59bus.py` their code and reading, `m59tune.py`
                  the correction beside the maps, its `recipe` command
                  the image (`ecu/tune_recipes.json`, the code kept by
                  version in `ecu/tel9_code.json`) and `image` the
                  checks on it; **release 10, `…-cut-cap-tel9`,
                  release 9 with the load's cap in it, written 23/12
                  evening, with the converter
                  that reads its frames** (canfuel's 7.1; one without the other shows
                  "not known"); **after its first drive the fuel at part
                  throttle and the spark at full throttle are found by
                  driving** (*the maintainer*, 23/12: each step read on the
                  laptop at once, the values then kept or written as
                  final; **done the night of 23–24/12: the fuel kept in the ECU, the
                  spark left at nought, both in release 11's maps**
                  (`m59tune.py recipe … --fold`, written 24/12, 03:38;
                  from it on the image sends its own
                  idle four, 0x6B6's page 9, and CylConfig 5555 is
                  those)), `tools/ecutune.py` asking and
                  `tools/tunestep.py` saying go on, go back or done; how far the
                  spark stands from the ECU's own best, and what a step
                  brings, is `sparkmap.py best`; **the idle's settings are
                  `ecu/m59try.py`'s** (*the maintainer*, 24–25/12: the
                  crank's last tooth in the idle's timed spark, in force by
                  itself and switched over CAN): release 12,
                  `…-cut-cap-tooth-vent-tel9`, written 25/12/2026, about
                  03:14, its idle at `tooth48`,
                  release 11's one request away (`tools/ecutry.py --stand
                  0`), two settings set against each other in one stop by
                  the ECU itself and read by `tools/abtest.py`;
                  `ecu/README.md`, *The idle's settings, tried against
                  each other*; **release 13,
                  `…-cut-cap-tooth-early-vent-tel9`, written 26/12/2026,
                  20:35** (*the maintainer*,
                  26/12: what release 12's drives asked for in one image;
                  read on `139`–`142`; in the car until 27/12):
                  its own idle `tooth48+early30`, the trim's centre, reach
                  and rule, the front probe's threshold as a setting
                  (`rich500`, `rich550`, off by itself), and **a RESTORE
                  that drops the idle's kept setting for the image's own**
                  (`tools/ecutry.py --restore`; *the maintainer*, 26/12: no
                  new converter for an image's new default — canfuel's 9.1
                  sends it at the parking brake's gesture); `ecu/README.md`,
                  *Release 13*, `docs/engine-health/plan.md`, *Release 13*;
                  **release 14, `…-tooth-early-vent-warm-light-tel9`,
                  built 27/12/2026, anew the same evening on the audit's A023.3,
                  through the gate, and written 27/12/2026, 21:28; in
                  the ECU to 28/12**
                  (*the maintainer*, 27/12: the open proposals for the
                  ECU read one by one, an image ordered at once; read
                  on `143`–`145`): the
                  trim's centre where the four rest with the earlier
                  injection, **the released pedal's spark by the intake
                  air** (`sparkmap.py warm` shows the curve, a recipe's
                  `warm` its two cells), the spark at a light load, the
                  trim's window held to a check and dropped where the
                  idle's setting changes, **the ECU's freeze frames on
                  the fault page** (`ecuframe.py --faults`); the code
                  version 5 of `ecu/tel9_code.json`; `ecu/README.md`,
                  *Release 14*, `docs/engine-health/plan.md`, *Release
                  14*; **release 15, `…-target2-…-warm-light-tel9`, built
                  27/12/2026 late night, through the gate, and written
                  28/12/2026, about 01:10: the image in the ECU**
                  (*the maintainer*, 27/12 night: the trim's target by
                  the ECU's counts, 1 = −0.4, 2 = −0.2, 3 = −0.1, 4 = 0,
                  and nothing else; a `-tel9` recipe's own `target`,
                  `m59tune.py recipe … --target C=UNITS`; read on
                  `146`; in the ECU to 28/12, 20:36); `ecu/README.md`, *Release 15*,
                  `docs/engine-health/plan.md`, *Release 15*; **release 16,
                  `…-wot7-…-warm-light-hold-each-tel9`, built 28/12/2026,
                  anew the same evening on the audit's A027.1, through
                  the gate, and written 28/12/2026, 20:36–20:53; in the
                  ECU to 29/12, 02:12** (*the maintainer*, 28/12: the lambda
                  controller held at nought while the full-load flag
                  stands, S32; a spark of each cylinder's own at full
                  load, four cells of the tuning, `cyl 1` to `cyl 4`, at
                  nought until asked for over CAN — in the place of the
                  fuel's `low` cells, named by the release,
                  `m59tune.cell_names(release)`; the common spark a
                  step earlier at 4,000 and 4,600 rpm; the converter's
                  test on 0x6B6's page 10; the code version 6, the
                  gate's format 11 with a check for each of the first
                  two, its format 12 with the cylinders' guard held at
                  the ignition's own read and the upshift named by the
                  guard's bit; read on `147`–`154`; **the spark found over
                  CAN the night of 28–29/12 and kept in it: `full 4000
                  +1`, `full 5000 +1`, cylinders 1 / 2 / 3 / 4 at +3 / −2 /
                  −1 / +2**, gone with a write or the battery off);
                  `ecu/README.md`, *Release 16*,
                  `docs/engine-health/plan.md`, *Release 16*; **release
                  17, `…-wot8-…-warm-light-hold-each2-tel9`, built
                  29/12/2026, through the gate, and written 29/12/2026,
                  02:12–02:29; in the ECU to 04:28 — release
                  16 with that spark its own** (*the maintainer*,
                  29/12/2026: the values hardwired — the common steps
                  folded into the main spark map, the cylinders' four the
                  image's set 1 and its default (`m59img.own_tune(release)`;
                  `ecutune.py --load 0` the maps without them, `--load 1`
                  back, `--expect own`), the guard read before the common
                  step is added, the cylinders' four bytes written in one
                  pass of four — every pass, as release 16 with the four
                  kept, ran a pass at full throttle past the gate's
                  limit; the code version 7, the gate's format 13, which
                  reads the maps with the tuning at nought and the set by
                  itself; `firstlook.py --release 17` GO only on set 1,
                  `tunestep.py --spark --release 17` reads a found image:
                  a cylinder with three knocks in 100 s one step back;
                  read on
                  `155`–`157`; `ecu/README.md`, *Release 17*,
                  `docs/engine-health/plan.md`, *Release 17*); **release
                  18, `…-hold-each3-idleair-tel9`, built 29/12/2026,
                  through the gate, and written 29/12/2026, 04:28–04:45:
                  in the ECU to 30/12, 20:47** (*the maintainer*,
                  29/12/2026: the audit's A028, which came after release
                  17's write, mended — the cylinders' four bytes made anew
                  at once on a fall of the load, the guard sealed on a step
                  that stands, no call with nothing to take away —,
                  cylinders 1 / 2 / 3 / 4 at +2 / −2 / −1 / +2, **the learnt
                  idle air begun at −1.1 g/s behind a write**, a recipe's
                  `idle_air`, `m59img.own_air(release)`; the code version
                  8, the gate's format 14; **kept over CAN from
                  29/12, 23:16, in the place of its own spark: `full 4000`
                  −2, `full 4600` −1, `full 5000` −1, cylinders 1 / 2 / 3 /
                  4 at 0 / −2 / −2 / 0** (gone with a write or the battery
                  off; `162`–`164`: 1 and 4 without a knock, D21, *Release
                  15's spark with 2 and 3 later, driven*); its own read on
                  `158`–`161`: the four knock over the limit, 1 and 4 for the
                  spark they were given, no mistake in any image —
                  `docs/engine-health/refuted.md` D21, *What the spark of
                  each cylinder's own bought*); `ecu/README.md`, *Release 18*,
                  `docs/engine-health/plan.md`, *Release 18*); **release 19,
                  `…-wot9-…-hold-each4-idleair-tel9`, built 30/12/2026,
                  through the gate, and written 30/12/2026, 20:47–21:04; in
                  the ECU to 31/12, 00:24** (*the maintainer*, 30/12/2026: the spark kept
                  over CAN baked into the image, was `docs/proposals.md`'s
                  C81 — the common steps folded into the main spark map,
                  27 cells, cylinders 1 / 2 / 3 / 4 at 0 / −2 / −2 / 0 its
                  set 1 and default; the
                  same at the map's cells, a step either way between them
                  at a seventh of the inputs, `m59tune.fold_between()`,
                  the audit's A034.3; **built anew the same day under the
                  same number** (*the maintainer*, 30/12/2026: everything
                  open for the ECU baked into it): **the knock control's
                  own decisions counted by cylinder and the camshaft
                  edge's place on 0x6B6's page 11** (`ecuframe.py
                  --knocks`; the factory's program files no fault for a
                  moved camshaft, `ecu/README.md`, *The camshaft's edge on
                  the crank wheel* — a fault of our own is
                  release 20's),
                  a pass relieved to pay for them, **and, anew once more,
                  the crank's teeth on the overrun's fuel cut on page 12:
                  a relative compression, cylinder 1 against 4 and 3
                  against 2** (was C82; `tools/teethscan.py`, the live
                  page's KOMPRESE; `ecu/README.md`, *The crank's teeth on
                  the fuel cut*; its cells in RAM over the factory's own,
                  `D600`; bank 8 full), **and a fourth time on the audit's
                  A035.2, a cut back 256 passes behind the last**, the code version 9, the gate's
                  format 18 with a check for each and one for the
                  cylinders' spark on a fall of the engine speed; read on `165` and `166`: 1 and
                  4 without a knock, the camshaft's edge at 105 to 108 °CA, 3 no weaker than 2 on
                  the fuel cut;
                  `ecu/README.md`, *Release 19*, `docs/engine-health/plan.md`,
                  *Release 19*); **release 20,
                  `…-hold-each5-idleair-belt-tel9`, built 30/12/2026, written
                  31/12/2026, 00:24–00:41; in the ECU to 1/1/2027, 21:44** (*the
                  maintainer*, 30/12/2026, behind release 19's first drive: **a fault of our own,
                  P0016 (`faultwords.OURS`), where the toothed belt has jumped** — the camshaft's
                  edge under 94 or over 119 °CA for two seconds at 520 to 3,000 rpm, the lamp at
                  once, healed by itself —, and **cylinder 3's own spark two steps later from
                  5,880 rpm at full load**, a rule in the code (`m59tune.cyl_step(…, release)`);
                  **and how loud each decided knock was, 0x6B6's page 13** (`ecuframe.py --knocks`; was
                  C88: cylinder 2's at 2,500 to 2,650 rpm, a knock or the exhaust's resonance — the
                  resonance is put right first, *the maintainer*); no map moved; the code version 10, the gate's format 19 (20 from 31/12) with a check for each,
                  the desk's camshaft pin at the car's place; read on `167` and `168`: no
                  P0016, 3 without a knock to 6,300 rpm, its last ones at the rev limiter, cylinder 2's
                  most likely a sound; `ecu/README.md`, *Release 20*, *A fault for a moved
                  camshaft*, `docs/engine-health/plan.md`, *Release 20*); **release 21,
                  `cyli-…-hold-each6-idleair-belt-pace-knock6-tel9`, built
                  1/1/2027, anew the same day on the audit's A037.1, through the gate, driven beside release 20 (passed), and written 1/1/2027, 21:44–22:01; in the ECU to 2/1/2027, 01:14** (*the maintainer*, 1/1/2027: the car to
                  jerk less at a release of the pedal, S33, and every open
                  proposal for the ECU with it): **the dashpot's pace a cell of
                  the tuning over CAN, `pace`** — 0 the factory's and by itself, 1
                  one and a half times as slow, 2 twice (the fuel's cut then
                  up to 1.7 s behind the pedal; never over 2 s, his limit: the cut's wait in 2nd to 4th made 5th's 0.8 s for it) —, in the
                  place of `fuel 1 high`, the other three `fuel C high` spare;
                  **cylinder 2's sound at 2,000 to 3,000 rpm no knock**: there, 2
                  alone and with the plate under 52°, a level has to pass
                  a quarter more (`m59try.hum_limit`), and one cylinder alone,
                  any of the four and at any pedal, is held back 6° at the most (a recipe's `retard`); cylinder
                  4 three steps richer at a light pedal; 3's two later steps
                  from 5,880 rpm from a load of 110 on; the code version 11,
                  the gate's format 21 with three checks more; read on
                  `169`–`171`: the kick × 0.79 at 1 and no less at 2, S33 closed
                  (`refuted.md` D30); `ecu/README.md`,
                  *Release 21*, *The dashpot's pace over CAN*, *Cylinder 2's sound at
                  2,000 to 3,000 rpm*, `docs/engine-health/plan.md`, *Release 21*);
                  **release 22, `…-belt-pace1-knock6-tel9`, built 2/1/2027, through the
                  gate, driven beside release 21 (passed), and written 2/1/2027, 01:14–01:31: the image in the ECU** (*the maintainer*, 2/1/2027: the pace he kept the image's
                  own, so that it outlives the battery): release 21 with `pace` at 1 in
                  its set 1 and default, three bytes; the code version 11, the gate's
                  format 22 (an image's own pace run with nothing asked); **every line at the car
                  carries `--release 22`**; `ecu/README.md`,
                  *Release 22*, `docs/engine-health/plan.md`, *Release 22*)
tools/            Python, standard library unless noted below
test/fixtures/    recordings from the car; README.md documents every one
docs/engine-health/  the car's own engine
docs/audit/       the independent auditor's, read-only to Claude (below)
ecu/changelog.md  the ECU's release notes, every image (below)
docs/proposals.md what could be done next, in one list (below)
lab/              neural networks on the recordings (*the maintainer*,
                  25/12/2026: for the learning of it; `docs/proposals.md`
                  F15): `numpy` its own dependency and no other directory's,
                  PyTorch the teaching's alone (`lab/teach.py`; no test, no
                  tool and not CI needs it), the tables and the training
                  outside the repository, only code, small weights and
                  scores committed; `lab/desk.py` runs an image's own
                  program on the learnt engine and, as the gate, needs the
                  owner's image and side file in the scratchpad;
                  `lab/calm.py` asks the idle's twin with the burn's
                  scatter as the warm stops taught it (26/12: a calmer
                  idle looked for by simulation), `lab/road.py` weighs
                  the engine's torque in gear by the car's own
                  acceleration; **`lab/lm.py` is a small transformer
                  on the repository's text and on the idle's half turns**
                  (28/12/2026: `teach.py --lm`; its rules and its score in
                  `lab/README.md`, *A small language model*);
                  `lab/target.py` asks another target of the
                  trim of the warm stops already driven (28/12: how
                  release 15's was chosen, and how it is held to its own
                  stops once three are in); **`lab/knock.py` reads the
                  knock at full throttle as a rate by cylinder** (*the
                  maintainer*, 28/12/2026: the knock control's retard by
                  cylinder is what is watched in a pull; F15's step off
                  the idle, for C69) over `lab/pulls.py`'s rows of every
                  capture from `90` — `limit` the spark at his limit
                  through a pull and each cylinder's own, `weigh NN` a
                  drive's pulls beside it, `fuel` the fuel's one step on
                  file, `rough` the roughness by the retard —, and
                  `lab/pull.py` the torque there by the road;
                  **`lab/health.py` holds the engine's air to the air
                  learnt from it, with every tenth capture** (*the
                  maintainer*, 30/12/2026; below, *After every captured
                  session*);
                  **`lab/held.py` holds the kept models to
                  captures recorded after their weights, by rules written
                  before the score is read** (the audit's A019, 27/12/2026:
                  a model taught again wants new captures of its own, and
                  `held.FROZEN` refuses any other; the score in
                  `lab/held.json`; step 7's two by `held.py drive`,
                  `held.FROZEN_DRIVE`, `lab/held-drive.json`); `lab/README.md`;
                  **`lab/compress.py` asks a synthetic crank whether a
                  relative compression can be read on the overrun's fuel
                  cut** (*the maintainer*, 30/12/2026, the audit's A034
                  study: no capture holds the teeth — release 19 reads them, and
                  `compress.py ecu` sets its four stamps beside the thirty);
                  **`lab/bus.py` reads every `_z1` capture from the car's
                  own four frames and `lab/dyno.py` asks them** (the same
                  day, the same studies): the images beside each other on
                  the road, a retard's cost, where to shift, the clutch,
                  the recorded use; **`lab/coast.py` reads the car's drag
                  off coast-downs with a phone's GPS and barometer beside
                  the capture** (31/12/2026, `167`: the published shape's,
                  so `road.ROAD` stands), the recording the owner's and in
                  no repository, no place printed; **`lab/light.py` reads
                  cylinder 4 at a light steady pedal by the fuel it is
                  given** (31/12/2026: the lambda there, its weak firings,
                  a few steps more to 4 alone asked of a small network;
                  in release 21)
```

**The ECU's release notes are `ecu/changelog.md`** (*the maintainer*,
23/12/2026: as canfuel keeps its own). **An image built for the car gets
its section, its row in *Versions* and its entry in
`ecu/tel_releases.json` in the commit that builds or releases it** — what
is new in it against the one before, in plain words, its SHA-256; **the
day it is written, the row and the section say so**, in the cloud
session's commit that reads its drive. **And the README's table of what it
costs the ECU** (*the maintainer*, 26/12/2026: a summary every release has
to change — flash, RAM, processor and bus beside the original's, the gate
holding the ceilings): `python3 ecu/budgets.py --write` after the gate's
verdict is stored, in the same commit; `ecu/test_budgets.py` is red until
the newest release's figures stand there. `ecu/test_tel_releases.py` holds
the two files together. **The ECU's number goes up only when the last one
is in the car** (*the maintainer*, 23/12/2026, after three numbers in a day
of which none had been written): until then everything new — a map, code, a
fix — joins that one image, built anew under the same number, its row, its
section, its entry and the plan's SHA-256 written over; one that has been in
the car is never built anew. **The converter's and the MFD's versions go on
as they did.**

**The specs of the owner's two private artifacts made from this work**
(the ECU document, the presentation) **were deleted once both were done**
(*the maintainer*, 19/12/2026), with the ECU document's figure builder:
`git show 0bb7953:docs/artifacts/`.

**`docs/proposals.md` is the one list of what could be done next**
(*the maintainer*, 18/12/2026) — on the car, in the ECU, in the tools, in
the converter and on its board: it replaced `docs/engine-health/roi-plan.md`
here, canfuel's `docs/firmware/ideas.md` and kicad's
`canfuel/docs/revision-b.md`. **A proposal, never the plan**: an item is a
step only once he names it. One that is done leaves it for the document
that describes it, one taken into `plan.md` leaves it too, one declined
moves to its *Declined, settled or tried* with the reason. **Kept as
`plan.md` is** (*the maintainer*, 29/12/2026): Part 1 every open proposal in
a line, with no explanation, by where it is done (the car, the ECU, the
converter, the tools); Part 2 why, in general and item by item; Part 3
what was closed, a line or two each — short throughout, an item in both
parts in the same commit, and no history of releases or drives in it.
**A new idea —
whichever of the three repositories it is for — goes there and nowhere
else.**

**The private artifacts are updated only when he asks** (*the maintainer*,
22/12/2026: he asks for it himself, after larger changes or when he wants
something in them edited; until then, from 19/12, they were kept current
unasked) — the ECU document (*Beetle AQY ECU — what we changed*) and
the presentation (*One cylinder, 170 recordings, 11,176 bytes*; find both
with `list_artifacts`). **A session that changes a fact one of them
states leaves the artifact as it is**: no update, no offer of one.
**When he asks for an update**, everything already there is brought up to
date with the repository — images, SHA-256, byte counts, figures, steps
done, readings replaced since the artifact's last version — and the
answer says what was changed; **no new section, slide or topic without
his word.** The presentation's slides are edited in place. **The ECU document carries its own source**, `src/`
in the artifact (the page's template and `figures.py`, as they left
this repository at `0bb7953` and were kept up since): both into the
scratchpad, the change made there, the page built from the factory
image and the recipes (`figures.py --original O --image I --capture
test/fixtures/140_tel9r13drive_z1.txt --out DIR --page TEMPLATE --commit
SHA`), its PDF printed by Chromium, and page, PDF and `src/` published
together — **the factory image and the built page never in the
repository**.

⚠ **The VCDS label file is deliberately not kept here** (Ross-Tech's,
commercial). This project keeps its own summary of the blocks it uses, in
`docs/engine-health/vcds.md`; the owner's copy (06A-906-018-AQY, Czech) is
in his private artifact *VCDS label 06A-906-018-AQY* (find it with
`list_artifacts`), never copied here. **The tools that name a block's
field show the label's own words beside theirs from the reader's own
copy, and are the same without one** (*the maintainer*, 19/12/2026;
`tools/vcdslabels.py`: `--labels FILE`, else `VCDS_LABELS`, else the
VCDS install on the laptop): **a cloud session saves the artifact's
page into its scratchpad** (`read_file` with `paths`) **and sets
`VCDS_LABELS` to it before a reading** — never into the repository.
The label holds no fault text: **a fault code is put into words by
`tools/faultwords.py`** — this project's own line for each of the 99
codes the ECU can file, kept with the tool, no network and no VCDS
asked (*the maintainer*, 19/12/2026: the faults spelled out, not only
their codes), VCDS's own text beside it for a code read off this car.
**Where the label
and the ECU's code disagree, the code is trusted** (*the maintainer*,
17/12/2026): the fields of 020, 022/023 and 026 are cylinders 1, 3, 4, 2
(`ecu/README.md`, *Knock control*), not 1 to 4 as the label has them.

**Work directly on `main`** — no branches, no pull requests; if a harness
hands you a branch, merge it into `main` and push `main`. CI is the review.
**One commit per problem, committed as each is finished**; but when edits
have mixed, **do not split them by hand** — a tree where code, tests and docs
agree beats a tidy log.

## Testing

```
cd tools && for t in test_*.py; do echo "$t: $(python3 -m unittest ${t%.py} 2>&1 | tail -1)"; done
cd ecu   && python -m unittest discover -p "test_*.py"
cd lab   && for t in test_*.py; do python3 -m unittest ${t%.py}; done   # with numpy; every test skips without it
python tools/fixturesummary.py --check      # every fixture against summary.json
```

The checks of an image itself, `ecu/preflash.py`, need the owner's original
and are run by hand on the very image to be written (*Where everything
lives*); CI runs the desk's own tests alone.

**A push known to leave `main` red carries `[skip ci]` in its last commit's
message** (*the maintainer*, 1/1/2027: a mail for every failed build): an
image whose gate, costs or comparison are still to come, a capture the
laptop pushes unregistered. **The commit that finishes the work never
carries it**, and its run is looked at: green, or mended at once. Before a
`[skip ci]` the tests are run by hand, and nothing fails but what is known
to. A push of `docs/audit/` alone starts no run (`ci.yml`).

The firmware's own gates (the C suite, `replay.py --host-build`,
`checkdocs.py`, XC8) are canfuel's and run there.

- **In a cloud container, never run the Python suite in one process**:
  `unittest discover` over `tools/` was killed for memory (exit 137,
  *the maintainer*, 14/12: it has happened several times). Run it file
  by file, in the background, as the first line above does.
- **The corpus-wide tests read `test/fixtures/summary.json`, not the
  corpus** (*the maintainer*, 15/12: the suite had outgrown the time and
  the memory). `tools/fixturesummary.py` keeps each fixture's facts under
  its size and SHA-256 and a fingerprint of the code that read them; a
  test reads afresh only a fixture that is new or changed, one file at a
  time, or all of them when that code changed. **A new capture is
  registered with `python tools/fixturesummary.py --write`**, and the
  summary committed with it — `test_fixturesummary.py` fails until it is.
  CI sets `CANFUEL_FULL_CORPUS=1` and reads every fixture again against
  the summary; `fixturesummary.py --check` does the same by hand.
- **Fixtures are real logs; never edit them.** Only the `_z1` logs have
  trustworthy time; `06`/`07` carry host time wrong by about ×2;
  `02_idle_60s` holds its recording twice and is corrected at read time.

---

## Engine health — `docs/engine-health/`

| file | what | lifetime |
|---|---|---|
| `open.md` | **the working summary, today's state alone** (*the maintainer*, 27/12/2026, as the audit's A021.3 records it): *Where it stands*, the open symptoms, the one ranking, each live hypothesis's for, against and next, the routine; short, every line linked to its evidence | ends |
| `evidence.md` | what `open.md` rests on: every reading and argument by symptom and hypothesis, dated, and the state drive by drive to 27/12/2026 | ends |
| `refuted.md` | every hypothesis settled against, every symptom closed; nothing deleted | ends |
| `plan.md` | the planned fixes in order: **Part 1** bare instructions for the car, **Part 2** why and how it is read — never mixed; a new instruction and its reason land in the same commit (*the maintainer, 8/10*) | ends |
| `idle-log.md` | the diary of the idle investigation | permanent |
| `vehicle-history.md` | the service book: parts, dates, distances, nothing more | permanent |
| `vcds.md` | the VCDS blocks used, their specifications, how to record them | permanent |
| `lambda-adaptation.md` | 032's negative idle cell: every reading, what the data say, its causes ranked; opens with *Where it stands* | ends |
| `audit-responses.md` | the response to every finding of the independent audit (`docs/audit/engine-health/`), by its ID: accepted, disputed or open, the evidence, where it was applied | permanent |

### Independent audit — `docs/audit/engine-health/` (*the maintainer*, 15/12/2026)

An independent auditor (OpenAI Codex, which the maintainer runs in
parallel through ChatGPT) reviews the engine-health investigation.
**The auditor is back** (*the maintainer*, 27/12/2026; away from 23/12, its
credits run out — the images since release 6 were written without a
review): A019,
on `lab/`, is answered, and so is its review of release 6 and C14
(`docs/audit/engine-health/work/`, `FINAL.md` and `results/`, 40
findings; the responses under *R6*), and its review of releases 7 to 13
(`A020-R13.md`, `r13/`, six findings; the responses under *A020*), and its
follow-up `A021.md` (four; under *A021*), and `A022-R13.md` on release 13's
idle and the trim's boundaries (six; under *A022*), and `A023-R14.md` on
release 14 before its first write (five; under *A023*: the image built anew on A023.3), and `A024-R14.md` on that rebuild (one, the live page's; under *A024*), and `A025-R14.md` on the page after it (two; under *A025*), and `A026-R14.md` on the page again (one; under *A026*), and `A027-R16.md` on release 16 before its write (six; under *A027*: the image built anew on A027.1), and `A028-R17.md` on release 17, which came after its write (four, and its follow-up `A028-response.md`; under *A028*: accepted, mended in release 18), and `A029-R18.md` on release 18 after its write (six; under *A029*: accepted), and `A030-R18.md` on that answer (five; under *A030*: accepted) and `A031-R18.md` on the next (three; under *A031*: accepted), and `A032-R18.md` on that (two; under *A032*: accepted), and `A033-R18.md` on that (one; under *A033*: accepted), and `A034-R18.md` beyond the idle (three; under *A034*: accepted), and `A035-R19.md` with `A035-readers.md` and `A035-followup.md` on release 19 before its write (eleven; under *A035*: accepted, the image built anew on A035.2, the gate's format 18), and `A036-R20.md` on release 20 after its write (nine, in three parts; under *A036*: accepted, no new image), and `A037-R21.md` on release 21 before its write (thirteen, in three parts; under *A037*: accepted, closed 1/1/2027, the image built anew on A037.1a; the 6° room shared by all four kept on his word). The rules are standing:

1. **`docs/audit/engine-health/` belongs to the auditor alone.** Claude
   only reads it: never edits, deletes, moves, renames or rewrites
   anything in it, its scripts included, nor creates the directory or
   a file in it (`.claude/settings.json` denies the edits). Its scripts
   are run read-only (from the repository root, `python3 -I`, output
   to the scratchpad if any).
2. **At the start of any engine-health work, and before the final
   reading of a new drive**: `git fetch origin main`, bring the working
   tree to it, and read `docs/audit/engine-health/latest.md` when it
   exists, then every review it names that has no response yet.
3. **Every new review and its scripts are verified independently** —
   re-derived from the data and the project's own tools (the real
   `changecheck.py`, `cylscan.py` …, never only the auditor's script),
   its numbers reproduced, its reading of the code checked against the
   code at the revision it names and at `main`. The auditor can be
   wrong; agreement is never automatic.
4. **Every finding gets a verdict — accepted, disputed or open — with
   its reasoning on data**: what was run, what it gave, why that
   settles it or what would.
5. **An accepted finding is applied by the project's usual rules**: the
   document, the tool and the test it touches, the currency pass — in
   the same commit as its response.
6. **The responses live outside `docs/audit/`**, in
   `docs/engine-health/audit-responses.md`, under the review's ID and
   the finding's (`A001.1`), so the auditor finds them on the next
   review; the commit message cites the same IDs.
7. **Disagreement is kept, with its reasons**: Claude keeps its own
   expert view and says why; the maintainer decides. A review never
   authorises a change to the car, the experiment or its predictions
   by itself.
8. **The auditor changes no main documentation, firmware, ECU images or
   maps, nor Claude's tools.** Claude stays the project's primary
   maintainer; a change the auditor wants made reaches the tree only
   through a finding Claude accepted, or the maintainer's word.

### Keeping it current — every time, unasked (*the maintainer, 28/10/2026*)

**Every change under `docs/engine-health/` — and every report from the
maintainer about the car — ends with a currency pass over the whole folder,
in the same commit.** He must never have to ask for it. The pass:

1. **`open.md`**: *Where it stands* — its date, the closed and open lists, the
   ranking line and **Next** — and every line under a symptom or a hypothesis
   that the change touches say what holds today and match the rest of the
   folder; **rewritten, never added to**, and the file no longer for it.
2. **`plan.md`**: a step that is done — by anyone, the maintainer on his own
   included — leaves **both parts**; Part 1 says what is really next; no
   "postponed", "booked", "current item" that is no longer true.
3. **`idle-log.md`**: every completed step or repair has its entry.
4. **`vehicle-history.md`**: everything fitted, changed, topped up or added
   (fuel cleaners, oil, adjustments) has its row; the odometer table has any
   new reading. **Fuel fills are not recorded** (*the maintainer*, 14/11:
   he keeps them himself; OMV MaxxMotion 100plus unless he says otherwise).
5. **Every symptom and hypothesis the change touches**, in `open.md` and in
   `evidence.md`: no "the next
   reading will…", "not yet", "tonight", "until X" that has since happened —
   replace it with what happened; superseded figures corrected where they
   stand; a settled item moved to `refuted.md`.
6. **`lambda-adaptation.md`** (*the maintainer*, 28/11/2026): **whenever
   anything touches the lambda adaptation** — a 032 reading, a reset, a
   repair or test bearing on the mixture, a P0171/P0172, a change to
   H7, H11, H22, H23 or S19 (the last three closed 27/12/2026, `refuted.md` C45, C46, D24) — its readings table, the evidence of every cause
   it touches, *Where it stands* and the ranking are updated in the
   same commit, unasked; a ranking change is agreed with him.
7. **`docs/proposals.md`**: a proposal that was done, taken into `plan.md`
   or declined since has left its place there; none is described as
   waiting for something that has happened.
8. Then `grep -n -i "not yet\|next \|tonight\|postpon\|waits\|until"` over
   the folder and read each hit.

**No page outside the repository mirrors the folder** (*the maintainer*,
18/12/2026: his private page *Pořadí hypotéz volnoběhu* is deleted, and
the rules for keeping it with it). `open.md`, *The idle's candidates,
ranked*, and `plan.md` are the only place the ranking and the order of
tests are kept; no artifact is published or edited for them.

**The pass applies to its own edits**: what it changes is checked the same
way before the commit. A commit that leaves the folder inconsistent with
itself is not finished.

### The rules for its content

- **`idle-log.md` entries**: a `##` heading with the date and a short title,
  then three lines in this order — **Repairs** (changed, fitted, adjusted,
  added), **Tests** (only tested, read, recorded), **Changes after** (split
  *measured*, *felt*, *not known*) — an empty line left out; then a short
  detail, no procedure. Analysis and questions that only re-read earlier data
  are not entries; their findings go to the symptom in `evidence.md` (*28/10*).
- **`evidence.md`**: a new measurement goes into the evidence of the symptom and
  of every hypothesis it touches, not into a dated section, and nothing into
  its two history parts (*Where it stands, drive by drive*, *How the ranking
  came about*) but a ranking replaced. Mark *owner*,
  *general* (engine knowledge), *reasoned* (inference).
- **`open.md`**: the line that measurement changes is rewritten, with no
  dated re-reading, superseded figure or older rank left in it. **When the
  symptom list changes, its one fit table, *What explains what*, gains or
  loses that column in the same commit and the ranking is re-read**; a symptom
  left out of the table says why, once. A ranking change is agreed with the
  maintainer. A symptom closed or a hypothesis settled leaves both files
  for `refuted.md`.
- **A change is judged on the data first** (*the maintainer*, 16/12):
  the seat — what he feels — enters a rule or a reading only when he
  says outright that he dislikes it or that it got much worse; it is
  not asked for and is otherwise not weighed.
- **Every new observation the maintainer reports** — a sound, a smell, a
  leak, a reading — **is flagged: could it be a new symptom, or change one,
  and why; then ask. He decides**; never add a symptom unasked, never let one
  pass without asking.
- **A photograph of the part on the car, or anything he reads directly off
  it, outranks everything in the repository.** The document is corrected in
  the same commit and says what it used to say.
- **Idle smoothness is always on the `IdleHealth` scale** — `idledips
  --roughness`'s mean step × 50 — never the raw rpm grade (*12/10*);
  **lower is calmer**. **A warm-stop reading is in the everyday state**
  (blower 1, one seat heater on 2, lights; *23/10*, the seat heater's
  setting corrected *8/11*), the only one since
  *28/10*: the two states (every load off, every load on; *19/10*) were
  dropped; never ask for a stop made only to read the display (a
  five-minute stop on a captured drive may be asked for, *12/11 night*,
  *Sessions at the car*). Idling itself is
  not limited for the converter (*6/11*: tens of kelvin at most, `evidence.md`
  S3). A figure without a state is in it.
- **The repository is public: nothing that identifies the car or owner** —
  not the full VIN, not a plate, not an address; photos cropped first
  (*12/10*). The full VIN is in his private claude.ai artifact *New Beetle
  VIN*; **the photo album** (Google Photos, every repair since 6/2026) is in
  the private artifact *New Beetle Photo Album* with how to page it from a
  cloud session — find both with `list_artifacts`, never
  copy either into a file here. **Whenever he says something is in the
  album, look at it at once, unasked** — every frame of that series, by its
  time — and report what the photos show (*the maintainer*, 26/11). **The ECU's two whole flash images** (the
  original calibration and the 2018 remap, 256 KB each, from the tuner
  3/11) are in the private artifact *Beetle AQY ECU flashes*, base64 with
  their SHA-256 and how to fetch them into the scratchpad; the comparison
  is *Beetle AQY remap diff*. **Never commit either image** (VW/Bosch
  software, and the repository is public). **The desk's side file is kept
  there with them** (`files/desk_extras.json`; *the maintainer*, 24/12/2026):
  a cloud session saves it beside the original, under that name, before it
  runs the gate, which refuses without it (`ecu/README.md`, *The gate before
  a write*) — never into the repository either.
- The dated log before `open.md` and `evidence.md` lives only in git
  (canfuel's [`7c69883:docs/engine-health.md`](https://github.com/PoJD/canfuel/blob/7c69883/docs/engine-health.md)); nothing cites it.

### Sessions at the car — who runs what

**Bring canfuel to its `main` first** (*The sibling checkout*): the recorder and the minute table are read from it.

**Find out where you are running first.** The maintainer's Windows laptop has
VCDS and the USBtin; a cloud container has neither, and then he is usually on
his phone. Check the platform and for a VCDS install; if unclear, ask once.

- **What the ECU's own frame or the display carries is not asked of
  VCDS** (*the maintainer*, 19/12/2026). On a capture from an image that
  sends 0x6B0, 032, 020, 014.4 and the misfires by cylinder, 001/033,
  036, 202, 204.1 and 006.4 are the frame's (`ecuframe.py`;
  `changecheck.py` reads them from it). **A captured drive needs no VCDS
  log** on an image that sends 0x6B1 as well (a recipe ending in `-tel3`,
  `-tel4`, `-tel5`, `-tel6`, `-tel7` or `-tel8`, the image in the ECU, and on `-tel9`, whose 0x6B4 to
  0x6B6 carry the same; *the maintainer*, 20/12/2026): 003,
  004, 055/056 and the fault memory, first and last, are the second
  frame's, and the tools read them there (`changecheck.py`'s
  `second_part`, `aftercapture.py`, the minute table; `plan.md`, *The
  tools off VCDS's logs*); `misf014`'s series ended at `94`. **032 is not
  asked of him, before a write or a clearing either** (*the
  maintainer*, 30/12/2026: it no longer moves): it is taken from a
  capture's frame, and from the album where he photographed page 6. **On an
  image with 0x6B0 alone** VCDS logged 003, 014 beside it on a drive
  read on the idle and 055 for 20 s at the end of a warm stop; **on an
  image without the frame the old way stands** (032 and 055 for
  20 s by VCDS). **The engine's fault memory goes two ways, by what is
  in the car** (*the maintainer*, 20/12/2026: the VCDS cable is quicker
  to plug in than the USBtin, which takes the MFD out; with the MFD out
  it is all one): **with the USBtin in**, on an image with 0x6B1, it is
  read off the fault page (`ecuframe.py --faults` on a capture,
  `ecuclear.py` listening before a write) and cleared over CAN
  (`ecuclear.py --confirm`, on his word each time, below); **without
  it** — a write alone, the MFD in — by VCDS as before, read and
  cleared. **VCDS's alone**: the other units' memories, and any image
  without 0x6B1. **After a write the cluster's and the gateway's
  sporadic "no communication" are left alone, and he is not asked
  about them** (*the maintainer*, 26/12/2026: the question dropped; an
  option he was asked about after every write from 20/12 until then):
  they bear on no reading, and VCDS clears them whenever he chooses to
  himself. **The basic setting 098 is no
  part of a write** (*the maintainer*, 26/12/2026: out of the plan; an
  option beside the codes from 20/12 until then): the adaptation's
  values are in the ECU's EEPROM, which a write leaves alone
  (`ecu/README.md`, *The throttle body's adaptation, and what a write
  does to it*). **At the first ignition-on after a write the
  accelerator is not touched, and the engine not started, until the
  positioner has stopped buzzing** — some 20 s, a click at its end
  (*the maintainer*, 26/12/2026; `plan.md`, *After every write*). After
  a battery disconnect or a throttle body 098 stays a step (`vcds.md`,
  *What the manual specifies*).
  `docs/engine-health/vcds.md`, *What VCDS is still needed for*.
- **On the laptop**, propose every time: **you run `usbtin_capture.py --filter
  kept`, always with the filter** (*the maintainer*, 30/12/2026: a drive begun
  without it caught 94 % of the frames; the raw upload is then that capture,
  `_kept_` in its name in `_unfiltered_`'s place),
  started before the ignition, to engine off; **once its first minute
  is in, `tools/framecheck.py CAPTURE --seconds 60` on the file being
  written, every time** (*the maintainer*, 20/12/2026 night: in case the
  USBtin's ground lead is ever forgotten) — CLEAN goes unsaid, DAMAGED is
  told him at once: the USBtin's GND lead to the MFD's connector B, else
  the laptop off its charger (`plan.md`, *The charger and the USBtin*);
  **you run
  `tools/minutetable.py CAPTURE [VCDS_OUT] --lang cs`** as a monitor from the
  capture's start — **never plain `livewatch.py`** — and **send him its
  table every minute as it prints it** — **unless the live page runs**
  (`tools/livepage.py`, *the maintainer*, 20/12/2026: it replaces the
  table): the session opens it at the start and closes it at the end, its
  right column's panel carries what is asked of him, one short line and
  never a stale one — **a stretch or a number of pulls asked for is written
  with `{stop N}`, `{left N}` or `{pulls N}`, which the page counts by
  itself** (28/12/2026) —, and no table is sent; **where a capture starts with
  band 1 not learnt, a monitor tells him when it is**, the misfires counted
  from then (20/12). The table, where it is sent: transposed, every row, the stop's
  length first at a standstill, the idle rows left out while driving (*the
  maintainer*, 12/11, 26/11, 15/12: asked for again and again) — with no
  VCDS log on an image with both frames; **only on an image without
  0x6B1, or where `plan.md` Part 1 names groups, you run
  `tools/vcds_log.py`** (`--groups 003` on an image with 0x6B0 alone,
  `014 003` on a drive read on the idle there, `014 001 003` on an image
  without the frame — `--out "C:/Users/Luboš/Downloads/<name> 14-1-3
  YY-MM-DD.CSV"` with the groups in the name, in the background). One run does the session: fault memory
  before, the log (reconnecting into `-2`, `-3` … when the ECU drops), fault
  memory after, then closes VCDS. He clicks nothing. **On a drive after a
  change the session follows `plan.md`'s protocol** (*The protocol after
  every change*) and **only times it, unasked**: says when the oil
  reaches 90 °C that the pulls are due, and from the bus when the warm
  stop has run its 25 minutes — **each only where the change's step
  holds it** (the protocol goes by what the change can move, *the
  maintainer*, 19/12/2026) — no reading of the figures there. **No stand
  of a captured drive is begun — the stand after a write and the warm
  stop alike — before the oil is at 90 °C, the crank wheel's band 1 is
  learnt and the converter's test has reported** (*the maintainer*,
  28/12/2026, after release 15's first drive: a stand begun on the warm
  coolant, the oil at 87 °C, and P0422 behind it; the oil's 90 °C is
  never traded for the coolant's): **the live page's header says it** —
  WAIT with what is missing, GO with a green bar, and a line on its
  console at the turn, which the session puts into the panel; **with no
  page running** `tools/standready.py CAPTURE --lang cs` every few
  minutes from the start of the driving, and one line to him at its GO
  (`plan.md`, *The first stand of a drive*, *The converter's test before
  a long idle*). **It is the page's and the session's alone, no digit of
  the converter's Learn** (*the maintainer*, 28/12/2026: without a
  capture he drives twenty minutes after a write, a clearing or a reset).
- **On the laptop, no `sleep` and no blocking wait** (*the maintainer*,
  17/12/2026, during the write of `ecu11`): while a wait blocks, his
  messages from the car only queue. Anything long — the ECU write, the
  capture, `minutetable.py`, `vcds_log.py` — runs in the background and is
  followed with the Monitor tool, which reports as it happens: **the
  write's progress every 5 % and any error at once**, the minute table
  as it prints. A `sleep` only by exception, and then a few seconds.
- **The ECU write session at the car** (*the maintainer*, 14/12/2026):
  before the black cable goes in, the fault memory (**no Adapt1 and
  Adapt2 off the MFD any more**, *the maintainer*, 30/12/2026) — by VCDS, or with the USBtin
  in by `ecuclear.py` listening (the image in the ECU sends 0x6B1); the
  image's verdict looked up (`ecu/preflash.py --verdict SHA256`: "may be
  written", else no write; the laptop runs none of the checks); then
  `flash_m59.py write … --recipe NAME --slow` with the black cable (every
  write since `ecu8` used `--slow`; `ecu11`'s first try without it failed
  at the wake, nothing erased), its output redirected to a file and its
  progress every 5 % by Monitor running **`ecu/writewatch.py FILE`** —
  never a watch written for the session (*the maintainer*, 20/12/2026:
  each such watch took the slow init's own 10–100 % bar for the
  write's); then
  the ignition OFF and the cable out at once, within seconds; the minute is
  the ignition's alone, not switched on again for at least 60 s (*the
  maintainer*, 27/12/2026); ignition on — **the accelerator
  not touched and the engine not started until the positioner has
  stopped buzzing, some 20 s; no 098, and no question about the other
  units' "no communication" codes, which are left** (*the maintainer*,
  26/12/2026; above) — the engine's own codes by VCDS, or over CAN on his word with
  the USBtin in, the new image sending 0x6B1; no read-back. **The ECU's
  count of its writes, as the write logged it at its start and one more, goes
  into `ecu/changelog.md`'s *Versions* in the session's commit** (*the
  maintainer*, 30/12/2026; a write broken off behind the erase adds an
  attempt alone). **On an image ending in
  `-tel9` the engine is not started until `tools/firstlook.py` says GO**
  (its press of the accelerator once the positioner is quiet),
  and every request of the plan's check has answered as written there (*the
  maintainer*, 23/12/2026); then the first standing idle by its `--idle`,
  before the car is driven. **After every write, once the drive's first
  stand may begin** (`standready.py`'s GO, above; on the first warm
  coolant from 24/12 to 28/12), **the stand that lets the learnt idle air
  settle** (*the maintainer*,
  24/12/2026): about five minutes at the idle, the accelerator touched to
  about 1,700 rpm **once, twice at the most, and only while the regulator is
  not learnt** (*the maintainer*, 29/12/2026: five times until then;
  `plan.md`, *After every write*);
  the live page's standing view says how many of the ECU's steps are left
  and when the idle's air is learnt (`tools/idleair.py`).
- **A laptop session ends fast and does no desk work** (*the maintainer*,
  12/11 night, after waiting nearly ten minutes at the laptop). On the
  laptop Claude **only runs the tools and gets the recordings to GitHub**:
  **no tests, no analysis, no fixes, no documents, no currency pass — not
  even when CI will be red.** The one reading there is a check a
  `plan.md` step names for the car (as C14's evening named `probecyl.py
  --windows 2` on the stop as it ran, *the owner*, 21/12, and the search
  over CAN names `tunestep.py` after every step, *the maintainer*, 23/12:
  that step alone, never the whole drive). All of that is a cloud session's, from what
  the laptop pushed.
  - **He says "konec"** — typically at the last idle before home, up to
    about five minutes before the garage — **and everything closes at
    once**: with a VCDS log `<out>.stop` (the tool reads the fault
    memory, ~30 s; the codes to him), 032 055 for 20 s **where the step
    asks for 055 or the image sends no frame**, VCDS closed; the capture
    stopped (`C\r`).
    **The capture need not reach engine off**; the last minutes home go
    unrecorded.
  - **While he drives on**: the raw upload and its checksum, the filtered
    fixture, the VCDS logs if any, **one commit and one push**. The commit
    message carries what only that session knows — **the session's date**
    and the clock time of every log and phase (with no VCDS log the
    capture's own first line dates it, the laptop's clock at its first
    frame, written by `usbtin_capture.py` from 20/12/2026; on one without
    it `changecheck.py add --date`), what he reported and when,
    the fault codes, 032/055 where VCDS logged them — because the cloud session has nothing else to go by.
  - **When he parks, the session is done**, or says in one line what is
    still uploading. Nothing waits for him, and nothing is asked of him.
- **In the cloud**: hand him the commands and read what he uploads. **A
  cloud session that finds a capture pushed and unread does the rest
  unasked**: `FILTERED` in `tools/test_canlog.py`, the row in
  `test/fixtures/README.md`, the count in `tools/test_coastscan.py`,
  `fixturesummary.py --write`, any test the capture breaks, then the lamp, the cylinders, the cylinder
  figure, **the capture against every capture since 24/9
  (`changecheck.py`)**, the reading and the currency pass (below) — all
  of it **in the cloud, never on the laptop unless he says so**
  (*the maintainer*, 29/11), and never waiting to be asked: he does not
  mention it at a repair or a capture.
- **A queue crawls, it seldom stands** (*the maintainer*, 12/11 night; `50`:
  23 standing idles of 10–58 s in an hour). **On a captured drive Claude
  may ask for one stop of about five minutes** — he pulls in at a petrol
  station — when a reading needs a standing idle the traffic will not give.
- **The fault memory is read after every session with VCDS connected**,
  without asking (never after a plain drive), saved beside the logs, the codes
  given to him with their status; **on a capture with 0x6B1 and no VCDS
  it is the fault page's**, first and last (`ecuframe.py --faults`, which
  `aftercapture.py` runs), given to him the same way; **he clears it** —
  by VCDS by hand, or with the USBtin in has the session send the
  clearing over CAN (below): his choice, by what is plugged in. Clearing resets 032;
  **he is not asked to read it first** (*the maintainer*, 30/12/2026): a
  capture has it, and `ecuclear.py` prints it. **By VCDS only on an image
  without the frame** (`--groups 032 055 --seconds 20`,
  saved as `test/fixtures/vcds/vcds-<step>-adaptations-032-055.csv`).
- **After every captured session, without asking** (the laptop: up to the
  filtered fixture and the logs, committed; the cloud: the rest): the
  capture to its next free `test/fixtures/NN_<name>_z1.txt`; **the whole capture uploaded
  unfiltered to the GitHub release `raw-captures`** — gzip a copy outside the
  repo as `YYYY-MM-DD_<name>_unfiltered_z1.txt.gz`, `gh release upload`,
  download it back and compare the decompressed `sha256sum`, **filter nothing
  until it matches**, delete the `.gz`; then filter the fixture to
  `grep -E '^(#|t(1A0|280|288|320|420|480|520))'` (`#`: the recorder's
  line with the laptop's clock at the first frame, kept since 20/12; 0x520,
  the odometer, kept since 10/11; **`|6B0` as well from the first capture on an image that
  sends the ECU's own frame**, a recipe ending in `-tel` or `-tel2`;
  **`|6B0|6B1` on one ending in `-tel3` or `-tel4`**, which sends a second frame;
  **`|6B0|6B1|6B2` on one ending in `-tel5` or `-tel6`**, whose 0x6B2 says
  which four idle bytes the ECU used — `-tel6`'s, whose, with the engine
  running too; **`|6B0|6B1|6B2|6B3` on one ending in `-tel7` or `-tel8`**, whose 0x6B3
  carries the front probe at every conversion; **`|6B2|6B4|6B5|6B6` on one ending in `-tel9`**, whose three
  new frames stand in the place of the other three), add it to `FILTERED` in
  `tools/test_canlog.py`, a row in `test/fixtures/README.md`, its count in
  `tools/test_coastscan.py` and its entry in `test/fixtures/summary.json`
  (`tools/fixturesummary.py --write`). VCDS logs go to
  `test/fixtures/vcds/vcds-<step>-<groups>.csv`. A capture stopped early leaves
  the adapter open: send `C\r`. **Never commit an unfiltered capture** (size:
  git keeps it for good); fetch one on demand into a temp dir (the scratchpad
  in the cloud) from
  `https://github.com/PoJD/aqyecu/releases/download/raw-captures/<file>.gz`
  and delete it after.
- **The cloud's whole reading runs as one command** (*the maintainer*,
  19/12/2026: no more scratchpad scripts for it): `python
  tools/aftercapture.py NN` prints every step below in order, each the
  project's own tool in a process of its own — the registration check
  (what of `FILTERED`, the README row, the coastscan count, the summary
  and `changecheck.py`'s `LOGS` is missing, and the counts to write
  in), the fault files, the lamp, **the ECU's own frame** (`ecuframe.py`,
  `--minutes`, `--vcds` with the session's logs, `--bus`, `--lambda`; `--probe`
  on a capture with 0x6B3),
  **the mixture by cylinder from the front probe** (`probecyl.py
  --windows 5`, every capture with 0x6B0; *the maintainer*, 21/12/2026,
  was `docs/proposals.md` F6), the cylinders, the knock (the pulls, by gear, and by the intake air), the reopenings,
  the converter (`catscan.py`), the whole range (`enginemap.py`),
  `changecheck.py check`
  (`--expect`, `--before`, `--record` as `plan.md` Part 2 wrote them);
  `--write` runs the steps that write too (`fixturesummary.py --write`,
  `probecyl.py --write`, `cylshare.py add`/`render`, `trimtrend.py add`/`render`, `changecheck.py add`/`render`, with
  `--event-en`/`--event-cs`, `--until`), `--out` keeps the report.
  **With every tenth capture its step `air` reads the last ten against
  the learnt air** (*the maintainer*, 30/12/2026: `lab/health.py due NN`,
  which knows by itself which ten is due; the first `151` to `160`, then
  `161` to `170`, the next with `180`): at the idle, a light plate and an open one HOLDS
  within 2 %, or MOVED — told him with the drive's reading and set beside
  `map_need_idle`, `map_need_part` and `wot_b7`; a symptom only on his
  word. `docs/engine-health/air-trend.csv`; it wants `numpy`, and says so
  where it was left out.
  The capture's `LOGS` line in `changecheck.py` comes first: the tool
  finds the session's VCDS logs by it. The prose — the README row, the
  reading, the currency pass — stays by hand.
- **Then, every time, the engine lamp from the bus** (`canlog.py
  --states`, 0x480 b1 bit 3; *the maintainer*, 10/11): every time it lit
  with the engine running, reported to him with the times and set
  against the fault memory read — a lamp lit with no injector cut is
  said at once, and its time dates the fault the memory does not.
- **Then, every time, each cylinder by name** (*the maintainer*,
  12/11; `cutscan.py --shares` did this until then, on a stroke count
  that slipped, and the option was removed — `cutscan.py` stays, for
  the cut reading, `read_vcds` and `align`): `tools/cylscan.py --minutes` on the
  capture — cylinder 3's
  deficit and weak strokes minute by minute against the others' — and
  `--vcds` with the session's 014 log, 014's rises by cylinder;
  reported to him and added to `evidence.md` S1, *Every stroke named*, and
  S3, *What 014 counts, by cylinder*. **The camshaft's mark names
  the cylinders, and nothing else does** (*the maintainer*, 18/12:
  `cylscan.mark()`; the ECU sends the frames after cylinder 4's
  stroke late; `plan.md`, *The camshaft's mark names the
  cylinders*): no injector cut, no VCDS 202 is asked for to name
  them, on any image; a run the mark does not name has no names —
  never fall back on the strongest slot. `cammark.py` on a capture
  with an injector cut (`cylscan.KNOWN_CUTS`) sets the mark against
  it, as a check.
  **On a capture with the ECU's own frame 0x6B0 (`90` on) the ECU
  names its cylinders itself** (*the maintainer*, 19/12/2026): its
  counter, and by cylinder the roughness (202), the misfire counts and
  the knock retard (`ecuframe.py`, `--minutes`); those names are the
  ones reported. `ecuframe.py --bus` holds the mark to the counter (99 %
  of the frames on `90` and `91`; exit 1 if it ever does not) — the
  mark, `cammark.py` and the name-giving in `cylscan.py` are **for the
  captures without the frame**, a check on the new ones. What
  `cylscan.py` measures beside the names (each stroke's deviation and
  weak strokes from the crank's speed) the frame does not carry, and
  stays its on every capture.
- **Then, every time, the cylinder figure** (*the maintainer*, 18/11):
  `tools/cylshare.py add` on the new capture only (`--event-en` /
  `--event-cs` when something was changed since the last capture),
  `cylshare.py render` for `cylinders-share.svg`. The old captures are
  not read again:
  `docs/engine-health/cylinders-share.csv` keeps their rows.
- **Then the trim's four, drive to drive** (28/12/2026, the audit's A022:
  a cylinder that gets worse shows first in what the trim has to give
  it): `tools/trimtrend.py add` on the new capture and `render` for
  `trim-trend.svg` (`aftercapture.py --write` runs both); a row a
  capture in `docs/engine-health/trim-trend.csv`, read apart by image and
  by the idle's setting (`trimtrend.py table`).
- **Then the fuel factor's table** (with `ecu/cylfuel.py`, 20/12/2026;
  by hand — `aftercapture.py` does not run it): `python ecu/cylfuel.py
  stops CAPTURE --recipe NAME --write` on a capture with a warm standing
  stop of four minutes and more, NAME the recipe in the ECU — its rows
  in `docs/engine-health/cylinder-fuel.csv`, which `cylfuel.py model`,
  `predict` and `suggest` read. The old captures are not read again.
- **Then, every time, the capture against every capture since 24/9**
  (*the maintainer*, 29/11): its line in `tools/changecheck.py`'s
  `LOGS`, `changecheck.py add` (with `--event-en` / `--event-cs` when
  something was changed, `--until` where the end of the session changed
  the car), `check NN` — **after a change with the `--expect` that
  `plan.md` Part 2, *After a change*, wrote down before it, and
  `--record` with the change's name** — reported to him, the predicted
  figures first, read on the shift against the captures before the
  change; `score` beside the ranking whenever it is re-read; `render` for
  `docs/engine-health/captures.svg`. **`check` prints the air mass
  meter's state** (b7 at full throttle, `wot_b7`): it is reported with
  every drive (*the maintainer*, 9/12), since 014 reads differently in
  its two states —
  **pull by pull** (`wot_pulls`) when the drive read both, never the
  median alone (`66`, 10/12: the median said low, the last eleven
  pulls were high). **014's share by cylinder is quoted as the last 30
  days pooled** (`share014`, *the maintainer*, 29/11), with its end date,
  **frozen at the last capture on the factory fuel mask, `75`**
  (`SHARE_LAST_CAP`, *the maintainer*, 18/12: from `76` the per-cylinder
  fuel factor feeds 3 and masks the fault the share shows) — a capture
  on a fuel image has its rises read on their own, never pooled into
  it; every current statement of it — `open.md`,
  `idle-log.md`'s picture — says so; a figure in a
  dated reading stays as it was. **A change is read on its prediction**; a figure
  nobody predicted that leaves its range is only watched until a second
  drive repeats it. **Every change on the car gets one captured drive by
  `plan.md`'s protocol** (*The protocol after every change*: **the pulls
  for a change that can move full throttle, the 25-minute warm stop for
  one that can move the idle, both for a repair or a part** — *the
  maintainer*, 19/12/2026). **A change is predicted before it is made, unasked**: whenever a
  change enters `plan.md` — or he reports one done that had none — its
  `--expect` and why go into Part 2, *After a change*, in the same commit,
  and its Part 1 step ends in a captured drive by the protocol and says
  which the change can move — the idle, the pulls or both; a change
  he made on his own is read on what the hypotheses it touches predict,
  written down before the capture is read. The `--event-en` / `--event-cs`
  of the first capture after it name the change, from `idle-log.md`.
- **Then, every time, the knock control and the reopenings from the
  bus** (*the maintainer*, 18/12): `tools/knockbus.py` on the capture
  (with `--vcds` and the session's 020 log when there is one) — every
  pull's retard in bits and its knocks, reported to him with the drive
  and set against `refuted.md` D21 (S4, **closed 27/12/2026 at his word:
  the knock as it is acceptable and watched**; a drive that reads like
  `136`, 17 knocks in 175 s in cold air, or a knock on 1 or 4, in warm
  air again and again or at the idle, is told him at once — the symptom
  reopened only by him);
  **`knockbus.py --gears`, and on a capture with 0x6B0 `ecuframe.py
  --knocks`** (*the maintainer*, 19/12/2026: the knock comes in 4th
  and 5th, where the engine stays) — every knock with its engine
  speed, load, gear and the seconds the plate had been open, and the
  seconds and knocks of each row of the spark map by gear (D21, *The
  row at 5,000 rpm by gear*); and `tools/tipinscan.py` — every full-throttle reopening after a lift,
  the slow ones (half a second or more for the ECU's torque to come
  back) by gear and engine speed, set against any "teď" he sent, in
  `refuted.md` D29 (S32, **closed 29/12/2026 at his word**, release 16 holding the
  lambda controller that was carried lean into the pull; D20 for the load's cap; a reopening that is LEAN in 3rd to 5th, or slow there
  in the dry, is told him at once); **and `tools/closedflag.py`** (*the maintainer*, 22/12: S12
  reopened as the jerk at a light held pedal) — the closed-throttle
  flag's flips and chatter a minute of driving and the spark's step at
  a flip, in S3 and `refuted.md` D28 (S31, closed 27/12; S12 closed 23/12, D19).
- **Then how he shifted** (*the maintainer*, 30/12/2026: with every drive's
  reading): `tools/revmatch.py` on the capture — the downshifts CLEAN, FAIR,
  LOW or HIGH with the median miss, the upshifts' line — told him in a line
  or two; no symptom, no figure of the engine's.
- **Then every release of the pedal**: `tools/liftscan.py` (S33, closed 2/1/2027, `refuted.md` D30) -- the kick in gear and into the
  clutch, by the dashpot's pace from release 21 on; reported with the drive.
- **The display's drives, every cloud session, unasked** (*the
  maintainer*, 29/11): he photographs the MFD after each drive into a
  shared album of its own. **From the converter's 3.0** (in the car
  since 19/12/2026, the pages redrawn by him; *the maintainer*, 19/12)
  **the drive's page (7) is the one read** — DrvHealth, DrvMisfIdle
  (the ECU's own misfires a minute of warm idle, `--drv-misf-idle`; called
  DrvMisf until the converter's 7.0, 23/12/2026, only the name changed;
  never mixed with 2.1's dips), DrvIdleMin, DrvRetard, DrvWeakCyl and DrvWeakBy
  (`--weak-by`) — with **DrvMisf from page 4** (`--drv-misf-all`; from
  7.0 every misfire of the whole drive), Knocks from page 5 (**from the
  converter's 10.0 on page 1, and another count: the ECU's own decisions in the
  drive's pulls, never set beside 9.1's**; page 5 then has the last pull's by
  cylinder, Knock1–4, the drive's retard and whose; **a wheel's number on page
  1's Tire is told him at once**) and
  Adapt1/Adapt2 from page 6;
  to version 2.1 it was the summary page (DrvHealth, DrvMisf, DrvWeak and
  the previous drive's). Its link
  is the owner's and **never goes into the repository**; it is in the
  private artifact *New Beetle Photo Album*. `tools/displaylog.py fetch
  LINK --out <scratchpad>` downloads the photographs not yet read, the album's
  every page (it passed the 300 its first one holds on 23/12); each is
  looked at and its drive written with `add` (a figure that does not read
  is left out, never guessed, and so is "not known" — from the
  converter's 3.0 a figure under the row's range, −1, −0.02 on WeakBy,
  −0.75 on the retard, 0 on DrvWeakCyl, which `add` drops itself); `compare`
  beside every `changecheck.py check` after a change, the drives before
  against the drives after.
- **When Claude drives VCDS, it may only read**: measuring blocks, logging,
  reading the fault memory and saving it. **Nothing that writes to a control
  unit, ever** — no clearing, coding, adaptation, basic settings, output tests
  or resets. Scripts click only an allow-list and stop on anything unknown. If
  a step seems to need a write, stop and ask.
- **One frame may be sent on the bus, and only on his word, each time**
  (*the maintainer*, 19/12/2026): `tools/ecuclear.py --confirm`, the
  clearing of the engine's fault memory over CAN on an image whose
  recipe ends in `-tel3`, `-tel4`, `-tel5`, `-tel6`, `-tel7` or `-tel8` (`ecu/README.md`, *The fault memory cleared
  over CAN*) — the ECU's own clearing, **032, the readiness and the
  misfire counters reset with the faults**, as by VCDS's. **Never by
  itself, never as a step of a routine, never on an earlier "ano"**: he
  says so at the car for that one clearing, the engine stopped (032
  is in the tool's own lines, nothing read off the MFD); the
  tool's lines go to him and into the session's commit. Without
  `--confirm` it only listens, and that needs no word. The adapter's
  port is one program's: the capture is not running then. **The same
  rule holds `tools/ecufuel.py --confirm`** (*the maintainer*,
  20/12/2026: the new flash prepared): one request on an image whose
  recipe ends in `-tel5`, `-tel6`, `-tel7` or `-tel8`, the idle's four bytes chosen before the start
  (`ecu/README.md`, *The idle's four bytes chosen over CAN*, *The idle's
  four bytes saved*) — **on his
  word for that one request, each time**, the ignition on and the
  engine stopped, the bytes read first with `cylfuel.py predict`; the
  bytes hold until the ignition goes off — **on `-tel6` a SAVE or a
  RESTORE outlives it** (`--save`, `--restore`, each only with
  `--persistent`, his word naming which: the four stay for every later
  start until the next SAVE or RESTORE); **on `-tel8`, which trims the
  four itself, a FIX (`--fix --persistent`) saves the image's own, and
  a SET may be sent with the engine running too** (`--running`, *the
  maintainer*, 21/12 evening: C16 built into the same image; **from
  release 5 the ECU takes it only with the car standing at the idle**,
  and every line at the car carries `--release 22`, the release in the
  ECU, which sends nothing to an image of another release) — on his
  word for that one request like every other; its lines go to him and into
  the session's commit; without `--confirm` it only listens. **Nothing
  else in this repository writes to the bus**, and the rule on VCDS
  above stands as it is, but **`tools/ecutune.py --confirm`** (23/12/2026, for an image ending in
  `-tel9`): one step of one cell of the tuning, a numbered set, or a KEEP (`--persistent`: every later
  start's) (and `tools/ecutry.py --confirm`, the idle's settings, from release 12 on -- release 22 the image in the ECU since 2/1/2027: `ecu/README.md`, *The idle's settings, tried against each other*) -- **on his word for that one request, each time**, by the same rule, the car standing and the
  engine at the idle or still, its lines to him and into the session's commit. **The converter sends the same frame from its
  version 4.0, on his pedal gesture alone** (and since 6.0, in the car
  since 22/12, a FIX or a RESTORE by the brake three times, the same way; since 9.0, in the car
since 25/12, a STAND by the parking brake pulled three times, the last tooth's law off or
on; from its 9.1, in the car since 26/12 and checked there 27/12, "on" is a RESTORE on release 13 and later) (19/12/2026: three times to
  the floor, the ignition on, the engine stopped; to 7.0 a fault in the memory too, from 7.1 without
  one, *the maintainer*, 23/12;
  canfuel's `frames.md`, *0x6B8*): the gesture is his word for that one
  request. (10.0's fourth gesture, the accelerator held down and the brake three
  times, teaches the converter the tyres and sends nothing.)
- **The A/C, the parking brake, the brake pedal, the lights, the
  engine lamp and the driver's door are on the bus**, and the odometer
  in an unfiltered capture (`tools/canlog.py --states`;
  [`docs/firmware/can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md), *The bus byte by byte*): read them
  from the capture, never ask him for them (*the maintainer*, 10/11).
  He reports only what the bus lacks — the blower, the seat heater, the
  hazard lights.
- **A VCDS log taken wholly at a standing idle is set by its header's
  clock**, not by engine speed (`docs/engine-health/vcds.md`, *Recording
  VCDS and the CAN bus together*; `50`'s 003 fitted 5½ minutes late):
  the capture's start comes from a driving log of the same session.
- **A capture's clock loses whole minutes over a key-off longer than a
  minute** (the adapter's timestamp wraps in the silence; `51` reads
  240 s short after its fill): every VCDS log of a session gets its own
  offset, and a clock time after such a gap is corrected
  (`docs/engine-health/vcds.md`, the same section).
- **You cannot hear him.** A reading at the car reaches you as text (phone
  dictation works); align it to the capture by an event it records, never by
  when the message arrived.
- **The MFD and the CAN capture are one or the other, and the converter goes
  with the MFD**: a capture never contains 0x600–0x607. Everything from a
  captured session is computed from the ECU's raw frames — `IdleHealth`,
  `Misfires`, the start, the cylinders and the drive by `tools/idledips.py`'s
  `health_summary()`, the oracle 0x604 to 0x606 are diffed against. Never ask him to read the display during a capture.

### Tools for the car

`pyserial` (for `usbtin_capture.py`) and `pywinauto` (for `vcds_log.py`,
Windows) are the only third-party dependencies (`injscope.py` calls
`sigrok-cli`, a program, not a Python package); there is no
`requirements.txt` because CI needs neither.

```
python tools/usbtin_capture.py --filter kept --seconds 60 --out idle_z1.txt   # **always with `--filter kept`** (*the maintainer*, 30/12/2026); --filter kept|split: only the identifiers a fixture keeps, tried 28/12/2026 with the engine stopped, `kept` the better (plan.md, F2: 0x480 from a fifth to whole); `framecheck.py --against` said WHOLE of it at the car 29/12, and the raw upload is the filtered capture, `_kept_` in its name
python tools/firstlook.py CAPTURE --release N [--idle] [--later] [--setting S]   # a -tel9 image's new frames held cell by cell before the first start (*the maintainer*, 23/12: every new frame before the first start, anything not right and there is no drive): with the ignition on and the engine stopped, twenty seconds and the accelerator once to the floor -- the rates by the ECU's own counter, every page, 0x6B2, the tuning's record the image's own in every whole record heard (the audit's A029.6), the fault page, each cell where 18 captures had it at rest; --idle: the cells that live only with the engine turning, on the first standing idle; 0x6B2's four have to be the image's own to the byte and say IMAGE, --later (a key after the first idle) and --idle within the trim's reach (the audit's A023.1); the idle's setting has to be the release's own, --setting S after one was kept; **from release 19 page 12's sums, from release 20 page 13's knocks too, at nought before the start** (their RAM stands over the factory's own), pages 11 and 12 heard whole, every slot and both pairs twice; from release 16 page 10 has to come, the converter's count inside the code's bounds, and a cylinder's own spark off nought is NO GO with the rest of the tuning's record; from release 14 the trim's thrown windows at nought and any freeze frame read whole; GO (exit 0), NO GO (1), not enough heard (2) -- a page of 0x6B6 too seldom under a minute is that, and the plate is held to the pedal only from five seconds after the key, behind the positioner's own pass after a write (27/12/2026: two NO GOs at the car that were the tool's); **a pass of the ECU's sixteen is held to the 0x6B4s caught of that same pass, and under --idle the lambda controller is judged on the loop alone** -- off it it is a test's own, the secondary air's ramping it to +30 % at a first idle (28/12/2026, `146`: three more NO GOs that were the tool's); reads a capture still being written, sends nothing
python tools/teethscan.py CAPTURE... [--each]   # a relative compression from the crank's teeth on the overrun's fuel cut (release 19 on, 0x6B6's page 12; 30/12/2026, was `docs/proposals.md` C82): for cylinder 1 against 4 and 3 against 2 -- each pair passes its dead centres on the same teeth -- the mean of a segment's time over the 54 degCA from 18 behind the compression's dead centre less the 54 up to 18 before it, in us and as rpm, its error, by engine speed, and CYLINDER X GIVES BACK LESS, NO DIFFERENCE RESOLVED (with the size it would have shown: a null rules out no more than that) or NOT ENOUGH YET (300 segments a cylinder, five errors, the sign kept in each third); **overrun by overrun, whether the figure is the same in each** (chi2 about their number: it does not come and go); one pair against the other, a valve, the rings and bar it cannot say; wants overrun in gear from 2,500 rpm down, a minute or two in all; `aftercapture.py` runs it where the page is, the live page shows it as it comes (KOMPRESE); reads a capture still being written, sends nothing
python tools/framecheck.py idle_z1.txt [--seconds 60]   # the adapter's damage: malformed, r/R/T, a line twice, an identifier not on this bus; CLEAN or DAMAGED (exit 1) -- run after every capture's first minute; `FILTERED --against UNFILTERED`: two captures of a minute at one idle, with the adapter's filter and without -- WHOLE where everything a fixture keeps comes as often, MISSING (exit 1) with what does not
python tools/minutetable.py idle_z1.txt ["C:/.../name 3 YY-MM-DD.CSV"] --lang cs   # the minute table sent to him at the car; the VCDS log of any groups, or none; on an image with 0x6B0 the ECU's own rows too (roughness, misfires, retard by cylinder, lambda, 032), with 0x6B1 003's air, plate and spark, and the intake air (at a stop with the stop's first minute); --intake-goal C: whether the drive between two sets of -tel5, -tel6, -tel7 or -tel8 has brought it back to the stop before's start
python tools/livepage.py idle_z1.txt [--intake-goal C] [--lang cs] [--table]   # the live page at the car, http://127.0.0.1:8765/: a standing and a driving view -- and driving while a tuning stands in a -tel9 image (else by its button) the tuning's own (**and by its button, on release 19, the compression's: whether the ECU is reading on the fuel cut now, and cylinder 1 against 4 and 3 against 2 as `teethscan.py` has them so far**): the spark and the step in it over the engine speed, each cylinder's fuel factor with its three cells, whether the driving is where tunestep.py reads the fuel, the guard fallen in red --, the ECU's own frames, the fault page -- **while the engine's memory holds a fault, a tile of it in the temperatures' place, in every view: the code in words and the ECU's own freeze frame of it (release 14 on), each record for five seconds in turn** (*the maintainer*, 27/12/2026) --, the frames caught and damaged, **in the banner one number, the converter's Learn** (*the maintainer*, 27/12/2026: band 1, the idle's air, the trim, the last tooth; green learnt or learning, amber not learnt or unable to now), **and beside it, no digit of it, whether the drive's first stand may begin** (*the maintainer*, 28/12/2026; `standready.py`'s rule: "1. stání ČEKAT" with what is missing of the oil's 90 °C, band 1 and the converter's test -- its seconds in the window until the ECU's bit --, then "MŮŽEŠ", a green bar for five minutes and a line on the console), **and after a write or a clearing the ECU's own tests still to run** (`readiness.py`: "testy 3/5 · zbývá …" in amber, gone once every one has run), whether the idle's air is learnt (the standing view, under IdleHealth: `idleair.py`'s rule), each of the trim's four with both its limits -- the reach from the image's own and 124 to 140 -- and the limit that holds a step the window is heading for (the audit's A022.3), messages from idle_z1.txt.message.txt -- **a message counts by itself** (*the maintainer*, 25/12/2026; in the tool 28/12): `{stop 25}` in its text is the minutes and seconds left of the standing stop until it is 25 minutes long, `{left 5}` five minutes from the message's own time, `{pulls 8}` the full-throttle pulls made since the message, of eight, off the capture, nothing typed again; **and during an order of two settings `abtest.py`'s own reading of the capture under the blocks**, in the spark's and the consumption's place, every 45 s: the steps, IdleHealth and the falls of A and B, B less A with its 95 %, and its last line, kept five minutes behind the order's end
python tools/idleair.py CAPTURE... [--now] [--lang cs]   # whether the ECU has learnt the idle's air (*the maintainer*, 24/12/2026: the regulator at the idle "under ±0.2"), from 0x6B6's page 2 or 0x6B1's pages 1 and 2: at a standing idle with the A/C off, not learnt at once while the learnt word (055.3) stands on the value a write of the image in the ECU leaves (by 0x6B2's release: `8000`, release 18's `7800`), until an idle has borne it out; learnt once the idle regulator (055.2) has stood within 0.20 g/s of nought for 10 s, the idle 20 s old and the coolant at 85.5 °C or over; not learnt again only after 60 s of one idle more than 0.55 g/s under nought; with the A/C on nothing is read. Each judged stop with the regulator, the learnt word and the ECU's steps of 0.28 g/s still to come, every change of the verdict, the verdict at the end; --now: one line, on a capture still being written too. **The live page's standing view shows the same**, and a digit of the converter's Learn is the same rule from canfuel's 8.0 (but for release 18's word: until the converter's 10.0, `docs/engine-health/plan.md`), by pages (its last there, its second of four from 9.0) (`test_idleair.py` holds the two together); before the capture's first judged idle both say that nothing is judged yet
python tools/livewatch.py idle_z1.txt   # a line a minute: temperatures; IdleHealth, Misfires and the cylinders' shares at a stop; --maf: 8ah's two minutes, from the bus
python tools/canlog.py FILE          # per-ID summary; --dump --id 0x480; --states
python tools/replay.py --every 100 FILE
python tools/idledips.py --roughness FILE
python tools/afterpull.py FILE       # the warm idle after high revs
python tools/cylscan.py --minutes FILE   # every stroke on its cylinder; --windows: each warm named stop in its fixed windows (0-5, 15-20, 20-25, 25-30 if held whole, 0-25), weak strokes of strokes and the pairs by name; --vcds LOG: 014 by cylinder (--offset S: a standing log, by its header)
python tools/cammark.py FILE...      # the camshaft's mark: cylinder 4's stroke from the timing of 0x280's frames, every standing run, and against a cut where the capture has one (`KNOWN_CUTS`); --windows N, --rounds [--shuffled]: the converter's shape
python tools/cylshare.py add FILE --event-en ".." --event-cs ".."; render [--lang cs --out X]   # the cylinder figure, one capture at a time
python tools/trimtrend.py add FILE...; table; render [--lang cs --out X]   # the trim's four from drive to drive (28/12/2026): from a capture's 0x6B2 over its warm standing idle with the trim running, cylinders 1, 2, 3, 4 -- the four as that idle ended, their mean, how much of it each stood on its lowest and highest allowed byte (the reach from the image's own, and 124 to 140), the release, the idle's setting, whether an order ran; table: the rows apart by image and setting, as steps from the image's own byte, the weak strokes left (cylinder-fuel.csv) and the display's CylConfig between the captures (display.csv's notes); render: docs/engine-health/trim-trend.svg
python tools/drivescan.py FILE          # the same through a whole drive: 3 less 2, 1 less 4 by speed and load; --weak, --vcds LOG, --count, --pulls
python tools/swellscan.py --series --falls FILE   # cylinder 3's swell and the common part; --corr over many
python tools/swellscan.py --floors FILE...   # floor and swell: shares, the longest floor, grade, dips, weak strokes; a pooled line
python tools/misfshare.py LOG...     # 014 at a standing idle, log by log: share, episodes, the longest silence
python tools/dipshape.py FILE...     # one weak firing per dip or several
python tools/knockscan.py LOG... [--events] [--cells]   # VCDS 020 through the pulls -- or a capture with 0x6B0 and 0x6B1 in a log's place (020 from 0x6B0, full throttle by 0x6B1's plate, under --cells the ECU's own A6): the knock control's retard counted as rises (one knock = one step, then its decay), by field and rpm band; --cells: the whole map, seconds and knocks by engine speed and load (003's air), a knock told from a stored retard put back; fields 1-4 are cylinders 1, 3, 4, 2 by the ECU's code (the owner, 17/12: the code is trusted over VCDS's label, no check on the car)
python tools/knockbus.py FILE... [--vcds LOG... --offset S...] [--frames T0 T1] [--gears]   # the knock control's retard through the pulls from the bus alone: 0x280's b4 - b1 frame by frame (b1 carries the computed cylinder's own spark, b4 the four's mean retard; ecu/README.md, *The torque bytes of 0x280*), a pull's largest retard in bits (about degCA at 4,700-5,900 rpm) and its knocks, a floor; --vcds: beside 020, pull by pull; no cylinder named, blind above ~5,900 rpm on the original calibration; --gears: every knock with its gear and the seconds the plate had been open, and the full-throttle seconds and knocks by the spark map's row and gear; **where a cylinder's own spark stood off nought (release 16 on) it says so first, under --gears too: b1 carries that step, and the knock is `ecuframe.py --knocks`'s there**; the converter keeps the same rule from its version 3.0 (PullRetard, DrvRetard, DrvKnocks; test_knockbus.py holds the two together)
python tools/ecuframe.py FILE... [--minutes | --dump [--second] [--page N --from S --to S] | --faults [--image ORIGINAL] [--vcds LOG...] | --bus | --knocks | --probe | --lambda [--pieces MIN] | --vcds LOG... [--offset S...]] [--labels FILE]   # the ECU's own frame, 0x6B0 (an image whose recipe ends in -tel -- the frame with the ignition on alone, `89` -- or -tel2, with the engine running too; ecu/m59tel.py holds its layout): what the adapter caught by the frame's own counter and against 0x280, when it was sent, and by cylinder -- the ECU's own names -- the roughness an evaluation (202), the misfires counted (015/016's cells), the knock control's retard (020); the lambda controller, the probes, the adaptations; --vcds: the frame against VCDS field by field (202, 020, 033, 036, 032, 006.4, 014.4, 204.1), each log set on the capture by its own values, its header's clock or engine speed, exit 1 unless every field agrees; --bus: the camshaft's mark (cylscan.py) held to the ECU's cylinder counter run by run, and knockbus.py's pulls beside the frame's four retards; --knocks: every knock by cylinder with engine speed, A6, gear and the seconds the plate had been open, a stored retard put back told from a knock, the seconds and knocks by the spark map's row and gear, and with 0x6B1 the intake air at each knock and the full-throttle seconds and knocks at 4,800-5,900 rpm by its band; **from release 20 how loud each decided knock was, page 13, a run of one cylinder's a line; from release 19 the ECU's own counts beside them, 0x6B6's page 11** -- by cylinder the knocks it decided, by the reference and by the level outright, and the stored retards it put back, with the ignitions judged and where the camshaft's edge stands; --probe: the front probe at every conversion, 0x6B3 (a recipe ending in -tel7 or -tel8) -- the frames that follow each other, the samples a second (the frame's counter turns at sixteen: the passes numbered by it and the adapter's clock), the A/D scan's place and the probe's age, the last sample against 0x6B0's page 2, exit 1 without the frame; reads a capture still being written; --lambda: the lambda loop at every standing idle update by update (the update every 10 ms, the jump, the ramp, half cycles, the gas's time, the probe's crossing to the jump — with 0x6B3 to a pass, and how often the probe stood back on the old side at the jump); `89` holds the frame with the engine stopped alone, `90` on with it running; **the second frame, 0x6B1** (a recipe ending in -tel3, -tel4, -tel5, -tel6, -tel7 or -tel8; `92` on): its catch and its cells' ranges in the report, its cells beside the first's under --vcds (003, 004, 055, 056, 014.3, 026, 030, 037.3, 070, 041, 100), --dump --second, and --faults -- the fault memory record by record as VCDS words it, every change with its second, **each record's first and last filing by the ECU's own running time** (a count every six minutes, sent on pages 3 and 7) with the two cells its entry keeps (named with --image, the owner's original in the scratchpad; raw without) **every record's code in words** (`faultwords.py`) and VCDS's own text for a code it has read off this car (the saved fault readings), and a clearing run over CAN by the count the empty fault page carries, **and the ECU's own tests since the last clearing or write in words** (`readiness.py`: what stood open at the start, each test with the second it closed, what is left at the end), **and with --vcds every fault reading VCDS saved beside the session's logs held to the page at its time** (exit 1 unless each one held agrees; `aftercapture.py` runs it); **from release 14 the ECU's freeze frames behind the records** -- each slot it holds for a confirmed fault's first conditions put into words (the code, engine speed, load, coolant, road speed, both trims), a slot taken only when read whole twice alike -- and the trim's windows thrown by their check; read only; --labels (or VCDS_LABELS): VCDS's label for each field beside the tool's own name, in the report and under --vcds -- the reader's own copy, the code's cylinder kept where the label names another
# ecuframe.py and every tool behind it read a -tel9 image's 0x6B4, 0x6B5 and 0x6B6 as well (busframes.py gives their cells the names of the older frames; ecuframe.py --dump prints them as the ECU holds them, --page N 0x6B6's; the report ends with the tuning's record)
python tools/ecuclear.py [--confirm [--unread]] [--out FILE] [--port P --listen S --wait S]   # the engine's fault memory cleared over CAN through the USBtin (an image ending in -tel3, -tel4, -tel5, -tel6, -tel7 or -tel8; **only on the owner's word, each time** -- above): listens (the two frames, the engine stopped, the fault page, 032, the ECU's tests run and left in words), sends the one frame only with --confirm and every record the page counts read (it listens on for them, and for a fault page not yet read twice, before the frame and after it, to half a minute; --unread sends without), listens again and says cleared (the memory empty, the empty page's count one more), not taken in or no answer; without --confirm listen-only; --out keeps what it heard as a capture
python tools/ecufuel.py [--set 1=V 2=V 3=V 4=V | --save 1=V 2=V 3=V 4=V | --restore | --fix | --expect own|set|image|temp|saved|fallback [1=V 2=V 3=V 4=V]] [--confirm [--persistent] [--unshown] [--running]] [--release N] [--out FILE] [--port P --listen S --wait S]   # the idle's four bytes chosen over CAN before the start (an image ending in -tel5, -tel6, -tel7 or -tel8; **only on the owner's word, each time** -- above; on -tel6 --save and --restore change every later start and need --persistent, a byte the display cannot show --unshown, the four together 496-544; on -tel8, which trims the four itself, SAVE, FIX -- the image's own four saved -- and SET switch the trim off, RESTORE on, and a SET with the engine running goes with --running -- from release 5 taken only standing at the idle; --release N: nothing sent to an image of another release, and --expect holds it): listens -- 0x6B2's four by cylinder and whose they are, the engine stopped -- and with --confirm sends one request (124-140 each, numbered one past the last accepted), then says accepted (the last two statuses alike and carrying the four), refused, not taken in or no answer; the bytes hold until the ignition goes off; without --confirm listen-only, and with --expect exit 1 unless the last two statuses carry those four (own: not active, set: active); --out keeps what it heard as a capture
python tools/ecutune.py [--cell "NAME=STEP" | --load SET | --keep | --expect "NAME=STEP, ..."] [--confirm [--persistent] [--running]] [--release N] [--out FILE] [--port P --listen S --wait S]   # the spark and the fuel off the idle moved over CAN (an image ending in -tel9; **only on the owner's word, each time** -- above): listens -- the correction's 22 cells as 0x6B6 shows them -- and with --confirm sends one request: a cell by one step (**from release 16 "cyl 4=1": cylinder 4's own spark 0.75 degCA earlier at full load, in the place of "fuel 4 low"; a name the release in the ECU does not have is refused**; **from release 21 "pace=1" and "pace=2": how slowly the air is let go at a release of the pedal, `liftscan.py` reading it**) ("full 4000=-1": 0.75 degCA later at full throttle at 4,000 rpm; "fuel 1 part=1": cylinder 1 0.78 % richer), a numbered set of the image's (0 is nought), or a KEEP for every later start; then says accepted, refused, not taken in or no answer; without --confirm listen-only, and with --expect exit 1 unless those cells stand
python tools/ecutry.py [--try A B [--block S --blocks N] | --stop | --stand S | --restore | --expect S [--kept none|S2]] [--confirm [--persistent] [--running]] [--release N] [--out FILE] [--port P]   # the idle's settings over CAN (a -tel9 image from release 12 on; release 22 the image in the ECU since 2/1/2027; **only on the owner's word, each time** -- above): listens, and with --confirm --release N (N required, in ecutune.py and ecufuel.py too) sends one request: two settings against each other in one stop, which the ECU itself changes block by block and ends when the car leaves the standing idle; or one kept for every later start (--persistent), 0 like any other: 0 is release 11's idle, and release 12 runs `tooth48` by itself; --restore (--persistent; release 13 on, refused before sending on 12): the kept one dropped, the image's own from then on; --expect S, listening alone: exit 1 unless S is in force and no order runs, and with --kept none unless nothing is kept besides (the audit's A022.2: the image's own setting reads the same with a copy of it kept)
python tools/abtest.py CAPTURE [--wheel] [--intake C ...] [--lang cs] [--json]   # (--json: the order as the live page shows it, `brief()`) reads such an order, also from a capture still being written: by setting the steps, IdleHealth, the falls, the slow swing, the misfires (no yardstick between a setting with the last tooth and one without), the difference with its error, one last line: B calmer / no difference / not enough yet -- "no difference" said of the intake air the pairs ran in, and of no other (the audit's A020 K02.1); --intake 30 45: the pairs by the intake air as well (27/12: a setting may tell in the cool first minutes of a stop alone), each band with a verdict of its own (`band_judged()`: under ten pairs or ± 5 points it is NOT ENOUGH), the last line the whole order's; **a second is the fan's where either `loadstep.py`'s rule or the supply's fall finds it (`abtest.FAN_RULE`; *the maintainer*, 28/12/2026), and the same figures made on the supply's fall alone, the rule every order to `145` was read on, are printed beside them, deciding nothing** (the audit's A022.1: on release 13's hot stops the supply's rule finds half the fan, on `137` `loadstep.py`'s misses 7 of 18 runs; a verdict the other rule does not share is said with the answer; `pairs_of()`, which `lab/held.py` reads through, stays on the supply's), and how much of the order's first block the capture has and how many pairs were read (A022.2); the first block's spark held to the formula at once (STOP); --wheel: the crank wheel's two constants off a warm idle at any setting, from release 10's captures on -- NOT RIGHT: the idle to 0
python tools/tunestep.py ROUND1 ROUND2 ... [--fuel | --spark] [--release N] [--lang cs] | --law FILE...   # after one step of the tuning over CAN (an image ending in -tel9), at the car, in seconds: every capture of the search in the order made, what stood read from 0x6B6 by the second and everything at the same step read together -- how far cylinder 1 stands from 4 and 2 from 3 at part throttle in steps of 0.78 % (the front probe's ripple, 2,000-2,700 rpm at A6 40-75: 5th at 65-85 km/h; three minutes and more), the seconds and knocks at full throttle by the stretch of engine speed and the step that stood there, and in warm air -- and for each: GO ON, GO BACK, DONE, NOT ENOUGH YET or STOP (DÁL, VRÁTIT, HOTOVO, ZATÍM MÁLO, STOP), with the cells `ecutune.py` is to ask for, each on his word; the seconds of 4th and 5th alone and where the step acts, a stretch the guard fell in over, **the last line, one for the whole record, whether it may be kept** (never with the guard fallen, nor while a cylinder's search is unfinished); a second of a pull counts only where each of the four cylinders' retards was heard; sends nothing, reads a capture still being written; exit 1 where the tuning's record is not whole for the release; **on release 16 each cylinder's own spark besides** (`judge_cyl()`: cylinder 4 first, then 1; GO ON after 40 s of full throttle at 4,300-5,900 rpm in 4th and 5th with no knock of that cylinder, at its first knock two steps back and DONE, at +7 after 100 s it stands, STOP — for every cylinder, no cell named — where the four pass 0.3 knocks a 10 s or the guard fell); --law: the way to the probe fitted anew
python tools/faultwords.py [CODE...] [--image ORIGINAL]   # every fault code this ECU can file in words: the 99 P-codes of the image's table at 0x79EE, this project's own lines (the P1 from VW's fault table for the 2.0 l Motronic), kept with the tool; a code or VCDS's number; --image: the list against the image's table, exit 1 unless the same codes; `ecuframe.py --faults` and `ecuclear.py` print them beside every record
python tools/vcdslabels.py [--labels FILE] [--group GGG]   # the copy of VCDS's label the tools would use (--labels, VCDS_LABELS, a VCDS install) and what it holds; never the repository's
python tools/aftercapture.py NN... [--write] [--only STEP...] [--expect ... --before CAPS --record X] [--event-en .. --event-cs ..] [--until S] [--date D] [--out FILE]   # the whole reading after a captured session, every tool in order, one report (the routine above); on every capture with 0x6B4 the crank wheel's check too (`abtest.py --wheel`: the ECU has none of its own), and on every capture with the ECU's frames the converter (`catscan.py`) and the whole range (`enginemap.py --counts`)
python tools/bursttime.py FILE... [--steps]   # the period of the ECU's burst (0x280) by engine speed, what its pass costs, against the captures before (the factory's code: 66, 75); --steps: on a -tel8 capture the bursts round each change of 0x6B2's four (ecu/README.md, *What a pass costs*)
python tools/closedflag.py FILE... [--flips]   # the ECU's closed-throttle flag while the car moves (0x280's throttle byte at its floor): its flips and the episodes of chatter a minute of driving, and on a capture with 0x6B0 and 0x6B1 the spark each side of a flip -- the step the turn makes -- by engine speed, by load and over the cells release 7 moves, the ECU's misfire counts that follow a flip, and the overrun's fuel cuts, those at a pedal still held (the load over 22) apart; and the ECU's misfire counts by cylinder at a steady open pedal at a light load (the flag clear a second and more, A6 22-48, 1,800 rpm and over: cylinder 4's price for its fuel there, refuted.md D21; under --flips every count with its engine speed and load) (refuted.md D19, D28; ecu/README.md, *The overrun's fuel cut*)
python tools/tipinscan.py FILE... [--slow]   # every full-throttle reopening after a lift: how long the ECU's torque (0x280 b7) takes to come back, the share of the first second missing, gear, rpm, the traction control's request, b4 - b1; on a -tel9 capture the lambda loop too -- how long it stayed closed into the pull and the controller's lowest value in it, LEAN at the controller's own 0.3 s and more at -10 % or under in that time (its seconds, not the loop's: release 16 holds it at nought with the loop still called closed): the controller carried lean from the lift, the fuel short with the torque byte right (28/12/2026: the hesitation felt at 4th to 5th on `146`) (refuted.md D29; D20, the load's cap)
python tools/revmatch.py CAPTURE... [--each] [--lang cs]   # how well the shifts were made, from the bus alone (*the maintainer*, 30/12/2026, the audit's A034 study): a gear is the engine speed a km/h held half a second (gears 2 to 5), a shift the stretch between two; at every downshift the engine speed a quarter second before the two lock against what the new gear wants at the road speed then, with its range, whether the accelerator was touched, how far the engine rose and how long it took -- CLEAN within 150 rpm, FAIR within 400, else LOW (the clutch pulled the engine up) or HIGH; the upshifts in a line, --each every one; it measures, nothing in the car acts on it; `aftercapture.py` runs it with every drive, and **what it says of his shifting is told him with the drive's reading**
python tools/liftscan.py CAPTURE... [--each] [--jobs N]   # every release of the pedal with the car moving (1/1/2027, S33, closed 2/1/2027; was `docs/proposals.md` F32): in gear the kick -- how far the engine falls under the gear's speed and swings back, rpm of the crank --, the ECU's net torque through nought and behind it, when half the deceleration is there, when the fuel is cut; into the clutch when it opens, how hard the play was met before it, the flare, the engine 0.8 s on, and how far over the new gear it stands as the clutch closes in an upshift; **from release 21 by the step of the dashpot's pace that stood**, each against the factory's -- **judged on the plan's releases alone, 3rd and 4th at 2,000-2,800 rpm, a light pedal, a second and a half (the audit's A037.2a)**, a release with the road speed's frames or the pace's record missing about it left out of it --; on `116`-`168` the kick 95 / 91 / 90 rpm in 3rd / 4th / 5th, on `169`-`171` × 0.79 at 1 and × 0.81 at 2; `aftercapture.py` runs it with every drive
python tools/readiness.py CAPTURE...   # the ECU's own tests in words (readiness, VCDS 100.1, the cell `C51D` on the ECU's frames; 28/12/2026): which of this ECU's five -- the converter's, the tank's venting's, the secondary air's, the probes', the probes' heaters' -- stood open at the capture's start, each with the second it closed, and which are left at its end; a write or a clearing opens them all (`6D`); the one table of names `catscan.py`, `ecuframe.py --faults`, `ecuclear.py` and the live page's header read
python tools/standready.py CAPTURE [--until S] [--lang cs]   # whether a drive's first long stand may begin (*the maintainer*, 28/12/2026: the oil's 90 °C kept, band 1 and the converter's test measured on the capture after a write), in one line, on a capture still being written: the oil (0x420) at 90 °C and over, the crank wheel's band 1 learnt (204.1 on the ECU's frames) with the second it was, the converter's test reported in the running trip (`catscan.py`'s reading) or the seconds it has had in its window, and the minutes driven; GO (exit 0) with all three, WAIT (1) naming what is missing, NOT ENOUGH (2) where the capture does not carry one or the engine is not running; **the report is the ECU's own bit (`C126` bit 7), the seconds the tool's reckoning of the engine's time in the test's window -- no number of them is a GO**; the oil once at 90 °C holds down to 88; `standready.Track`, the rule frame by frame, is the live page's too; --until S: the capture as it stood S seconds in (`146` at 785 s: WAIT on the oil, 87 °C, and the test, 51 s in its window) (plan.md, *The first stand of a drive*)
python tools/catscan.py FILE...   # the catalytic converter from the bus (28/12/2026, for P0422 after `146`; a capture with both probes on the ECU's frames): when each readiness test closed and which are open at the end; the rear probe's swing against the front's in windows of 4 s, at an idle and on the loop at a part load -- a working converter leaves the rear probe quiet --; each standing idle of three minutes and more with the minute the rear probe begins to follow the front (the converter out), and how long it stays so once the car is driven off; **the ECU's own test trip by trip** -- when it reported (bit 7 of `C126`, on the frames), the seconds the engine had spent in its window by then (1,720-3,200 rpm at a middle load, on the loop: some two minutes are wanted) and the rear probe's swing there, before and behind each long idle; **from release 16 the test's own figures beside it, 0x6B6's page 10** (046.3's amplitude figure against its limit of 115, the count of evaluations of 2,500, the modelled temperature, the running bit); --now: one line, on a capture still being written, whether the test has reported in the running trip (**after a write or a clearing a long idle waits for it**: plan.md, *The converter's test before a long idle*; at the car `standready.py` says it with the oil and band 1) (evidence.md, *Other*; ecu/README.md, *The converter's diagnosis*); `aftercapture.py` runs it on every capture with the ECU's frames, and `changecheck.py` keeps its figures drive by drive (`cat_...`, `catscan.series()`: a converter going as a trend before P0422)
python tools/enginemap.py FILE... [--counts]   # the whole range of a drive from the ECU's frames, not its warm stop alone (28/12/2026: the reading of 22/12 kept as a tool; refuted.md D21, *The whole range on the frame*): warm, by engine speed and load (A6), cylinders 1, 2, 3, 4 -- the seconds in each cell; the ECU's roughness with the fuel cut (the crank wheel's two halves: 1 and 4 over nought, 2 and 3 under, the pair's term) and under load (1 less 4, 3 less 2, a stroke's scatter); every misfire counted with the car moving, named by what the pedal did (within 1.2 s of its release, a light pedal, the engine drawn down in gear), --counts each with its engine speed, load, gear and fuel; the lambda controller on the loop by cell and the share of the time on it, the front probe at full throttle beside 032 at the capture's start and end; **what the engine needs of fuel over the image's, neither cell of 032 alone** (28/12/2026: the controller times the part-load cell, plus the idle cell at its share), at the standing idle and by the air off it, the venting valve shut and open and the oil's hot minutes apart, every warm stop's last minute, the two cells' steps -- one outside the range the code learns it in said aloud, --counts lists them all -- and the tank's litres; the knock sensor's four levels; the spark with the pedal released and open; `aftercapture.py` runs it, and `changecheck.py` keeps five of its figures (`map_d14`, `map_d32`, `map_lift_h`, `map_need_idle`, `map_need_part`: the last two with the valve shut in the oil's first hot half hour, none of a capture begun with the oil warm)
python tools/changecheck.py add FILE [--event-en .. --event-cs .. --until S --date D]; check NN [--expect KEY+@H KEY-@H KEY=@H --record CHANGE]; score; share014; regrade [NN...]; converter [NN...]; range [NN...]; swing [NN...]; render [--lang cs --out X]   # every capture against every one since 24/9, ~90 figures; regrade: the figures on canfuel's rule of the idle's grade alone read again, for the day that rule changes (24/12/2026, its 7.5); converter: the converter's figures alone read again the same way, for the day `catscan.py`'s rule changes; range: `enginemap.py`'s five (`map_...`) the same; swing: the slow swing's two (`hunt_...`), each stand read from where the engine is at its idle, clear of a touch of the accelerator (29/12/2026); on a capture with 0x6B0, 032, the lambda loop, the probes, 014.4 and the ECU's own misfires (misf_ecu) from the frame, with 0x6B1 003's air, plate and (from -tel4) spark, 055, 004 and the pulls' air a stroke where no VCDS log gave them -- each named in the row's src, and check says where a series changes its source; a session with no VCDS log is dated by the capture's host clock line (`canlog.host_clock()`), else --date (add refuses one with none)
python tools/displaylog.py fetch LINK --out DIR; add --time T --drv-health H --drv-min N [--drv-misf-idle M --drv-misf-all N --weak-by B --weak-cyl C --drv-retard R --drv-knocks K --adapt1 A --adapt2 A]; compare [--at DATE]   # the display's drive summaries from his photographs, and Adapt1 + Adapt2 beside the captures' two needs of fuel (to 2.1 --drv-misf, --drv-weak)
python tools/weakcontext.py --bus FILE...   # 6 s before to 4 s after every weak stroke, 3's and the others', less random moments; --strokes, --coupling, --split CH, --vcds (the logs SESSIONS lists, set and trimmed on the idle; on a capture without, the fields the ECU's frames carry), --spark (003's advance against engine speed), --phase (the strokes against the lambda loop's swing; on a capture without a VCDS log the frame's controller, every frame), --svg OUT [--lang cs]
python tools/swingscan.py shape LOG... | dose NN... [--pairs] | phase NN...   # the lambda loop's swing: its shape, weak strokes by its value (scenarios only), 2 and 3 apart by phase, state and load; dose and phase on a capture without a VCDS log from the ECU's frame 0x6B0
python tools/loadstep.py FILE... [--cycles] [--until S | --on FROM-TO ... | --ac]   # what an electrical load does to the warm idle, inside one stop: the radiator fan's cycles found on the bus (the torque asked, the injection, the fuel, the supply, the speed's dip; the coolant only confirms), and with it off and on the strokes' scatter about their forecast, the falls over 8 and 10 rpm, IdleHealth and the scatter by cylinder, their ratio with its error, the off after against the off before as the control; --cycles: every cycle, and the steps found that are not the fan's; --on: a load switched by hand, by the capture's seconds, ten seconds of it enough; --until: the end left off, other loads on there; --ac: the A/C's switchings, once the speed has settled. **Read after a repair of the ribbed belt's drive, the same loads on as before it**: a cure is the ratio at 1 (0.83 on `94`-`132`) and the scatter with the fan off down to what it was with it on; another load left on reads the same (evidence.md S1, *The electrical load*; docs/proposals.md A8)
python tools/probecyl.py FILE... [--windows MIN] [--bytes 1=V 2=V 3=V 4=V] [--dips] [--cold] [--write] | --fit   # the mixture by cylinder from the front probe (a capture with 0x6B0): the probe's ripple once an engine cycle, read against the mark's stroke count, as two contrasts inside the pairs -- 1 less 4, 2 less 3 -- in steps of the fuel factor, by the probe and less the idle's bytes (--bytes, else cylinder-fuel.csv by each stretch's own time, else 0x6B2; a stop or a piece with more than one set in it on none, and no row of the table), the rear probe as the control and the strokes' work beside it, and the same with the probe in its turn alone; **on a capture with 0x6B3 the ring beside it** -- the probe at every conversion: the same ripple at half the error, the cycle's harmonics 2-4, and by the probe's level the second harmonic against the first (the probe's bent curve, or a pair against the other); --windows: each stop in pieces; --dips: the probe after weak strokes (a lean dip 0.4 s on; at 10 ms on the ring, a hundred weak strokes or none); --cold: the cold standing stops too, never written; --write: the whole stops into docs/engine-health/probe-cylinders.csv; --fit: the gain and the engine's own part from that table, each stop left out in turn (evidence.md S1, *The mixture by cylinder, from the front probe*, *The probe at every conversion*)
python tools/probedrive.py FILE... [--recipe NAME] [--no-model]   # the same off the idle (a capture with 0x6B3): the front probe's ripple through a drive at 1,500-3,600 rpm on the lambda loop, the phase kept by the ECU's own cylinder counter; by engine speed and load beside what the maps feed there, and the engine's own part of 1 less 4 and 2 less 3 in steps of the fuel factor (refuted.md D21, *The mixture by cylinder off the idle*; docs/proposals.md C23); by hand, aftercapture.py does not run it
python tools/misfthreshold.py FILE... [--each]   # the roughness at which the ECU counts a misfire, from its own frame 0x6B0 (a capture with it): every evaluation caught, each cylinder's roughness in whole units (the high byte the code compares), whether a count followed it, warm and cold by engine speed and load (A6), the lowest unit counted; and what was not counted with detection off (evidence.md S3, *The threshold read on the car*)
python tools/loadaxis.py LOG [--air]   # a VCDS 006 log: the lambda gain maps' load A6 by window, D rebuilt from 006.4 and 006.3; --air: A6 against 003's air a revolution; a capture with both frames: the ECU's own A6 and D, and D's rebuild held to the CA92 it sends
python tools/altfactor.py LOG... [--image original.bin]   # (a capture with both frames in a log's place, the ECU's own A6) the ECU's cap on the load (014.2 at 99.5 % at full throttle), its altitude factor rebuilt, the air against the throttle model by angle; --direct: on a log with 006, the rebuild against 006.4 and 006.3, by stable minutes; --fit [--hold NAME]: the throttle model fitted to the logs' air as one angle curve (`m59img.py`'s `THROTTLE_REMAP`), drives held out read against it
python tools/idletwin.py ask [--curves K --under A,B,C,D,E,F --over .. --spark DEG --target RPM --swing RAMP/JUMP --fresh D --tooth D --cap D --older-fuel --burn X] | score [--write] | fit [--write] | measure CAPTURE... [--image NAME --write] | referee IMAGE [--quick]   # the twin of this car's warm idle: what a change of the ECU's rules would do to it, on an engine fitted to the captures, an hour of idling in some five seconds, no image needed; every answer says inside what this car has driven, outside it or never run, and how far the twin was off on the images already driven (docs/engine-health/idle-twin.json); its last two rows the ECU's own roughness of the twin's crank, by the listing's formula on the ECU's segments, and the evaluations 4 units over a cylinder's mean (27/12: `roughness()`, `read()`; ecu/README.md, *Misfire detection*, *The roughness itself*); score: each of them asked and set against the car, and one change at a time; referee: its rules against an image's own program on the same burns; a warm standing idle with the A/C off, nothing else (ecu/README.md, *An engine on its crank*)
python ecu/m59shift.py ORIGINAL IMAGE... [--factor reset learnt] [--from 6000 --to 4600 --lift 0.4 --moments 100 --jobs 4] [--each]   # an upshift at the desk at every moment of a second (28/12/2026, `docs/proposals.md`'s F21 done): the gate's upshift begun at a hundred moments 10 ms apart, the original beside, the altitude factor the throttle model reads at its reset value (115, what a write leaves) and learnt (124, the car's) -- the moments that end on the model's load in the meter's place (the air mass meter's own diagnosis, `C524` bit 4, for 2.3 s), the load then, and the longest cut to an old cap; some fifteen minutes of four processors for four images; the owner's images and side file, read only (ecu/README.md, *An upshift at every moment*)
python ecu/m59replay.py IMAGE CAPTURE --from S --to S [--lead 3 --settle 12] [--phases N --each] [--slow N --jobs 4] [--csv OUT]   # the ECU at the desk driven by a recording (28/12/2026, `docs/proposals.md`'s F11 done): a stretch of a -tel9 capture put on the board every 10 ms -- the engine and road speed, the air by the meter's curve, the plate, the throttle body's idle switch (0x280's flag), both probes, the intake air; the altitude factor and the adaptations held as the car had them -- and the desk's own frames set beside the car's nearest in time: the inputs (how well the recording stands on the board) and the answers, the load, the cap, the spark and the lambda controller, each with its mean difference, the mean of its size and the largest; any fault the desk files in the stretch named; --phases N: the stretch at N moments of the air mass meter's diagnosis, at how many the model's load took the meter's place; some four seconds of a processor for one of the car's; **true on `146` to 0.3 of the load, the cap's count, 1.6 deg of spark and 1.4 % of the controller at part load**; **--slow N: a lift in the stretch at N moments of the ECU's slow loop, whose verdict the lambda loop's closing is** -- when the loop closes behind the idle switch and opens behind the plate, the controller at the plate and its lowest, the car's first, and at how many moments the carry reached the pull, the controller at -10 % and under for 0.3 s and more behind the plate, its own seconds (`146`'s felt upshift: 3 of 40 on release 15, 6 on the original; an image that mends it is held to 0); the owner's image and side file, read only (ecu/README.md, *The ECU at the desk driven by a recording*)
python ecu/m59loop.py IMAGE [--seconds 30 --seed N --quick --quiet-burn --out ROWS.csv]   # an image's whole program holding this car's warm idle by itself, an engine on the emulator's crank, at the car's pace: some four seconds of the machine for one of idling; it and `idletwin.py referee` need the owner's side file beside IMAGE, as the gate does, and refuse by name without it
python tools/twinbeyond.py dabs CAPTURE... [--each] | fit CAPTURE... [--hold NN --write] | program CAPTURE --image IMAGE   # the twin's engine past the warm idle (28/12/2026, `docs/proposals.md`'s F14): every standing dab at the pedal on a -tel9 capture, the engine given the car's air and spark and left to turn beside it; three figures fitted into docs/engine-health/twin-beyond.json; an image's whole program through the same dabs, how it comes back to its idle -- one image beside another on the same dab, warm and standing, under some 50 rpm nothing; the idle's own figures stay idletwin.py's; `program` needs the owner's image and side file, as the gate does (ecu/README.md, *The engine past the warm idle*)
python tools/vcds_log.py --faults FILE
python tools/injscope.py cal --volts V | capture --label X --out-dir D | read FILE...   # the LHT00SU1 under sigrok (6r), Windows
python tools/torquesim.py FILE --start S --out X.html   # 0x601's Torque, Power and Pedal, the old gate against the rule's tuning model, a page to play; --summary, every knob an option
# also in tools/, each saying what it does in its docstring and --help: cutscan.py (an injector cut read; read_vcds, align), pairscan.py (1/4 or 2/3 from the crank wheel's halves), scatterscan.py, dipcontext.py, s3align.py (014 against the dips), fuelratio.py, idleadvance.py, oilwatch.py, coastscan.py (canfuel's)
```
