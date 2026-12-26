# lab — neural networks on the recordings

*The owner's*, 25/12/2026: machine learning tried on this car's recordings and
its simulator, **for the learning of it more than for what it gives**
(`docs/proposals.md`, F15, has what could follow). The idle's twin and its
regression stay what they are (`ecu/README.md`, *An engine on its crank*);
nothing here is needed by a tool, the desk or the gate.

**The rules of this directory**

- `numpy` is its dependency and no other directory's. Every test here skips
  without `numpy`; CI installs it for this directory only.
- **PyTorch is the teaching's alone** (`teach.py`, steps 3 and 4). What *runs*
  a taught model is `numpy` (`gru.py`, `engine.py`, `crank.py`, `desk.py`), so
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
median in per cent (*measured* 25/12):

| | numbers | the idle | part throttle | open | all |
|---|---|---|---|---|---|
| a line | 4 | 1.90 · 68 % | 4.64 · 31 % | 45.8 · 83 % | 4.75 · **65 %** |
| a quadratic, ten terms | 10 | 0.40 · 13.1 % | 2.29 · 7.0 % | 5.47 · 5.5 % | 1.19 · **11.9 %** |
| a map, plate × engine speed | 105 cells | 0.21 · 3.9 % | 2.12 · 5.7 % | 2.87 · 3.6 % | 1.01 · **4.1 %** |
| **the network, 3-8-1** | **41** | 0.09 · 2.3 % | 0.37 · 2.0 % | 1.92 · 2.5 % | 0.25 · **2.3 %** |
| rows | | 34,813 | 9,001 | 321 | 44,135 |

- **Forty-one numbers, learnt in four seconds, miss by 2.3 %** where the ECU's
  own way of holding such a thing, a map, misses by 4.1 % with 105 cells and a
  regression written by hand by 12 %. Six starts from other random weights:
  2.2 to 2.6 %.
- **It is at the floor of its inputs at the idle**: rows that are the same to
  all three inputs — one count of the plate, 20 rpm, 3 °C — differ by 2.1 %
  among themselves. What moves the idle's air beyond that is not in these
  three (*reasoned*: what the engine has to turn — the alternator, the fan).
- **More neurons buy nothing**: three (16 weights) 2.3 %, two layers of
  sixteen (353) 2.2 %. The bend was needed; its size was not.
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
captures it learnt from and was held to, and the score above. `airnet.py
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
  smooth (F15's step 5).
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

**What it is**: an engine an ECU's program can be let loose on at a
standstill, warm, from the idle to some 2,700 rpm and back, right in the
direction of every cause and to some 3 % at the peak of a touch. **What it is
not yet**: a drive — a gear and a road (F11, F14); a mixture off the idle, and
with it the front probe; a cold engine under the program (the desk's stands
at 90 °C); the scatter of one burn and the next off the idle. `docs/
proposals.md`, F15, has what is left.

`lab/crank-net.json` keeps the model (11 kB): the written figures as they
were taken from the twin, the network, step 2's network, the score, the
nudges and the touches. `crank.py score` reads the captures again and has to
give the same; `test_crank.py` holds the direction of every cause for any
weights at all, and the figures to the twin's of today.
