# Spec — the presentation: debugging a 26-year-old Beetle with an AI on the team

**Status: approved to build, every decision taken** (*the owner*,
19/12/2026: "Super", then the language, the title, the length and the
attribution below). This file stays the source the deck is built from,
and every change to the deck starts here.

## What it is

**A private claude.ai deck for a talk of about 30 minutes to colleagues
in IT who are keen on technology**: the whole story of the car's repair,
told for what it shows about **an AI as an engineering partner** —
diagnosing a fault nobody on the forums solved, building instruments,
reading and changing an ECU's code. Parts swapped are told in a line
each; the time goes to the AI's part.

- **What the audience should leave with**: that the method that
  debugs software — observability, reproducible data, a hypothesis
  written down before the test, review by a second party — works on a
  car when an AI does the tireless part, and that a human still decides
  every change that reaches the car.
- **Tone**: a story with real data, honest about what the AI got wrong;
  no hype words. The car's open question (cylinder 3) is told as open.
- **Chapter 5 is the ECU document** (`ecu-changes.md`) printed as a
  chapter of its own (*the owner*, 19/12/2026: "for an IT audience the
  most interesting part"), its figures and code condensed to one slide
  a section; the document whole sits in Appendix A.

## Format and delivery

- **The Slides artifact type** (16:9), private. It shows on any computer
  or phone through its link, and **Share › Export makes the PDF** (and
  PowerPoint) — the PDF the owner asked for, one click on his side.
- **Speaker notes on every slide**: what to say, in about the slide's
  time, and the one number to remember.
- **Language** (*the owner*, 19/12/2026): **everything in English**, the
  slides and the speaker notes alike — the audience reads code, and
  Chapter 5 is the English document. What was said or printed in Czech
  (his prompts, the minute table, "konec") is given in English.
- **Look** (*a decision, unless a design system of his is marked
  default*): dark slides for the story, light ones for figures and code;
  the Beetle's blue as the accent, orange for "less" in the figures;
  Space Grotesk for headings, Inter for text, JetBrains Mono for code.
  Photos full-bleed with a scrim behind their caption.
- **Footer of the last slide**: "Built from aqyecu `docs/artifacts/
  beetle-story-deck.md` at `<commit>`."

## Privacy

The repository is public; the deck is private and goes to colleagues by
the owner's hand. **In the deck**: no VIN, no number plate (cropped or
blurred), no address, no faces but those he picks; photos without
EXIF, 1,600 px at most. **In this file**: no link to an album, nothing
that identifies the car or the owner.

## Prompt cards — the owner's words that turned the work

A recurring slide form: **the prompt** (large, in quotes, dated) → **what
the AI did** (two lines) → **what came of it** (one figure or photo).

- **Quoted** where the repository records his words (translated from
  Czech when they were written down; the record named in the notes);
  **marked "reconstructed"** where only the gist is recorded. Never a
  prompt invented to fit a slide.
- Candidates, from the record (the build picks five to seven):

| date | prompt (as recorded, or the gist) | what followed | record |
| --- | --- | --- | --- |
| 8/2026 | *reconstructed*: a fuel-consumption display for the car's MFD, from the CAN bus | the converter: firmware, board, display file | canfuel's first commits |
| 11/2026 | *reconstructed*: which cylinder is it, stroke by stroke? | a stroke count that does not slip (engine speed integrated, the wheel's error out); cylinder 3 | `open.md`, *The count that does not slip* |
| 11–12/2026 | "send me the table every minute" (asked again and again) | `minutetable.py`, the table on his phone at the car | `CLAUDE.md`, *Sessions at the car* |
| 14/12 night | *reconstructed* (the owner's recollection, 19/12/2026; asked of **ChatGPT Astra**): "Can you think of any other way to help the idle? Isn't there some hack or workaround — that we try running richer today, or somehow hack the ECU and send just cylinder three more fuel?" | **ChatGPT Astra found the factory's per-cylinder fuel factor**; Claude read it again byte by byte, placed the mask's bits in firing order (the factory's `05` feeds 1 and 4) and built `fuel3` the same night; six images in two days | canfuel's `75e27cd`; `ecu/README.md` |
| 15/12 | an independent auditor on every reading | eleven reviews, every finding answered on data | `docs/audit/`, `audit-responses.md` |
| 17/12 | "the pulls felt weaker above 5,000 rpm — has the throttle model's fit taken fuel away under load?" | no: it gave the pulls their true load, and the spark map is later there | `ecu/README.md`, *Full throttle on the fitted model* |
| 17/12 night | "this car on this petrol is the yardstick, not the original map — no knock anywhere" | the knock read cell by cell; the top capped; `wot3`, then `wot4` | `open.md`, *Where it stands* |
| 18/12 | can the ECU itself send what VCDS shows, in a frame? — "build it as a recipe" | 404 bytes of MCS-96 code, the frame 0x6B0 | `ecu/README.md`, *The ECU's own figures on the bus* |
| 18/12 night | "the frames come with the ignition on only, not with the engine running — find out why and propose a fix" | two programs, not one; the dispatcher's jump; fixed the next night | `ecu/README.md`, *The fix* |
| 19/12 | *gist*: can a further change to the ECU end the need for VCDS in recordings altogether — the fault memory read too, VCDS kept for writes, the OBD socket for changes, not reading | proposal C8: a second frame, 0x6B1, eight pages | `docs/proposals.md`, C8 (`a2d1c7f`) |

**Attribution** (*the owner*, 19/12/2026): he put the question above to
**ChatGPT Astra**, which found the per-cylinder factor; Claude read it
again byte by byte and placed the mask's bits in firing order, so the
factory mask `05` is cylinders 1 and 4 (canfuel's `75e27cd`). The deck
tells it so, **naming the model**, as two AIs checking each other.

## Which model did what — generated, not remembered

The owner asked that the deck say which Claude model did which part
(19/12/2026). **It is read from the record, never from memory**: every
commit across the five repositories carries a `Co-Authored-By` trailer
naming the model its session was configured with. The build counts
the commits by model, by week and by what they touched (`ecu/`, the
firmware, the engine-health documents, the tools, the board, the
display, the headliner) and draws it as one strip; the prompt cards and
Chapter 5's slides each carry the model of the commits behind them.
Limits, said on the slide: the trailer names the configured model, not
a turn a fallback served; a few dozen commits carry none (the laptop's
early sessions, the owner's own). **No model is named in this file**:
the names live in the deck and in the commits' trailers.

## Outline — about 30 minutes

Times are speaking times; the notes carry them. 36 slides in the talk (6a, 8a, 8b and 19a added; more than 30 minutes is
fine, the owner skips slides by the time, 19/12/2026),
the appendix after the closing slide.

### Opening — 1.5 min
1. **Cover** — the engine with its intake off, full-bleed (no photo
   of the whole car without its plate); the title: *One cylinder, 90
   recordings, 404 bytes — debugging a 2000 VW Beetle with an AI* (the
   count of recordings as it stands at the build: 90 fixtures).
2. **The complaint** — the idle dip in one picture (`dip-profile.svg`):
   every few seconds the engine stumbles; forum threads about this
   engine end unresolved.

### 1 · The classic way — 3 min
3. **The car** — New Beetle 2.0 AQY, Bosch Motronic M5.9.2 from 2000,
   bought 2017, remapped 2018; the symptoms in two lines.
4. **Three months of parts** — text only, four columns September to
   December: the catalytic converter (found burnt through — the one
   hard fact), plugs and leads three times, injectors, fuel filter, MAF,
   valve cover and breather, gaskets, hoses, both lambda probes, purge
   valve, earth points, timing belt, water pump, alternator … "and the
   idle stayed". Generated from `vehicle-history.md`. **Each item marked
   by who did it** (*the owner*, 19/12/2026): a garage, the tuner or a
   specialist in orange, the owner himself in blue, by a marker's colour
   and shape and a legend — taken from `vehicle-history.md` and
   `idle-log.md`, where every job a garage did says so; a job with no
   name beside it is the owner's.
5. **We even looked inside** — borescope photos of cylinder 3
   (`docs/engine-health/photos/`), a line on what they did not show.

### 2 · Instruments first — 4 min
6. **Treat the car as a system you cannot SSH into** — the bus, the
   USBtin capture, VCDS, the converter, the display: one diagram.
6a. **It began with the heater** (*the owner*, 19/12/2026) — the heater
   replaced in July with the whole dashboard out (14–18/7,
   `vehicle-history.md`, *Heater replacement, dashboard dismantled*);
   while it was out he soldered taps for CAN-H, CAN-L, 12 V and earth
   onto the cluster's loom and ran them into a loom of his own, crimped,
   with a four-pin connector, up to the vent where the converter sits
   today; the only aim then, to see the fuel consumption. Four
   photographs from the album: the dashboard out (16/7), a tap just
   soldered at the cluster (18/7), a terminal crimped and the loom at
   the vent (26/7).
7. **Our own instrument, built with the AI** — the converter: a pure C
   core tested against real recordings on a PC, a PIC18 board designed
   in KiCad, a printed box; photos of the board and of it in the vent;
   the firmware's versions to 3.0.
8. **The display** — the MFD's pages with the converter's rows; a
   photograph of page 7 after a drive.
8a. **Out of the factory, the ECU says nothing by cylinder**
   (*the owner*, 19/12/2026) — three cards: the bus (no byte names the
   cylinder, no figure for the idle's roughness, one speed a stroke
   unlabelled); VCDS (014 a total, 015/016 by cylinder not answered by
   this ECU, 202 and 020 by cylinder but a few readings a second, 020's
   label in the wrong order); inside the ECU (it works out each
   cylinder's roughness and counts each one's misfires, and shows none
   of it). Then **the principle**: what the car does not say, derived
   from what it does, each way kept until a better one agrees with it.
8b. **Which cylinder? Six answers, each checked by the next**
   (*the owner*, 19/12/2026) — a dated table, from `open.md`, *Naming
   the cylinder* and *The count that does not slip*: the injector cuts
   (10/10–9/11, standing idle); the strongest slot taken for 2 (the
   owner's rule, warm idle only, true through `75`); the count that does
   not slip, engine speed integrated into crank angle and carried
   through a whole drive (12/11, Fable 5.2); VCDS 202 binding the names
   (17/12); the camshaft's mark, 20.1 ms against 19.2 after cylinder 4's
   stroke (17/12, at the owner's question; right in all 297 named runs);
   the ECU's own counter in 0x6B0, 99 % (19/12). Closing line: the mark
   agreed with every one, and replaced them on 18/12.
9. **Roughness: ours first, the ECU's later** (*the owner*, 19/12/2026:
   the same story as the names) — 11/9 the dips are the misfires;
   21/9 IdleHealth, on the display from 24/9; 12/11 by cylinder from the
   crank's speed (`cylinders-share.svg`: cylinder 3 gave 8–12 % less,
   swelling to 20–27 %); 17/12 VCDS 202 agrees, 2 the calmest; 19/12
   0x6B0 sends 202 every 10 ms.

### 3 · The debugging loop — 5 min
10. **A session at the car** — the laptop runs the capture, VCDS by
    automation (read-only clicks, an allow-list) and the minute table,
    sent to his phone every minute while he drives; "konec" and the
    recordings are on GitHub before he parks. *A real minute table*,
    rendered from `91` by `minutetable.py`.
11. **Nearly a hundred recordings** — every drive a fixture, the raw
    capture in a release with its SHA-256, a summary per fixture; every
    capture against every capture since 24/9, about 60 figures
    (`captures.svg`).
12. **A prediction before every change** — `plan.md`'s `--expect`
    written before the write, the drive read on it; `refuted.md` never
    deleted (its count generated). One example end to end: `fuel3`'s
    prediction and its result.
13. **The team: two Claude models, one auditor, one human** — which
    Claude model did which part, week by week, from the commits'
    trailers (*Which model did what*); the auditor on ChatGPT: eleven
    reviews, every finding accepted or disputed with data,
    disagreement kept and the owner deciding; one finding and its
    answer.
14. **The ECU starts talking** — since 19/12 the ECU streams its own
    figures (0x6B0) every 10 ms, and beside it the second frame (0x6B1,
    `tel3`) with the air, the spark, the idle regulator, the knock
    sensors and the fault memory: no recording needs VCDS, which is
    kept for writes, and the OBD socket for changes. **`wot4` and
    `tel3` are told as in the ECU and working** (*the owner*,
    19/12/2026: "count that this map is already in the car and
    everything works; we tune it on the car this weekend").

### 4 · The prompts that mattered — 4 min
15–18. **Prompt cards**, five to seven from the table above, one or
    two a slide, ending on the per-cylinder fuel factor as the bridge
    into the ECU.

### 5 · Chapter: inside the ECU — 8 min
The document `ecu-changes.md` as a chapter; each slide one of its
figures and the core of its snippet. **The spark map is `wot4`'s, as
the image in the ECU** (*the owner*, 19/12/2026: it will be written
before the talk); `wot3` is one step of its history.
19. **The ECU in one picture, and how a change is made safely** (F1, F2).
19a. **The black cable: one wire to pin 43** (*the owner*, 19/12/2026) —
    how a write gets in: pin 43 at +12 V at power-up starts the write
    session; the spare KKL cable (FTDI) bridged 16 to 13 inside its plug
    on 11/12, labelled "PIN 43 — FLASH ONLY"; three of his photographs
    of that evening (the cable, the plug's numbered contacts, the
    bridge); the owner made it, Claude Opus 5.5 wrote the procedure
    (`ecu/README.md`, *The procedure*).
20. **The idle's spark** (F3).
21. **The main spark map: where we added, where we took away** (F4).
22. **The full-throttle line and the knock** (F5, F6).
23. **Fuel by cylinder — the factory's own correction, turned to 3
    and 4** (F7, F8). The factory's mask `05` gives 1 and 4 its map's
    factor — up to 130 / 128 (+1.6 %) in the 800 and 1,000 rpm rows, up
    to 133 elsewhere — and 3 and 2 none (1.0); the image in the ECU gives
    3 and 4 134 / 128 (+4.7 %) in those two rows, 16 of the map's 48
    cells, and 1 and 2 none (`ecu/m59img.py`, `fuel34b`). Never "1 and 2
    at the factory's 1.0": the factory's 1 had a factor.
24. **The lambda ramp** — measured, against the factory's (F9).
25. **The throttle model and the misfire gate** (F11, F12).
26. **The hook: 404 + 376 bytes of our own code** — the program's flow
    (F13), the frame (F14), real MCS-96 beside Java.
27. **The whole program on one screen** — the overall pseudocode,
    calls only.

### 6 · What we learnt — 2.5 min
28. **Where the AI was wrong, and what caught it** — the tables' axes
    read one place off (an idle prediction missed by 6° until a
    measurement settled it); the "main loop" that was the loop before
    the start; parts swapped on forum lore; the hypotheses in
    `refuted.md`. What caught each: a measurement, a test, the auditor.
29. **The rules that keep an AI honest** — datasheets only for parts;
    real logs never edited; a number printed by a command is generated,
    never typed; a prediction before each change; one repository as the
    lab notebook and `CLAUDE.md` as the team's memory; the human writes
    nothing to the car without his word; and, spanning two tiles, the
    principle of 8a — what the car does not say, we derive.

### 7 · A side quest: the headliner — 1.5 min
30. **The headliner** — a generated scene (five passes to the approved
    one), its signs, plate and clock face typeset by a script that
    rejects any font losing Czech diacritics, a 144 × 155 cm print on
    fabric; before and after (`headliner/photos/`).

### Close — 1 min
31. **By the numbers** — days since the first commit, commits across
    the five repositories, recordings, VCDS logs, ECU writes, tools,
    hypotheses refuted: **every number generated at build time**.
32. **Where it stands, and questions** — cylinder 3 still the open
    question; the image in the ECU, `wot4` with `tel3`, tuned on the
    car the weekend of 19–20/12; what comes in spring.

### Appendix (after the closing slide; in the PDF, not in the talk)
- **A · The ECU document** — every section of `ecu-changes.md` on its
  own slide or two, with its full snippet; the last slide the
  document's link. The document is rebuilt with the deck, `wot4` as
  the image in the ECU, so the two agree.
- **B · Every repair, dated** — from `vehicle-history.md`, two or three
  slides, a column *by* naming who did each (garage, tuner, specialist
  or owner), tinted as on slide 4.

## Pictures

| source | for | rule |
| --- | --- | --- |
| `docs/engine-health/*.svg` (`dip-profile`, `cylinders-share`, `captures`, `idlehealth-parts`, `weak-stroke-context`) | slides 2, 9, 11 | as they are, or redrawn in the deck's palette |
| `docs/engine-health/photos/` | 5, 7, 28 | already cropped for the public repository |
| the owner's photo album (private artifact *New Beetle Photo Album*) | 1, 6–8, 10, 32 | picked by date against `idle-log.md`: the car, the engine bay, the board in the vent, the laptop and USBtin at the car, the OBD cable at a write; EXIF stripped, plates out |
| the display's album | 8 | page 7 after a drive |
| kicad's `canfuel/docs/*.svg` | 7 | the assembly drawing |
| `headliner/photos/`, `headliner/output/headliner_preview.png` | 30 | before / after |
| `ecu-changes.md`'s figures | 19–27, appendix A | the same files as the document's |
| `minutetable.py` on `91` | 10 | rendered as a picture of the terminal |

## How it is built

1. `ecu-changes.md` rebuilt first, `wot4` as the image in the ECU
   (its figures are reused).
2. The numbers for slides 4, 11, 12, 13, 31 printed by commands at build
   time (full clones of the repositories, not the session's shallow
   ones) and kept in the build's notes, never typed.
3. The deck made from the Slides type: the index, the shared styles,
   the slides three at a time; photos uploaded as the deck's assets.
4. Looked at slide by slide; the link handed over; the PDF from Share ›
   Export by the owner.

## Decisions (*the owner*, 19/12/2026)

- The language: English slides; the speaker notes English too (the
  owner, later the same day: everything in English).
- The repairs: who did each, a garage or the owner, shown in colour.
- The title: the draft on slide 1, its count generated at the build.
- The attribution: ChatGPT Astra found the per-cylinder factor, Claude
  verified and built on it; the model named.
- The length: 32 slides, 25–30 minutes, nothing cut.
- The spark map: `wot4` as the image in the ECU.
- Which Claude model did what: on the deck, from the commits' trailers.
- `wot4` and `tel3` as the image in the ECU, written and working; the
  auditor named as ChatGPT Astra.

## Revisions

- 19/12/2026 — first proposal; approved the same day.
- 19/12/2026 — the owner's decisions: language, title, length, the
  fuel factor credited to ChatGPT Astra with his reconstructed prompt,
  `wot4` as the map, the Claude models' parts from the record; slide 13
  the team, slide 14 with proposal C8.
- 19/12/2026 — C8 taken as the next step: slide 14 and slide 32 tell it
  as being built, or as written if it is by the build.
- 19/12/2026 — the owner: `wot4` and `tel3` in the ECU and working
  (slides 14, 32); built — the cover the engine with its intake off,
  the title's count 90 (the fixtures at the build), the figures from
  `…-wot4-tel3` itself (`059be42`).
- 19/12/2026 — the owner: the speaker notes in English too, and the
  repair lists (slide 4, appendix B) coloured by who did each, a garage
  or he himself.
- 19/12/2026 — the owner: the lambda probes' plugs (25–26/11) were
  missing from the repairs; added, with every other repair of
  `vehicle-history.md` the lists had left out (the regulator's vacuum
  hose, the heat shields' clips, the earth points, the light switch's
  clean); appendix B on three slides.
- 19/12/2026 — the owner: the making of the black cable, with a photo;
  slide 19a, three photographs of 11/12, 33 slides in the talk.
- 19/12/2026 — the owner: how the cylinders were named, told as a story
  (the cuts, the strongest slot at idle, the count through a whole
  drive, 202, the camshaft's mark) with a slide on what the factory ECU
  does not say, the same for the roughness, and the principle stated:
  slides 8a and 8b, slide 9 rewritten, a tile on slide 29; the prompt
  card of 11/2026 corrected (the frames' timing named the cylinders
  from 17/12, not 12/11); 35 slides in the talk.
- 19/12/2026 — the owner: slide 6a, the dashboard out for the heater in
  July and the loom of CAN, 12 V and earth it gave him, with two album
  photographs; the Astra card and slide 23 corrected (the factory's
  factor fed 1 and 4, so 1 was not at 1.0 before); longer than 30
  minutes is fine; 36 slides in the talk.
- 19/12/2026 — the owner: slide 6a's wire was soldered, not burnt (a
  typo, *připájený*); the photograph replaced by the tap just soldered,
  and the crimping and the loom at the vent added.
