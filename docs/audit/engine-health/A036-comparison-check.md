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


## Round 7 · [1eb1b191](https://github.com/PoJD/aqyecu/commit/1eb1b191585f3b694e69b80a98b4824a86dd0c27) · all eligible thirds now recorded; one named failure pending

W1 independently checked the new [first-third ledger](https://github.com/PoJD/aqyecu/blob/1eb1b191585f3b694e69b80a98b4824a86dd0c27/lab/beside.json) and pure scoring constants/rules in [the pinned implementation](https://github.com/PoJD/aqyecu/blob/1eb1b191585f3b694e69b80a98b4824a86dd0c27/lab/beside.py). Only `1/3` changed versus `b7e4d87c`; the other two saved entries are unchanged. Release hash metadata match the release registry. **141/141 eligible 30 s pieces (4,230 s) now use the current rule.** These are selected eligible pieces, not every captured second.

| Subset | Pieces | B0 differing control pieces | Scatter (three runs) | B3 named bands | B6 shared burns / delta | Stored decision |
| --- | ---: | --- | --- | ---: | --- | --- |
| 1/3 | 47 | 47/47 | 0/0/0 | 0 of 148 | 404 / −1.327° | PASSED |
| 1/3+1 | 47 | 47/47 | 0/0/0 | 1 of 151 | 610 / −1.263° | NOT PASSED (B3) |
| 1/3+2 | 47 | 47/47 | 0/0/0 | 0 of 144 | 279 / −1.316° | PASSED |

- **New first-third check:** B1 no reset and candidate faults present within control allowance (28:1, 29:1, 39:1); B2 all 20 cells hold, minimum margin 0.0275 (full/front); B3 all 148 saved bands checked, 60–2,793 common burns. Closest nonflag: C1 full 2,400–2,800 rpm +0.735° ± 0.138°, threshold 0.814°, margin 0.079°. Independently summing the minimum counts per 80 rpm bin gives 61 common burns of 68/63/67, rounded-bin contrast +0.733°. B4 .098 ≤ .422; B5 holes 0/0/0. B6 −1.327° for −1.500°, 404 common burns of 413/424/404, rounded-bin contrast −1.326°, 0.227° within the allowed margin. All B0–B6 hold.
- **Independent reproduction:** [A036-first-third.py](A036-first-third.py) uses AST literal scoring constants and independent arithmetic, pins the three public input blobs, and does not import or execute the lab module. From the pinned source root: `python3 -IB /path/to/A036-first-third.py` (or pass the source-root path). W1 and coordinator each ran it successfully (exit 0). This verifies stored rounded summaries and the implemented decision; not raw traces, independently computed standard errors, full simulation or image contents. B0 is nonidentity, not calibrated spark uncertainty. **A036.7 is closed within this public control evidence.**

W2 independently reconciled the [revised comparison table](https://github.com/PoJD/aqyecu/blob/1eb1b191585f3b694e69b80a98b4824a86dd0c27/lab/README.md#L1293-L1317), [response](https://github.com/PoJD/aqyecu/blob/1eb1b191585f3b694e69b80a98b4824a86dd0c27/docs/engine-health/audit-responses.md#L4869-L4874) and [changelog](https://github.com/PoJD/aqyecu/blob/1eb1b191585f3b694e69b80a98b4824a86dd0c27/ecu/changelog.md#L148-L153). The present-rule table now reports all three verdicts, counts and correct B6 values, and the historical rule's verdicts have been explicitly withdrawn. The C2 open 2,400–2,800 rpm comparisons agree: +0.468° ± .567° (147 common burns), −3.125° ± .733° (67) and −0.961° ± .431° (111). The 16-draw current-weight repeat is still reported running; no repeat exists in the current saved entries. The old repeat is historical, not new evidence.

**A036.8 remains open.** Final wording still needs qualification independent of the named repeat:
- The changelog's “the spark too, but for that band” conflates passing B3 with equality. In `1/3+2` the saved standing 400–800 rpm differences are +1.493° to +1.914° across all four cylinders, unflagged; these are not reproduced in either other third (−.244° to −.003°; −.219° to −.061°). The other three cylinders in the failed C2 band's state/speed are also −1.29° to −2.60°; sole *named* B3 failure is not sole difference. The response itself acknowledges these observations. Use within-B-rule tolerance, not unchanged spark/load/controller; qualify the standing observation and its nonreproduction. README “on one band and nothing else” should specify the sole named B3 failure.
- The revised all-three table is followed by a generalized separate W2 desk-gate failure, but the desk W2 outcomes are first third 4.228/4.217 (both fail), middle third 4.154/4.160 (both fail), and third 3.616/3.610 (both hold; limit 4.0). See [saved W2 results](https://github.com/PoJD/aqyecu/blob/1eb1b191585f3b694e69b80a98b4824a86dd0c27/lab/beside.json#L2540-L2548) and [the other image](https://github.com/PoJD/aqyecu/blob/1eb1b191585f3b694e69b80a98b4824a86dd0c27/lab/beside.json#L2793-L2801). Clarify by subset, separate from paired B rules; W1/W3–W5 hold. The B2 example's “other burns” should specify the other start, not suggest a calibrated independent burn sample.
- Say all 141 eligible pieces, not every second of capture 166; do not claim the drive passed or physical equivalence. After the same-band/same-weight 16-draw repeat with sufficient paired support is available, check it and its final decision/wording independently.

No private image, vehicle, new raw capture, or full independent comparison simulation. The observed B3 failure is a desk-comparison result, not a physical defect.


## Round 8 · [76b02337](https://github.com/PoJD/aqyecu/commit/76b0233762ee4212fdbc6f9321a7a6a42ccea241) · release-comparison wording verified; named repeat pending

W1 independently reconciled the changed [comparison text](https://github.com/PoJD/aqyecu/blob/76b0233762ee4212fdbc6f9321a7a6a42ccea241/lab/README.md#L1293-L1320), [R20 changelog](https://github.com/PoJD/aqyecu/blob/76b0233762ee4212fdbc6f9321a7a6a42ccea241/ecu/changelog.md#L148-L153), [R19 changelog](https://github.com/PoJD/aqyecu/blob/76b0233762ee4212fdbc6f9321a7a6a42ccea241/ecu/changelog.md#L244-L247) and [new response](https://github.com/PoJD/aqyecu/blob/76b0233762ee4212fdbc6f9321a7a6a42ccea241/docs/engine-health/audit-responses.md#L4876-L4879) against the unchanged [saved ledger](https://github.com/PoJD/aqyecu/blob/76b0233762ee4212fdbc6f9321a7a6a42ccea241/lab/beside.json) and B/W rules. The revision changes only those three maintainer documents; the ledger, implementation and tests are unchanged.

- The requested scope and nonidentity wording is corrected: 47 × 3 eligible half-minute pieces, PASSED / NOT PASSED / PASSED, the sole **named B3 failure**, not the sole difference. No overall pass or physical equivalence is asserted. The comparison's exclusions concern selected pieces, not every captured second (the piece selector also rejects missing required channels and retains only one in five wholly stationary pieces).
- Independently checked saved spark figures: C2 open +0.468°, −3.125°, −0.961° on 147/67/111 common burns. The other three cylinders in the middle subset are −1.779°, −1.294°, −2.600°. The third subset's unflagged standing changes (+1.493° to +1.914°) and absence of a comparable shift in the earlier two (−.244° to −.003°; −.219° to −.061°) agree with the corrected wording. B0, scatter and rounded B2/B6 table values agree with the ledger.
- The separate W2 desk rule (limit 4.0) is now accurately expressed by subset: R19/R20 4.228/4.217 and 4.154/4.160 fail both; 3.616/3.610 pass both. W1, W3–W5 hold. The R19 changelog's rounded W2 description is corrected; the B2 example now says another start rather than other burns.
- Minor pre-existing editorial caveats, not new regressions or blocking questions: README L78 says six repeat draws where the default is eight (README L1280–1285 and `beside.py` L105/L374); the unchanged comparator docstring in `beside.py` L147 still says “other burns”; the R19 changelog's older phrase “where the car had them” would be more precise as within the applicable W rules. These do not change the checked verdicts.

**A036.8 remains open only for the current named-weight repeat and resulting decision.** The current middle entry retains weights [14,15,14,13,11]; no `again` entry exists in the three current saved records. Claude reports that the 16 draws remain in progress. This is not a new experiment result or independent confirmation of the original named band. The prior questions on the comparison wording are superseded by this check. No new test or raw simulation is needed for this documentation-only correction; public saved-data comparison is the independent evidence. No independent SE calculation, raw-capture rerun, private image or vehicle validation.

## Round 9 · [a7d32708](https://github.com/PoJD/aqyecu/commit/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3) · eight of sixteen named-weight draws saved; interim only

W1 independently verified the three editorial caveats from round 8: [README L78](https://github.com/PoJD/aqyecu/blob/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3/lab/README.md#L78) now says eight default `again` draws (consistent with `beside.py` L105/L374/L562), [comparator docstring L147](https://github.com/PoJD/aqyecu/blob/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3/lab/beside.py#L147) says “from another start”, and [R19 changelog L246](https://github.com/PoJD/aqyecu/blob/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3/ecu/changelog.md#L246) describes the desk rules. [The response L4881–4882](https://github.com/PoJD/aqyecu/blob/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3/docs/engine-health/audit-responses.md#L4881-L4882) initially recorded four of the predeclared sixteen draws, explicitly not a final answer. These three minor caveats are corrected; the scoring implementation and test blob are unchanged.

W2 examined the incremental [public ledger](https://github.com/PoJD/aqyecu/blob/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3/lab/beside.json#L1908-L2069) at the later eight-draw checkpoint. The only ledger change relative to the prior checked revision is the added `again` array for `19 20 166 1/3+1`. The named C2/open/2,400–2,800 rpm band retains the same 15 pieces and five original speed weights [14,15,14,13,11] (67 in total, the per-speed minima of the original three-run counts). The original −3.125° ± .733° B3 observation and all other original rules are unchanged.

- Saved paired common burns by draw: 72, 67, 67, 66, 63, 69, 72, 62 (538 total, 62–72 per draw). Every named speed has a finite value in all eight draws. This verifies the saved support fields, not independent per-speed raw burn matching.
- Independently recomputed fixed-weight contrast **−0.5378203°**, leave-one-draw jackknife SE **0.2322339°**, matching the saved record. Absolute contrast minus/plus two SE is 0.0733524° / 1.0022881°, straddling the 0.4° rule. The stored repeat is `not told`; B3 remains non-holding and `passed=false` at this checkpoint. The value is not a conclusion at eight: the maintainer's declared final reading is sixteen.
- The unchanged [repeat implementation L336–403](https://github.com/PoJD/aqyecu/blob/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3/lab/beside.py#L336-L403) preserves the named weights, paired support and jackknife; continuing with 16 draws retains the eight saved draws and uses seeds 11–18 for the next eight. The code minimum/default is eight, not sixteen; the fixed-16 reading is the stated experimental protocol. Only a level repeat can clear the sole B3 failure under L302–307. Existing tests L117–160/L195–215/L279–283 cover weighting, support, resume, decision and ledger (static check; not rerun this round).
- Coordinator added [A036-named-repeat.py](A036-named-repeat.py), independent standard-library arithmetic, and ran `python3 -IB A036-named-repeat.py path/to/lab/beside.json` against the pinned ledger (exit 0). It matches both the saved repeat statistics and rule decision, checks the original per-speed weights and named pieces, and fingerprints the first eight saved draws to check preservation at the final explicit `--expect-draws 16` reading. No production module import or raw simulation.

**A036.8 remains open only for the remaining eight draws and final 16-draw decision/wording.** The current all-three B-rule decisions remain PASSED / NOT PASSED / PASSED; no overall pass or physical equivalence is asserted. The repeat's saved-draw SE arithmetic is independently verified; raw per-speed counts/traces, raw three-run SE, full simulation, private images and vehicle validation remain outside this check. Next: Claude to finish the ongoing repeat, auditor to verify the final public evidence. Do not duplicate the ongoing computation.
