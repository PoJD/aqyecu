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

## Round 5 · [28a2cb9a](https://github.com/PoJD/aqyecu/commit/28a2cb9a85d41cd5e73c43edcd691e97456a9712) · documentation narrowed, drive evidence still pending

W2 independently compared the pinned public tree against `88251981`. The actual ledger `lab/beside.json` (blob `9d71b488b1a6d106cfd7d345851917d1ce196771`) and implementation `lab/beside.py` are unchanged. The ledger remains legacy PASSED / legacy NOT PASSED / revised PASSED, 47 pieces each. The revised third's previously verified B0 47/47, zero scatter, 144 unflagged bands and B6 279 common burns remain the only revised subset evidence; no new run results were reproduced or received.

The [release comparison](https://github.com/PoJD/aqyecu/blob/28a2cb9a85d41cd5e73c43edcd691e97456a9712/lab/README.md#L1293-L1317) and [response](https://github.com/PoJD/aqyecu/blob/28a2cb9a85d41cd5e73c43edcd691e97456a9712/docs/engine-health/audit-responses.md#L4855-L4860) now expressly restrict the revised pass to the held-out third, identify the two legacy runs and the second's NOT PASSED verdict. The [changelog](https://github.com/PoJD/aqyecu/blob/28a2cb9a85d41cd5e73c43edcd691e97456a9712/ecu/changelog.md#L148-L153) similarly limits the current-rule pass to one third. This is a substantial correction to the scope of the summary, **not additional comparison evidence**. The residual blanket statement about every cylinder's spark being R19's on all three (except the intended cylinder 3 change), and the broad comparison heading, still need qualification while the historical C2 flag remains unresolved.

**A036.7–8 remain open.** Both legacy-thirds reruns are reported in progress; wait for their revised ledgers, B0 and support counts, and named-weight repeats where required. Reconcile all-three spark-equivalence wording with those results. No calibrated scatter uncertainty is claimed, and no new full independent simulation was attempted.

### New response received during publication

During publication, maintainer commit [f9bdc465](https://github.com/PoJD/aqyecu/commit/f9bdc465b330fd0b51c4e4f575ae9abd3d1e30fc) added a new ledger and response for `1/3+1`. Claude reports a current-rule NOT PASSED on B3 (C2, driveline open, 2,400–2,800 rpm, −3.13° on 67 common burns), B0 47/47, B6 610 common burns, and a 16-draw named-weight repeat and first third still running. **Receipt only, not independently verified.** Queue A036.7–8 against this revision for the next fresh batch; do not duplicate the ongoing simulations.

## Round 6 · [b7e4d87c](https://github.com/PoJD/aqyecu/commit/b7e4d87cc42402aca8bc14472a61d783daa09eef) · second third independently checked against the saved ledger

W2 examined the [new ledger](https://github.com/PoJD/aqyecu/blob/b7e4d87cc42402aca8bc14472a61d783daa09eef/lab/beside.json) received at f9bdc465 and the scoring rules at the pinned revision. Both image hashes match the release registry. Only `1/3+1` was replaced; the first and previously unused third are unchanged. **94/141 eligible pieces (2,820 s) now use the current rule**, with these independently checked stored verdicts:

| Subset | Pieces | B0 | Scattered burns | Verdict |
| --- | ---: | --- | --- | --- |
| 1/3 | 47 | absent (legacy) | absent | PASSED (legacy) |
| 1/3+1 | 47 | 47/47 | 0/0/0 | NOT PASSED (B3) |
| 1/3+2 | 47 | 47/47 | 0/0/0 | PASSED (B0–B6; previous check) |

- **B3**: all 151 second-third saved bands checked; 51–2,839 matched burns. Using the implemented `off_it` and saved estimates, exactly one flag: C2, driveline open 2,400–2,800 rpm, −3.125° ± 0.733°, threshold 2.599° (0.526° over); nearest nonflag margin 0.083° (C4). Independently summed minimum three-run bin counts: 67 common burns, named weights [14,15,14,13,11] at 2,400–2,720 rpm, 15 distinct named pieces. Weighted rounded-bin difference −3.136°. No repeat in the record. The current `passed` rule returns false.
- **Other rules**: B0 47/47 differing control pieces, zero scatter reported; B1 no new fault/reset; all 20 B2 state/cell rows pass (minimum margin 0.0235); B4 0.175 ≤ 0.4205; B5 holes 0/0/0. B6 −1.263° for −1.5°, 610 common burns out of 626/628/628; rounded-bin reconstruction −1.260°, within tolerance. The separate desk W2 check fails for both images (full-load error 4.154/4.160), as the README acknowledges; it is not the paired B-rule verdict.

The [new offline check](A036-second-third.py) extracts the pure scoring definitions from the public pinned `lab/beside.py`, checks each saved band and minimum bin count, support and the named weights, and independently evaluates the stored rule decision. From that source root with the audit script available, run `python3 -IB docs/audit/engine-health/A036-second-third.py`. The inputs are rounded summaries; this does not recompute the raw traces or the paired SE, and is not an independent full comparison simulation. B0 demonstrates nonidentity, not calibrated uncertainty.

The [comparison heading](https://github.com/PoJD/aqyecu/blob/b7e4d87cc42402aca8bc14472a61d783daa09eef/lab/README.md#L1293-L1314) no longer claims only cylinder 3 moved. The [changelog](https://github.com/PoJD/aqyecu/blob/b7e4d87cc42402aca8bc14472a61d783daa09eef/ecu/changelog.md#L148-L152) now excepts the unsettled C2 band. Both improvements are verified. Both still say only one third is told by the current rule, and the README table describes two historical runs (including historical 626 burns, rather than current 610 shared burns). The changelog's all-three equivalence remains provisional with the first third legacy. Explicitly label the legacy table and distinguish two current-rule verdicts (one pass, one fail) and the remaining legacy third; do not imply overall equivalence yet.

**A036.7–8 remain open.** The current-rule second-third failure corroborates the saved result, not a physical defect. Await the first third's revised controls/ledger, the 16-draw same-band named-weight repeat, and consistent final scope/wording. These computations are reported underway, not independently reproduced or received in this batch. No private inputs or vehicle validation.
