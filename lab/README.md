# lab — neural networks on the recordings

*The owner's*, 25/12/2026: machine learning tried on this car's recordings and
its simulator, **for the learning of it more than for what it gives**
(`docs/proposals.md`, F15, has what could follow). The idle's twin and its
regression stay what they are (`ecu/README.md`, *An engine on its crank*);
nothing here is needed by a tool, the desk or the gate.

**The rules of this directory**

- `numpy` is its dependency and no other directory's. Every test here skips
  without `numpy`; CI installs it for this directory only.
- **PyTorch is the teaching's alone** (`teach.py`, steps 3 to 5). What *runs*
  a taught model is `numpy` (`gru.py`, `engine.py`, `crank.py`, `desk.py`, `burn.py`, `calm.py`), so
  a simulator and CI need no PyTorch; the tests that hold `numpy`'s arithmetic
  to PyTorch's skip without it. Its processor build installs with `pip install torch --index-url
  https://download.pytorch.org/whl/cpu` (223 MB), into an environment of its
  own outside the repository.
- **Only code, small weights and scores are committed.** The tables made of
  the captures and anything a training leaves are kept outside the
  repository (`LAB_TABLES`, else the system's temporary directory) and made
  again in a minute.
- A network's weights are kept in a file `numpy` reads (JSON here), so that
  what uses one needs no more than what learnt it.

```
python lab/tables.py 126                    # a capture as a table: its rows, its columns
python lab/net.py                           # the network's own check
python lab/airnet.py fit --starts 6         # learn the air, score it beside three regressions
python lab/airnet.py ask --plate 12 --rpm 2500 --intake 20
python lab/airnet.py rows                   # every capture's rows through each filter, and who gave any
python lab/airnet.py held                   # the kept network and its rivals capture by capture
python lab/airnet.py held --lines           # beside a map read between its points, as the ECU reads its own
python lab/series.py 132                    # a capture as series: a row for every pass, the lost ones filled
python lab/gru.py                           # a memory cell set by hand: it keeps a number until told to write
python lab/engine.py score                  # the engine with a memory and its rivals, 30 s free runs
python lab/engine.py run 134 --at 333       # one free run beside the car
python lab/engine.py nudge                  # what it says of a spark nobody answered
python lab/teach.py --write                 # the teaching (PyTorch), a quarter of an hour
python lab/crank.py lacks                   # what the written law lacks, read straight off the recordings
python lab/crank.py score                   # the written law with its learnt part beside step 3's cell
python lab/crank.py nudge                   # a spark nobody answered, asked of it
python lab/crank.py touch                   # 134's touches of the accelerator, the car's and the models'
python lab/crank.py burn                    # what its network learnt
python lab/teach.py --crank --write         # its teaching, six minutes
python lab/desk.py touch IMAGE 134 --quick  # the same touches played to an image's own program (the owner's file)
python lab/desk.py idle IMAGE               # the idle that program holds on it
python lab/strokes.py all                   # every warm standing half turn of the captures with what the ECU said round it
python lab/burn.py inside                   # what moves inside a stop, read with no network
python lab/burn.py score                    # the burn's network on captures it never saw
python lab/burn.py learnt                   # what it says of the mixture, a cylinder's fuel, the idle's settings
python lab/burn.py ask --mixture 0.3        # the same half turns, a condition other
python lab/teach.py --burn --write          # its teaching, 35 networks, eighteen minutes
python lab/calm.py --write                  # a calmer idle looked for: the twin with the burn's scatter by a line in the controller (--network: by the network, as to 28/12)
python lab/calm.py --probe                  # the front probe as the stops hold it
python lab/lm.py idle [score]               # a small language model on the idle's half turns: the likelihood, and what it idles by itself
python lab/lm.py idle draw 146 --at 3200    # the car's next 64 half turns and the model's
python lab/lm.py text [--say "The idle " --seed 2 --warmth 0.8 --length 300]   # the same on the repository's text, beside the counted rivals; --say goes on from the words given
python lab/teach.py --lm idle --write       # its teaching, six minutes, and its score, ten; --lm text: the text's
python lab/road.py                          # the engine's torque in gear off the car's own acceleration
python lab/road.py --spark                  # what a degree of spark would seem to be worth there, and why it is not
python lab/pulls.py [CAPTURE...] [--fuel]   # the drive in half seconds from `90` on: its pulls, what each cylinder was fed at full throttle
python lab/pull.py teach | curve | weigh CAPTURE... | go CAPTURE   # the torque at full throttle learnt on the road, a pull let go on it
python lab/slope.py PHONE_DIR... --captures NN... [--each]   # the road's slope under a pull from a phone's GPS and barometer, and the pulls weighed with it; the recording is the owner's, in no repository
python lab/coast.py PHONE_DIR --capture NN [--air C --hpa P]   # the car's drag from coast-downs driven both ways over one stretch with the phone beside them, the wind and the slope fitted; and the full throttle beside the phone by the road
python lab/knock.py rows | teach             # the knock at full throttle as a rate: the seconds and knocks there are, the models
python lab/knock.py limit [--intake C...]   # the spark at his limit through a pull, each cylinder's own limit beside it
python lab/knock.py ask --rpm 5000 --spark 22 --intake 15   # the knocks a 10 s there and the retard they are, and whether the rows hold it
python lab/knock.py weigh 146               # a drive's pulls beside the line: counted, foretold, the steps to the limit
python lab/knock.py fuel                    # the fuel's one step at full throttle on file, on the knocks and on the knock sensor's level
python lab/knock.py rough                   # the ECU's roughness by the knock control's retard
python lab/held.py drive [--write]          # step 7's two models on the captures held from them, by rules written first (lab/held-drive.json)
python lab/held.py all [--write]            # the kept models on captures recorded after their weights, by rules written first (lab/held.json)
python lab/held.py next [--write]           # the next round: the same weights on `143`-`146`, by the rules the first score left (lab/held-next.json)
python lab/third.py all [--write]           # the third round: every kept model on `147`-`164` (lab/held-third.json); freeze: the knock's rivals (lab/knock-rivals.json)
python lab/drive.py whole IMAGE 146 --write    # a recorded drive at the desk, the engine learnt, the foot alone given (the owner's image; lab/drive.json); run: one stretch
python lab/beside.py run BEFORE AFTER 166 --expect ".." --write   # a new image beside the one before it on that drive, with every image (the owner's; lab/beside.json); show: what is kept
python lab/beside.py again BEFORE AFTER "19 20 166 1/3+1"   # the bands its rule B3 named, their pieces on eight more draws of both images (`--draws`)
python lab/health.py due 170 --write           # with every tenth capture, by tools/aftercapture.py: the engine's air against the air learnt from it; table: ten by ten
python lab/causes.py [--write]               # the two other ways of teaching step 3's cell, scored (lab/causes.json); taught by `teach.py --also law | orders | again`
python lab/fourth.py knock | calm CAPTURE...   # the fourth round, on captures behind `164` alone; freeze: the knock's lines it asks (lab/knock-next.json)
python lab/held.py speed --developed        # the same reading of the four captures the models were developed on
python lab/held.py order                    # 142's order read link by link beside what was foretold for it
python lab/target.py 140 141 142 144 145 --target 1=-0.4 2=-0.2 3=-0.1    # the trim's target, asked of stops already driven (no network)
python lab/compress.py pass | reach | segments | gauge   # a relative compression on the overrun's fuel cut, asked of a synthetic crank (no network, no capture)
python lab/bus.py [CAPTURE...]              # every `_z1` capture from the car's own four frames: the drive in half seconds, the use
python lab/dyno.py images | retard | shift | slip | use   # the images beside each other on the road, where to shift, the clutch, the recorded use (no network)
python lab/light.py lam | dose | ask        # cylinder 4 at a light steady pedal by its fuel: the lambda there, its weak firings, 1 to 4 steps more asked of a small network
cd lab && for t in test_*.py; do python3 -m unittest ${t%.py}; done
```

## Step 1 — the recordings as tables (`tables.py`)

A network learns from rows of numbers, every row the same columns. **A row is
one pass of the ECU**: a 0x6B4 frame of a `…-tel9` image (release 10 on,
`117`–`135`) with what the other frames last said set beside it, each no older
than its own pace allows and NaN otherwise. Twenty-three columns: the engine
speed, the air, the plate, the spark, both probes, the lambda controller, the
load and its cap, the overrun's fuel cut, the intake air, the supply, the
coolant, the road speed, the gear (`tables.py`'s docstring has them with their
units). Nothing is filled in and nothing smoothed.

- **The nineteen captures make 1.41 million rows**, read in 48 s (*measured*
  25/12).
- **The adapter loses passes, and the table says where** (`lost`, by the
  frame's counter and the clock): standing, 1 to 7 % of the rows follow a lost
  pass; on a drive, 16 to 27 %, when the bus carries more. A model with a memory
  (F15's step 3) has to live with that: runs with no pass missing are a second
  long, runs with no more than three missing in a row several minutes
  (`runs()`).
- **0x280's engine speed is the same pass's**: it leaves 1 to 6 ms before the
  0x6B4 of its pass; a row whose 0x280 was lost has no speed (some 6 %).
- **Training and test are whole captures**, never rows drawn from one: two
  rows 10 ms apart are all but the same row.

## Step 2 — a network by hand (`net.py`), and the air it learnt (`airnet.py`)

`net.py` is the whole of a network in some sixty lines of arithmetic: layers of
weighted sums with a bend (`tanh`) between them, the error's slope by every
weight found by the chain rule from the answer back, and a step against the
slope. **Its slopes agree with the same slopes found by nudging each weight in
turn to 3 in 10¹¹** — the test of the method. Its docstring is the explanation.

`airnet.py` puts it on the plainest thing an engine does that no line
describes: **the air through the throttle in a steady state, by the plate, the
engine speed and the intake air.** Learnt from 9,990 steady rows of eleven
captures (`119`–`128`, `130`; the idle held to its share), held to 44,135 rows
of four captures no model saw: `129` with its full-throttle pulls, release
11's drive `132`, release 12's `134` and `135`. The miss, g/s rms and the
median in per cent (*measured* 25/12; the map with the intake air 27/12):

| | numbers | the idle | part throttle | open | all |
|---|---|---|---|---|---|
| a line | 4 | 1.90 · 68 % | 4.64 · 31 % | 45.8 · 83 % | 4.75 · **65 %** |
| a quadratic, ten terms | 10 | 0.40 · 13.1 % | 2.29 · 7.0 % | 5.47 · 5.5 % | 1.19 · **11.9 %** |
| a map, plate × engine speed | 105 cells | 0.21 · 3.9 % | 2.12 · 5.7 % | 2.87 · 3.6 % | 1.01 · **4.1 %** |
| a map with the intake air | 105 cells and a slope | 0.11 · 2.5 % | 2.12 · 4.8 % | 2.83 · 3.2 % | 0.99 · **2.7 %** |
| a map read between its points, with the intake air | 150 points and a slope | 0.10 · 2.2 % | 0.56 · 1.9 % | 1.89 · 2.4 % | 0.31 · **2.2 %** |
| **the network, 3-8-1** | **41** | 0.09 · 2.3 % | 0.37 · 2.0 % | 1.92 · 2.5 % | 0.25 · **2.3 %** |
| rows | | 34,813 | 9,001 | 321 | 44,135 |

- **Forty-one numbers, learnt in four seconds, miss by 2.3 %** where a map of
  the plate and the engine speed misses by 4.1 % with 105 cells and a
  regression written by hand by 12 %. Six starts from other random weights:
  2.2 to 2.6 %.
- **Against a map given the same three inputs it is 2.3 for 2.7 %** (27/12,
  the audit's A019.1: a map of two inputs beside a network of three does not
  say what the network's shape is worth). The ECU's own way is a map *and a
  correction*; with one slope by the intake air fitted beside the cells the
  map's idle goes from 3.9 to 2.5 %, the network's 2.3 and the floor 2.1.
  **At the idle what the network had over the map was its third input, not
  its shape**; over these cells it keeps a lead at part throttle, 2.0 for
  4.8 %, and in the tail (the worst tenth 5.1 % for 12.9) — which the next
  point takes back. `python lab/airnet.py held`
  has it capture by capture, each capture one voice: the idle 2.1 for 2.3 %
  (the lower on four of four), part throttle 2.2 for 4.8 (three of three),
  and **open is one capture's word**: 256 of the 321 open rows are `129`'s,
  and no other capture has a hundred.
- **Against a map read as the ECU reads its own it is a draw** (27/12;
  thought of when the new captures' score was in — *Held to captures they
  never saw*, below — and so no part of any rule written first). The cells
  above answer one value over a whole cell; the ECU reads a map between its
  breakpoints. The same breakpoints with a value at each, the line between
  them and the one slope by the intake air, fitted by least squares
  (`MapLines`: 150 points a row reaches) miss by 2.2 % where the network
  misses by 2.3, the idle 2.2 for 2.3, part throttle 1.9 for 2.0 — the lower
  median on three of the four captures. **What the network had over "a map"
  at part throttle was the cells' steps, not a shape a map cannot have.**
  What it keeps is its size, 41 numbers for 151, and that nobody chose its
  breakpoints. The slope comes out at −0.32 % of the air a °C: the gas law's
  own at 40 °C.
- **Fifteen captures could be learnt from and eleven were** (27/12, A019.1:
  `lab/air-net.json` named the fifteen): on `117`, `118`, `131` and `133` the
  engine never ran and none gave a row. **And the eleven are not alike**
  (`python lab/airnet.py rows`; the file keeps every capture's rows through
  each filter): of the 9,990, `120` gives 4,134, `126` and `127` ten and six
  — a standing idle fills its one cell of 150 and no more —, and the 507 open
  rows are four captures' (250 of them `128`'s).
- **It is at the floor of its inputs at the idle**: rows that are the same to
  all three inputs — one count of the plate, 20 rpm, 3 °C — differ by 2.1 %
  among themselves. What moves the idle's air beyond that is not in these
  three (*reasoned*: what the engine has to turn — the alternator, the fan).
- **More neurons buy nothing**: three (16 weights) 2.3 %, two layers of
  sixteen (353) 2.2 %. The bend was needed; its size was not. Six starts of
  each, every capture one voice (27/12): the 41 weights 2.2 to 2.5 %, the 353
  2.2 to 3.1 — no better, and less sure of itself from start to start.
- **The intake air is worth having**: without it the idle is missed by 5.8 to
  8.9 % (three starts).
- **What is asked is what is got**: with the miss counted in grams, not in
  per cent (the logarithm), three starts gave 2.3 to 3.6 % and the idle 2.4
  to 4.2 — an error in grams hardly sees 3 g/s beside 80.
- **It knows what it was shown, and says where that ends**: the rows learnt
  from have the intake air from 9 to 42 °C, and only 27 idle rows over 40;
  14,454 of the test's idle rows are hotter (`135`'s long stop). There the
  network is asked at the edge of its range and `Air.inside()` says so. Before
  that guard, and with the miss in grams, one start in five missed the hot
  idle by 8 %.
- **Where the rows are thin it guesses smoothly**: at 2,500 rpm it has the air
  rise from 21.6 g/s at 30° to 36.6 at 40° and stand at 38.7 from 50° — on 139
  rows between 30 and 40° and 34 beyond (*general*: two litres at 2,500 rpm
  draw some 40 g/s).

**What it is not**: the engine's air off a steady state — step 3 asked a
memory for what comes through while the manifold fills, and found next to
nothing (below); and not the ECU's own throttle model (`altfactor.py --fit`), which needs the owner's
image and answers another question, how the ECU's map stands against the
meter.

`lab/air-net.json` keeps the network: its weights, the range it was shown, the
captures it learnt from (and the four that gave no row), every capture's rows
through each filter, what it was held to, and the score above. `airnet.py
score` reads the four captures again and has to give the same.

## Step 3 — an engine with a memory (`series.py`, `gru.py`, `engine.py`, `teach.py`)

Step 2's network answers from what it is shown now. An engine's speed in the
next hundredth of a second depends on what it was doing: the same plate at
the same speed is one thing with the speed falling and another with it
climbing. **A network with a memory is called once a pass and hands itself a
row of numbers from one call to the next** — here thirty-two of them — and
learns by itself what to keep there.

- **`gru.py` is the cell**, the same arithmetic as `net.py`'s with three
  gates: how much of the memory to read, how much of it to keep, what to write.
  `python lab/gru.py` runs one set by hand, which holds a number until told to
  take a new one. It gives what PyTorch's own cell gives to 10⁻¹² (its test).
- **`series.py` makes the tables whole**: a memory cannot be called over a
  hole, and the adapter loses a pass in five on a drive. A series has a row
  for every pass, a lost one filled between its neighbours and marked — **fed,
  never scored** — and ends where more than eight are lost in a row. It also
  says when the engine's speed is the road's (`closed`: the two in a gear's
  ratio for 0.3 s): 88 to 96 % of a drive's moving passes. Eleven captures
  to learn from give 50 series and 917,399 passes (2.5 h); the four held out,
  19 series and 726,460 (2 h).
- **`engine.py` is the model**, and all of it runs on `numpy`. Each pass it is
  given what the ECU ordered (the spark, the lambda controller and whether
  its loop is closed, the overrun's fuel cut) and what the driver, the road
  and the weather force (the plate, the road speed, the coolant, the intake
  air, the supply); it answers **the air and the engine speed of the next
  pass**. The air is step 2's steady answer and what the memory adds to it.
  **The speed it is fed is its own last answer**, except where the driveline
  is closed and the road gives it. 4,578 weights, 78 kB.
- **`teach.py` is the teaching, and PyTorch's**: the error's slope by every
  weight through hundreds of calls in a row, which `net.py` did by hand for
  one. A quarter of an hour of four processors.

**How it is judged**: let go. 231 runs of 30 s from the four captures it never
saw (`129`, `132`, `134`, `135`), each shown the measured speed for a second
and then left with its own; the miss in per cent, its median and its 90th
percentile. The speed counts only where it is the engine's own (the driveline
open), by how long ago it was last given, apart at a calm standing idle and
anywhere else — a blip, an arrival at the idle, the clutch down on the move
(*lively*). *Measured* 25/12, the compressor off (`python lab/engine.py
score`):

| median · 90th percentile, % | air, moving | air, standing | calm, 0–1 s | calm, 1–5 s | calm, 5–30 s | lively, 0–1 s | lively, 1–5 s | lively, 5–30 s |
|---|---|---|---|---|---|---|---|---|
| nothing changes | 32.1 · 181 | 2.5 · 5.5 | 0.5 · 1.5 | 0.7 · 2.0 | 0.8 · 2.3 | 5.4 · 30.9 | 13.9 · 49.0 | 27.6 · 69.5 |
| a line | 6.2 · 22.2 | 3.7 · 8.9 | 0.7 · 1.8 | 1.7 · 5.1 | 3.0 · 7.2 | 5.2 · 22.2 | 11.7 · 30.0 | 15.8 · 62.6 |
| step 2's network, the measured speed | 2.5 · 6.2 | 2.3 · 5.2 | | | | | | |
| the cell, taught one pass ahead | 2.2 · 5.7 | 1.9 · 5.8 | 1.0 · 3.3 | 3.9 · 15.8 | 10.4 · 25.7 | 3.6 · 19.8 | 13.2 · 35.2 | 41.8 · 83.7 |
| the same cell as kept, its memory wiped every pass | 2.5 · 6.7 | 2.1 · 6.0 | 11.2 · 19.4 | 31.1 · 45.5 | 38.1 · 51.5 | 8.4 · 25.4 | 16.6 · 35.9 | 17.2 · 42.9 |
| **the cell, taught running free** (kept) | 2.5 · 6.4 | 2.0 · 6.0 | 0.7 · 2.2 | 0.9 · 3.1 | 0.9 · 2.9 | **3.8 · 11.7** | 12.0 · 23.0 | **11.0 · 30.3** |
| passes | 110,382 | 396,347 | 12,059 | 49,798 | 307,180 | 9,182 | 5,881 | 4,594 |

- **The four captures are what it was developed on, and one of them speaks
  for the lively columns** (27/12, the audit's A019.2; `python lab/held.py
  speed --developed`, step 4's passes). Every choice below was made with this
  table in view, so it is no blind score; and a run is not a measurement by
  itself — thirty seconds of one drive share its day. Capture by capture, of
  the lively passes after five seconds 1,955 are `134`'s, 489 `132`'s, and
  the other two captures have none: **on `134` the cell is 5.8 % off where
  "nothing changes" has 35; on `132` it is 23 % off where "nothing changes"
  has 15.** Between one and five seconds it has the lower median on all three
  captures that hold such passes. **On the six captures recorded after its
  weights** (*Held to captures they never saw*, below) the first five seconds
  repeat — 2.9 % for 5.1 and 6.4 for 29 —, the 11.0 % after five seconds does
  not (19.6 % on 3,575 passes, one capture's nearly all), and at release 13's
  hot idle the calm columns do not either: 6.2 and 8.3 % where this table has
  0.9.
- **Taught to be right one pass ahead, it is useless let go.** Shown the
  measured speed at every pass it learns "as before, nearly", right to 0.4 %
  — and left with its own answers it has walked 10 % off a calm idle in half
  a minute and 42 % off anywhere else, worse than a model that says nothing
  changes. It was never shown what its own mistakes look like. **Taught as it
  is used** — let go after half a second, the miss counted where it has added
  up, on windows of 3 s and then of 10 — it holds a calm idle within 0.9 % for
  the thirty seconds. This is the step's lesson, and it is why the judging
  above is by free runs and not by the next pass.
- **It is the memory that holds it**: the kept weights with the memory wiped
  before every pass are 38 % off the calm idle.
- **Where it earns its weights**: the speed where something happens. In the
  first second its worst tenth is 11.7 % off where "nothing changes" has 31
  and a line 22; after five seconds its median is 11 % where they have 28
  and 16. Between one and five seconds it is the line's equal at the median
  (12.0 against 11.7) and better in the tail. `python lab/engine.py run 134
  --at 333.3 --seconds 8` is an arrival at the idle from 1,900 rpm: right to
  1,270 rpm at 1.6 s, then it lets the speed fall to 830 while the car, still
  rolling, is held at 1,000 — 14 % under.
- **At a calm idle nobody beats "nothing changes"** (0.8 % against the cell's
  0.9): what moves the speed there is the scatter of one burn and the next,
  which nothing given to the model foretells. A model of the mean idles
  smooth (F15's step 5; *A small language model*, below).
- **The air gains next to nothing from a memory.** Step 2's 41 weights with
  the measured speed are 2.5 % off on the move; the cell is 2.5 % taught
  running free and 2.2 % taught one pass ahead. At a hundredth of a second,
  on this meter, the air is what the plate, the speed and the intake air say
  now; the manifold's filling is not in these recordings to be learnt.
- **An input that never moved in the lessons is a trap.** The compressor's
  flag was nought in every capture learnt from and one through half of
  `132`. Scaled by its own spread — nought — it reached the cell as a number
  in the millions, and the air on the move was 6 to 8 % off at the median and
  122 % at the 90th percentile until it was found (*measured while it was
  built*). The flag is left out, every input is held to the range the lessons
  showed (`Engine.inside()`), and the passes with the compressor on are
  scored apart: the air as good (1.7 · 4.5 % moving), the lively speed between
  one and five seconds worse than the line's (18.3 % against 10.8).
- **It learnt the regulator, not the engine.** Asked what an earlier spark
  does when nothing answers it — 394 calm idles run twice, the second time
  with the spark 3° earlier from two seconds in (`python lab/engine.py
  nudge`) — **it has the speed fall by 23 rpm; an engine's rises**, by some 30
  rpm on the twin's figures (*reasoned*, `m59loop.py`'s fit). In every
  recording the ECU's stabiliser set that spark *by* the speed: 0.16° earlier
  for every rpm the speed is down. Read backwards that is −6.2 rpm a degree,
  and the model's answer is −7.8. In a free run on recorded orders the spark
  is a gauge of where the car's own speed stood, and the model reads it. The
  plate's 0.43° more (one count) gives 6.9 % more air, step 2's part, and no
  more speed. The cell taught one pass ahead says the same of the spark (−19
  rpm). **Recordings of an engine under its regulator show what goes with
  what, never what follows from what** (`test_engine.py` holds this as it
  stands, to be changed with the model that mends it).
- **The front probe is left out for the same reason**, seen before it was
  tried: on `132` the lambda controller's direction gives away which side
  the probe stands on at 87.6 % of the standing closed-loop passes and 86.0 %
  of the driving ones. A model would read the probe off the controller and
  know nothing of the mixture.

**What it is, then**: a companion that follows a recorded drive — the air to
2.5 %, the engine's own speed through a blip or an arrival for a few seconds —
at 125 times the car's pace by itself and half a million passes a second in a
batch. **What it is not: an engine an ECU's program can be let loose on.**
Under the image's own stabiliser, which gives an earlier spark to raise the
speed, this model would answer with a fall. Step 4, below, is the engine
that can.

`lab/engine-net.json` keeps the model: its weights, step 2's network inside
it, the captures it learnt from and was held to, the score above and what it
said of the spark and the plate. `engine.py score` reads the captures again
and has to give the same; the row of the cell taught one pass ahead is kept
as scored (`teach.py --one-pass`), its weights are not.

## Step 4 — the crank's law written, a part of the burn learnt (`crank.py`, `desk.py`)

Step 3's cell learnt everything, and the ECU's regulator with it. **Here what
is known of an engine is written, and a network learns only what is not**
(*the owner*, 25/12: the first of F15's three ways). Forty-two weights where
step 3 has 4,578.

- **Written**, a pass at a time (`Crank.step()`): what comes through the plate
  fills the manifold and what the cylinders draw empties it; the manifold's
  pressure is a burn's charge; the burn's work, less the gas exchange and the
  friction, is what the crank gains. The spark gives a share of the best work
  by the twin's curve, and a burn without fuel gives none. Every figure is
  the twin's (`ecu/m59loop.py`'s `CAR`, and its wheel's work summed over a
  burn) — and the twin's came from this car with one thing changed at a time:
  the idle's air on five images with five sparks, six captures with an
  injector cut.
- **Learnt** (`Burn`, a network 2-8-2 of the engine speed and the coolant): the
  work a mg of charge gives, as a share of the twin's, and a loss a burn the
  twin's friction does not have. The spark and the air reach the crank
  through the written law alone: the network is given nothing the ECU orders.
- **The air** is step 2's network at the model's own speed; **the speed** is
  the model's own, pass after pass.

**With not one number learnt, the written law already answers a cause the
right way** (`python lab/crank.py nudge`, step 3's question): the spark 3°
earlier with nothing answering, and the speed is 39 rpm up after a second and
22 after six, on every one of 394 calm idles; by itself it settles 24 rpm
higher. The twin's figures say 30. Step 3's cell says 23 *down*.

**And the first network taught round it found its way back to the regulator
all the same.** Left free at every speed, on every pass, its 42 weights took
the work of a mg down to 45 % of the twin's at the idle and to a twentieth off
it, and put a source of 50 to 78 J a burn in its place that goes by the speed
alone: an engine that holds its speed whatever the air and the spark — 5 rpm
for those 3° — and follows a recorded calm idle as well as the cell does (0.8
% after five seconds; *measured while it was built*, that network is not
kept). **A recording of a held idle rewards that every time**:
the ECU moves the air and the spark against loads the model cannot see, so
the model that follows the recording best is the one in which they do
nothing. Writing the law round a network does not stop it; what it may say
has to be bounded, and by something other than the recordings.

**Where an engine shows itself** (`python lab/crank.py lacks`: no free run and
no network — the manifold carried along the measured air and speed, and what
the crank gained over 0.2 s set against what the untaught law gives it there;
*measured* 26/12 on the eleven captures learnt from):

| | passes | the crank gains, J a burn | the law has | it lacks |
|---|---|---|---|---|
| a calm idle, warm | 265,367 | 0.0 | −0.2 | 0.0 |
| a calm idle, colder than 50 °C | 8,385 | 0.0 | +61.9 | **−62** |
| the fuel cut, the driveline open, 1,400–1,800 rpm | 365 | −63.0 | −102.4 | **+42** |
| … 1,800–2,400 rpm | 467 | −65.1 | −115.9 | **+54** |
| … 2,400–4,000 rpm | 244 | −70.7 | −142.8 | **+73** |
| burning, warm, 1,200–1,600 rpm | 1,338 | −5.9 | −58.4 | +45 |

- **At the warm idle it lacks nothing, and that says nothing**: the regulator
  sees to it, whatever the engine.
- **A coast-down with the fuel cut is the engine's losses and nothing else**:
  63 to 71 J a burn, hardly more at 2,700 rpm than at 1,600, where the twin's
  friction — a line fitted at 750 to 900 rpm, its slope assumed — has 102 to
  143. A cold idle wants 62 J more than the law gives.
- **There is little of it**: of 2.5 hours, the engine's own speed is over 1,200
  rpm for 69 seconds and colder than 80 °C for 152.

**So the network is bounded** (`away()`): inside the twin's own range — warm,
to 900 rpm — it is not asked and the twin's figures stand; it comes in from
there to 1,200 rpm and from 80 °C down to 60; the work it may claim is 0.61 to
1.65 of the twin's; it is taught on the windows that hold a pass outside that
range and no start (650 of 9,050 of 3 s, 455 of 4,460 of 6 s), six minutes.
Two more things had to be written before any of it could be learnt:

- **A clutch is a hand on the crank the bus does not report** (0x280's bit is
  never set on this car). Pulling away, and in the second before a gear
  takes hold, the driveline is open by its ratio and the car holds the
  engine: with the car gaining more than 1 km/h a second the untaught law was
  35 % over the car at the median. Those passes are given to the road
  (`own()`: the car gaining more than 0.3 km/h a second, the second before,
  the second before a gear), and the judging below is on what is left.
- **A load nobody told it of is found in the second it is shown.** The fan,
  the alternator, the steering, the compressor: what the measured speed did
  against the law in that second is taken for a load that stays through the
  run, 40 J a burn at most. Without it the untaught law is 3.2 % off a calm
  idle after five seconds, with it 2.2. It is the one thing the model reads
  off the recording, and step 3's cell fills its whole memory in the same
  second.

**Let go on the same four captures** (*measured* 26/12: 231 runs of 30 s, the compressor off;
`python lab/crank.py score`; the clutch's passes the road's, so the lively
columns hold fewer passes than step 3's table):

| median · 90th percentile, % | air, moving | air, standing | calm, 0–1 s | calm, 1–5 s | calm, 5–30 s | lively, 0–1 s | lively, 1–5 s | lively, 5–30 s |
|---|---|---|---|---|---|---|---|---|
| nothing changes | 32.1 · 181 | 2.5 · 5.5 | 0.6 · 1.6 | 0.7 · 2.1 | 0.8 · 2.2 | 3.9 · 31.1 | 17.4 · 47.3 | 34.1 · 85.0 |
| step 3's cell | 2.5 · 6.4 | 2.0 · 6.0 | 0.7 · 2.2 | 1.0 · 3.5 | 0.9 · 2.8 | **3.7 · 11.0** | 11.3 · 22.2 | 15.2 · 40.5 |
| the law, the twin's own burn (nothing learnt) | 2.5 · 6.2 | 2.3 · 5.2 | 1.4 · 4.3 | 1.9 · 5.8 | 2.2 · 6.8 | 7.3 · 29.1 | **8.1** · 29.1 | **9.3** · 40.3 |
| **the law, the burn learnt** (kept) | 2.5 · 6.2 | 2.3 · 5.2 | 1.3 · 4.1 | 1.9 · 5.5 | 2.2 · 6.6 | 5.0 · 17.7 | 10.5 · 28.9 | 13.7 · 27.8 |
| passes | 110,382 | 396,347 | 12,155 | 50,527 | 303,303 | 3,712 | 2,849 | 2,444 |

- **What a model that does not peek pays**: 2.2 % off a calm idle where the
  cell is 0.9 and "nothing changes" 0.8. The recorded spark and air are the
  ECU's answer to things the model cannot see; the cell reads them as a gauge
  of the speed, this model takes them for what they are, more work, and is
  out by the load it did not know. On a recording that is a loss. Under a
  regulator of its own it is the only one of the two that can be used.
- **In the lively passes the learnt part is no clear gain on a recording**:
  better than the untaught law in the first second (5.0 against 7.3), worse
  after it (10.5 against 8.1, 13.7 against 9.3), better in the worst tenth
  after five seconds (27.8 against 40.3).

**The touches of the accelerator** are the exam that tells them apart
(`python lab/crank.py touch`): `134` has five of them, the car standing and
warm, the plate from 2.2° to between 12 and 30° for a quarter of a second to a
second — **and no capture learnt from holds one**. Each model is let go a
second before the foot comes:

| | the peak, rpm, touch by touch | its miss (median) | back under 1,000 rpm, off by | the lowest after, under the car's by |
|---|---|---|---|---|
| the car | 2,259 · 2,601 · 1,778 · 2,381 · 1,908 | | | (786 to 804 rpm) |
| step 3's cell | 1,197 · 1,629 · 1,209 · 1,506 · 1,207 | **36.8 %** | 0.46 s | 7 rpm |
| the law, the twin's own burn | 2,464 · 3,075 · 1,673 · 2,679 · 1,914 | 9.1 % | 1.26 s | 173 rpm |
| **the law, the burn learnt** | 2,335 · 2,683 · 1,649 · 2,387 · 1,855 | **3.2 %** | 0.52 s | 138 rpm |

- **The cell is a third short**: it learnt that the speed stays.
- **The untaught law is within a tenth at the peak and falls back too fast**
  (1.3 s early): the twin's friction off the idle, as the coast-downs said.
- **What the network learnt puts both right** (`python lab/crank.py burn`):
  warm, the loss is 15 J a burn less than the twin's at 1,000 rpm and 57 to
  60 less from 1,500; at 20 °C and the idle's speed it is 15 J more; and off
  the idle a mg of charge is given 0.61 of the twin's work — **the bound**.
  Taught with the
  work left the twin's and the loss alone learnt (`teach.py --crank
  --work-most 0`), the cold loss comes out at the 62 J read off the
  recordings and the touches' peaks 23.5 % over. So the work a mg off the idle
  is less than at it, by more than this model may say; whether that is the
  burn or the manifold, which the twin has at twice what one can hold, these
  recordings do not tell. **The choice between those two was made on these
  five touches**, so the 3.2 % is not a blind figure; the cell's and the
  untaught law's are.
- **Both fall under the car's idle after the touch** (by 138 and 173 rpm): on
  a recording the ECU's catch comes when the *car* fell, half a second after
  the model did. That is the recording's doing, and it goes under a program
  of the model's own:

**Under the image's own program** (`desk.py`): `m59loop.py`'s engine three
degrees at a time with the work, the friction and the spark's share said by
`crank.py`'s model (four small methods of `m59loop.Engine`, which give the
twin's idle to the last digit as they stand), on the board of `m59ecu.py`
running release 12 from its reset. **Of the recording the program is given the
foot alone** — the plate's angle to the throttle pot, the air through the
wider plate by step 2's network over the idle's — and no spark, no air, no
speed. *Measured* 26/12 (`python lab/desk.py touch IMAGE 134 --quick`, five
minutes of three processors):

| the same five touches | the peak, rpm | its miss (median) | back under 1,000 rpm, off by | the lowest after, against the car's |
|---|---|---|---|---|
| the car | 2,259 · 2,601 · 1,778 · 2,381 · 1,908 | | | 802 · 801 · 804 · 786 · 798 |
| the program, the twin's own engine | 1,985 · 2,838 · 1,373 · 2,553 · 1,641 | 12.1 % | 1.49 s | 64 rpm over |
| the program, the burn learnt | 2,378 · 2,242 · 1,376 · 2,082 · 1,499 | 13.8 % | 0.27 s | 17 rpm over (788 to 839) |
| … and its mixture taken as right | 2,330 · 2,796 · 1,565 · 2,461 · 1,916 | **3.4 %** | 0.58 s | 11 rpm over (781 to 841) |

- **The program catches the fall where the car's does**: 781 to 841 rpm after
  the touch against the car's 786 to 804, and no fall under the idle. The
  regulator, the dashpot and the spark are the image's own code, answered by
  an engine that answers the right way. The way down is less sure than the
  peak: back under 1,000 rpm 0.6 s off at the median, and 1.6 to 1.7 s late
  on two of the five.
- **The first thing the program found wrong with the engine is the mixture.**
  As the plate opens the meter reads the air that fills the manifold, the
  program injects for it, and on a manifold of the twin's 11 litres the
  cylinders have a third less than that for a quarter of a second: lambda
  0.60 to 0.72 on the third touch read burn by burn, where the twin's law of
  the work by the mixture — the idle's, fitted on swings of a few per cent —
  gives no burn at all. Five burns without work, and the peaks late and 14 %
  off. With the work taking the mixture as right, as `crank.py`'s model does,
  the peak is 3.4 % off. The car's own manifold and what a burn at lambda 0.7
  gives are not learnt here.
- **At the idle the learnt engine is the twin's**, by `away()`: the network
  is not asked there, and 30 s under the program at the car's pace are the
  same on both to the last digit (`desk.py idle`: 800.9 rpm, the spark 9.47 ±
  2.51°, 2.829 g/s, 2.69 rpm stroke to stroke).

**The same on `140`, touches none of this was chosen on** (28/12/2026: `python
lab/desk.py touch IMAGE 140`, release 13's image from its reset, at the car's
pace; the check `held.py`'s first score left to the closed loop):

| `140`'s five touches, the plate to 21–41° | the peak, rpm | its miss (median) | back under 1,000 rpm, off by | the lowest after, against the car's |
|---|---|---|---|---|
| the car | 1,756 · 1,699 · 1,769 · 2,105 · 1,820 | | | 797 · 820 · 800 · 802 · 789 |
| the program, the twin's own engine | 1,367 · 1,748 · 1,689 · 1,881 · 1,606 | 10.6 % | 1.31 s | 17 rpm over (742 to 840) |
| the program, the burn learnt | 1,401 · 1,672 · 1,707 · 1,934 · 1,475 | 8.1 % | 0.35 s | 18 rpm under (710 to 809) |
| … and its mixture taken as right | 1,550 · 1,862 · 1,818 · 2,207 · 2,118 | 9.6 % | 0.24 s | 18 rpm under (740 to 830) |

- **The fall is the program's to catch, and it does**: let go on the recording the
  same engine fell to 614–750 rpm behind these touches (`held.py`), under release
  13's own regulator to 710–809 for the car's 789–820.
- **The peak is a tenth off, not 3 %**: the 3.4 % of `134` was the choice made on
  those five touches; blind, with the mixture taken as right, it is 9.6 %, and with
  the program's own mixture 8.1 — the two no longer told apart. The way down holds:
  a quarter to a third of a second off the car's, the twin's own engine 1.3 s early.

**What it is**: an engine an ECU's program can be let loose on at a
standstill, warm, from the idle to some 2,700 rpm and back, right in the
direction of every cause and to some 3 % at the peak of a touch on a recording
and a tenth under a program of its own. **What it is
not yet**: a drive — a gear and a road (F11, F14); a mixture off the idle, and
with it the front probe; a cold engine under the program (the desk's stands
at 90 °C); the scatter of one burn and the next off the idle. `docs/
proposals.md`, F15, has what is left.

`lab/crank-net.json` keeps the model (11 kB): the written figures as they
were taken from the twin, the network, step 2's network, the score, the
nudges and the touches. `crank.py score` reads the captures again and has to
give the same; `test_crank.py` holds the direction of every cause for any
weights at all, and the figures to the twin's of today.

## Step 5 — the burn's scatter by its conditions (`strokes.py`, `burn.py`, `calm.py`)

*The owner's task*, 26/12/2026: find by simulation what more in the ECU's code or
maps would calm the warm idle — judged on the ECU's misfire counts, the scatter,
`IdleHealth` and the weak strokes a thousand; nothing dismissed for being at the
edge of the noise, several taken together.

At the warm idle step 4's engine *is* the twin (`away()`), so asked the same it
would answer the same. What a recording can add is the one thing the twin has as a
plain figure: **the burn's own scatter**, the same in the twin whatever the mixture
(`m59loop.py`'s `sigma` and `fall`).

**The table** (`strokes.py`): a row a half turn of the crank at a warm standing
idle — `idletwin.stretches()`' own stretches — with the ECU's frames beside it:
whose it is, how far it came off its forecast, the spark, the air, the lambda
controller, the front probe, each cylinder's fuel factor, roughness and misfire
count, the venting, the supply, the temperatures, the idle's setting. **352,894
half turns, 221 minutes, 23 stops in 17 captures** (`120` to `138`; `117`–`119`,
`131` and `133` hold no warm stop).

**The first network was the lesson.** Given everything in the table — the intake
air, the oil, the supply, the time stood among it — it explained the stops it was
taught on and, taught seventeen times with one capture left out, foretold the one
it had not seen **worse than no network at all** (−1.0, −0.8 and −2.0 thousandths
of a nat a half turn for the spread, the weak strokes and the falls, against each
cylinder's own level). Twenty-three stops are twenty-three days' worth of a
day's conditions; 350,000 rows of them are not 350,000 measurements. `teach.py
--burn` still teaches it and prints that line, for it is why the kept one is as it
is.

**The kept network is asked only what moves inside a stop** (`burn.py`; 8 inputs,
8 neurons, 107 weights): the cylinder, its fuel factor against the four's mean,
the lambda controller where the burn's fuel was reckoned against its own level,
the last tooth heard or not, the injection's end. Every five minutes of every
stop and every cylinder of a stop have a level of their own, which the teaching
fits beside the network and throws away. What is left to learn from are
experiments: the controller swings once in 1.4 s, the ECU sets one setting against
another block by block. On each capture by the network taught without it, on that
capture's own levels: **+0.35, +0.25 and +0.26 thousandths of a nat a half turn,
better on 13, 13 and 16 of the 17**. Small — **and on release 13's three stops,
recorded after the weights, not found again** (27/12, *Held to captures they
never saw*, below): −0.09, +0.01 and +0.01, each inside its own doubt, and a line
of three numbers in the controller alone has more on all three. The seventeen
left out in turn were release 10's to 12's; what the network learnt of them does
not carry to an image with another idle. **The levels are the
scored capture's own** (27/12, the audit's A019.3): the network foretells what
differs between half turns of the same five minutes and no level of a stop it
has not seen — a use that wants a new stop's level is none of its. And a gain in
the likelihood says the conditions go with the scatter, not that they cause it:
of what it is asked, the controller's swing and the ECU's orders are
experiments, the trim's steps are not (below).

**What the stops say with no network** (`burn.py inside`), and what the network
makes of it (`learnt`, ± over the seventeen taught without one capture):

| inside a stop | the spread | weak strokes | the network |
|---|---|---|---|
| the controller over its level, against under (11 stops) | −4.0 ± 0.7 % | −2.6 ± 0.5 a thousand, of 6.1 | **1 % richer: −23 ± 7 % of the weak strokes; 0.3 %: −9 ± 1; 1 % leaner: +39 ± 8** — the spread −1 and +2.5 |
| the tank's venting on, against off (9 stops) | −0.7 ± 0.7 % | +0.1 ± 0.4, of 4.6 | not asked: nothing there |
| the last tooth heard, against not (`135`, the ECU's order) | −8.2 % | −3.9, of 5.9 | −8.5 ± 3.4 %, −59 ± 16 % |
| the injection's end 10 teeth earlier (`137`) | +1.4 % | +0.9, of 2.1 | it cannot say: +8 ± 24 % |
| … 30 teeth earlier (`138`) | −3.0 % | −1.6, of 6.4 | it cannot say: +20 ± 60 % |
| a cylinder's own fuel a step richer (160 steps of the trim) | −2.5 ± 0.9 % | −1.8 ± 0.5 | 0 ± 2 % — **neither is an experiment** |

- **The mixture is the burn's condition, and the lean side costs more than the
  rich side gives.** It is `refuted.md` C39's reading of 24/12 found again another
  way (a quarter of a per cent for 7 to 9 % of the weak strokes).
- **The venting does nothing to the burn** at the idle: a valve held shut there
  would calm nothing.
- **A cylinder's own fuel cannot be read from the trim's own steps**: the trim
  feeds the cylinder that has just been the roughest, and a rough half minute is
  followed by a calmer one whatever is done. The step's before and after flatters
  it; the network, levelled over five minutes, sees none. What the centre and the
  reach of the next image bring is the trim's replay's to say (`cylfuel.py trim`),
  and an experiment would be the four set against another four block by block.
- **The injection's end**: one order each, pointing opposite ways, and a network
  with two orders has learnt nothing. `abtest.py` on `138` is the reading: the
  steps −3.1 ± 3.4 %, `IdleHealth` −6.7 %, the falls over 8 rpm −27 ± 18 %.
- **The ECU's misfire counts are weak strokes**: 474 in the 221 minutes, 2.1 a
  minute, 55 % of them cylinder 2's; three quarters have the cylinder's own half
  turn 8 rpm and more under its forecast in the two seconds before. Of 1,588 such
  half turns the ECU counted about a third (`calm.py`'s `Counted`).

**The search** (`calm.py`). The twin got two things for it: a rule for the front
probe's threshold and `run()`'s `luck` — at every burn the network is asked what
this cylinder's scatter and chance of a weak stroke are worth with the controller
where it stands, and the burn is drawn that much wider and falls that much
oftener. The weak strokes themselves are reckoned and not counted: five in a
thousand, an hour of the twin tells two rules apart by no less than a tenth.
Against release 12's rules, two hours of the twin a rule:

| | the mixture | weak strokes | misfires | `IdleHealth` | the slow swing | the loop's turn |
|---|---|---|---|---|---|---|
| the lambda loop's jump 20 → 12 | — | +0.1 ± 0.8 % | −1 % | −1.0 % | −6 % | +0.04 s |
| … → 8 | — | +0.1 ± 0.9 | +1 | −1.5 | −8 | +0.12 |
| … → 4 (C51) | — | +0.3 ± 0.9 | +1 | −1.2 | −10 | +0.23 |
| the probe's threshold 435 → 480 mV | +0.19 % | −5.1 ± 1.1 | −3 | 0 | +1 | — |
| … → 500 mV | +0.27 | −7.4 ± 1.5 | −6 | 0 | +1 | — |
| … → 550 mV | +0.53 | −14.4 ± 2.5 | −9 | +0.6 | +2 | — |
| … → 600 mV | +0.88 | −22.9 ± 4.1 | −12 | +2.6 | +3 | — |
| the hold on the rich side, 20 updates | +0.22 | −6.0 ± 1.1 | −6 | 0 | +1 | +0.11 |
| … 40 updates | +0.36 | −9.9 ± 1.4 | −3 | +0.8 | +1 | +0.34 |
| the jump 8 and the threshold 500 mV | +0.28 | −7.8 ± 2.2 | −4 | −1.9 | −8 | +0.13 |
| the jump 8 and the threshold 550 mV | +0.53 | −15.2 ± 3.0 | −12 | −1.5 | −7 | +0.11 |
| the jump 4 and the threshold 550 mV | +0.54 | −15.1 ± 3.0 | −9 | −1.5 | −8 | +0.23 |
| the jump 4 and the hold, 20 updates | +0.21 | −6.1 ± 1.7 | −4 | −2.0 | −9 | +0.46 |

(the misfires are counted on the twin's own half turns and carry its noise, some
± 4; the scatter and the steps move by under 1 % in every row.)

- **Two levers, and they add.** The loop's jump takes from the slow swing and
  nothing from the weak strokes; the mixture's mean takes from the weak strokes
  and the misfires and nothing from the swing. `IdleHealth` answers neither by
  more than two in a hundred: it is the steps of every half turn, which the
  stabiliser and the last tooth make.
- **A jump of 8 does four fifths of what C51's 4 does to the swing, for half the
  slowing** of the loop.
- **The mixture's row is only as good as its first column, and that is the
  twin's probe, not the car's** (`calm.py --probe`). The car's front probe is a
  switch: it passes from 435 to 550 mV in 10 ms. By the crossings alone a
  threshold of 550 mV is +0.07 % and one of 600 mV +0.15 %. But its rich half
  turns reach only 655 mV at the median at this idle, 590 at the lower quarter:
  **16 % of them never reach 550 mV and 29 % never 600**, and each of those is a
  turn of the loop in which the controller goes on adding fuel. The car's shift
  for a threshold lies between the crossings' and the twin's, and only the car
  says where — in one stop, for the controller's mean under each of two
  thresholds *is* the shift. Off the idle the probe reaches 725 to 745 mV at its
  ninth tenth (1,500 to 3,500 rpm), so the idle is where a threshold is nearest
  the plateau.
- **Nothing here is an image.** C51 and C56 of `docs/proposals.md` that day; in the next
  image since its evening (`docs/engine-health/plan.md`, *Release 13*, 8 and 9).
- **The threshold tried on the car, read link by link** (`142`, 26/12; 27/12, the
  audit's A019.3: the probe apart from the burn; `python lab/held.py order`; B less
  A over 32 pairs of blocks, each with its standard error, of which two are the
  interval `abtest.py` prints):

  | the link | read on `142` | foretold | |
  |---|---|---|---|
  | the probe's answer: the controller's mean | +0.08 ± 0.06 % | the crossings alone +0.07; the desk's probe +0.42; the twin's +0.53 | **the crossings stand; both models of the probe are out**, by 6 and 7 errors |
  | the weak strokes for that shift (falls over 8 rpm) | +39 ± 20 % | the network −2.0; no network 0; the network on the twin's probe −14 | not told apart |
  | the steadiness (the steps' scatter) | +1.1 ± 1.6 % | −0.1; 0; −1.0 | not told apart |
  | `IdleHealth` | +1.1 ± 4.2 % | the twin with the network +0.6; nothing moves 0 | not told apart |
  | the ECU's misfires | −54 ± 33 % | −9; 0 | not told apart |
  | the slow swing | +2.8 ± 4.8 % | +2.4; 0 | not told apart |

  **One link is settled and it is not the network's**: the twin's probe is wrong for
  this car's, and the search's first column with it — every row of the mixture above
  is to be read at the crossings' shift, a seventh of the twin's. **Of the burn's
  network `142` says nothing either way**: a tenth of a per cent of mixture is 2 % of
  the weak strokes by it and nought without it, and one stop reads them to ± 20 %:
  two errors of 2 % are four hundred such stops, and of the 14 % the twin's probe
  promised, eight.

- **And the column of the weak strokes is the network's word, which did not carry
  to release 13's stops** (27/12; *Held to captures they never saw*, below, B1 and
  B2): on `140` to `142`, none of which it saw, its gain is nought inside its doubt
  and a line of three numbers has more. The table stands as what the twin said on
  26/12; **no setting is to be chosen on it.**

- **From 28/12/2026 the line asks in the network's place** (*The next round,
  scored*, below: on releases 14 and 15 the network was again no better than the
  line, and the rule for that was written before). `calm.py` draws the twin's
  burns by `held.Controller` — three numbers fitted to the half turns of `120`
  to `138`, a per cent richer inside a stop 29 % fewer weak strokes, 21 % fewer
  falls, the spread 2 % narrower — and its doubt is the same line fitted without
  each capture in turn; `--network` asks the network as before and keeps nothing.
  The same thirteen rules, the network's two columns beside the line's
  (`lab/calm.json` keeps the line's):

  | | weak strokes: the network | the line | the spread: the network | the line |
  |---|---|---|---|---|
  | the lambda loop's jump 20 → 12 | +0.1 ± 0.8 % | −0.6 ± 0.1 % | 0.0 ± 0.1 % | 0.0 ± 0.0 % |
  | … → 8 | +0.1 ± 0.9 | −0.9 ± 0.2 | 0.0 ± 0.1 | 0.0 ± 0.0 |
  | … → 4 (C51) | +0.3 ± 0.9 | −0.9 ± 0.2 | 0.0 ± 0.1 | 0.0 ± 0.0 |
  | the probe's threshold 435 → 480 mV | −5.1 ± 1.1 | −6.1 ± 0.6 | −0.4 ± 0.1 | −0.4 ± 0.1 |
  | … → 500 mV | −7.4 ± 1.5 | −8.8 ± 0.9 | −0.6 ± 0.1 | −0.5 ± 0.1 |
  | … → 550 mV | −14.4 ± 2.5 | −16.6 ± 1.6 | −1.0 ± 0.3 | −1.0 ± 0.2 |
  | … → 600 mV | −22.9 ± 4.1 | −26.1 ± 2.4 | −1.3 ± 0.7 | −1.7 ± 0.4 |
  | the hold on the rich side, 20 updates | −6.0 ± 1.1 | −6.8 ± 0.7 | −0.4 ± 0.1 | −0.4 ± 0.1 |
  | … 40 updates | −9.9 ± 1.4 | −10.7 ± 1.0 | −0.7 ± 0.2 | −0.7 ± 0.2 |
  | the jump 8 and the threshold 500 mV | −7.8 ± 2.2 | −9.6 ± 1.0 | −0.6 ± 0.1 | −0.6 ± 0.1 |
  | the jump 8 and the threshold 550 mV | −15.2 ± 3.0 | −17.2 ± 1.7 | −1.1 ± 0.2 | −1.1 ± 0.2 |
  | the jump 4 and the threshold 550 mV | −15.1 ± 3.0 | −17.2 ± 1.7 | −1.1 ± 0.2 | −1.1 ± 0.2 |
  | the jump 4 and the hold, 20 updates | −6.1 ± 1.6 | −7.2 ± 0.8 | −0.5 ± 0.1 | −0.4 ± 0.1 |

  **The line says a seventh more than the network did and with half its doubt; no
  row changes its reading.** A line has no curve: where the network had the lean
  side cost more than the rich side gives, the line has one slope, so the lambda
  loop's smaller jump — the same mean, a narrower swing — reads −0.6 to −0.9 %
  by it where the network had nought inside its doubt; under a per cent either
  way. And **the caution above stands whoever asks**: the mixture's column is
  the twin's probe, seven times the car's at the crossings, and `142` read the
  weak strokes for a threshold at +39 ± 20 %.

`lab/burn-net.json` (26 kB) keeps the network, the seventeen taught without one
capture, the score, the first network's score and the first table above;
`lab/calm.json` the search's table and the probe's reading (`calm.py --write`,
five minutes; by the line since 28/12/2026). `test_burn.py` holds the features, the levels, the teaching on a planted effect
and the kept network to the stops' own reading.

## Held to captures they never saw — the rules, written first (`held.py`)

*The independent audit's A019*, 27/12/2026 (`docs/engine-health/audit-responses.md`):
a reproducible evaluation before a larger network — what is scored, on which
passes, beside what, and what the score decides, **set down before the score is
read**.

**Why the four are not enough.** `129`, `132`, `134` and `135` were held out of
every teaching, and every choice of steps 2 to 4 was made in view of their score:
the compressor's flag left out, the teaching run free, the bound on the burn's
work, the clutch's passes, the load found in the first second, the two ways of
the burn chosen on `134`'s touches. They are what the models were developed on.
Read capture by capture they already part (step 3, above): the lively passes
after five seconds are two captures, and the cell wins on one and loses on the
other.

**Frozen**: the weights as committed — step 2's 25/12 at 19:56, step 3's at
21:29, step 4's 26/12 at 00:10, step 5's at 01:44 — by the SHA-256 of what each
model runs on (`held.FROZEN`; `test_held.py` holds the kept files to it). A model
taught again is refused: its new captures are new no longer.

**The captures**: `136`, `137` and `138` (release 12; in the repository 26/12 at
00:18, after the weights) and `140`, `141` and `142` (release 13, an image none
of the models saw a pass of). `139` has no engine running. Step 5 was taught on
`136` to `138`: its are release 13's three. **Read of them before**, and so no
part of the score: `road.py` weighed step 4's torque in gear at full throttle on
`136` and `137`; `calm.py --probe` read the front probe on `136` to `138`;
`abtest.py` read the four orders, and `142`'s is the table above.

**Everything scored is a replay**: a model fed what the ECU ordered on the
recording. It says how a model follows a drive; what another program would get
from it is `desk.py`'s question, a closed loop, and none of these figures answers
it (step 3: "it learnt the regulator").

| | on the same rows or passes | reported | the rule |
|---|---|---|---|
| **the air** (step 2) | the kept 41 weights; a quadratic; a map; **a map with the intake air** — all fitted to the 9,990 rows | the median and the 90th percentile by capture, by the plate, inside and outside what those rows span; every capture one voice; a cell under 100 rows shown and without a voice | **A1** "better than a map of the same inputs" stands for a region where the network's median is the lower on all the captures with a voice but one at the most (three at least) and its 90th percentile over all their rows is not the higher. **A2** the 41 weights stay unless a network of 353, six starts each, is lower in the mean by more than the small one's own range from start to start |
| **the engine's own speed, let go** (steps 3, 4) | nothing changes; a line; step 3's cell; the written law with the twin's own burn (the physics, nothing learnt); with the burn learnt (the hybrid) | the miss 0–1, 1–5 and 5–30 s after the speed was last given, and at 1, 5 and 30 s; calm and lively, the compressor's passes apart; by capture; the passes forced (the road's), free and scored, free and lost by the adapter | **S1** one model gains on another in a cell where its median is the lower on two thirds of the captures with 300 scored passes of it, three at least, and its 90th percentile over all is no more than a tenth over the other's; else nothing is shown, either way |
| **the standing touches** (step 4) | the cell, the physics, the hybrid, each let go a second before the foot | every touch `crank.touches()` finds: the peak, the way back | **S2** the hybrid's reading holds if the median miss of its peak is under both the others', on three touches at least |
| **the burn's scatter** (step 5) | the kept network; no condition known (the learnt part off: nought); **a line in the controller alone**, three numbers fitted to `120`–`138` | the likelihood's gain a half turn on each capture's own levels, by capture; its doubt over the seventeen networks taught without one capture | **B1** an answer holds on stops it never saw where its gain is over nought on two of the three captures and over all their half turns. **B2** the network is worth its 107 weights where its gain is over the line's on two of the three and over all |

**What the four foretell** (the retrospective, `--developed`): the air 2.2 % with
every capture one voice, the idle within half a point of the map with the intake
air and part throttle at half of it; `141` and `142` stood at 48 to 66 °C of
intake air, **wholly outside the 9 to 42 °C the rows learnt from span**, where
`135`'s idle was 2.4 % for 1.6 inside. Nobody gains on "nothing changes" at a calm
idle. The cell gains on it in the lively passes between one and five seconds; the
hybrid gains on the physics in the first second and loses to it after. On `134`'s
touches the hybrid was 3.2 % off, the physics 9.1, the cell 36.8 — the first of
those chosen on them, so a blind one is expected to be worse. The burn's gain is
expected at the size the seventeen left-out captures had (+0.35, +0.25, +0.26),
and on `137` and `138`, which it learnt from, the line has between a sixth and a
half of the network's.

### The score (27/12/2026)

The rules above reached `main` as `ecc1819`; `python lab/held.py all --write` was
run after it, and a second time for the same figures. `lab/held.json` keeps them
all: 108,234 steady rows of the air, 517 free runs with 1.02 million scored
passes, five touches, 130,004 half turns.

| rule | verdict | the figures |
|---|---|---|
| **A1** the air: better than a map with the intake air | **stands** at the idle, at part throttle and over all; open has two captures with a voice, too few | the median, every capture one voice: the idle 2.3 for 4.0 % (the lower on 6 of 6), part throttle 2.0 for 5.3 (3 of 3), open 3.2 for 4.2 (2 of 2), all 2.2 for 4.1 (6 of 6); every row together 2.0 · 5.4 % for 3.5 · 8.6 |
| **A2** 41 weights or 353 | **the 41 stay** | six starts each: 2.15 to 3.01 %, the mean 2.42 (the kept one 2.23); the 353: 2.28 to 4.64, the mean 2.96 |
| **S1** a calm idle | **nobody gains on "nothing changes"**: the cell loses to it in all three bands, the law does with the burn learnt and without | 5–30 s, every capture one voice: nothing changes 0.8 %, the law 2.5, the cell 3.2, a line 9.1 |
| **S1** lively, the first five seconds (`136`, `137` and `140` have a voice) | the cell **gains** on "nothing changes" (2 of 3; 3 of 3) and on a line; the hybrid **gains** on the physics (3 of 3; 2 of 3) and on "nothing changes" (in the first second by the rule's count alone, two captures of three: the means are a draw), and **loses** to the cell (0 of 3, twice); the physics **loses** to "nothing changes" in the first second | 0–1 s: nothing changes 5.1 %, the cell 2.9, the hybrid 5.3, the physics 11.9; 1–5 s: 29.0, 6.4, 11.4, 12.0 |
| **S1** lively, 5–30 s | **too few captures** — `140` alone has 300 scored passes of it: nothing is shown, either way | on `140`: nothing changes 27.5 %, the cell 22.5, the physics 15.1, the hybrid 7.0 |
| **S2** the standing touches | **holds**: five on `140`, the plate to 21–41° | the peak missed by 2.9 % (the hybrid), 3.6 (the physics), 32.2 (the cell) |
| **B1** the burn's network on stops it never saw | the spread **does not hold**; the weak strokes and the falls **hold by their sign alone**, inside their own doubt | over all, thousandths of a nat a half turn: −0.09 ± 0.29, +0.01 ± 0.03, +0.01 ± 0.02 |
| **B2** worth its 107 weights | **no, for none of the three** | a line of three numbers in the controller: +0.12, +0.06, +0.03 |

**The air: the rule stands, and its rival was the weak one.** *Read after the
score, and so no verdict*: a map of cells answers one value over a whole cell,
and at the idle half a degree of the plate is a twelfth of the air — `142`'s hot
idle stands at 3.0° where the others' stand at 2.2 to 2.6, and the cells miss it
by 8.4 %. The ECU reads a map between its breakpoints. Read that way, with the
same one slope by the intake air (`airnet.MapLines`, step 2; `python lab/airnet.py
held 136 137 138 140 141 142 --lines`), the map misses by 2.4 % for the
network's 2.2: the idle 2.5 for 2.3 (the network the lower on 4 of 6), part
throttle 1.8 for 2.0 (0 of 3), open 3.4 for 3.2 (2 of 2). One fit, its tie
between neighbouring points never tried at another value. **"Better than a map
of the same inputs" is not shown, and step 2 no longer says it**: the network is
as good as a map read the ECU's way, with 41 numbers for 151. `141` and `142`
stood wholly outside the intake air learnt from (51 to 66 °C): the network,
held at its 42 °C, 1.6 and 3.7 % — `142` its worst capture —, the map read
between points 2.3 and 2.7, its line by the intake air carried on where a
network has to be stopped.

**A calm idle: nobody beats "nothing changes", as foretold; and the cell drifts
at release 13's hot idle, as nobody foretold.** Five to thirty seconds after it
was let go the cell is 0.6 % off on `136`, 0.9 on `138`, 1.4 on `140`, 2.0 on
`137` — and **6.2 on `141`, 8.3 on `142`**, where "nothing changes" has 0.8 and
the written law 2.5 and 3.1 (2.3 to 2.4 on the other four). On those two every
calm pass has the intake air over the 42 °C the cell was shown, the plate at 2.6
to 3.0° for 2.2 and the supply at 12.9 V for 13.2; `137`, as hot for most of its
stop, is a third of that. Which of them it is was not looked for. **A learnt
regulator does not carry to an idle its captures did not hold; the written law
is as far off there as anywhere.**

**Lively: the first five seconds repeat, the rest has one capture.** The cell
follows a recording best; the burn learnt is worth having over the twin's own in
the first second (5.3 for 11.9 %) and, narrowly, after it (11.4 for 12.0), where
on the four it lost. Of step 3's headline, 11.0 % five to thirty seconds on, nothing is shown:
3,354 of the 3,575 such passes are `140`'s, where the cell is 22.5 % off and the
hybrid 7.0; on `136`'s 139 and `137`'s 82 it is the other way about (1.5 and 1.8
for 5.7 and 18.4).

**The touches: the hybrid's peak holds on touches it was not chosen on** —
1,692 to 2,165 rpm for the car's 1,699 to 2,105, back under 1,000 rpm a quarter
of a second off the car's, where the physics is back a second early and the cell
never gets there (1,117 to 1,623). **And it falls under the car's idle after**, to 614
to 750 rpm for the car's 789 to 820, as on `134`: on a recording nobody opens
the plate for the model's own fall. Under a regulator of its own that is
`desk.py touch IMAGE 140`'s to say — the closed loop, with the owner's image:
run 28/12 on release 13's (step 4, *The same on `140`*), the fall is caught, 710
to 809 rpm for the car's 789 to 820.

**The burn's network does not carry to release 13.** By capture, the network ±
its doubt, and the line:

| thousandths of a nat a half turn | half turns | the spread | weak strokes | falls |
|---|---|---|---|---|
| `140` | 45,655 | −0.19 ± 0.22 · +0.02 | −0.13 ± 0.03 · −0.02 | +0.04 ± 0.02 · +0.04 |
| `141` | 41,791 | +0.02 ± 0.37 · +0.14 | +0.06 ± 0.05 · +0.07 | +0.00 ± 0.04 · +0.02 |
| `142` | 42,558 | −0.09 ± 0.33 · +0.21 | +0.13 ± 0.05 · +0.12 | +0.00 ± 0.02 · +0.03 |
| all | 130,004 | −0.09 ± 0.29 · **+0.12** | +0.01 ± 0.03 · **+0.06** | +0.01 ± 0.02 · **+0.03** |

The left-out captures had +0.35, +0.25 and +0.26. B1 asked for a sign and should
have asked for the doubt: "holds" at +0.01 ± 0.03 is no finding. **What it
decides**: `calm.py`'s rows that lean on the network — the weak strokes and the
steadiness for a shift of the mixture — are to be read with nought and the line
beside them, and no setting is to be chosen on them; the line's own slopes, fitted
to `120`–`138` (a per cent richer inside a stop: 29 % fewer weak strokes, 21 %
fewer falls, the spread 2 % narrower), are what carried: over nought in eight of
its nine cells above.

**`142`'s order, link by link** (read before these rules, step 5's table; here
with the rule): the probe's answer tells the rivals apart — the controller's mean
moved +0.08 ± 0.06 %, the crossings alone said +0.07, the desk's probe +0.42 and
the twin's +0.53, six and seven errors off. For that shift the weak strokes
(+39 ± 20 % read; the network −2, nought 0), the steadiness, IdleHealth, the
ECU's misfires and the slow swing are **not told apart**: no rival is inside two
errors where another is outside.

### The next round, written before any capture after `142` is read

- **The models**: as frozen (`held.FROZEN`). One taught again — a larger network
  among them — is a new model: it is scored on captures recorded after its own
  weights, by these rules, and on none of `136` to `142`.
- **The captures**: every capture after `142` in which the engine runs, in the
  order recorded, until three have a voice in a cell; none left out for its
  score. For the burn, those with a warm standing stop of four minutes and more.
  A capture on an image with other idle rules is kept: it is the point.
- **A1′**: the rival is the map read between its points with the intake air, as
  fitted here; the rule's words as A1's. Not standing, "as good as a map, with
  fewer numbers" is step 2's last word.
- **S1, S2**: as written. The cell's 11 % in the lively passes after five
  seconds stays unshown until three captures have 300 scored passes of it;
  nothing is asked of a drive for that. **S3**: the cell's calm idle, 5–30 s,
  within twice "nothing changes" on every capture whose calm passes are inside
  what it was shown; where they are not, it is not asked, and is said so.
- **B1′**: a gain over its own doubt on two captures of three and over all. **B2**
  as written. Failing B2 again, the network leaves `calm.py`'s rows for the line.
- **Before a larger network of the engine is taught** (`docs/proposals.md` F15):
  what it is to beat is written first, on these passes — the cell in the first
  five seconds, the hybrid at a touch's peak, the law at a calm idle.

### The next round, scored (28/12/2026)

`python lab/held.py next --write` (`lab/held-next.json`), the weights as frozen, on
every capture after `142` in which the engine runs: `143` (release 14's first idle
behind its write, 7.6 minutes), `144` and `145` (release 14) and `146` (release 15).
68,898 steady rows of the air, 338 free runs with 653,000 scored passes, ten
touches, 168,118 half turns. **One thing was set down this day and not on 27/12,
before the score was run**: what S3's "inside what it was shown" is — nine tenths of
a capture's calm passes with the intake air inside the 9 to 42 °C of the series the
cell learnt from (`held.S3_SHOWN`).

| rule | verdict | the figures |
|---|---|---|
| **A1′** the air: better than a map read between its points, with the intake air | **does not stand**, at the idle, at part throttle or over all; open has no capture with a voice | the median, every capture one voice: the idle 2.4 for the map's 2.1 % (the lower on 0 of 3), part throttle 2.0 for 1.8 (0 of 3), all 2.3 for 1.9 (0 of 4); every row together 2.4 · 5.4 % for 2.0 · 4.9 |
| **S1** a calm idle | in the first second **nothing is shown**; one to five seconds on the cell **loses** to "nothing changes" (0 of 4); **five to thirty seconds on it gains** (3 of 4) — by a tenth of a per cent; the law **loses** to "nothing changes" in all three bands, with the burn learnt and without | 5–30 s on `144`, `145`, `146`: the cell 0.65, 0.64, 0.67 % for 0.78, 0.78, 0.74; the law 2.3, 2.1, 2.4; on `143` the cell 21.4 for 3.0 |
| **S1** lively | **too few captures** in every band — `144` and `146` alone have 300 scored passes: nothing is shown, either way; the cell's 11 % five to thirty seconds on stays unshown | 5–30 s: the cell 5.3 and 22.8 %, the hybrid 11.6 and 9.1, the physics 15.8 and 13.1, nothing changes 30.4 and 46.5 |
| **S2** the standing touches | **holds**: ten, five on `144` and five on `146`, the plate to 20–36° | the peak missed by 2.6 % (the hybrid), 4.0 (the physics), 30.4 (the cell) |
| **S3** the cell's calm idle within twice "nothing changes" | **does not hold**: within on `144` and `146`, **over on `143`**; `145` not asked (86 % of its calm passes inside) | `143`: 21.4 % for 3.0, every pass inside the intake air shown |
| **B1′** the burn's network, a gain over its own doubt | the weak strokes **hold** (all three captures, and over all); the spread and the falls **do not** (one capture of three each) | over all, thousandths of a nat a half turn: the spread +0.21 ± 0.41, the weak strokes +0.13 ± 0.05, the falls +0.04 ± 0.04 |
| **B2** worth its 107 weights | **no** for the spread and the weak strokes; for the falls yes by the rule's count, inside the doubt B1′ did not pass | the line: +0.39, +0.12, +0.03 |

**The air: a map read the ECU's way is the better of the two, and that is step 2's
last word.** 151 numbers for the network's 41, lower on every capture with a voice,
by 0.2 to 0.4 % of the air. Outside the rows learnt from the two part either way:
`146`'s hot idle (2,639 rows) 2.1 % for the map's 2.5, `145`'s (1,855) 2.4 for 2.1.

**The touches hold a second time, on touches of two images later**: the written law
with the burn learnt gives the peak to 2.6 % — 1,572 to 2,023 rpm for the car's 1,632
to 1,985 — and is back under 1,000 rpm 0.35 s off the car's; the law with the twin's
own burn 4.0 % and back a second early; the cell never gets there. **And it still
falls under the car's idle after**, by 123 rpm in the median (632 to 732 rpm for the
car's 785 to 820): on a recording nobody opens the plate for the model's own fall.

**A calm idle**: on the three driven captures the cell is as near as "nothing
changes" five to thirty seconds on, and loses to it before — a regulator learnt,
which says nothing a held speed does not. **`143` is what S3 was written for and my
"inside" did not catch**: the first idle behind a write, the learnt idle air at its
reset value and the regulator working it out, the intake air cool — every pass
inside what the rule counts, and the cell a fifth off. *Read after the score, and so
no verdict*: "what it was shown" wants the regulator's state in it, not the intake
air alone; the verdict stands as written.

**The burn: the weak strokes by the mixture carry, at the line's size and no more.**
By capture, the network ± its doubt, and the line:

| thousandths of a nat a half turn | half turns | the spread | weak strokes | falls |
|---|---|---|---|---|
| `144` | 40,930 | +0.64 ± 0.50 · +0.63 | +0.20 ± 0.07 · +0.21 | +0.14 ± 0.04 · +0.12 |
| `145` | 42,420 | +0.15 ± 0.39 · +0.35 | +0.14 ± 0.07 · +0.14 | +0.03 ± 0.11 · +0.01 |
| `146` | 84,768 | +0.03 ± 0.40 · +0.29 | +0.10 ± 0.04 · +0.07 | +0.00 ± 0.02 · −0.01 |
| all | 168,118 | +0.21 ± 0.41 · **+0.39** | +0.13 ± 0.05 · **+0.12** | +0.04 ± 0.04 · **+0.03** |

On releases 14 and 15 a richer moment inside a stop has fewer weak strokes, as on
`120`–`138` — the line's three numbers say it as well as the 107 weights, over
nought in eight of its nine cells again. **What it decides, as written before**:
B2 has failed twice for the two answers `calm.py` asks the network for, so **the
network leaves `calm.py`'s rows for the line** (below).

**What the next round is**: the same rules on the captures after `146`, until three
have a voice in the lively cells — two have. S3's "inside" as fixed above, with the
idle air's learnt word not at its reset value added to it now, before `147` is read.

### The third round, written before a score of it was read (30/12/2026)

*The owner*: do all of what is left of `docs/proposals.md`'s F15. `third.py`: the same
frozen weights on **every capture from `147` to `164`** — releases 16, 17 and 18, none
of which a model saw a pass of — and the transformer's and the pull's models beside
them. This section and the code went to `main` before the first score was run.

- **A1′, S1, S2, B1′, B2, P1, P3, K1 to K3, L1, L2 as written before**, word for word
  (above; *Step 7*; *A small language model*). S1's lively cells want three captures
  with a voice: where the new ones alone have fewer, `144` and `146` stand beside them.
- **P2 over every pull past 6,000 rpm since `136`**, as the last round wrote it.
- **S3 with the learnt idle air**: a calm pass is inside what the cell was shown with
  the intake air inside 9 to 42 °C *and* the learnt idle air (055.3) off the value a
  write leaves — `8000`, release 18's `7800`. Nine tenths of a capture's calm passes,
  as before, or it is not asked.
- **KL, the line with the load**, fitted to every capture to `146`: *knows the charge*
  if it passes K1 here where the kept line does not. **It was to be frozen before
  release 16's drive and was not** (the last round wrote it and nobody did it): it is
  fitted now, to those captures alone, by code unchanged since, and no number of it was
  chosen. That is less than a freeze in time.
- **KH, the evening's heat**: three lines fitted to `91`–`161` — the three conditions;
  with the full throttle the evening had made before (`knock.hot()`: ln(1 + its seconds
  over 3,000 rpm / 30)); with the oil — asked of `162` and `164` alone, **17 minutes of
  full throttle in one evening on one spark** but for a step of cylinder 3. A heat
  *foretells* where its gain over the three conditions' line is over nought on both, and
  over all beyond its spread over the 200 draws; *is against it* the other way round;
  else nothing is shown. In what they were fitted to a fold of `e` in the full throttle
  made goes with × 1.63 of the rate (1.23 to 2.37), 5 °C of oil with × 1.70 (1.35 to
  1.97) — inside evenings in which the spark was being moved up as they went on.
- A row's spark is the cylinder's own from now on, the common one and its cell
  (`pulls.py`'s `own1-4`); nought before release 16, so nothing frozen moves by it.

**What it is not: blind to the project.** The tools read every one of these captures the
day it was driven, and `docs/engine-health/refuted.md` D21 has their knocks by cylinder
and says of the evening's hot part that it knocked no more than the cool. No weight,
input or constant was chosen on them, but for the heat's two lines, whose form comes
from `91`–`161`. **From release 19's first drive on a score is blind again.**

### The third round, scored (30/12/2026)

`lab/held-third.json`; every verdict is the rule's on the kept figures
(`test_third.py`). In a sentence: **the mean engine carries over to three releases it
never saw, the idle's transformer does too, and the knock's line does not count
cylinders 1 and 4.**

| | what was asked | the verdict |
|---|---|---|
| A1′ | the air's network against a map read between its points | *does not stand* at the idle (9 of 17 captures), at part throttle (10 of 16) and over all (14 of 18); **stands with the plate open** (8 of 8, 3.4 % for 14.9) |
| S1 | step 3's cell against "nothing changes" | calm: nothing shown to 5 s, *gains* at 5–30 s (13 of 18); **lively: gains in all three bands**, the last shown for the first time (4 of 4, 24.5 % for 54.3) |
| S1 | the same against a line | gains in all six |
| S1 | step 4's hybrid against the twin's own burn | gains lively at once and at 5–30 s; else nothing shown |
| S1 | the hybrid against the cell | loses, but for lively at 5–30 s, where it gains (3 of 4, 16.7 % for 24.5) |
| S2 | a touch's peak, 23 of them | **holds**: the hybrid 7.9 %, the twin's burn 12.7, the cell 31.0 |
| S3 | the cell's calm idle within its bound | *does not hold*, on `162` alone (below) |
| B1′, B2 | the burn's scatter by its conditions | *does not hold*, no more than a line in the controller, for all three answers |
| P1 | the torque in a pull | step 4's law and the network over the ECU's own figure (15 of 15 each); **the network loses to the curve** (5 of 15) and is not told from step 4's law |
| P2 | the top, past 6,000 rpm since `136` | six pulls: the curve and the network hold, the law not shown |
| P3 | a pull's gain in speed | *does not*: half the pulls within 10.5 % |
| K1, K2 | the knock's line against one rate, against the table | **hold** (11 and 12 of 14) |
| K3 | the count | **outside**: 72 for 27; cylinders 1 / 2 / 3 / 4 counted 20 / 22 / 17 / 13, foretold 5 / 12 / 8 / 1 |
| KL | the line with the load | passes K1, and so does the kept line: *not shown to know the charge* |
| KH | the evening's heat | the full throttle made: *nothing is shown*; the oil: ***is against it*** |
| L1 | the transformer's likelihood | **gains on every rival, 11 of 11** |
| L2 | its draw | the grade and the falls *the car's*, 8 of 11 each |

- **The line knows when it knocks and not who.** It ranks the seconds right and counts
  1 and 4 at a quarter and a tenth. It was taught on captures in which all four had one
  spark; 1 and 4 hardly knocked there, so their levels rested on next to nothing, and
  releases 16 to 18 gave just those two an earlier spark of their own. **A level
  learnt from no event is no knowledge that there will be none.**
- **The hot evening does not knock more, and the model that said so is refused.** Over
  17 minutes of full throttle eleven knocks came; three conditions foretell 15, with the
  oil 18, with the throttle already made 21. What `91`–`161` showed as heat went with a
  spark that was being moved up as those evenings went on (*reasoned*). It agrees with
  D21's reading of the same drives and is not independent of it.
- **S3's miss is a cold idle, looked at after the score.** All of `162`'s calm passes
  in its first four minutes are at 48 to 73 °C of coolant, and are missed by 5 to 17 %;
  its warm idle at the end by 0.6. The rule had asked of the intake air and the learnt
  idle air and not of the coolant.
- **B1′ was a rule for three captures.** "All but one" of fourteen lets one be wrong
  where the network is over its doubt on 11 for the weak strokes. That does not rescue
  it: B2 asks what matters, and a line in the lambda controller alone does as much.
- **A network is not worth its weights in a pull.** 115 pulls, and the curve of three
  numbers is nearer. What is left between any model and the road, 8 Nm from capture to
  capture, is the road's.

### The fourth round, written before release 19 had driven

`fourth.py`, and this one is blind: no capture behind `164` exists as it is written.
S1, S2, B2, L1 and L2 stay as they are; the rest:

- **K1″ and K3″ with the knock's line fitted anew** on everything to `164`
  (`lab/knock-next.json`, frozen; 4,406 s of pulls, 23 / 58 / 38 / 13 knocks): × 0.25
  a 1,000 rpm (0.17 to 0.42), × 1.63 a degree of the cylinder's own spark (1.46 to
  1.73), × 1.70 for 10 °C of intake air (1.09 to 2.09). At 5,000 rpm, 22° and 15 °C:
  0.028 / 0.130 / 0.077 / 0.018 knocks a 10 s.
- **KO, a slope by the spark of each cylinder's own**, frozen beside it: × 1.70 / 1.55 /
  1.72 / 1.77 a degree as fitted — alike, and worth its numbers only if the new drives
  say so.
- **S3″ asks of a warm idle**: the coolant at 80 °C and over besides. Read so, the third
  round has `162` not asked and the rule holds — after the fact, so it counts for nothing.
- **B1″**: over its own doubt on two thirds of the captures.
- P1 to P3 are not asked again without a network taught again: what stood was a curve.

### The fourth round, its first two captures (30/12/2026)

`165` and `166`, release 19's first idle and first drive, came to `main` an hour and more
after the rules. Three captures with a voice are wanted by every rule but K3″, so
**these are figures and one verdict**:

- **K3″ inside, the four together and each by itself**, over the pulls from 3,800 rpm:
  cylinders 1 / 2 / 3 / 4 counted 0 / 2 / 6 / 0, foretold 2.7 / 7.0 / 4.1 / 1.7, 8 for
  15.6 in all. K1″ and KO have one voice, the right way both (+1.17 and +0.32). **The
  line asks of full throttle alone**: cylinder 2's knocks at part throttle under 2,700
  rpm on `166` are outside every row it was fitted to.
- **Over 5,900 rpm the four are near and the cylinder is wrong.** The owner held it there on
  purpose: 54.5 s, up to 21 s in one pull, where no capture before held it over 5 s (68 s in
  all, no knock). Counted 0 / 0 / 5 / 0, foretold 0.9 / 3.0 / 1.8 / 0.6. The five came 2 to
  10.5 s behind 5,900 rpm and 20 to 30 s into a pull in 4th, so the heat of the hold and the
  engine speed itself are not told apart. One drive; the lines stay as they are frozen.
- **S1**: the cell's lively speed on `166` 2.6 / 5.2 / 5.7 % by band, "nothing changes"
  7.3 / 36.6 / 37.7.
- **The cell taught on over the orders is under the kept one in every cell of both**: on
  `166` 0.6 for 0.8 % at the calm idle past five seconds, 5.1 for 6.3 lively; on `165`, a
  first idle after a write, 7 for 21. `again` is not: 25 on `165`, 6.6 lively on `166`.
  Blind, and one capture short of a verdict.
- **S3″** not asked of either (`165` cold and on a write's idle air, `166` eight tenths
  inside); **S2** one touch, the hybrid's peak 2.4 % off.

### What a larger network has to beat (30/12/2026)

Written before one is built, from the third round's figures: the incumbent of every
question a network here answers. A larger one is taught on what the incumbent was, or
both are taught anew, and is judged by the same rule on captures behind its weights.

| the question | who holds it, and how large | what has to fall |
|---|---|---|
| the air through the plate | step 2's network, 41 weights | the median 3.4 % with the plate open; at the idle and part throttle a map read between its points is as good, so there is nothing to win |
| the engine's own speed, calm | "nothing changes", 0 | 0.7 % within 5 s; past it step 3's cell, 4,578 weights, 2.4 % |
| … lively | the cell to 5 s, 2.8 and 5.4 %; the hybrid, 42 weights, past it, 16.7 % | both, by one model |
| a spark nobody answers | the written law, 0 learnt | up by some 30 rpm for 3° — as a cause and not as the law's copy |
| a touch's peak | the hybrid | 7.9 % |
| the idle's next half turn | the transformer, 34,209 numbers | −2.765 nats, and the grade within a tenth on 8 of 11 |
| the scatter by the conditions | a line in the lambda controller | its gain, 0.33 / 0.19 / 0.03 |
| the torque in a pull | a curve, three numbers | 8 Nm from capture to capture, most of it the road's |
| the knock | a line, 7 numbers | K1″ to K3″; 132 knocks on file in all |

**Two of these are worth a larger network and the rest are not.** The lively speed past
five seconds is missed by a sixth, and the idle's order is the one question here whose
answer grew with every number spent on it so far. For the air, the pull and the
knock the limit is the recordings, not the weights: a map, a curve and a line stand
level with networks that had more to say.

**The first one asked is the idle's** (`teach.py --lm larger`; the rule written here
before it was taught): a transformer of six times the numbers, on the half turns the
kept one learnt from. *Worth its numbers* where its likelihood is the higher on two
thirds of the third round's captures with 5,000 half turns and by a hundredth of a nat
over all of them. Those captures are behind both networks' lessons, and their score for
the kept one had been read: no blind test.

**Its score** (`lab/idle-lm-larger.json`; 217,473 numbers, 4,000 steps, the weights
outside the repository): −2.756 nats a half turn for the kept one's −2.765 — **the
higher on every one of the eleven captures, and by 0.009, a tenth short of the
hundredth asked: not worth its numbers.** The kept one stands. Six times the numbers
heard a little more of the idle's order in every stop, so there is a little more to
hear; it is a small part of what the best table lacked
beside the kept one (0.114).

## A whole drive at the desk (`drive.py`; 30/12/2026)

Step 4's last part: an image's own program, from its reset, drives the learnt engine in
the car's gear with the driver's foot alone given. `ecu/m59replay.py` puts a recording's
air, speed and probes on the board and reads what the ECU answers; here the engine makes
them itself. What is taken from the recording, what is the program's and what the
engine's is in the tool's docstring, and so are its four rules, which went to `main`
before a whole drive was run.

`146` on release 15 and the evening of `162` and `164` on release 18 with the spark the
car had kept over CAN, asked for on the desk's bus as it was at the car; the mixture still the idle's; pieces of 30 s,
each begun at the recording's speed, a flat road (`lab/drive.json`):

| | `146` | `162` | `164` |
|---|---|---|---|
| pieces, of them at full throttle | 49, 5 s | 63, 633 s | 50, 447 s |
| **the road speed 10 s on**, km/h off the car's (r.m.s.) | 3.1 | 4.3 | 4.9 |
| … by the ECU's own torque, the same car and road | 4.6 | 4.6 | 5.3 |
| … held as it was | 21.2 | 17.7 | 17.5 |
| … 30 s on, the desk / the ECU's torque | 4.4 / 7.8 | 9.6 / 10.8 | 9.6 / 11.4 |
| the load, `A6`: open plate / full / let go | 4.0 / 4.3 / 1.9 | 3.4 / 3.9 / 1.1 | 4.1 / 3.9 / 1.7 |
| its cap | 1.1 / 4.4 / 1.3 | 0.7 / 1.0 / 0.9 | 0.8 / 0.7 / 0.8 |
| the spark, deg | 1.7 / 1.1 / 2.7 | 0.8 / 1.2 / 0.8 | 1.3 / 1.3 / 1.6 |
| the lambda controller's swing at an open plate, s, the desk / the car | 0.82 / 0.58 | 0.66 / 0.52 | 0.68 / 0.55 |
| W1 the speed | holds | holds | holds |
| W2 the load, its cap, the spark | *does not hold* | holds | *does not hold* |
| W3 no reset, hardly a fault | holds | holds | holds |
| W4 the swing | *does not hold* | *does not hold* | *does not hold* |

With the car's own road speed given, `146` holds W2 (2.7 / 2.8 / 0.7 of the load, 1.0 /
0.6 / 2.1° of spark): what puts it over on the flat road is mostly the engine at another
speed than the car's, up or down a hill the desk does not know.

- **It runs, and it goes where the car went**: 162 pieces, 81 minutes, no reset, and the
  speed a little nearer the car's than the ECU's own torque puts it. That margin is thin
  on `162` and `164` (0.3 and 0.4 km/h), and the hills are in both.
- **W2 misses by little**: a tenth of `A6` at an open plate on `164` and `146`. `146`'s
  full throttle is five seconds, no reading.
- **The mixture off the idle is the weak part, and W4 says so on every drive.** The
  controller swings a quarter to two fifths slower than the car's; at the idle, where the
  gas's way to the probe was fitted, it swings as the car's (2.04 s for 2.01 on `146`).
  At full throttle the probe reads 0.18 V under the car's on `162` and `164`. The gas's
  time by the air, and the probe's voltage in a rich mixture, are general knowledge here
  and fitted to nothing.
- **Between gears it falls short**: the driveline open, the engine is 150 to 240 rpm off
  and the spark 4 to 7°. The clutch is on no frame.
- **The faults it filed are the desk's**: both knock sensors "signal too low" and the
  throttle's drive in a piece or two of a drive (it hears no engine, and its plate is
  turned by a recording), one record of no P-code, and P1300 once on `164`, not looked
  into. The car filed none on the three drives.

**The mixture made for a drive, and the drives asked again** (the same evening). Two
constants were the idle's and stayed so at fourteen times the air: the gas's mixing at the
probe, now by the exhaust's flow, and the wall's film, now by the engine cycle; and the probe
reads over the idle's 730 mV in a rich mixture. Set on six steady stretches of `159` and
`161` (on one of them the desk's loop never closed) and on the full throttle of `156` to
`161`; W5, the probe's level at full throttle, written before a drive was run.

- **The first run, one piece in three: W4 held on all three** (0.46 / 0.50 / 0.48 s for 0.52 /
  0.53 / 0.47 on `162` / `164` / `166`) **and W5 on none** (0.12 / 0.16 / 0.07 V low). The
  fault was in the start: for a hundred seconds behind one the ECU waits up to ten seconds of
  an open plate under 4,200 rpm before it takes full load, and every piece began seconds
  behind a start (`ecu/README.md`, *Who closes the loop, and when*, which had this wrong too).
- **The second, the engine long since started, the same rules, on pieces the first had not
  asked**; `162` and `164` had been run whole above, `166` never:

| one piece in three | `162` | `164` | `166`, release 19 |
|---|---|---|---|
| pieces, of them at full throttle | 21, 260 s | 17, 206 s | 47, 249 s |
| the road speed 10 s on, km/h: the desk / the ECU's torque / held | 4.6 / 4.9 / 17.7 | 3.8 / 5.0 / 18.7 | 4.9 / 6.4 / 18.3 |
| … 30 s on | 9.0 / 10.8 / 36.5 | 9.6 / 13.7 / 36.7 | 7.4 / 11.6 / 34.5 |
| the load, `A6`: open plate / full / let go | 3.5 / 3.9 / 1.2 | 3.9 / 3.9 / 1.7 | 3.5 / 4.2 / 1.4 |
| the spark, deg | 0.9 / 1.1 / 0.8 | 1.1 / 1.3 / 1.7 | 1.2 / 1.4 / 1.3 |
| the controller's swing at an open plate, s, the desk / the car | 0.48 / 0.52 | 0.54 / 0.59 | 0.49 / 0.51 |
| the front probe at full throttle, V off the car's in the mean | +0.00 | −0.01 | +0.02 |
| W1, W3, W4, W5 | hold | hold | hold |
| W2 the load, its cap, the spark | holds | holds | *does not hold* (4.15 for 4 at full) |

In the held stretch of `166` over 6,000 rpm the desk's load stood 6 to 8 of `A6` under the
car's: the air there was learnt from a few seconds a capture.

**What it is for**: how an image behaves in a drive of the car's before it is written —
where the load, the cap and the spark stand, whether it runs through — set beside the
image before it on the same drive, which is the next section. **What it is not for**: a knock
(the desk has none, ask `knock.py`), a change of gear, a cold engine,
or a figure finer than the table's. Some forty minutes of four processors a drive,
`--every 3` a third of it.

## A new image beside the one before it (`beside.py`; 30/12/2026)

*The owner*, 30/12/2026, asked what the learnt engine is good for: the first of its two
standing uses. **Every new image, behind the gate and before its write, is driven beside the
image in the car** on the newest capture with a stand and pulls in it; the answer goes into
`lab/beside.json` with the image's commit, and `test_beside.py` is red until the newest
release has one.

```
python3 lab/beside.py run IMAGE_IN_THE_CAR NEW_IMAGE 166 --expect "3 full 5880-6600 load 117- = -1.5" --write
```

- **Same foot, same gears, same burns.** Both images get the same pieces of the drive and the
  same start, every burn the mean one, so what the hills, the clutch and the learnt engine get wrong is
  in both and falls out.
- **What two runs differ by for nothing is measured, not assumed**: the image before is run a
  second time on another draw — **another start, no scatter of the burns** (the audit's A036.7: the
  meter's noise at the idle a piece begins from, and from there the slow loops, the controller and the
  crank a little elsewhere). What a burn's own scatter would do is not asked. The rule (B0 to B6, in the tool's docstring) reads the new one
  against that.
- **`--expect` is written before the run**, from the image's changelog. A difference foretold is
  no fault; one nobody foretold is named, and so is one foretold and not there.
- **NOT PASSED refuses no write**: it is looked into, said to the owner and his to decide. The
  gate's verdict is the one a write asks for; this engine is a learnt one, and `numpy` is no
  part of `ecu/`.

**A band B3 names is asked again**: `python3 lab/beside.py again BEFORE AFTER "19 20 166 1/3+1"`
runs every piece it comes from on eight more draws of both images and makes B3's own figure of
each: the same engine speeds against each other, what was foretold left out, the two images of a
draw paired, **each speed by what it weighed when the band was named** (to the audit's A036.8a the repeat
weighed them by its own two runs, and +2° named was nought asked again of the very same traces); a speed that does not come
in eight draws leaves the figure untold. **It stands, it is level, or it is not told, and only level passes** (the audit's
A036.8; to 31/12/2026 the mean of the whole band on three pieces, and "does not stand" passed).
**Fifty burns all three runs have in common** are wanted of every band and of what is foretold,
each 80 rpm weighed by the fewest any of them has there (A036.9). A rule B0 wants the two runs of the image before to
differ in nine pieces of ten: that there is something to read against, not that it is a calibrated error.

### Release 22 beside release 21, on `169` (2/1/2027)

**PASSED, on a third of the drive** (`1/3`, 25 pieces of half a minute, 75 runs; the other two thirds not asked), foretold before the run: nothing named, in any state. **The two read alike to the last figure**:
the load, its cap, the lambda controller, the front probe and the spark of every cylinder differ by nought in all 120 bands, where release 21's own two draws differ in 25 pieces of 25. That is what three bytes of data, one of them the pace, should do.
**What it does not say**: anything of a slower release. The desk takes the throttle body's way from the recording, so the pace has nothing to let go more slowly here; that it acts is the gate's to show (*the dashpot's pace at a release*) and the car's (`169` to `171`).
Faults 29 and 39 in the desk's numbers were filed in one piece by both images alike; the car filed none. Beside the car W1, W3 and W4 hold, W2 for neither.

### Release 21 beside release 20, on `166` (1/1/2027)

**PASSED, on a third of the drive** (`1/3`, 47 pieces of half a minute, 141 runs; the other two thirds not asked), what the image moves written before the run: cylinder 3 two steps later over 5,880 rpm at a load of 110 to 116 as well.

| the rule | `1/3` |
|---|---|
| B0 release 20's two runs differ; burns with a scatter of their own | 47 of 47; none |
| B1 resets, faults | none; none that release 20 does not file as often |
| B2 the load at part throttle, `A6`; at full throttle | 0.13 for 0.13; 0.17 for 0.24 |
| the lambda controller at part throttle, % | 1.6 for 2.0 |
| B3 the spark by cylinder, state and 400 rpm | 148 bands, none named |
| B4 the road speed at a piece's end | holds |
| B5 holes in the load, the controller carried lean | none in any run |
| B6 cylinder 3 at full throttle over 5,880 rpm at a load of 110 to 116, −1.5° foretold | **−1.44°**, 323 burns in common |

**What it does not say**: the pace stood at 0 all through, so nothing of a slower release; cylinder 2's quarter is asked by the gate alone, no burn on the learnt engine having a knock. Under what is named, and so only noted: 2 and 4 with the driveline
open at 2,000 to 2,400 rpm −1.6° (its error 0.5°) and −1.1° (0.5°), 3 at 2,400 to 2,800 −1.4° (0.5°), 1 and 3 with the pedal let go at 2,800 to 3,200 +0.6 and +0.5° (0.2°); the image moves no spark there, and of 148 bands some lie so by
chance. Beside the car itself both read alike again: W1, W3, W4 and W5 hold, W2 for neither (the load at full throttle 4.22 and 4.21 off, 4.0 wanted).

### Release 20 beside release 19, on `166` (31/12/2026)

**By the rule as it stands now every piece of the drive the comparison takes has been told, a third at a time** (47 pieces of half a minute each, 141 in
all: the cold start, the long standing and what falls short of a piece are left out; each image and release 19 a second time): **two thirds PASSED, one did NOT**, B3 with its one named band the only rule that
fell. **So the drive as a whole has not passed.** That band asked again on sixteen draws (`again`, the number fixed before the first; 60 to 72 burns in common a draw, each engine speed
in all sixteen): **−0.46 ± 0.21°, NOT TOLD** — neither level, which wants the whole of it at or under 0.4°, nor standing over it. The −3.13° it was named by does not come back; a few tenths of a degree, up to
some 0.9°, are not ruled out. No draw is added: asking on until it passes would be no test (the audit's A036.7, A036.8).

| the present rule | `1/3` | `1/3+1` | `1/3+2` |
|---|---|---|---|
| the verdict | **PASSED** | **NOT PASSED** (B3) | **PASSED** |
| B0 release 19's two runs differ; burns with a scatter of their own | 47 of 47; none | 47 of 47; none | 47 of 47; none |
| B1 resets, faults | none; none that release 19 does not file as often | the same | the same |
| B2 the load at part throttle, `A6` | 0.11 for 0.14 | 0.10 for 0.12 | 0.11 for 0.13 |
| at full throttle | 0.15 for 0.21 | 0.19 for 0.20 | 0.12 for 0.19 |
| the lambda controller at part throttle, % | 1.3 for 1.8 | 1.5 for 1.9 | 1.5 for 1.8 |
| B3 the spark by cylinder, state and 400 rpm | 148 bands, none named | 151, **one named: cylinder 2, driveline open at 2,400 to 2,800 rpm, −3.13°**, 67 burns in common | 144, none named |
| B4 the road speed at a piece's end | holds | holds | holds |
| B5 holes in the load, the controller carried lean | none in any run | none in any run | none in any run |
| B6 cylinder 3 at full throttle over 5,880 rpm, −1.5° foretold | −1.33°, 404 burns in common | −1.26°, 610 | −1.32°, 279 |

**A rule that holds says that the difference is within the rule, not that there is none.** In the other two thirds the named band reads +0.47° (its error 0.57°) and −0.96° (0.43°), under what is named; where it
was named the other three cylinders lie the same way, −1.3 to −2.6°. Standing at 400 to 800 rpm the new image's spark lies 1.5 to 1.9° earlier on all four in
`1/3+2`, some two of its own errors and not named, and does not come back in the other two (−0.24 to 0.00°, −0.22 to −0.06°).
"0.11 for 0.14": the new image lies 0.11 from the old one, which lies 0.14 from itself on another
start. Cylinder 3's
is under 1.5° for the burns at the band's edge, where the engine is under the rule's speed or
load a pass before; under a load of 117 it does not have the two steps at all
(release 21 gives them from 110 on). **Beside the car itself**, which is `drive.py`'s question and no part of B0 to B6, both read alike: W1, W3, W4 and
W5 hold in every third; W2, the load at full throttle within 4.0 of the car's, holds for neither in `1/3` (4.23 and
4.22 off, release 19 and 20) and in `1/3+1` (4.15, 4.16), and for both in `1/3+2` (3.62, 3.61).

**What the first runs taught of the rule** — history: the older rule on `1/3` and `1/3+1`, no verdict of it standing any more. As it was written on 30/12 B3 named two bands
on the first third, cylinders 1 and 2 with the driveline open, +1.0° and +0.5°, on cylinders
release 20 does not touch. **By the same rule release 19 did not pass beside itself**, on four
bands one way round and seven the other. A band's yardstick was its own difference on one other draw; at a shift the spark
hangs on the instant, and whole pieces lie 2° apart by nothing. It is now what chance leaves of
a band by its pieces, over every band of the state. That was written and pushed before the other
third was run, and there it named one: cylinder 2, driveline open at 2,400 to 2,800 rpm, −3.3°,
where the first third had +0.5°. Asked again on the three pieces it came from, six more draws
of both images gave −1.25 ± 0.56° and sixteen −0.84 ± 0.37° (the last ten alone −0.6 ± 0.5): **by
that older rule it did not stand, and it shrank as it was asked; a few tenths of a degree in the moment
of those three shifts, no torque on the wheels, are not ruled out.** One of the three ends at
8.7 or at 17.4°, the one or the other on either image.

**Would it see a change?** Release 19 beside itself with the tuning asked of one of them (`--tune
"19: full 4000=-2"`, 12 pieces; the request drops the image's own set, so 2 and 3 lose their two
steps later): NOT PASSED, cylinders 2 and 3 at full throttle +1.5° at 4,800 to 5,200 rpm and +1.3°
at 5,200 to 5,600, as they should. The two steps at 4,000 rpm themselves, some 60 burns a
cylinder in one piece, lie under what it names (−1.3° there): **a change of a degree in a band the drive passes in
a second or two is not found unless it is foretold.**

**What it cannot say**: a fault filed in one piece or the load of a minute's standing can fall so by
itself — release 19 beside itself had both. The idle is `idletwin.py`'s and the gate's.

## The engine's air, ten captures at a time (`health.py`; 30/12/2026)

The second standing use. `airnet.py`'s network keeps what air this engine drew in December
2026; **with every tenth capture the last ten are read against it**, as the step `air` of
`tools/aftercapture.py`. The network's own misses are taken off by reading each cell of
plate and engine speed against the captures `119` to `150` in the same cell: without that the
later drives, longer at high revs, read 2 to 4 % low at full throttle and up to 14 % high at
20 to 40 degrees over 3,800 rpm, all of it the network's shape.

| per cent of air off the base | idle | light, 4 to 20° | open, from 20° |
|---|---|---|---|
| one capture of the base against the rest: standard deviation, the largest | 1.1, 3.1 | 0.6, 1.8 | 1.3, 2.3 |
| the middle of ten of them, the largest | 0.7 | 0.1 | 0.5 |
| **`151` to `160`** | **+0.0** | **−0.2** | **−1.4** |
| **`161` to `170`** | **−1.8** | **−1.3** | **−1.4** |

**The limit is 2 % on the middle of ten**, three times what such a middle strays by. `151` to
`160` hold, and so do `161` to `170`, nearer it: `169` alone lies −4.3 / −4.0 / −4.4, every region alike, which is the
meter's or the weather's way and not a leak's or a valve's (*reasoned*). One capture alone says little: the days' pressure is in it, and no frame carries
that. What a move could be, and that **air let in behind the throttle does not show here at
all**, is in the tool's docstring. The next is read with `180`.

## The two other ways of teaching the cell, tried (`causes.py`; 30/12/2026)

Step 3's cell learnt the regulator: a spark 3° earlier with nothing answering, and it
has the speed fall. F15 named two rivals to teaching it on recordings alone. Both start
from the kept cell and teach it on; the rules went to `main` before either was taught.

- **`law`**: every recorded window once more with a spark, a plate or both moved by a
  chance amount for a stretch of it, and what step 4's engine says that does put on the
  car's own air and speed.
- **`orders`**: the stops in which the ECU changed its idle's setting block by block
  (`135`, `137`, `141`, `142`, `144`, `145`), so that no one law read backwards fits.
- **`again`**, the control, *thought of when the two had been scored*: the same teaching on
  the old recordings and nothing else.

The median miss of the engine's own speed on `129`, `132` and `134`, %, and what each
says of the spark there:

| | calm to 1 s | 1–5 s | 5–30 s | lively to 1 s | 1–5 s | 5–30 s | 3° earlier, after 1 s / 6 s |
|---|---|---|---|---|---|---|---|
| the kept cell | 0.7 | 1.0 | 0.9 | 3.8 | 12.0 | 11.0 | −22 / −11 rpm |
| `law` | 1.6 | 2.4 | 2.1 | 4.0 | 11.1 | 12.8 | 0 / +3 |
| `orders` | 0.7 | 0.8 | 0.7 | 3.9 | 10.3 | 8.3 | −23 / −12 |
| `again` | 0.7 | 0.9 | 0.8 | 3.9 | 11.3 | 8.9 | −22 / −13 |

| | C1, the cause (+15 to +45 rpm) | C2, the price | C3, on `147`–`164` against the kept cell |
|---|---|---|---|
| `law` | *does not hold* | *does not hold* | *does not hold*: loses in five cells of six |
| `orders` | *does not hold* | holds | holds, and gains in all six |
| `again` | *does not hold* | holds | holds, and gains in four |

- **One spark cannot be both a cause and a gauge.** In every recording an earlier spark
  says the car was slow; in the simulated half it makes the engine faster. The cell is
  shown no difference between the two, and answers with their mean: nothing for the
  spark, and a calm idle followed twice as badly. The plate it did learn: +16 rpm
  for a count, where the kept cell has none.
- **The orders teach no cause either.** They change *how* the regulator answers, never
  whether it does.
- **Most of what `orders` gained was more teaching.** Against the control it gains at the
  calm idle, to a second and past five, and nothing is shown elsewhere. The kept cell
  had not been taught to the end.
- **What would do it** (*reasoned*): the regulator's own part of the spark given to the
  cell apart from the rest, by its rule in the image's program, or the law written, which is step 4 and answers it today with nothing learnt.

**Step 4's engine stays the one under a program**, and the kept cell stays kept: the
fourth round's S1 and S3″ are asked of frozen weights. `orders` is its rival there
(`causes.WAYS`; learnt to `145`), and only captures behind `164` decide between them.

## A small language model (`lm.py`)

*The owner's*, 25/12/2026: a small language model of his own, for the learning of
it — first on this repository's text, then the same code on the idle. Steps 2 to 4
learnt a mean and step 5's first network how the scatter goes with its conditions; a
language model **answers with a distribution over what comes next, and a sequence is
drawn from it**, a token at a time. The idle's grade is scatter, and a model of the
mean idles smooth. **Asked: does a model of the next token, taught on nothing but the
half turns' own order, idle as rough as the car?**

**The rules, written before a score was read** (28/12/2026; `lm.gains()`,
`lm.draw_rules()`). A half turn of the crank is a token, its speed less the one
before in halves of an rpm; beside it the speed against the 96 before and the
cylinder that comes next; nothing said of the mixture, the spark or the setting. The
rivals, on the same half turns: each cylinder's histogram over the captures taught on;
the stop's own histogram, no order; a line in the twelve steps before with the stop's
own spread.

- **L1, the likelihood** of the half turn that came: the model *gains* on a rival
  where its likelihood is the higher on two thirds of the captures with 5,000 half
  turns, three at least, and over all of them.
- **L2, the draw**: every 1,600 half turns it is shown the 96 before and left to idle
  for 1,600, twice. *The grade is the car's* where its `IdleHealth` is within a tenth
  of the car's own next minute on two thirds of the captures, three at least; *the
  falls are the car's* where its falls over 10 rpm are within a half of the car's and
  nearer them than the line's draw, on two thirds.
- **`144`–`146` are what it was developed on**, no blind figure: the blind score is the
  captures after `146`, by these rules and the weights as committed.

**On the repository's own text**, a byte a token (6.84 million characters to learn
from, one file in ten left out by its name and scored, 1.06 million; the auditor's
directory in neither): 875,520 numbers, 128 characters looked back over, 2,000
steps.

| bits a character | |
|---|---|
| counted, the 0 before | 5.005 |
| counted, the 1 before | 3.870 |
| counted, the 2 before | 2.874 |
| counted, the 3 before | 2.262 |
| counted, the 4 before | 2.035 |
| counted, the 5 before | 1.989 |
| **the transformer** | **1.901** |

**It writes the repository's shape and none of its sense.** 0.09 bits a character under
counting five characters back, some 4 % fewer; asked to go on from "The idle", it
answers with "fuel cut (before the engine it; the ECU round on the same stack, and
whether the driver is clamp one logs into a standing": whole words, a document's
references and its line breaks, Python's indents after `def`, and no statement in it to
be believed. It was taught for 2,000 steps on four processors, and its loss was still
falling (1.284 to 1.251 nats over the last 500). Its weights are outside the repository
(`text-lm.json`, 2.3 MB, in `LAB_TABLES`); its score and three of its passages are in
`idle-lm.json`. `lm.py text --say "The idle " --seed 2` plays with it, some fifth of a
second a character.

**On the idle** (483,018 half turns of 20 captures, `120` to `142`, to learn from; 34,209
numbers, 4,000 steps, some six minutes of four processors). `144`–`146`, 167,906 half
turns, each asked with its 96 before:

| nats a half turn | `144` | `145` | `146` | all |
|---|---|---|---|---|
| **the transformer** | −2.742 | −2.766 | −2.704 | **−2.729** |
| a table by the cylinder and the line's mean | −2.848 | −2.887 | −2.816 | −2.841 |
| the line, the stop's own spread | −2.872 | −2.910 | −2.832 | −2.862 |
| each cylinder's histogram, the taught captures' | −2.905 | −2.936 | −2.886 | −2.903 |
| the stop's own histogram, no order | −2.992 | −3.016 | −2.945 | −2.974 |

The car's next minute and each model's own, from the same 99 prompts (`IdleHealth`; the
steps' scatter, rpm; falls over 10 rpm and weak strokes a thousand half turns; the slow
swing, rpm):

| | `144` | `145` | `146` |
|---|---|---|---|
| the car | 23.7 · 2.51 · 1.6 · 2.8 · 3.3 | 24.8 · 2.55 · 1.5 · 3.1 · 2.9 | 21.5 · 2.39 · 1.2 · 1.9 · 3.1 |
| the car, the minute before | 24.0 · 2.52 · 1.7 · 3.0 · 3.3 | 25.0 · 2.57 · 1.5 · 3.2 · 2.9 | 21.6 · 2.40 · 1.3 · 2.0 · 3.1 |
| **the transformer** | 26.4 · 2.65 · 2.2 · 3.5 · 3.1 | 27.2 · 2.68 · 2.4 · 3.5 · 3.1 | 26.5 · 2.64 · 2.3 · 3.8 · 3.2 |
| the line and a bell | 29.0 · 2.90 · 0.7 · 1.7 · 3.1 | 29.6 · 2.95 · 0.8 · 1.9 · 3.1 | 25.8 · 2.74 · 0.6 · 1.3 · 2.9 |
| the stop's own histogram | 29.5 · 3.20 · 2.8 · 7.5 · 4.2 | 29.1 · 3.05 · 2.6 · 6.3 · 4.0 | 26.2 · 3.03 · 2.4 · 4.8 · 4.0 |

- **L1: it gains on all four**, on every capture: 0.11 nats a half turn over the
  nearest, the half turn that came 1.12 times as likely. The order of the half turns
  holds more than twelve steps on a line say.
- **The fourth rival and the third's edges came after the first score was read**, and
  are no part of the rule as written. The bus gives the speed in quarters of an rpm, so
  an even token holds three of the quarters and an odd one a single one; the line's
  smooth bell did not know it and stood at −2.99, *under* the plain histogram: half
  of what the transformer first seemed to gain on it was that comb. The table was added
  because the three were weak. The gain stands against both.
- **L2: neither the grade nor the falls are the car's** by the rule (one capture of
  three each: `IdleHealth` 11, 10 and 23 % over the car's, the falls 1.3 to 2.0 times).
  **It does idle rough, and with the falls a bell does not have** — the line's draw
  has half the car's —, its slow swing within a tenth of the car's.
- **What it idles is the mean of the stops it was taught, not the stop it was shown**:
  26.4, 27.2 and 26.5 whichever of the three it goes on from, 2.2 to 2.4 falls a
  thousand, where the taught stops have 26.9 and 2.6 by the same measure (one minute in
  four; 36 on release 10's, 21 on release 13's). *Reasoned*: 96 half turns, 3.6 s,
  hold too few falls to tell a calm stop from a rough one — and "the last minute again",
  which knows nothing but the level, is within 2 % on every capture. A longer look back,
  or the stop's level given beside the tokens, is what it would want next.
- **So**: a second engine for the twin it is not. As a reading of what the half turns'
  order holds beyond a line it says there is something, 0.11 nats, and not what.

`lab/idle-lm.json` (123 kB) keeps the weights as 16-bit floats, the rivals and the
score; the text's weights stay outside the repository.

## The trim's target, asked of the stops (`target.py`)

No network: the ECU's own evaluations of the warm stops, moved by what each
cylinder's fuel does to its roughness, the trim's rule run on them with another
target, the counts of 4 units and over summed (*the owner*, 28/12/2026: the
study release 15's target came from kept as one command, to be made again once
more stops are in). What it assumes and cannot say is in its docstring, what it
gave in `docs/engine-health/evidence.md` S3, *The trim's target by the counts*.

- **Release 15's stops**: `python lab/target.py THEM --target 1=-0.3 3=-0.3`
  asks what release 14's target would have counted on them; `--grid` where the
  fewest counts lie. Under a hundred counts it says that chance alone moves
  them as far.
- `--release 14` replays every capture on that image's centre, as the table in
  `evidence.md` was made: −15 % for release 15's target, 183 to 156. Each
  capture on its own image's centre: −16 %. Release 12's stops: +3 % (−3 to
  +11), no gain.
- **Release 15's first two stops** (`146`, 28/12): its own target replayed 74 counts
  for the car's 72; release 14's target on the same evaluations 5.0 % fewer (−12 to
  +1), the four level 8.2 % fewer — no verdict, the tool's own last line: more stops
  first.
- `lab/c67/` is the car's own first reading, as the laptop wrote it 27/12: the
  counts by the byte a cylinder stood on, which `target.py` does not print.

## Step 6 — the car as the engine's scale (`road.py`)

*The owner's*, 26/12/2026: why was the engine off the idle taught on 69 s, with
so many drives on file — go on with more; and the drive itself next: the spark's
maps and its retard by the intake air, the fuel at a light pedal, the injection's
end.

**Why 69 s**: steps 3 and 4 learn the engine from its own speed, and that is the
engine's only while nothing else holds the crank — standing, out of gear. In
gear the speed is the road's. And of the 138 fixtures only `117` on carry the
air, the plate, the spark and the probe a hundred times a second (0x6B4 to
0x6B6): the 4.8 hours those steps read *are* every such capture.

**In gear the car is the scale** (`road.py`): the gear by the engine speed a
km/h, and what the engine gives at the crank is what speeds 1,350 kg up, less
what the road takes. A row is half a second in one gear, the clutch closed and
the brake let go, by the adapter's clock: **6,365 s of them** in `120` to `137`
— 1,236 s in 3rd, 1,160 in 4th, 3,917 in 5th.

**Full throttle is where the scale is fair** — the foot gives all, whatever the
road — and there, on 313 s that no step was taught on:

| Nm at the crank | the road | the ECU's own | step 4's law | the twin's law |
|---|---|---|---|---|
| 4th, 2,600–3,400 rpm | 142 ± 1 | 155 | 135 | 214 |
| 4th, 3,400–4,200 rpm | 146 ± 1 | 161 | 145 | 235 |
| 5th, 3,400–4,200 rpm | 149 ± 1 | 165 | 148 | 240 |
| 5th, 4,200–5,000 rpm | 148 ± 2 | 171 | 153 | 253 |
| all of it | **146** | 161 | **143** | 232 |

- **Step 4's law, taught on 69 s out of gear and never over 2,700 rpm, is
  within 3 Nm of the road at full throttle to 5,000 rpm.** The twin's own law,
  the idle's, has half as much again: it was never meant for it.
- The ECU's own figure (0x280's torque byte at canfuel's 1.06 Nm a bit, less the
  drag it reckons) stands 15 Nm over the road: the gearbox and the tyres take
  some 5 %, and **the road itself is only known to some ten Nm** (below).

**What the scale cannot weigh.**

- **The road's slope is in every row** — a per cent of gradient is 0.1 m/s² —
  and it comes to nought over many drives only where the foot does not answer
  it. At a held speed the driver gives more uphill: of 4,566 s at a held speed
  the rows at A6 55 to 80 have the road at 32 to 46 Nm where the ECU and step 4
  both have 53 to 64, and at 80 to 110, 35 to 58 against 82 to 95. **Under full
  throttle the road cannot check an engine.** There step 4's law and the ECU's
  own figure, which share nothing, are 9 Nm apart at the mean.
- **The road's drag and the motored engine are not told apart**: 262 s on the
  fuel's cut in gear, and fitted free the road comes out with a drag area of
  1.7 m² and a rolling drag under nought. With the car's published shape
  (0.012, 0.80 m²) the motored engine reads 8 to 29 Nm where the ECU reckons
  22 to 35 — and from −15 to +33 capture by capture in one gear at one speed:
  the hills again.
- **What a degree of spark is worth cannot be read off the spark as it stands**
  (`--spark`): inside cells of the gear, 250 rpm and 8 of A6 a degree earlier
  "is worth" −1.7 ± 0.3 % of the torque at a light load and +10.5 ± 1.8 at a
  high one. The spark stands where the map, the knock control and the intake
  air put it, and each has a cause of its own: step 5's first network again.
  And an experiment would not do it either (*reasoned*): 1.5° at a light load are half a
  newton metre, 0.004 m/s² in 5th, against 0.1 m/s² of road in every half
  second — an hour and a half of alternation for two errors.

**So, of the drive's four questions** (*reasoned* from the above):

- *The spark's maps and the retard by the intake air*: the torque side cannot
  be measured on the road with what the car carries; what can is **the knock's
  frontier** — the ECU's own knocks by the engine speed, the spark and the
  intake air (`ecuframe.py --knocks`, `knockscan.py --cells`), which every pull
  adds to — beside the ECU's own best spark (`sparkmap.py best`). The model of
  the knocks by those three is *Step 7*'s, below.
- *The fuel at a light pedal*: `probedrive.py` reads it from the probe's ripple,
  cylinder by cylinder; a network has nothing to add to three minutes a step.
- *The injection's end*: off the idle it was never moved on the car, and
  nothing learns what was never varied. At the idle `abtest.py` has it.
- *The twin replaced by a network*: the ECU's side is its code and stays code;
  the engine's side is learnt wherever a recording holds an experiment — step
  4's work of a burn, step 5's scatter — and the twin asked the network at
  every burn (a line of three numbers since 28/12). Where there is no experiment the network learns the regulator
  (step 3) or the day (step 5), and the twin's reasoned figure is the better.

**What would make the road a scale under full throttle too**: the slope.
*The road's slope from a phone* and *The drag*, below, gave both.

`test_road.py` holds the rows and the torque to a drive made up.

## The road's slope from a phone (`slope.py`)

*The owner*, 28/12/2026: the coast-downs of `docs/engine-health/plan.md` were not
driven for the wind, and a phone recorded GPS and its barometer through the night's
search for the spark instead — three recordings of a sensor logger, a second a row,
over `148` to `154`. **The recording is his and is in no repository**: it holds where
he drives. `slope.py` reads its time, speed, height and heading and never the place,
and prints none of them by place; a directory of it is given on the command line and
left where it is.

**What `road.py` could not know.** In gear the car is the engine's scale, and the
scale's zero is the road: one per cent of slope is the car's weight on it, 11.5 Nm at
the crank in 5th and 9.3 in 4th. `road.py` takes the road as level and says so; a
drive parts from the next by 4 to 9 Nm for it.

**How it is read.**
- **The two clocks by the speed**: the phone's speed is slid along the bus's road
  speed for the shift and the scale that fit best (`lag()`), a capture at a time —
  **the phone's clock 3.1 to 3.2 s ahead of the laptop's on all seven**, to 0.4 to 2
  km/h between them. **GPS reads 1.3 to 1.45 % more speed than the bus**: the road
  speed of 0x1A0 is that much low (*measured*; the tyres' own figure, not a fault),
  and with it every acceleration `road.py` weighs.
- **The height by the barometer**, which is smooth where GPS height wanders — **but
  the cabin's pressure falls with the speed squared**: beside GPS height, and beside
  the same place passed at another speed, it reads **7.6, 7.8 and 8.3 m higher at 144
  km/h** than standing on the three recordings (`cabin()`: a fit of the difference on
  the speed squared and a slow drift of the weather). Left in, a pull — which is the
  car gaining speed — reads as a hill: `test_slope.py` holds that. Taken out, the
  barometer's slope and GPS height's own agree to r = 0.98 through the pulls.
- **The slope at a moment**: the height two seconds on less two seconds back over
  the metres driven between (`grade()`).
- **The wind as one number a drive**: what is left of a pull's torque over its
  engine speed's level, fitted on the car's heading (`wind()`). Only the part along
  the roads driven is found — the least-squares answer with nothing across them.

**What the seven captures gave** (`python lab/slope.py S1 S2 S3 --captures 148 149 150
151 152 153 154`): **716 s of full throttle in 42 pulls**. The slope under them +0.13 %
on the mean and **1.7 % about it, −4.2 to +4.3 %: 18 Nm at the crank**.

| the pulls weighed with | the pulls apart at one engine speed | 4th and 5th at 3,500–5,500 rpm |
|---|---|---|
| the road level, the bus's own speed (`road.py` as it was) | 16.4 Nm | 127 and 144 Nm |
| the slope | 9.6 Nm (9.2 by GPS height alone) | 140 and 143 |
| the slope and a wind of 2.5 m/s along the roads | **6.6 Nm** | 140 and 145 |

- **4th and 5th agree once the road is in it**: 17 Nm apart on a level road, 3 to 5
  with the slope — the gap was the road's (the pulls in 4th were made where it
  climbs), not the gears'.
- **The torque at full throttle by engine speed**, with the slope and the wind: 144 /
  152 / 151 / 145 / 134 / 120 Nm at 3,000 to 6,000 rpm in steps of 500 (the kept
  curve of `pull.py`, learnt on a level road: 139 / 143 / 147 / 143 / 134 / 124; the
  ECU's own figure 152 to 166). **Not taught on yet**: the kept weights are `held.py`'s,
  and a model taught again wants captures of its own.
- **No step of the search shows**: capture by capture the pulls lie −8.5 to +6.1 Nm
  off their engine speed's level, in no order of the spark's steps (`151`, the most
  spark on cylinder 4, the highest; `153`, a fill of the tank behind it, the lowest)
  — as foretold: four steps on a cylinder are under half a per cent of the engine's.
- **What was still the published shape's**: the drag. The slope and the wind are the
  road's; the drag by speed is what the coast-downs gave (*The drag*, below).

`test_slope.py` holds the cabin's fall, the slope, the clocks, the wind and the
weighing to a drive made up.

## The drag, from coast-downs beside a phone (`coast.py`)

31/12/2026, on `167`: the car let roll out of gear, neither pedal touched, from 92 to 38
km/h, twice each way over one straight stretch, the owner's phone recording beside the
capture (his, in no repository). `road.py` weighs the engine by the car's acceleration
and took what the car needs to roll from a published shape; this is the car's own.

**How it is read.** What slows the car is a rolling part, a part with the square of the
speed through the air, and the road's slope, the same at each metre from both ends:
- **the coasts are found on the bus** — from 80 km/h and over down to 42 and under, half
  a minute at least, the engine at its idle and no brake (`coasts()`);
- **the place on the stretch is the phone's, in metres along one line** and never as a
  place: `clocks()` sets the two clocks and the scale of the road speed by it, all runs
  at one shift — a shift a run turned with the scale into nonsense;
- **one fit over every run** (`fit()`): the two parts of the drag, the wind along the
  stretch, the height at a knot every so many metres, and the cabin's pressure falling with
  the speed squared, the barometer held to the height.

**What it gave** (3 °C and 970 hPa taken for the air; the coast's mass with the wheels'
turning, as in `road.py`):

| km/h | N, this car | the two pairs | the published shape | in 4th at the crank |
|---|---|---|---|---|
| 50 | 269 ± 5 | 268 / 270 | 255 | +1.0 Nm |
| 70 | 357 ± 3 | 359 / 355 | 347 | +0.7 |
| **90** | **474 ± 5** | 481 / 467 | **471** | +0.2 |
| 110 | 620 ± 11 | 634 / 608 | 625 | −0.3 |
| 130 | 796 ± 18 | 817 / 778 | 809 | −0.9 |

Over 92 km/h it is drawn on by the square. Rolling 1.34 % of the weight; the air's part
0.77 m² (the shape's drag times its area), at the air taken: only the newtons are measured. The
wind 0.7 m/s along the stretch, the height over it 2.3 m, the cabin 8.3 m high at 144
km/h as on 28/12. **A newton metre at the most: `road.ROAD` stays, and with it every
kept weight that was taught on it.**

**The engine on the same stretch**: full throttle in 3rd just before each coast, 2,700 to
4,650 rpm, the slope under it known: **148 / 150 / 148 / 149 Nm at the crank by the road, the
kept curve's 148 / 148 / 147 / 148** (`pull.py`, learnt on roads taken as level); the
ECU's own figure 158 to 159, some 7 % over.

`test_coast.py` lets a car roll over a road made up and holds the drag, the wind, the
clocks, the cabin's fall and the finding of a coast to it.

## Step 7 — the engine in a pull, and the knock as a rate (`pulls.py`, `pull.py`, `knock.py`)

*The owner*, 28/12/2026: the learnt engine taken off the idle, so that
questions like C69's can be asked of it (fuel for two cylinders at full
throttle; closed on this step's answer, `docs/proposals.md`, *Declined,
settled or tried*) — and, the same day, what C69 is to ask: **the knock
control's retard by cylinder is what is watched in a pull**; it has stood
mostly on 2 and 3 and the spark of all four was set by it; find the fuel, a
cylinder's own if need be, that brings the four to their limit together,
and the spark over the whole of a pull that then stands on it. Part
throttle is no part of it.

**The table** (`pulls.py`): steps 1 to 6 read the `…-tel9` captures alone.
A pull is a few seconds and the question is by cylinder, so this one goes
back to `90`, the first capture with the ECU's own frame and the engine
running, and reads the older frames as the tools do: **a row is half a
second in one gear**, with the road's and the engine's acceleration, the
air, the load, the spark before any cylinder's own retard, the intake air,
and for each cylinder the roughness, the retard, the knocks counted, the
knock sensor's level and the fuel factor — on the bus from `117`, the
image's own maps before (`pulls.FED`) — **and, from release 16, each
cylinder's own step of spark as it acts in the row** (`own1`–`own4`, °CA,
from the tuning's record by `m59tune.cyl_step`; nought on every capture
before it: "the spark before any cylinder's own retard" is then that
cylinder's common spark, and its own is this beside it). 57 captures, **2,635 s of pulls at
full throttle in 23 of them**; over 6,100 rpm none holds more than 6 s.
*A lesson of the table*: `road.py`'s gears, 1.5 % each way, lose the pulls
in 2nd and 3rd — the road speed on the bus trails the car by some 0.2 s
and reads 3 to 4 % slow there; the clutch is taken as closed from 2 %
under to 4.5 % over.

### The torque at full throttle, learnt on the road (`pull.py`)

Step 6 found the car a fair scale for its engine at full throttle. This is
the model that scale teaches: **the torque by the engine speed and the
intake air on 25 weights**, taught on every half second of the pulls of
`91` to `134` (1,514 s in 17 captures), beside the ECU's own figure, step
4's written law, and a curve by the engine speed read between its points —
the map a calibrator would draw.

| each capture by the model taught without it | the captures' mean miss, Nm | the captures apart | a pull, rms |
|---|---|---|---|
| the ECU's own figure | +19.8 | 6.9 | 22.3 |
| step 4's law (taught out of gear, never over 2,700 rpm) | +2.0 | 7.2 | 12.6 |
| a curve by the engine speed, nine points | +0.8 | 8.1 | 13.0 |
| **the network, 2-6-1** | +1.3 | 9.2 | 13.2 |
| a network 2-12-12-1 | +1.1 | 9.9 | 14.0 |

- **A network learns no more here than a line between points, and a
  larger one less.** The captures part by 7 to 9 Nm whatever the model:
  that is the road's slope, which no frame carries (a per cent of gradient
  is 5 to 12 Nm at the crank, 2nd to 5th).
- **Inside one pull the slope leaves**: over the twelve taught pulls that
  hold both 5,000 to 5,600 rpm and a second over 6,000, the road has the
  torque fall 33.5 Nm; the learnt curve 35.1, **step 4's law 18.9 and the
  ECU's own figure 22.1** — neither knows how fast this engine runs out of
  breath.
- **A pull let go** (`let_go()`: the start given, then the model's torque,
  the car as written and Newton's law): the speed gained after 4 s within
  7.4 % for half the taught pulls.
- **What it cannot weigh** stays step 6's: a degree of spark is a few
  tenths of a per cent of torque (`sparkmap.py best`), a twentieth of what
  two drives part by.

### The knock as a rate (`knock.py`)

**A row is half a second of a pull and one cylinder** from 3,800 rpm (under
it no pull on file knocks): the knocks the ECU's own control counted, the
engine speed, the spark before any cylinder's retard, the intake air.
**The retard needs no model of its own**: a knock is 3.0 °CA on its
cylinder (4.5 between 2,520 and 5,000 rpm) given back 0.75 every 2.3 s, so
a rate is a mean retard (`retard_area()`). The taught captures, 1,254 s:

| rpm | s | knocks, cylinders 1 / 2 / 3 / 4 | a 10 s | the spark |
|---|---|---|---|---|
| 3,800–4,300 | 168 | 0 / 2 / 0 / 0 | 0.12 | 19.6° |
| 4,300–4,800 | 330 | 1 / 3 / 0 / 0 | 0.12 | 21.2° |
| 4,800–5,300 | 445 | 1 / 10 / 3 / 0 | 0.31 | 21.9° |
| 5,300–5,900 | 263 | 1 / 6 / 8 / 0 | 0.57 | 25.0° |
| 5,900 and over | 48 | none | 0 | 29.0° |

**Thirty-five knocks**, so every number has a doubt — the same model
fitted to the captures drawn anew, 200 times, and each answer given with
where nine of ten fits put it. The models, each capture by the one fitted
without it, the gain in the counts' likelihood over one rate a cylinder
(thousandths of a nat a row):

| | gain | better on, of 11 captures with 40 s |
|---|---|---|
| a table by the engine speed (`knockbus.py`'s stretches) | −0.83 | 4 |
| **the line: engine speed, spark, intake air** (kept, 7 numbers) | **+2.02** | 8 |
| the line with the cylinder's fuel too | +1.63 | 8 |
| the line, a cylinder's own slope by the engine speed | +2.03 | 8 |
| the line, the engine speed alone | +0.04 | 8 |
| a network, 8-4-1 | +0.75 | 9 |
| *the line with the load `A6` too (thought of after the held score, below)* | *+2.98* | *11* |

**What the kept line says** (`knock-line.json`; nine of ten fits):

- **Who knocks first**: cylinder 2; **3 follows 1.6° of spark later** (0.5
  to 6.2), **1 4.6° later** (2.8 to 11), **4 never knocked** — 8° at the
  least, a figure the line's own prior sets. The ECU's thresholds do not
  make that order: from 5,120 rpm cylinder 1's is the lowest of the four
  and 4's the highest, a fifth apart (`ecu/README.md`, *Knock control*).
- **A degree of spark is half as many knocks again**: × 1.49 (1.15 to
  1.65). **10 °C of intake air is what 2.2° of spark are**: × 2.42 (1.22
  to 2.92). The map of the spark by the intake air (`sparkmap.py air`)
  takes 3.75° between 10 and 20 °C from 5,000 rpm, 2.25° at 4,000, and
  2.25° more from 20 to 40 °C: in mild air more than the knock asks, in
  warm air less — where the rows are few (8 to 38 °C is what they span).
- **The engine speed's part is not held**: × 0.42 a 1,000 rpm, and × 0.21
  to × 1.37 by the fits. A cylinder's own slope by it gains nothing, though
  3 has more of the knocks from 5,300 rpm than under it.
- **What the control costs**: the mean retard over all 2,335 s from 3,800
  rpm on file is 0.05 to 0.38° on cylinder 2 by the stretch of engine
  speed, 0 to 0.28° on 3, nothing on 1 and 4. **Levelling the four would
  give 2 and 3 a third of a degree; what it would free is 1 and 4.**

**The fuel** (`knock.py fuel`). It moved once at full throttle on file:
cylinders 1 and 2 from 128 to 132, +3.1 %, with release 9; 3 and 4 stood.
1,016 s before, 494 s after, on the taught captures:

| cylinder | knocks before, after | the rate, after over before |
|---|---|---|
| 1 (+3.1 %) | 2, 1 | × 1.24 (0.23 to 6.8) |
| 2 (+3.1 %) | 20, 8 | × 0.85 (0.44 to 1.67) |
| 3 (no change) | 13, 3 | × 0.53 (0.20 to 1.43) |
| 4 (no change) | 0, 0 | — |

- **The knocks do not hold the fuel's part**: cylinder 2 with more fuel
  knocked as before within a factor of two either way, and 3, which got
  none, fell by more. The line with the fuel in it gives × 1.16 a per cent
  (0.82 to 1.55, the sign open) and foretells unseen captures worse than
  the line without.
- **The knock sensor's level** (026, by cylinder: the noise of its own
  burns, every half second where a knock comes once a minute). It rises
  3.1 to 4.5 % a degree of spark within a capture and 300 rpm, on every
  cylinder; cylinder 2's is the highest of the four at every speed to
  5,900 rpm (11.1 for 7.0 to 8.3 at 4,800–5,300). After the step,
  against 3 and 4's and each capture one voice: **cylinder 1 −3.9 ± 1.9 %,
  cylinder 2 −1.8 ± 2.6 %** — what 1.2 ± 0.6° and 0.5 ± 0.7° of spark
  later would do to it. *Reasoned*: the level is the burn's noise, not the
  knock; at its face a per cent of fuel is 0.2 to 0.4° of spark on the
  cylinder that gets it, the size engine knowledge gives enrichment.
- **So** the fuel cell's whole reach over CAN, 5.5 %, is worth one to two
  steps of spark on its cylinder at the most — as much as 2 stands before
  3, and a quarter of what 1 has in hand. **The recordings hold no more of
  it than that; a pull with one cylinder's cell moved, read on that
  cylinder's sensor level against the others', is what would.**

**The retard and the roughness** (`knock.py rough`; the owner: maybe the two
go together). Within a capture and 300 rpm, all four retards at once, units
of the ECU's roughness a degree (+: reads weaker; a row the cylinder
retarded, a column the cylinder read, 1 / 2 / 3 / 4):

| a degree on | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 2 (174 s with any) | −0.13 ± 0.02 | **+0.10 ± 0.02** | −0.05 ± 0.02 | +0.07 ± 0.02 |
| 3 (66 s) | +0.09 ± 0.06 | −0.12 ± 0.04 | **+0.08 ± 0.06** | −0.06 ± 0.06 |
| 1 (8 s) | +0.20 ± 0.10 | −0.03 ± 0.02 | −0.17 ± 0.09 | −0.08 ± 0.07 |

**They do go together, and it is small**: a degree taken from a cylinder
has it read a tenth of a unit weaker and the cylinder that fires after it
(1 after 2, 2 after 3) as much stronger — the formula sets a stroke against
its neighbours. A unit is some 1.6 Nm of one stroke's mean torque, so a
degree costs the cylinder some 0.2 Nm of 190, a tenth of a per cent: **the
torque is flat in the spark where the pulls stand**, flatter than the
ECU's own curve has it (0.3 % a step at 4,000 to 5,400 rpm in cool air).
The steady 3 to 5 units between the cylinders of a pair in a pull
(`refuted.md` D21) are thirty times a knock's retard: not the knock
control's.

### Held to `136`, `137`, `140`, `144` and `146` (`held.py drive`)

Both models were taught on `91` to `134` and frozen (`held.FROZEN_DRIVE`);
the rules P1 to P3 and K1 to K3 (`held.py`'s own text) reached `main`
with the weights (`058115b`) before a score of the five was read. **Not
blind to the project**: each was read by the tools the day it was driven,
`136`'s "17 knocks in 175 s in cold air" stood in the documents, and the
roughness's contrasts had been tabulated over them. No weight, input or
constant here was chosen on them. `lab/held-drive.json`, 860 s of pulls:

| the torque | the captures' mean miss, Nm | apart | a pull, rms |
|---|---|---|---|
| the ECU's own figure | +21.0 | 5.4 | 25.5 |
| step 4's law | +0.4 | 4.6 | 13.7 |
| the curve | −1.9 | 6.3 | 13.9 |
| the network | +0.6 | 4.0 | 14.8 |

- **P1**: the network gains on the ECU's own figure (all five captures)
  and **on neither the curve nor step 4's law** (nothing shown, 2 and 3 of
  5); the law gains on the curve. **A torque learnt on the road is worth
  no more than the law written from the idle** — except at the top:
- **P2**: on the five pulls that reach over 6,000 rpm the network's fall
  is the road's (+1.7 ± 9.8 Nm) and the curve's (−4.2 ± 6.4): both hold
  the top. The law (+15.5 ± 8.7) and the ECU's figure (+10.6 ± 8.3) are as
  far off as on the taught pulls, and five pulls do not show it.
- **P3**: a pull let go on the network: half of 38 pulls within 8.1 % of
  the speed the car gained in 4 s. It foretells a pull.

823 s from 3,800 rpm, knocks 0 / 15 / 10 / 0:

- **K3 holds: the line counts right** — 25 counted for 13.6 foretold (7.9
  to 29.6 by the fits), and by cylinder 0 / 15 / 10 / 0 for 1.3 / 7.9 /
  4.1 / 0.3: who knocks, and about how often.
- **K1 and K2 do not: its conditions foretell a new drive no better than
  one rate a cylinder** (−0.98 thousandths of a nat a row; over nought on
  3 of the 4 captures with a voice, and `136` undoes it: 18 knocks where
  5.1 were foretold, on the spark and in the air of `140`, which had 4 for
  3.3). **Two drives in the same air on the same spark part by a factor of
  three — some three degrees of spark** — and no line of these three
  conditions says which a night will be.
- **Read after the score, and no part of the rules** (`knock_after()`):
  what `136` was said to have had on the night — the largest charge on
  file (`refuted.md` D21, *Release 12's drive*). A line with the load `A6`
  beside the three, fitted to the same taught rows, beats the kept one
  there with a capture left out in turn (+2.98, on all 11) and on the held
  five has +0.45 over one rate a cylinder, `136` 18 for 9.6 foretold.
  **5 of `A6`, some 3.5 % of charge, are what 1.8° of spark are** (0.8 to
  2.7); with it the engine speed's slope goes (× 1.09). It under-reads the
  top as the logs of before 17/12 have it (0.2 to 0.5 a 10 s where the
  original's rows counted 1.8), where the load falls because the engine
  runs out of breath, not because the air is thin; the kept line has 1.2
  to 1.4 there. **Neither is held at the top.**

**The next round, written before release 16's pulls are read**: K1 to K3
on them for the kept line as it is; and the line with the load, refitted to
every capture to `146` and frozen before the drive, *knows the charge* if
it passes K1 there where the kept line does not. P2 again with every pull
over 6,000 rpm since `136`. **Release 16's search of each cylinder's spark** (C72: the owner closed
the fuel on this step's answer, 28/12, and took the spark by cylinder;
`docs/engine-health/plan.md`, *Release 16*) is scored on nothing either: it
is the measurement of the gaps, and the line's are written there before it
— 1 six steps behind 2 (four to fifteen), 4 not within the cell's seven. A
stepped cylinder's own spark in the rows is the common one and its cell.

### What it answers of C69, and what it cannot

1. **The four cannot be brought to one limit by fuel.** 2 knocks first, 3
   a degree or two behind it, 1 three to six behind, 4 further. What the
   recordings hold of the fuel is one step, and at its kindest reading the
   cell's whole reach moves a cylinder's limit by one to two steps of
   spark. *Held*: the order and the size of the gaps (the fits; the held
   five). *Not held*: the fuel's slope — a guess beside one hint.
2. **The spark through a pull stands on the limit now, as near as it can
   be told.** On the maps in the car (`140`, `144`, `146`; 394 s): no
   knock in 90 s at 3,800 to 4,800 rpm, 0.07 a 10 s at 4,800 to 5,300,
   0.34 at 5,300 to 5,900, none in 12 s above. The line's own limit
   (`knock.py limit`) lies 1 to 3° over the spark carried from 4,100 to
   5,300 rpm in air of 5 to 15 °C and on it from 5,300; **but a drive
   moves the limit by three degrees**, the charge and what it stands for.
   *Held*: who and how often. *Not held*: where the limit stands to a
   step, at any speed; the top at all. **Set beside the search of 23/12
   afterwards, the room at 3,800 to 4,800 rpm is one step in cold air, not
   the two to three the line has in mild**: the seconds without a knock
   are mostly where the intake-air map holds the spark back, and four
   steps over 23/12's maps knocked three times in 30 s
   (`docs/engine-health/refuted.md` D21, *The room at 3,800 to 4,800
   rpm*). One step of the common spark is in release 16.
3. **What would free torque is a spark by cylinder, not a fuel by
   cylinder** (*reasoned*): 1 and 4 run 3° and more under their own limits
   on the map 2 sets. By the ECU's own curve four steps earlier are 0.4 to
   1.2 % on a cylinder in cool air and 2 % in warm; by the crank's own
   reading of a retard, less.
4. **4 and 3 rough by the burn or by the crank's twist** — not answered.
   The contrasts inside the pairs are nought on the fuel cut at every
   speed and grow with the load from 2,000 rpm and with the speed (1 less
   4 −2.2 units at 2,000–2,500 rpm, −4.8 at 5,000–6,000; 3 less 2 +2.1 and
   +3.3); with 3.1 % more fuel 1 and 2 read 0.2 to 0.5 of a unit stronger
   against their mates, a step in time again. A burn and a twist under
   load look the same to one wheel at one end of the crank.

`test_pulls.py` holds the rows to a made-up table and to `130`;
`test_pull.py` the road's torque, the rivals and a pull let go to a car
made up; `test_knock.py` the line, its limit, the fuel's step and the
retard to counts made up, and the kept files to what is said of them here;
`test_held.py` the rules to figures made up and the score to the rules.

## A relative compression on the overrun, asked of a synthetic crank (`compress.py`)

*The owner*, 30/12/2026, on the audit's A034 study
([`A034-studies.md`](../docs/audit/engine-health/A034-studies.md), *Relative
compression on fuel cut*): of its diagnostics the one tried first, in
simulation. **No network and no capture**: no recording holds the crank
wheel's teeth, so this is a model and its referee, and nothing of it is a
reading of the car.

**The model.** Four cylinders with the fuel cut — each one's air squeezed and
let out again between its valves' closing and opening, the manifold at
30 kPa, the moving masses, friction — on the twin's flywheel, in gear on a
driveline that swings at 6 Hz, turning a 60-2 wheel that is out of centre and
whose teeth are not where they should be, each edge stamped by a timer of a
given grain. **A leak is a hole**: the charge goes out while the cylinder
stands over the other side and comes in while it stands under it, by time —
so it is worth less the faster the engine turns, and `gauge()` gives each
leak as the bar a compression tester would read at the starter's speed (a
sound cylinder 13.3; the car's four read 12, and 13 in 2018,
`evidence.md` H1).

**The reading.** 3 against 2 and 1 against 4 alone, each pair on the same
teeth a revolution apart, the logarithm of every tooth's time, a dead centre
less the mean of its partner's before and after: the wheel leaves that
difference whole, and a steady fall of the speed with it. Three figures in
rpm — the slowing into the dead centre, what is got back, and the speed left
behind (*net*) — and a cylinder is named only where the net stands five
errors off nought with one sign in each third of the stretch.

**The audit's pass condition holds** (`compress.py pass`, `test_compress.py`):
a wheel 0.3° out of centre, a timer of 4 µs, the brake pressed in the stretch,
the drag doubled, the driveline swinging, a bump, the dead centre two teeth
off either way, and all of it at once name nobody in 72 readings (the net at
most 2.5 errors off nought); a leak planted in each cylinder in turn, to the
crankcase or to the manifold, names that cylinder in 32 of 32 and its partner
once the camshaft's names are a revolution out.

**What it wants** (`compress.py reach`; seconds of fuel cut, added up over a
drive, for five errors):

| the teeth's times from | rpm | a cylinder at 12.3 bar | 11.3 | 9.5 | 7.0 |
|---|---|---|---|---|---|
| the ECU's timer, 1 µs | 1,600 | 42 s | 9 s | 2 s | 1 s |
| | 2,200 | 345 s | 74 s | 17 s | 5 s |
| | 3,000 | 4,400 s | 960 s | 226 s | 63 s |
| a sound card, edges to 0.3 µs | 1,600 | 9 s | 2 s | — | — |
| | 2,200 | 36 s | 8 s | 2 s | 1 s |

**Low in the speed is where it reads**: 1,500 to 2,000 rpm, the crank
wheel's band 1, a leak worth four times what it is at 3,000. A cylinder a
tester would pass (11 to 12 bar for 13) shows in a minute or two of such
overruns — the pressure there, 6 bar at the dead centre, lies between the
idle's and the tester's, which is where H1's leak would have to be.

**The 180° segments on file do not read it, and name the wrong cylinder**
(`compress.py segments`). The ECU's segment begins 72° before a dead centre:
it holds the weak cylinder's saving into the dead centre and its loss behind
it, which cancel. The speed it leaves behind is in the *next* segment — a
leak in 3 reads 3 less 2 at nought and **1 less 4 at +0.3 to +1.1 rpm** at
1,600 rpm (11.3 to 7 bar), +0.1 to +0.5 at 2,200. So the pairs' contrasts at
nought on the fuel cut (above, *What it answers of C69*, 4; `refuted.md`
D21) hold a leak of any of the four under that order of size — some 10 bar
on the gauge at 1,600 to 2,000 rpm, by the model alone — and say nothing
finer. *Not done*: the bus's own speeds (0x280) and `cylscan.py`'s share of a
stroke run on the synthetic crank, which is what would put a figure on file
beside these rows.

**What it is not.** The sizes rest on the hole's law, the twin's flywheel
and a driveline assumed; no figure here was held to the car. It cannot give
bar, cannot tell a valve from the rings (a hole to the manifold reads as one
to the crankcase), and one pair against the other stays the wheel's. **It
needs the teeth**: the sound card of `docs/proposals.md` A1, or the ECU's own
tooth times — **which release 19 reads** (30/12/2026, was C82; `ecu/README.md`,
*The crank's teeth on the fuel cut*): four stamps a segment, the 54° from 18
behind the dead centre less the 54° up to 18 before it, summed by cylinder on
the cut. `compress.py ecu` sets that beside the thirty teeth on the same
synthetic crank (`four_stamps()`): the figure over its error for 3 against 2
in 20 s of overrun, a leak in cylinder 3 —

| rpm | on the gauge | thirty teeth | four stamps | of the cut for five errors |
|---|---|---|---|---|
| 1,600 | 12.3 bar | 3.6 | 3.4 | 42 s |
| 1,600 | 11.3 bar | 8.1 | 5.8 | 15 s |
| 1,600 | 9.5 bar | 15.7 | 9.4 | 6 s |
| 2,200 | 11.3 bar | 3.2 | 1.5 | 232 s |
| 2,200 | 9.5 bar | 5.2 | 2.6 | 74 s |

With the stretches right at the dead centre (72° each side) the four stamps
kept half of this; the 36° about the dead centre carry the timer's noise and
little else. `tools/teethscan.py` reads the car's.

## Cylinder 4 at a light pedal, and more fuel for it (`light.py`)

31/12/2026 (*the owner*: did the lambda move when 4 got a little back, and what if 4 alone had more?). 4's fuel off
the idle is one of the few things ever varied on purpose, so this could be learnt. What it
found is `docs/engine-health/refuted.md` D21, *Cylinder 4 at a light pedal, by the fuel it is given*; here is how.

- **The rows**: every evaluation of the ECU's roughness at a steady open pedal, 1,800–2,700 rpm, `A6` 28–75, warm, with
  the state beside it and what each cylinder was fed — off the bus from `117`, by the image's maps before.
- **A cylinder's fuel less the four's mean** is what it burns: the lambda loop holds the mean. A step to 4 alone is
  ¾ to 4 and −¼ to each other.
- **A model shown all four fuels at once was wrong**: the releases moved 1 against 4 every time, and a line put
  4's roughness on 1's fuel (+0.15 a step of 1's, −0.02 of 4's own). So each cylinder is shown its own fuel alone, with one law
  for the four, which were moved differently. The first is kept here as the lesson.
- **The network adds little to the line** here (a capture's mean of 4 never seen: 0.066 for 0.075): it bends, so at +3 it says
  −0.17 where the line says −0.23. That the two disagree by so little is the answer's strength.
- **The rare strokes are a rate** (`rates()`): a Poisson line in the fuel, the speed and the load; every error by drawing whole
  captures again, for the counts come in bunches.

**Read on the car** (2/1/2027, release 21, `169` to `171`, 3.9 minutes there): 4 on +3 reads 0.71 for the network's 0.68, no count.

`test_light.py` makes drives with a known price of a step and holds the lambda, the dose, the rate and the network to it.

## Every capture's own frames — the images on the road, the shift, the clutch, the use (`bus.py`, `dyno.py`)

*The owner*, 30/12/2026, of the audit's A034 studies
([`A034-studies.md`](../docs/audit/engine-health/A034-studies.md)): the shift points
"somewhere in the documentation", a slipping clutch, the releases beside each other —
"that checks what we said of a small gain" —, the recorded use. **No network.**
`pulls.py` begins at `90`; `bus.py` reads what every capture from the first carries —
the engine speed, the throttle, the ECU's torque, the road speed, the brake, the
coolant, the oil — the same way on all 157 with the adapter's clock, the 2018 remap's
and the original's among them, and `dyno.py` asks four things of those rows.

### The images beside each other (`dyno.py images`)

`road.py`'s scale on every pull in gears 3 to 5 at 3,000 to 5,600 rpm: one curve by the
engine speed for all, an offset a gear; a capture is its pulls' mean miss, an image the
mean of its captures. **The captures of one image part by 7 to 8 Nm, 5.6 % of the
torque** — the road's slope, as in *Step 7* — and an image differs only where it stands
two of its errors from the other *and* further than that.

| against the original | captures | seconds | Nm | % | |
|---|---|---|---|---|---|
| the 2018 remap (the day's air taken off; to 1/12) | 7 for 7 | 350 for 556 | −4.7 ± 4.1 | −3.4 | no difference shown |
| gate-wot, wot3 (`86` to `91`) | 4 for 16 | 506 for 1,270 | +1.4 ± 3.3 | +1.0 | no difference shown |
| wot4, to release 10 | 13 | 1,265 | 0.0 ± 3.1 | 0.0 | no difference shown |
| wot5, releases 11 and 12 | 3 | 454 | −0.6 ± 5.9 | −0.4 | no difference shown |
| wot6, releases 13 to 15 | 3 | 340 | −0.4 ± 7.2 | −0.3 | no difference shown |
| wot7 and the search, release 16 | 8 | 810 | −2.5 ± 4.0 | −1.8 | no difference shown |
| wot8 and each cylinder's own, 17 and 18 | 5 | 632 | −1.7 ± 2.5 | −1.2 | no difference shown |
| release 15's rows with 2 and 3 later (`162`, `164`) | 2 | 1,032 | −0.5 ± 3.5 | −0.3 | no difference shown |

- **No image is shown to pull harder or weaker than the original, and none could be**:
  what the spark's steps were reckoned to give, some tenths of a per cent to one or two
  (`sparkmap.py best`), is a third of what two drives on one image part by. The small
  gain is neither borne out nor refuted on the road; nothing was lost.
- **The 2018 remap pulled no harder than the original**: 3.4 % under it if anything, not
  shown. Its captures are September's and October's, warmer by ten degrees; the day's
  mean air is taken off, and its slope in these rows is nought (+0.04 Nm a degree).
- **The second comparison takes nothing off for the air** (`weather.csv` ends on 1/12 and
  no capture before `92` carries the intake air): the original's December against the
  images of 17 to 29/12, all in the cold.
- **The gears are not alike in the rows, and the tool says so** (the audit's A035.9): release
  15's rows with 2 and 3 later have no 3rd gear and 20 s of 4th, 17 and 18 two seconds of
  3rd — those two are 5th gear against 5th. The curve gives each gear a term of its own; two
  images with no gear in common are not compared at all.
- `test_dyno.py`: a road that parts the captures by 8 Nm shows no 2 % and shows 10 %.

### Does a retard cost, on the road? (`dyno.py retard`)

*The owner's* question with it: does the comparison take the knock control's retard
into account, since a retard must lose some power. **It is in it**: the scale is the
car's own acceleration, whatever spark was fired. **What a degree costs cannot be read
there**: inside 89 pulls in which the four's mean retard moved by half a degree and
more, the pull's own mean and its trend by the engine speed taken off, a degree of
retard goes with **+0.86 ± 0.28 Nm**, more torque, not less — the knock comes with the
charge (*Step 7*: 5 of `A6` are what 1.8° of spark are), and the half seconds with a
retard are the ones with the most air. By the ECU's own curve a degree at full throttle
is a few tenths of a per cent; a row's mean retard through all those pulls is 0.11°.

### Where to shift (`dyno.py shift`)

At one road speed the next gear turns the engine `q` times as fast and pulls
`q × T(n q) / T(n)` as hard. The curve on every pull of 37 captures from `91` (4,953 s),
its band the captures drawn again 300 times; full throttle, intake air 15 °C:

| shift | the pull at 5,200 rpm | at 5,800 rpm | as hard from |
|---|---|---|---|
| 2 → 3 | −29 % (−32 to −28) | −22 % (−25 to −18) | over 6,000 rpm |
| 3 → 4 | −15 % (−17 to −13) | −8 % (−11 to −5) | over 6,000 rpm |
| 4 → 5 | −9 % (−11 to −8) | −6 % (−9 to −3) | over 6,000 rpm |

**To 5,800 rpm the lower gear pulls harder at every shift, the band's whole width under nought**
(the tool's last line goes by the fit, shift by shift, since the audit's A035.11). The
crossings the fit gives, 6,030 to 6,130 rpm, lie where the pulls end — 37 s from 6,000
rpm in all the captures — and are the curve's stiffness as much as the car. So: hold
the gear to 6,000 rpm at least, and nothing here says where over it. (The audit's own
figures, 5,560 to 5,910 rpm for 3 → 4 and 4 → 5, are the kept models', taught to `134`:
with the pulls since, the engine holds its torque a little longer at the top.) Steady
pull alone — the time a shift takes, the wind and the slope are not in it. No light and
no message on the display (*the owner*, declined).

### The clutch (`dyno.py slip`)

The engine speed a km/h at full throttle against the same gear at a light pedal in the
same capture, the road speed's lag fitted off full throttle (0.11 s) and taken off.

| | 3,000–4,000 rpm | 4,000–5,000 | 5,000–6,500 |
|---|---|---|---|
| 3rd | +0.22 % (24 captures) | +0.43 (48) | +0.57 (48) |
| 4th | +0.27 (11) | +0.42 (36) | +0.47 (38) |
| 5th | +0.29 (24) | +0.42 (42) | +0.43 (32) |

**No slip in the seconds a gear was read in**: under 0.6 % everywhere, the same in every gear and no larger where the
torque is highest, the newest five captures as the median. A clutch that slips would read
whole per cents that grow with the torque and the gear. **A gear is read where the engine is
within 4.5 % over its speed, so a clutch that slips by more leaves the table and does not
show in it** (the audit's A035.9). The tool counts those seconds apart: of the 9,848 s at
full throttle from 20 km/h, **0.8 s with the engine 4.5 to 15 % over a gear's speed** in all
157 captures, the shifts' own among them, the most in one 0.4 s (`79`). What is there goes with the
engine speed — the lag's fit and the tyres. `test_dyno.py` plants 3 % in one capture's
pulls and finds it there and nowhere else.

### The recorded use (`dyno.py use`)

**What 157 captures heard, to 29/12/2026: 86.9 h with the engine running** —
nothing of the drives between them, and a tester's use, not a driver's.

- **59 % at the idle** (300 to 1,000 rpm, 51 h; 56 % standing), 29 % at 1,500 to 3,500
  rpm, 4.8 h over 4,000 rpm, **0.7 h over 5,500**.
- The ECU's torque byte at 160 and over, full throttle: 3.4 h, 4 %.
- The coolant at 90 to 100 °C for 88 % of it; **the oil at 90 °C and over for 79 %, at
  100 to 110 °C for 27 h**, over 110 °C for a few minutes.
- **108 starts heard, 51 of them under 40 °C.** From such a start the coolant was at
  80 °C after 4 to 11 minutes (the median 7), the oil after 8 to 19 (12).
- With the oil under 60 °C, every second the engine ran with the oil heard: 7.9 h, **12.6
  minutes of it over 3,000 rpm or over 110 of the torque byte**. (*To 30/12/2026 evening*
  7.7 h: it was summed over the starts heard, and a capture begun on a running engine gave
  nothing — the audit's A035.10; the minutes under load are the same.)

`test_dyno.py` holds the seconds to a stretch with a silence in it and finds its start.

