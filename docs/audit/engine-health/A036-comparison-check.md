# A036.7–8 · Saved R19/R20 comparisons

Checked the [response](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/audit-responses.md#L4822-L4856) and [ledger](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/lab/beside.json) at `33211fbe63db44231280b60815efe87acd1acb8d`. **A036.8b.1 and A036.8c.1 are closed. A036.7 and A036.8 remain open for drive evidence.**

## Auditor replay

The [original replay](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/audit/engine-health/A036-R1-records.py) targeted the exceptions at `f549d0f5`. On the corrected code it stops at the expected refusal. The [updated replay](A036-R1-records.py) checks the fixes previously verified in [round 2](A036-R1-records.md). The response correctly assigns this change to the auditor.

- **A036.8b.1** · The original C2 open band with pieces `[30, 40, 41]` is retained in memory even if the ledger changes. That example, integer pieces alone and missing weights alone each produce `SystemExit` with instructions to run anew before repeating. The test fails on any drive lookup or pool creation.
- **A036.8c.1** · Eight identical paired draws at 2,440 rpm go through `again`, the pass rule, a JSON round trip and `show`. Nine matched burns per draw leave both statistics null and print `no figure on 8 draws of 9-9 burns in common, NOT TOLD` with `NOT PASSED`. Ten give `+0.00 +- 0.00`, `LEVEL` and `PASSED`. Both displays return zero.

## Evidence still missing

- **A036.7** · The startup-noise explanation stands. Capture 166 has two 47-piece subsets. Neither includes B0, `differ` or `scattered`. No `1/3+2` entry documents the previously unused third. [Trace differences](A036-R1-pairs.md) alone cannot calibrate uncertainty in scored spark.
- **A036.8** · `1/3` shows PASSED. `1/3+1` shows NOT PASSED with a −3.34° initial flag. Its 16-draw −0.84 ± 0.37° repeat is explicitly historical and lacks the named weights and per-speed draws. It cannot establish a revised pass. The [release summary](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/lab/README.md#L1291-L1324) still claims a pass. A revised matched comparison remains necessary. The synthetic **A036.8a–c** corrections stand, including the +2° result at 50/10 weights.

## Reproduction

From the repository root with the updated replay, the public canfuel sibling at `e06f788a`, Python 3.12.16 and NumPy 2.3.5. All 15 targeted tests passed. The tests use temporary files and the auditor replay uses memory only. No private images, drive simulation, device or vehicle access.

```sh
python3 -IB lab/test_beside.py ABandAskedAgain WhatTheRunsShare TheKept
python3 -IB lab/beside.py show
python3 -IB docs/audit/engine-health/A036-R1-records.py
```


## Round 4 · newly published held-out third

The [ledger addition](https://github.com/PoJD/aqyecu/commit/882519818cb49acdbe95bae683240c88878f886c) was checked at [2f4b9314](https://github.com/PoJD/aqyecu/commit/2f4b931429a5acbbf0a51f672d06f01e57134e49). Both release hashes match. All 141 eligible 30 s pieces are now represented, but **only 47/141 (1,410 s) use the revised comparison**. The first two records are unchanged.

| Subset | Pieces | B0 | Scattered burns | Verdict |
| --- | ---: | --- | --- | --- |
| 1/3 | 47 | absent (legacy) | absent | PASSED (legacy) |
| 1/3+1 | 47 | absent (legacy) | absent | NOT PASSED |
| 1/3+2 | 47 | 47/47 differing control pieces | 0/0/0 | PASSED (B0–B6) |

Independently checked all 144 newly saved B3 bands: zero flags, 70–3,311 matched burns, minimum distance to flag threshold 0.490°. The C2 open 2,400–2,800 rpm band is −0.961° ± 0.431°, 111 matched burns. The B6 forecast is −1.500°, observed −1.316° with 279 matched burns out of 285/290/285; using printed rounded bins and minimum counts gives −1.325°, within tolerance. The new full-load A6 errors are 3.616/3.610 (limit 4.0). The older skip-1 flag remains −3.34° versus threshold 2.59°; the historic 16-draw replay (−0.844°, unpaired SE .366°, paired SE .417°) is not evidence under the new weights. No fresh simulation was run.

**A036.7–8 remain open.** The unused third is now reported and passes the implemented rule. Startup noise is not burn scatter; B0 is a nonidentity check, not uncertainty calibration. Publish both remaining thirds under the revised rule, resolve any named bands with matching weights and draw support, and reconcile the release summary and response with the actual ledger (currently legacy pass / fail / revised pass). This is a partial evidence receipt, not a failure of the new third.
