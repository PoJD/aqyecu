# aqyecu

One car's engine and its ECU: a VW New Beetle with the 2.0 AQY (85 kW) and a
Bosch Motronic M5.9.2. It began as a hunt for an uneven idle and grew into a
set of tools that read this ECU, change it, test the change at the desk and
write it back over the diagnostic socket.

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
release 11 (24/12/2026).

**Fixed**

| what was wrong | what was done |
|---|---|
| jerking at a light held pedal | the spark no longer jumps by some 12° as the idle switch turns, and the fuel is cut only with the pedal let go |
| a hesitation after an upshift | the throttle model fitted to the new throttle body; the load's cap no longer cuts the fuel in the next gear |
| knock at full throttle about 5,000 rpm, mostly in warm intake air | the spark there set to where this engine does not knock, and less of it in warm air |

**Tuned**

- **Fuel for each cylinder** instead of one map for all four, at the idle and
  under way.
- **The idle**: the spark 6° earlier, a smaller swing of the lambda loop, and
  misfires counted at a warm idle too.
- **Full throttle**: more spark where the engine takes it.

**Added** (the factory's ECU has none of these)

- **The ECU evens out its own idle**: it trims the fuel of each cylinder by how
  roughly it runs, and remembers it.
- **Its inner figures on the CAN bus**: air, spark, lambda, and each cylinder's
  roughness, misfires and knock, the fault memory too
  ([`ecu/frames.md`](ecu/frames.md)).
- **Requests over CAN**: clear the faults, choose the idle's fuel, tune the
  spark and the fuel without a write.

**What it gave at the idle**: on long warm stops the roughness figure fell from
about 55 to 39 (lower is calmer), and cylinder 3's weak strokes from about 14 to
3 in a thousand. *Medians of stops of eight minutes and more: `52`–`66` on the
factory's image, `97`–`132` on ours; `docs/engine-health/captures.csv`.*

**What is still open**: the ECU makes up for a weak cylinder 3, it does not
repair it. Its cause is not found; a jerk as the pedal is released is left too.
[`open.md`](docs/engine-health/open.md) has every symptom,
[`plan.md`](docs/engine-health/plan.md) what comes next.

## What it costs the ECU

Our code and our frames live on what the factory's program leaves free: erased
flash, RAM it never names, time in the processor's main loop and room on the
bus. **Every release puts its figures here beside the original's**, and the gate
holds each to a limit:

<!-- budgets:begin -->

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
