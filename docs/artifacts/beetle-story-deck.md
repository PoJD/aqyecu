# Spec — the presentation: debugging a 26-year-old Beetle with an AI on the team

**Status: approved to build after the ECU document** (*the owner*,
19/12/2026, "Super"); the language and the length still his to decide
before the deck is made. This file stays the source the deck is built
from, and every change to the deck starts here.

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
- **Language** (*for the approval*): **slides in English** — the
  audience reads code, and Chapter 5 is the English document — **with
  the speaker notes in Czech**, since the talk is given in Czech.
  Either can be switched whole.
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
| 11/2026 | *reconstructed*: which cylinder is it, stroke by stroke? | every stroke named from the frames' timing; cylinder 3 | `open.md`, *Naming the cylinder* |
| 11–12/2026 | "send me the table every minute" (asked again and again) | `minutetable.py`, the table on his phone at the car | `CLAUDE.md`, *Sessions at the car* |
| 14/12 night | "can the ECU give 3 more fuel, instead of hours at the intake for an uncertain answer?" | **the factory's per-cylinder fuel factor**, the factory mask feeding cylinders 1 and 4; six images in two days | `plan.md` at canfuel's `75e27cd`; `ecu/README.md` |
| 15/12 | an independent auditor (Codex) on every reading | eleven reviews, every finding answered on data | `docs/audit/`, `audit-responses.md` |
| 17/12 | "the pulls felt weaker above 5,000 rpm — has the throttle model's fit taken fuel away under load?" | no: it gave the pulls their true load, and the spark map is later there | `ecu/README.md`, *Full throttle on the fitted model* |
| 17/12 night | "this car on this petrol is the yardstick, not the original map — no knock anywhere" | the knock read cell by cell; the top capped; `wot3`, then `wot4` | `open.md`, *Where it stands* |
| 18/12 | can the ECU itself send what VCDS shows, in a frame? — "build it as a recipe" | 404 bytes of MCS-96 code, the frame 0x6B0 | `ecu/README.md`, *The ECU's own figures on the bus* |
| 18/12 night | "the frames come with the ignition on only, not with the engine running — find out why and propose a fix" | two programs, not one; the dispatcher's jump; fixed the next night | `ecu/README.md`, *The fix* |

**Attribution, for the approval**: the owner recalls the per-cylinder
factor as Claude's discovery. The record (canfuel's `75e27cd`, 14/12)
says **an independent review found the table and Claude read it again
byte by byte**, placing the mask's bits in firing order — so the factory
mask `05` is cylinders 1 and 4. The deck tells it so, as "two AIs
checking each other", unless he remembers it otherwise.

## Outline — about 30 minutes

Times are speaking times; the notes carry them. 32 slides in the talk,
the appendix after the closing slide.

### Opening — 1.5 min
1. **Cover** — the car, full-bleed; the title (draft): *One cylinder,
   91 recordings, 404 bytes — debugging a 2000 VW Beetle with an AI*
   (the count of recordings as it stands at the build).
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
   idle stayed". Generated from `vehicle-history.md`.
5. **We even looked inside** — borescope photos of cylinder 3
   (`docs/engine-health/photos/`), a line on what they did not show.

### 2 · Instruments first — 4 min
6. **Treat the car as a system you cannot SSH into** — the bus, the
   USBtin capture, VCDS, the converter, the display: one diagram.
7. **Our own instrument, built with the AI** — the converter: a pure C
   core tested against real recordings on a PC, a PIC18 board designed
   in KiCad, a printed box; photos of the board and of it in the vent;
   the firmware's versions to 3.0.
8. **The display** — the MFD's pages with the converter's rows; a
   photograph of page 7 after a drive.
9. **The idle as a number** — IdleHealth, and every stroke named to its
   cylinder from the frames' timing (`cylinders-share.svg`): cylinder 3
   gives 8–12 % less, and swells to 20–27 %.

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
13. **Two AIs** — Claude maintains, Codex audits: eleven reviews, every
    finding accepted or disputed with data, disagreement kept and the
    owner deciding. One finding and its answer on the slide.
14. **The ECU starts talking** — since 19/12 the ECU streams its own
    figures (0x6B0) every 10 ms: the procedures turn round, VCDS only
    for what the frame and the display lack (*the owner*, 19/12/2026);
    and what comes next, if it is in the record by the build: no
    recording needing VCDS at all, the OBD socket kept for writes.

### 4 · The prompts that mattered — 4 min
15–18. **Prompt cards**, five to seven from the table above, one or
    two a slide, ending on the per-cylinder fuel factor as the bridge
    into the ECU.

### 5 · Chapter: inside the ECU — 8 min
The document `ecu-changes.md` as a chapter; each slide one of its
figures and the core of its snippet.
19. **The ECU in one picture, and how a change is made safely** (F1, F2).
20. **The idle's spark** (F3).
21. **The main spark map: where we added, where we took away** (F4).
22. **The full-throttle line and the knock** (F5, F6).
23. **Fuel by cylinder — the factory's own correction, turned to 3
    and 4** (F7, F8).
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
    nothing to the car without his word.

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
    question; the image in the ECU; what comes in spring.

### Appendix (after the closing slide; in the PDF, not in the talk)
- **A · The ECU document** — every section of `ecu-changes.md` on its
  own slide or two, with its full snippet; the last slide the
  document's link.
- **B · Every repair, dated** — from `vehicle-history.md`, two or three
  slides.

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

1. After `ecu-changes.md` is built (its figures are reused).
2. The numbers for slides 4, 11, 12, 31 printed by commands at build
   time (full clones of the repositories, not the session's shallow
   ones) and kept in the build's notes, never typed.
3. The deck made from the Slides type: the index, the shared styles,
   the slides three at a time; photos uploaded as the deck's assets.
4. Looked at slide by slide; the link handed over; the PDF from Share ›
   Export by the owner.

## Decisions for the approval

- The language: English slides with Czech notes, or all Czech.
- The title.
- The attribution of the per-cylinder factor (above).
- The length: 32 slides in 30 minutes is a slide a minute; cutting
  slides 8 and 25 gives breathing room.

## Revisions

- 19/12/2026 — first proposal; approved the same day.
