# aqyecu

One car's engine and its ECU: a VW New Beetle with the 2.0 AQY (85 kW) and a
Bosch Motronic M5.9.2. It began as a hunt for an uneven idle and grew into a
set of tools that read this ECU, change it, test the change at the desk and
write it back over the diagnostic socket.

**The project rests since 2 January 2027**: release 22 is in the car and no
further step is planned.

## What it can do

- **Record a drive and read it** (`tools/`): the CAN bus through a USBtin, and
  VCDS where the bus does not have it. From a recording: how evenly the engine
  idles, which cylinder is weak and by how much, misfires, knock, how the
  cylinders' mixtures differ, read from one lambda probe, and how a drive after a change
  compares with every drive before it. At the car, a live page in a browser.
- **Change the ECU's image** (`ecu/`): the spark and fuel maps from short
  recipes, and new code of our own beside the factory's.
- **Run the whole ECU at the desk**: an emulator of the processor and the
  board around it. No image but the original is written to the car before it
  has passed every check of the gate on it (*What it costs the ECU*, below,
  has their number).
- **Ask before the car is**: a copy of its warm idle in the computer, the ECU's
  own program or its rules on an engine fitted to the recordings, says what a
  change would do to it — and how far off it was on the changes already driven.
- **Write it over OBD**, with NefMoto's ECUFlasher and guards around it.
- **Talk to the running ECU over CAN**: read and clear the fault memory, move
  the spark and the fuel a step at a time from the seat.

## What was changed in the ECU

Every image since the original, with its reasons and which one is in the car
now, is in [`ecu/changelog.md`](ecu/changelog.md); the list below is as of
release 22 (2/1/2027).

**Fixed**

| what was wrong | what was done |
|---|---|
| jerking at a light held pedal | the spark no longer jumps by some 12° as the idle switch turns, and the fuel is cut only with the pedal let go |
| a jerk as the pedal is released | the air is let go one and a half times as slowly: the kick is about a fifth smaller, not gone |
| a hesitation after an upshift | the throttle model fitted to the new throttle body; the load's cap no longer cuts the fuel in the next gear, and the lambda control is held at nought at full throttle |
| knock at full throttle about 5,000 rpm, mostly in warm intake air | the spark there set to where this engine hardly knocks, later for the two cylinders that do, and less of it in warm air |

**Tuned**

- **Fuel for each cylinder** instead of one map for all four, at the idle and
  under way.
- **The idle**: the spark 6° earlier and timed by the crank's last tooth, a
  smaller swing of the lambda loop, and misfires counted at a warm idle too.
- **Full throttle**: more spark where the engine takes it.

