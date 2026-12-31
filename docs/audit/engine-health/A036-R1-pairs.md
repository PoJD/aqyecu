# A036.7–9 · Round 1 · R19 and R20 comparison

[Response](../../engine-health/audit-responses.md#L4790-L4810) at [f549d0f](https://github.com/PoJD/aqyecu/tree/f549d0f5838b2ff110189b745afb59e25a7286c4) · [Lab changes](https://github.com/PoJD/aqyecu/commit/851e773ae4a9efb4edc89c8f229a36389f3f2062) · [Original checks](A036-beside.md) · [Replay](A036-R1-pairs.py)

**B6 rejects both original counterexamples. B3 can still clear a flag when only the weights change.** The following checks use synthetic data. They establish no effect on the actual R20 comparison.

## A036.7 · Seed description corrected, drive evidence pending

[Drive setup](../../../lab/drive.py#L316-L341) keeps burns quiet. The seed varies [startup meter noise](../../../ecu/m59loop.py#L481-L490). Across seeds 1–18 the new counter agreed with direct calls, 0/1,800 nonzero with quiet enabled and 1,800/1,800 with it disabled. [B0](../../../lab/beside.py#L147-L156) rejected differences in 8/10 pieces and accepted 9/10. Changing one front-probe sample by 0.01 per changed piece sufficed with identical burn sequences. B0 checks whether traces differ. It cannot establish spark variability or calibrate uncertainty.

The [counter interval](../../../lab/drive.py#L450-L462) includes the [12 s lead](../../../lab/drive.py#L410) that [scoring excludes](../../../lab/beside.py#L126-L133). This distinction cannot change a true zero. Check the revised control counts and results on the previously unused third of 166 when available.

## A036.8 · Pooling corrected, contrast still open

The original +3° in each bin now gives +3° in `one_draw`. Only 40 burns match, so [initial B3](../../../lab/beside.py#L213-L221) omits this band and returns `holds`. Doubling the example yields 80 matched burns, an initial +3° flag and eight +3° repeats, `it stands`. Excluding the forecast preserved a 0.001° residual. A C4 result cannot clear C2. The [repeat functions](../../../lab/beside.py#L332-L350) require ten matched burns per draw, eight valid draws and at least 90% usable. Zero, one and too few finite differences gave `not told` in `answer`.

### A036.8a · P2 · Removing the third run changes the weights

Synthetic C2 open, one piece. Both R19 runs have 12° at both speeds. The same first two traces are supplied to every repeat.

| rpm | R19 / R20 / control burns | R20 less R19 | Initial weight | Repeat weight |
|---:|---:|---:|---:|---:|
| 2,440 | 50 / 50 / 50 | +3° | 50 | 50 |
| 2,680 | 50 / 50 / 10 | −3° | 10 | 50 |

[Three-run minima](../../../lab/beside.py#L240-L256) give +2° with zero estimated error, so B3 flags it. [Two-run minima](../../../lab/beside.py#L345-L350) give 0° on all eight draws, `level` and **PASSED**. A control with 50/10 burns on both sides retained +2° on every draw and returned `it stands`.

**Request.** Preserve the initial bin weights in confirmation, or demonstrate that the repeat tests the original contrast. Report inadequate support when a required bin is missing. Include this case in the tests.

## A036.9 · Shared-count correction verified

Both original C3 cases gave 50 burns per run before matching, one in common, no estimate and no pass. With the control limiting overlap to 49 the rule also failed. At 50 in common, −1.5° passed. [Saved output](../../../lab/beside.py#L476-L486) includes per-run totals and shared bins for eligible bands and forecasts. It omits subthreshold B3 bands and unmatched bins, and rounds bin differences to 0.1°. R20 overlap needs the revised results. The 10 ms labels still cannot verify the exact trigger at decision time.

## Reproduction

From the repository root with the public canfuel sibling, Python 3.12.16 and NumPy 2.3.5. All 20 selected tests and the replay passed. The replay substitutes traces at the drive boundary and runs the actual comparison functions. No vehicle, private images or simulation.

```sh
python3 -IB lab/test_beside.py TheRule AMomentsChance ABandAskedAgain WhatTheRunsShare TheKept
python3 -IB docs/audit/engine-health/A036-R1-pairs.py
```
