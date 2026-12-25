# lab — neural networks on the recordings

*The owner's*, 25/12/2026: machine learning tried on this car's recordings and
its simulator, **for the learning of it more than for what it gives**
(`docs/proposals.md`, F15, has what could follow). The idle's twin and its
regression stay what they are (`ecu/README.md`, *An engine on its crank*);
nothing here is needed by a tool, the desk or the gate.

**The rules of this directory**

- `numpy` is its dependency and no other directory's; a later step's PyTorch
  will be its alone too. Every test here skips without `numpy`; CI installs
  it for this directory only.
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
cd lab && for t in test_*.py; do python3 -m unittest ${t%.py}; done
```

## Step 1 — the recordings as tables (`tables.py`)

A network learns from rows of numbers, every row the same columns. **A row is
one pass of the ECU**: a 0x6B4 frame of a `…-tel9` image (release 10 on,
`117`–`135`) with what the other frames last said set beside it, each no older
than its own pace allows and NaN otherwise. Twenty-two columns: the engine
speed, the air, the plate, the spark, both probes, the lambda controller, the
load and its cap, the intake air, the supply, the coolant, the road speed, the
gear (`tables.py`'s docstring has them with their units). Nothing is filled in
and nothing smoothed.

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

**What it is not**: the engine's air off a steady state — what comes through
while the manifold fills is F15's step 3, and why a memory is needed; and not
the ECU's own throttle model (`altfactor.py --fit`), which needs the owner's
image and answers another question, how the ECU's map stands against the
meter.

`lab/air-net.json` keeps the network: its weights, the range it was shown, the
captures it learnt from and was held to, and the score above. `airnet.py
score` reads the four captures again and has to give the same.