**Added** (the factory's ECU has none of these)

- **The ECU evens out its own idle**: it trims the fuel of each cylinder by how
  roughly it runs, and remembers it.
- **Its inner figures on the CAN bus**: air, spark, lambda, and each cylinder's
  roughness, misfires and knock, the fault memory too
  ([`ecu/frames.md`](ecu/frames.md)).
- **Requests over CAN**: clear the faults, choose the idle's fuel, tune the
  spark and the fuel without a write, set two idles against each other.
- **Two things a newer car watches**: a fault where the toothed belt has jumped,
  and a relative compression read as the fuel is cut.

**What it gave at the idle**: on long warm stops the roughness figure fell from
about 55 to 39 (lower is calmer) by release 11, and cylinder 3's weak strokes from about 14 to
3 in a thousand; by release 21 the figure reads 24 to 26 (`169`, `171`). *Medians of stops of eight minutes and more: `52`–`66` on the
factory's image, `97`–`132` on ours; `docs/engine-health/captures.csv`.*

**What is still open**: the ECU makes up for a weak cylinder 3, it does not
repair it. Its cause is not found.
[`open.md`](docs/engine-health/open.md) has every symptom and
hypothesis still standing, [`evidence.md`](docs/engine-health/evidence.md) what each
rests on,
[`plan.md`](docs/engine-health/plan.md) what was agreed and is left for when it is
taken up again.

## What it costs the ECU

Our code and our frames live on what the factory's program leaves free: erased
flash, RAM it never names, time in the processor's main loop and room on the
bus. **Every release puts its figures here beside the original's**, and the gate
holds each to a limit:

<!-- budgets:begin -->

|  | the original | release 20 | release 21 | release 22 | the limit the gate holds |
|---|---|---|---|---|---|
| **Program memory** — flash in use, of 262,144 bytes | 169,753 | 180,192 | 180,517 | 180,517 |  |
| … erased flash left | 92,391 | 81,952 | 81,627 | 81,627 |  |
| … bytes that differ from the original, maps and code | — | 10,842 | 11,176 | 11,176 | the recipe's and no other |
| … the least room left under a bank's bound, bytes | — | 0 in bank 8, 19 in bank 7 | 0 in bank 8, 67 in bank 7 | 0 in bank 8, 67 in bank 7 | none at or past the bound |
| **RAM** — the kept window's bytes laid out for our cells, of 128 | 0 | 71 | 71 | 71 | no other byte of it given a value |
| … the stack at its deepest, bytes | 28 | 36 | 34 | 34 | 99 |
| **Processor** — what the interrupts leave the main loop, at the idle / at 6,150 rpm and full throttle | 83 % / 55 % | 83 % / 55 % | 83 % / 55 % | 83 % / 55 % |  |
| … of its time in our own code, there | 0 | 2.8 % / 2.9 % | 2.8 % / 2.9 % | 2.8 % / 2.9 % | 4 % |
| … a pass of the main loop at 5,250 rpm and full throttle at the car's own load | 10.16 ms | 10.89 ms | 10.89 ms | 10.89 ms | 10.96 ms |
| … a pass of the main loop at 5,250 rpm and full throttle, a retard held at 15.00 deg on cylinder 3, its own tuning, the point nearest its limit | 10.11 ms | 10.88 ms | 10.86 ms | 10.86 ms | 10.91 ms |
| **Bus** — the ECU's frames a second, at the idle | 400 | 656 | 656 | 656 |  |
| … their share of the bus's 500 kbit/s | 9.6 % | 15.7 % | 15.7 % | 15.7 % | the original's and 8 % |

Weighed by the gate at the desk, each image beside the original, among its 83 checks ([`ecu/preflash.py`](ecu/preflash.py)): the whole ECU on an emulator at the car's own pace. **An image over a limit gets no verdict and is not written.**

- **The processor is the budget nearest its limit.** All of our code runs in the main loop, which starts a pass every 10 ms while the interrupts leave it the time; from some 4,500 rpm they do not, in the original either, and a pass grows by what ours takes. Release 22's nearest stands 0.05 ms under what it may be. Spark and injection are the interrupts' and wait for no pass.
- **The bus**: every bit on the wire is counted, the stuffed ones too; release 22's own frames a second: 0x6B2 6, 0x6B4 100, 0x6B5 100, 0x6B6 50. The car's other units take 12.2 % beside the ECU's, so with release 22 the bus stands at about 28 %. Ours have higher identifiers than any frame the car's units send, and so the lowest priority.
- **The flash** is short only where a bank is full; the two fullest are named.

How each figure is weighed and why the limits are what they are: [`ecu/README.md`](ecu/README.md), *What an image costs*. Written by `python3 ecu/budgets.py --write` from the verdicts in `ecu/preflash.json`, and checked in CI: a new release has to put its figures here. Do not edit by hand.

<!-- budgets:end -->

## Where things are

| | |
|---|---|
| [`ecu/`](ecu/README.md) | the image tools, the emulator, the flashing, how the ECU works inside |
| `tools/` | recording and reading; each tool says what it does with `--help` |
| [`test/fixtures/`](test/fixtures/README.md) | over a hundred recordings of drives and idles |
| `docs/engine-health/` | the investigation: symptoms, what was ruled out, the plan, the diary, the service book |
| [`docs/proposals.md`](docs/proposals.md) | what could be done next |
| `docs/audit/` | an independent auditor's reviews |

**No ECU image is ever kept here** (it is VW's and Bosch's software); the tools
build one from the owner's own original. **The maps are fitted to this one
engine** and are not meant for another car.

## Running it

Python, standard library alone but for `pyserial` (recording) and `pywinauto`
(driving VCDS). The tools shared with the converter firmware live only in the
sibling repository [canfuel](https://github.com/PoJD/canfuel), which shows these
figures on the dashboard display, so clone the two side by side:

```
git clone https://github.com/PoJD/canfuel
git clone https://github.com/PoJD/aqyecu
cd aqyecu
python tools/canlog.py --states test/fixtures/132_tel9r11drive_z1.txt
```

Licensed under the Apache License 2.0 (`LICENSE`, `NOTICE`).
