# A029 · What the recorded pulls establish

29 December 2026 · [Reviewed revision](https://github.com/PoJD/aqyecu/tree/154af1ea1afac1afacced6f8b34a7c7a5686eecc) · [Replay](A029-drives.py)

**The R18 forecast failed on the first drive.** Capture 159 alone gives eight qualifying events in 126.5 s, or 0.63 per 10 s against a target below 0.30. Four are on cylinder 1, or 3.16 per 100 s. Two arguments in the subsequent decision need correction. Neither finding establishes physical damage or a defect in the R18 image.

## P2 · D21 compares different spark steps under the same label

[Latest D21 interpretation](../../engine-health/refuted.md#L6699-L6710) · [Earlier account of 154](../../engine-health/refuted.md#L6591-L6594) · [Decision](../../engine-health/plan.md#L678-L681) · [Row calculation](../../../lab/pulls.py#L246-L259)

A tuning cell counts steps. The pull table's `own1` through `own4` measure **crank degrees** after the speed and load weights. One step equals 0.75°. The latest explanation labels the three events on 154 as +3 and likewise the three on cylinder 4 of 151. Both groups occur at **+3.00°, or +4 steps**. The original analysis script is absent from the repository, so the exact source of the labeling error remains unknown.

| Capture | Cylinder | Modelled steps | Seconds | Events | Start of each event row, seconds |
|---|---:|---:|---:|---:|---|
| 151 | 4 | +4 | 65.0 | 3 | 313.258, 323.258, 421.758 |
| 153 | 1 | +3 / +4 | 3.5 / 67.5 | 0 / 0 | — |
| 154 | 1 | +3 / +4 | 4.5 / 39.5 | 0 / 3 | 531.751, 607.251, 669.751 at +4 |

For the groups named in D21, cylinder 1 at +2 and +3 on 150, 151 and 153 saw **0 in 125.5 s**. At +1 and +2 on 156–160 it saw **7 in 304.5 s**. The published 190 s and 9 in about 450 s include different steps. Even a simple common-rate comparison conditional on seven independent events puts all seven later with probability `(304.5 / 430)^7 = 0.089`. This is illustrative. The groups mix settings and conditions, the cutoff was chosen retrospectively, and events can cluster within a pull.

The strongest like-for-like cylinder 1 comparison on R16 is **+4 on both 153 and 154**, going from 0 in 67.5 s to 3 in 39.5 s. Cylinder 4 changed from +3 to +2 between those captures. All three cylinder 1 events on 154 fell close to 4,600 rpm, and the gear and load mix can change as well. This supports a late cluster at a high setting within one image. The data do not establish an onset at +3 on 154 or exclude a contribution from later changes. Retain the descriptive association with advance. Recompute the step groups and any fit using them, preserving both the configured cell and weighted degrees.

## P2 · The display decision assumes an unobserved exposure

[Display decision](../../engine-health/plan.md#L670-L689) · [Cylinder rule](../../../ecu/m59tune.py#L317-L329) · [Historical split](../../engine-health/refuted.md#L6687-L6698)

Cylinder advance depends on speed and A6. It can reach its full value below the pull classifier's 0x280 throttle cutoff of 205. On 161 with the R18 defaults, the cylinder 1 event at 887.21 s lies in a half-second row starting at 886.756 s, averaging 4,498 rpm and A6 146.9. The model gives +2, −2, −1, +2 steps. Every recorded throttle sample in the surrounding 4.5 s lies between **192 and 204**. On 160, six additional event rows have a maximum below 205 over the row and a second either side, with cylinder 1 set to +1.

The earlier, cleaner part of an evening is also a poor control for the current settings. The clocked historical captures through R15 give 8 events in 568 s before the 90 s cutoff and 50 in roughly 1,230 s after it. On the R16–R18 night through 160 the corresponding counts are 4 in 78.5 s and 55 in 1,244.5 s. **None of that night's first 90 s tested positive cylinder 1 or 4 advance.** The first such row is on 150 at about 426 s of accumulated exposure. The historical split describes the sample. It cannot identify how the R18 defaults behave on the first pulls of a different evening.

Treat the display thresholds as a reason to review a drive. A low total without time at relevant load provides little evidence about the correction. A high total does not identify a cylinder. For attribution, report exposure and events together by cylinder, configured cell, estimated step, speed and load. Keep the below-floor cases separate. Without these data the result is inconclusive.

## Checks and boundaries

| Capture | 4,300 to below 5,900 rpm, seconds | Events on 1 / 2 / 3 / 4 |
|---|---:|---|
| 156 | 157.0 | 3 / 1 / 3 / 1 |
| 157 | 121.5 | 0 / 0 / 1 / 1 |
| 159 | 126.5 | 4 / 2 / 1 / 1 |
| 160 | 52.0 | 2 / 0 / 1 / 3 |
| 161 | 26.5 | 0 / 1 / 0 / 2 |

The first-stand captures 155 and 158 contribute no qualifying pull rows. The table uses `lab/pulls.py` half-seconds in gear after a second at the floor. `tunestep.py` credits time and debits events under [different rules](../../../tools/tunestep.py#L487-L525). Its totals should not be substituted into these rates. The counts are classified retard rises. The weighted step is a row estimate, with no direct measurement of each ignition.

Run `python3 -I docs/audit/engine-health/A029-drives.py` with NumPy and [canfuel](https://github.com/PoJD/canfuel/tree/498b784a909fa77807f9a592b8bae53ff719b65e) alongside the checkout. The reader caches derived pull tables under the system temporary directory or the directory named by `LAB_TABLES`. Use a fresh temporary directory for independent replay. The default checks the disputed rows and 161's surrounding raw samples. Add `--history` for the slower clocked comparison. Count full-throttle rows from 3,000 rpm, reset after a gap of at least four hours between qualifying rows, and score rows from 3,800 to below 5,900 rpm. Historical totals were checked with an independent SLCAN pass using the same row rules and the 60,001 ms wrap. The default replay was also run through the repository readers.
