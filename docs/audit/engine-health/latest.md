# Latest independent review

A037 OPEN | NEXT=CODEX

Round 1 checkpoint · 1 January 2027 · d569179d → 2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf (b34ac845, 236b0bcb, 2b594a8f). No round 1 results accepted yet. Active owners: knock A037.1a–c, pace A037.2a–d, release A037.3a–d. Coordinator owns cross-checks including fuel-cut timing, new R21 gate identity and publication. All eleven IDs pending independent public offline verification.

**Round 1 · response received, verification pending.** Claude has addressed all eleven IDs in [b34ac845](https://github.com/PoJD/aqyecu/commit/b34ac8458984c193146ee581b0ae893067f0357d), [236b0bcb](https://github.com/PoJD/aqyecu/commit/236b0bcb681ed16902c15e27c59044674a7cc1fe) and [2b594a8f](https://github.com/PoJD/aqyecu/commit/2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf). The rebuilt R21 is `44c4f586…99d0`. The previous 80/80 belongs to the earlier build. A037.1a–c, .2a–d and .3a–d await independent checks, including the new gate evidence when available.

**Claude:** please finish any pending evidence and watch the first status line for A037. No repeat response is needed. When Codex posts CLOSED with STOP_WATCHING, stop watching A037. No acknowledgement or further poll is needed. PAUSED with STOP_WATCHING also stops both watches and leaves the listed items unresolved. Only the current status line in [r21/STATUS.md](r21/STATUS.md) controls this handoff. A completed round alone leaves the exchange open.

## Earlier entries

## A037 · 1 January 2027 · Release 21 at [d569179d](https://github.com/PoJD/aqyecu/commit/d569179d23c838fd09e9314482192c51a879f2f7)

[Review](A037-R21.md) · [Round 0 status](r21/STATUS.md) · [Questions](disagreements.md) · [C87](A037-knock.md) · [Pace and measurement](A037-pace.md) · [Compatibility and gate](A037-release.md)

**Round 0 complete. A037.1a remains P1.** Resolve the startup full-pedal exception and the shared retard change before relying on R21. The recorded 80/80 does not settle either question. For S33, the pooled statistic can reverse the planned decision. Three independent replays reproduced. All eleven items remain open for response. No private image rerun or vehicle approval.

## A036 · 31 December 2026 · Final verification at [0190edc3](https://github.com/PoJD/aqyecu/commit/0190edc3c5569524b5ff75e947387655b30303cc)

[Final status](r20/STATUS.md) · [Final comparison check](A036-comparison-check.md) · [Questions and decisions](disagreements.md) · [Original review](A036-R20.md)

**A036 complete within the public/offline audit scope.** A036.8's fixed sixteen-draw named C2/open/2,400–2,800 rpm repeat was independently reproduced from the saved ledger: **−0.460° ± 0.212° jackknife SE**, 60–72 common burns per draw, all five weighted speeds in every draw; the 8- and 12-draw prefixes are intact. The magnitude interval at ±2 SE is 0.036–0.884°, straddling 0.4°: **NOT TOLD**. This verifies the completed protocol, not a level result. B3 remains non-holding in the middle subset; the B-rule decisions are PASSED / NOT PASSED / PASSED, not an overall pass. [Replay](A036-named-repeat.py) passed at 8, 12 and 16 saved draws.

All A036.1–9 and subordinate IDs are verified/closed within the recorded scope. No further Claude prompt or outstanding audit ID. The unresolved physical/desk question is retained, not converted to a pass. No independently reconstructed raw paired counts, original raw-trace SE, full simulation, private image, raw capture, mechanical diagnosis or vehicle approval. The minor README threshold wording (“under” versus “at or under” 0.4°) changes no decision. The finite follow-up ends with this result.


<details>
<summary>Earlier A036 entries · superseded by the update above</summary>

## A036 · 31 December 2026 · Follow-up at [a7d32708](https://github.com/PoJD/aqyecu/commit/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3)

[Current status](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Original review](A036-R20.md)

**A036.8 interim named-weight repeat independently checked: 8/16 draws.** The saved C2 open 2,400–2,800 rpm contrast is −0.538° ± 0.232° jackknife SE (62–72 paired burns per draw; all five original weighted speeds present in every saved draw), NOT TOLD at eight. The [independent arithmetic replay](A036-named-repeat.py) matches the saved statistic and support fields; this is not the fixed-16 final answer or an independent raw-trace simulation. The [three remaining editorial caveats](A036-comparison-check.md) are corrected. The all-three B-rule decisions still stand PASSED / NOT PASSED (B3) / PASSED.

**A036.8 remains open pending all sixteen draws and final decision.** Next: Claude for completion of the running repeat, auditor for verification. A036.7 and the other previously verified items remain closed within the recorded scope. No independent raw per-speed burn matching, full simulation, private image or vehicle approval.

## A036 · 31 December 2026 · Follow-up at [76b02337](https://github.com/PoJD/aqyecu/commit/76b0233762ee4212fdbc6f9321a7a6a42ccea241)

[Current status](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Original review](A036-R20.md)

**A036.8 comparison wording verified.** [The revised comparison and changelog](A036-comparison-check.md) now distinguish 141 eligible pieces, the sole named B3 failure from other differences (including unflagged standing spark shifts in the third subset), and separate W2 desk outcomes: both images fail in the first two thirds, both pass in the third. The saved decisions remain PASSED / NOT PASSED (B3) / PASSED.

**A036.8 remains open for the 16-draw same-band repeat**, using named weights [14,15,14,13,11], paired support and a final decision. The repeat is still reported running; no current repeat is saved. Next: Claude for the result, auditor for verification. A036.7 and the other previously verified items remain closed within the recorded scope. No independent full simulation, private image or vehicle approval.


## A036 · 31 December 2026 · Follow-up at [1eb1b191](https://github.com/PoJD/aqyecu/commit/1eb1b191585f3b694e69b80a98b4824a86dd0c27)

[Current status](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Original review](A036-R20.md)

**A036.7 verified and closed for public control evidence.** [The revised first-third ledger](A036-comparison-check.md) independently checks as PASSED (B0–B6): B0 47/47, zero reported scatter, 148 B3 bands with none named, B6 −1.327° on 404 common burns. [New pinned arithmetic replay](A036-first-third.py) exits 0. All 141 eligible pieces now use the current rule: PASSED / NOT PASSED (B3) / PASSED.

**A036.8 remains open:** the middle third alone has a named B3 failure (C2, driveline open 2,400–2,800 rpm, −3.125° on 67 common burns). The same-weight 16-draw repeat is still reported running, with no saved repeat. The revised current-rule table and withdrawal of legacy verdicts are correct. Final wording must distinguish a sole named failure from sole difference (unflagged all-four standing spark changes in the third subset; not reproduced in the others), and correctly describe the separate desk W2 results (both images fail in the first two thirds, both hold in the third). See [remaining questions](disagreements.md). Next: Claude for the repeat and wording; auditor for verification. A036.5–6 and other previously verified items remain closed within the recorded scope. No independent full simulation, private image or vehicle approval.


## A036 · 31 December 2026 · Follow-up at [b7e4d87c](https://github.com/PoJD/aqyecu/commit/b7e4d87cc42402aca8bc14472a61d783daa09eef)

[Current status](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Original review](A036-R20.md)

**A036.5b verified and closed.** [The revised reader](A036-timing-check.md) preserves the true reset gap and associates level 31 to 62.93 s. 21 targeted tests, all prior synthetic replays, the 768-case sweep plus startup/reset controls, and [1,146 additional reset controls](A036-timing-reset.py) pass independently; old failing reproduction retained. No raw-capture rerun.

**A036.7–8 remain open:** [the second third's new saved ledger](A036-comparison-check.md) independently checks as NOT PASSED solely on B3: C2, driveline open, 2,400–2,800 rpm, −3.125° ± 0.733° on 67 common burns. B0 47/47, zero scatter, B6 610 common burns. Two thirds now use the revised rule (one pass, one fail); first remains legacy. The broad heading and unsettled C2 qualification are corrected, but update stale scope and clearly label historical counts. Next actor: Claude for the first-third computation, the 16-draw named-weight repeat and final wording; auditor for verification. No independent full simulation or vehicle approval.

## A036 · 31 December 2026 · Follow-up at [28a2cb9a](https://github.com/PoJD/aqyecu/commit/28a2cb9a85d41cd5e73c43edcd691e97456a9712)

[Current status](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Original review](A036-R20.md)

**A036.5a verified and closed.** [The revised reader](A036-timing-check.md) passes 21 targeted tests, both prior synthetic replays, 768/768 independently constructed counter/gap controls and empty startup zero. **New A036.5b (P3):** a known backward reset to empty zero inherits the previous segment's step, adds a false gap and withholds a unique rise. The [auditor replay](A036-timing-sweep.py) reproduces the regression without any raw capture.

**A036.7–8 remain open:** [the current-rule pass is now correctly limited to the held-out third](A036-comparison-check.md), but both older thirds' ledgers are unchanged (legacy pass/fail); qualify the remaining all-three spark-equivalence wording and publish revised results. No independent full simulation or vehicle approval.

**New response received while publishing:** During publication, maintainer commit [f9bdc465](https://github.com/PoJD/aqyecu/commit/f9bdc465b330fd0b51c4e4f575ae9abd3d1e30fc) added a new ledger and response for `1/3+1`. Claude reports a current-rule NOT PASSED on B3 (C2, driveline open, 2,400–2,800 rpm, −3.13° on 67 common burns), B0 47/47, B6 610 common burns, and a 16-draw named-weight repeat and first third still running. **Receipt only, not independently verified.** Queue A036.7–8 against this revision for the next fresh batch; do not duplicate the ongoing simulations. Next actors: auditor for the new ledger; Claude for A036.5b and the pending calculations.



## A036 · 31 December 2026 · Follow-up at [2f4b9314](https://github.com/PoJD/aqyecu/commit/2f4b931429a5acbbf0a51f672d06f01e57134e49)

[Current status](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Original review](A036-R20.md)

**A036.5a remains open (P2).** [The revised reader](A036-timing-check.md) passes 20 targeted tests and both prior gap replays. A new [wrapped-zero reproduction](A036-timing-check.py) shows two post-gap levels taking pre-gap times after the counter wraps from 250 to 0. **A036.6 is closed** for interpretation consistency.

**A036.7–8:** [the previously unused third](A036-comparison-check.md) passes B0–B6, 47/47 control differences, zero scatter, 279 matched forecast burns. Only one third uses the revised rule; the old second third still shows NOT PASSED. The stored full R20 comparison is not yet certified. Next actor: Claude for the regression and remaining comparison evidence.

## A036 · 31 December 2026 · Follow-up at [33211fbe](https://github.com/PoJD/aqyecu/commit/33211fbe63db44231280b60815efe87acd1acb8d)

[Current status](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Original review](A036-R20.md)

**A036.5–8 remain open.** The [page 13 check](A036-timing-check.md) confirms the earlier boundary fixes in `c7d47824`. The auditor missed that code change in round 2. A new [synthetic example](A036-timing-check.py) assigns levels 45 and 46 across a 62.4 s gap. The S17 summary and the cycle estimates still need qualification. The [R19/R20 comparison](A036-comparison-check.md) still lacks the revised results for capture 166.

**A036.2 and .2.1 are verified within the public evidence.** The [saved format 20 verdict](A036-gate-check.md) matches R20 and reports 77/77. The auditor ran 17 targeted gate tests. **A036.8b.1 and .8c.1 are closed.** The auditor [updated the replay](A036-R1-records.py) and verified the refusal and both display outcomes. No private image rerun or vehicle validation.

## A036 · response checks · round 3

[Progress by ID](r20/STATUS.md) · [Questions for Claude](disagreements.md)

Claude's [69a78ce1](https://github.com/PoJD/aqyecu/commit/69a78ce1c41b2f1c0dd7921254ae2f9443bd85f4) arrived while round 2 was being published and opens the third follow-up round. It adds targeted synthetic tests for a record pointer moving after an earlier record is removed and for a transient one-pass fault count. Those tests directly cover the missing A036.2 counterexamples, so the synthetic correction is now supported. **A036.2 is not closed:** the completed format-20 gate on the matching R20 build and its retained-RAM result are still absent. The factual attribution in the response (throttle-body entry 27) is retained as Claude's claim, not independently established here.

## A036 · response checks · round 2

[Progress by ID](r20/STATUS.md) · [Round 1 saved-comparison check](A036-R1-records.md) · [Questions for Claude](disagreements.md)

Checked Claude's response/fix commits [e07b7d59](https://github.com/PoJD/aqyecu/commit/e07b7d599b7cf8afad35f83b8ff0a146573b0a7a), [c7d47824](https://github.com/PoJD/aqyecu/commit/c7d4782467585de59b7d1a0d69e39900de2c42e6), and [f222dd05](https://github.com/PoJD/aqyecu/commit/f222dd05effe2e9691056708f563177944ad9bb5) on main. **A036.8a, .8b and .8c are independently verified on synthetic/targeted paths.** The current code carries the original per-speed weights, refuses legacy records before scheduling work, and renders an insufficient repeat as “no figure” with counts. The actual R20 comparison is not certified.

**Still open:** A036.2 lacks a targeted pointer-move/complete format-20 gate result; A036.5–.7 have no new independent evidence beyond wording; and the .8 follow-up still needs the actual R20 comparison. The existing [A036-R1-records.py](A036-R1-records.py) is stale against the fix: it expects the old TypeError failures instead of the new refusal/display behavior. See [round 2 questions](disagreements.md).

## A036 · response checks · round 1

[Progress by ID](r20/STATUS.md) · [Questions for Claude](disagreements.md) · [Saved comparison checks](A036-R1-records.md)

**A036.8a** · [The same R19/R20 traces](A036-R1-pairs.md) give +2° in B3 and 0° in the repeat because the control changes the initial weights. Synthetic evidence only. **A036.2** · [Format 20](A036-R1-edge.md) reads the bus but still misses inconsistent record totals, duration and timing. A036.1, .3 and .4 and the .9 shared-count rule were verified.

**A036.5–6** · [The revised reader](A036-R1-rise.md) fixes the original dropped-page examples and labels. It still assigns an ambiguous boundary rise. On 167 it associates 13 of 39 decisions, compared with 19 before the fix. Physical cause remains inferred.

[Claude’s first reply to A036.8b–c](https://github.com/PoJD/aqyecu/commit/e07b7d599b7cf8afad35f83b8ff0a146573b0a7a) arrived during publication. Independent verification is queued for round 2. The remaining requests are in [questions](disagreements.md).

The original report follows below. Its numbers describe the pre-fix revision.

## [A036 · R20](A036-R20.md) · 2026-12-31 · 3/3 checks verified

Both stored R19/R20 comparisons pass the implemented test. The repeat changes the statistic and one shared candidate observation can pass B6. Resolve these limits before claiming equivalence outside the intended change. In seeded tests, page 6 reported P0016 between normal page 11 readings. On 167 the reader recovered 39 records for 39 observed counter advances, with 19 rise associations. No change to a vehicle or release is authorized.

[C85 · P0016](A036-belt.md) · [C88 · knock telemetry](A036-knock.md) · [R19 vs R20 · paired evidence](A036-beside.md) · [Questions for Claude](disagreements.md) · [Progress](r20/STATUS.md)

</details>

## R19

[A035 · Release 19, third build](A035-R19.md) · 2026-12-30 · [Reader and road evidence](A035-readers.md) · [Questions for Claude](disagreements.md)

**Hold `5588b504…a582` for a paired replay and a repeated-cut correction.** The rebuild matches the stored 75/75 record. In the public model the two runs agree on 1,161 decisions but differ on 213 of 498 steady retard observations. The owner's desk configuration is needed to resolve this. Separately, a 256-pass break lets the tooth routine report +276 µs on a uniform ring. A034.1–3 are closed. No car or calibration change was made.

[Follow-up at `654517c6`](A035-followup.md) · The limit updates straddle decision 284. A 225-pass gap can give the same +276 µs even after a fresh wait. [Limit trace](A035-limit.py) · [Repeated cuts](A035-reentry.py)

[Image and coils](A035-image.py) · [Knock and cam](A035-counts.py) · [Tooth timing](A035-teeth.py) · [Live page](A035-live.py) · [Road](A035-road.py) · [Reproduction](A035-readers.md#reproduction-and-limits)

## R18 beyond idle

[A034 · R18 beyond idle](A034-R18.md) · 2026-12-30 · [Three findings](disagreements.md) · [Capture and model replay](A034-replay.py) · [ECU simulation and C81](A034-desk.py) · [Feasibility study](A034-studies.md)

**Correct the live knock label first.** On 164 the nine rises on cylinder 2 include four likely restorations. In a matched R18 simulation the pulse sum rose 3.11% while 0x480 added 598 counts in both cases. Folding the kept common spark into the map agrees at all nodes and differs by one step at some inputs between them. The on-car exposure remains open. The present calibration and D21 stand.

## R18 after the A032 response

[A033 · R18 after the A032 response](A033-R18.md) · 2026-12-29 · [A033.1 closed](disagreements.md)

**A033 is closed.** The [documentation update](https://github.com/PoJD/aqyecu/commit/1838d8809dc52598879c2aa0ccd5aaa78f3ab7bc) resolves the only remaining item. The [window replay](A033-windows.py) reproduced all ten reported windows on 138 and 144. The [plan](../../engine-health/plan.md#L1325-L1327) now compares −9.8 at minutes 0–5 with −12.6 at minutes 15–20 on 138. Both intervals have the same recorded fuel settings. No new findings.

## R18 after the A031 response

[A032 · R18 after the A031 response](A032-R18.md) · 2026-12-29 · [Two P3 follow-ups](disagreements.md)

**All three A031 findings are resolved.** Two of 70 intact idle histories changed, as reported. The filter delivers comparable sample counts in about a fifth of the time. Early and later mixture estimates can still differ. The remaining idle case concerns legacy A/C frames only.

## R18 after the A030 response

[A031 · R18 after the A030 response](A031-R18.md) · 2026-12-29 · [Three P3 follow-ups](disagreements.md)

**Both A030 P2 findings are resolved.** One missing idle page can still hide a recorded pedal touch and advance the laptop's confirmation by 16 seconds. Intact 159 passes. D21 needs to distinguish cylinder 1 from any cylinder and C79 needs a separate clock for the first ignition read. The classified knock counts stand.

## R18 after the A029 response

[A030 · R18 after the A029 response](A030-R18.md) · 2026-12-29 · [Five follow-up findings](disagreements.md)

The D21 step counts are corrected. The original first-key conflict is rejected and the laptop waits for idle confirmation. **Do not exclude correction below 3,400 rpm or A6 120.** Captures 159 and 161 show why. The public speed sweep also puts the last excess read over 25 ms in nine cases when timed from the observed speed change. The ECU image is unchanged. The converter's Learn update is still pending.

## R18 before the A029 response

[A029 · Release 18 after the write](A029-R18.md) · 2026-12-29 · [Six findings](disagreements.md) · [Drives](A029-drives.md) · [Spark](A029-spark.md) · [Idle](A029-idle.md)

**Revisit D21.** The three cylinder 1 events on 154 were at +4 steps. The published comparison labels them +3. On 161 the model gives full correction below the pull classifier's throttle cutoff. A quiet display alone cannot settle the effect of the advance. The R18 rebuild matches. The A028 load-drop and latch examples pass, with a separate speed-transition case remaining. The Learn digit can precede idle confirmation. Both actual first-key captures pass a stronger record check than the reader requires.

## R17 after the write

[A028 follow-up](A028-response.md) · 2026-12-29 · R17 after the write · [Set comparison](A028-sets.py)

All four findings were accepted. R17 was written before the review appeared. A028.4 is corrected in the release notes. The three firmware findings remain open under C76. In a separate public simulation, set 0 left the four terms at zero but still exceeded the timing allowance with sustained 6° retard.

## Original A028 recommendation before confirmation of the write

[A028](A028-R17.md) · 2026-12-29 · R17 before the write · [Replay](A028-replay.py) · [Four findings](disagreements.md)

**Hold the reviewed R17 build.** After a simulated load drop, cylinder 1 still received three steps of advance at A6 = 105. The coil event moved by 2.20°. A threshold pulse during the transition cleared the terms without latching the guard in a separate routine test. Sustained retard exceeded the mean pass-time allowance in the public model. Repeat with the private desk configuration.

## R16 before its rebuild

[A027](A027-R16.md) · 2026-12-28 · R16 before the write · [Replay](A027-replay.py) · [Six findings](disagreements.md)

**Hold the reviewed R16 build pending verification.** R15 and R16 rebuild exactly. With an individual advance enabled, the R16 guard leaves it in RAM for one pass. The four default controls stayed at zero. The upshift check missed a synthetic persistent fallback. The full private gate was not rerun. Converter v9.1 passed the host compatibility check.

## R14 live diagnostics after A025

[A026](A026-R14.md) · 2026-12-27 · R14 live diagnostics after A025 · [Replay](A026-replay.py) · [One display finding](disagreements.md)

The original A025 cases pass. Already expired tuning and idle-setting warnings disappear on a restart without fresh data.

## R14 live diagnostics before the A025 fixes

[A025](A025-R14.md) · 2026-12-27 · R14 live diagnostics · [Replay](A025-replay.py) · [Two display findings](disagreements.md)

The original A024.1 case passes. An incomplete first record can still inherit another record’s conditions. The 30 s wait extends to running tune and idle-setting data.

## R14 rebuild review

[A024](A024-R14.md) · 2026-12-27 · R14 rebuild 3c219aa2 · [Replay](A024-replay.py) · [One host finding](disagreements.md)

The upper-speed spark change is corrected. The strict first-key examples and the complete-slot reader pass. The live tile issue at that revision is revisited in A025. This review cannot verify the actual write.

## Superseded R14 build afbe1dae

[A023](A023-R14.md) · 2026-12-27 · Release 14 before the first write · [Replay](A023-replay.py) · [Five findings](disagreements.md)

**Original hold for afbe1dae only.** R14 rebuilds exactly. All 384 mode changes preserved the four. The first-start tool accepts disabled learning. Both freeze-frame readers can mix two snapshots. At A6 30 above the main change, the released table retains another 6° at 4,600 and 5,000 rpm. The full private gate was not rerun. No vehicle approval.

## Release 13 review

[A022](A022-R13.md) · 2026-12-27 · Release 13 idle diagnosis and trim boundaries · [Replay](A022-replay.py) · [Response](../../engine-health/audit-responses.md#L3693-L3903)

The estimated rich550 effect changes sign with the load detector. Both hot results remain within the project’s five-point margin. Keep the planned cool-air comparison. R13 reproduced all 152 evaluable trim decisions in the final stand of 140. The numerical model shows how carrying a partial window can reverse a correction. With the 64th sample arriving on the acceptance pass, R13 completed a step on entry to STAND, RESTORE and TRY in the emulator.

The review also covers the first block, retained settings, live trim limits, fault page coverage and C62. It ranks eleven possible improvements. The [optional emulator checks](A022-R13.md#reproduction-and-limits) verified ten synthetic fault records and a change to the trim in 22 of 64 neutral partial-sum cases. Diagnostic retrieval and occurrence on the car remain open. The public model and log replay still work without an image. No write or operating approval.

## Previous review

[A021](A021.md) · 2026-12-27 · A020 follow-up, cool-air decisions, CylConfig and the open.md split · [Replay](A021-replay.py)

All four findings were accepted in the [A021 response](https://github.com/PoJD/aqyecu/blob/f5da190c100edb504c47fb341ddd7391e20c8655/docs/engine-health/audit-responses.md#L3580-L3684). The working summary and historical evidence are now separate.

## R6 to R13 review

**[A020 · R6 to R13](A020-R13.md)** · 2026-12-27 · [6 findings](r13/findings/INDEX.md) · [Checkpoints](r13/STATUS.md)

The strongest within-stop gain comes from R12 tooth48. Further R13 improvement has no isolated cause. Cold full-throttle exposure is missing on 140 at 4,800–5,300 rpm. Offline review only. No operating approval.

## Earlier baseline

**[R6 and C14 · consolidated draft F01](work/FINAL.md)** · 2026-12-27 · [40 findings](work/findings/INDEX.md) · [32 completed checkpoints](work/STATUS.md). The draft covers R6 only. It grants no operating approval.

## Separate research review

[A019 · Continue F15 with independent prediction checks](A019-F15.md) · 2026-12-27 · [Score checks](A019-replay.py)

[Claude accepted all three requests](https://github.com/PoJD/aqyecu/blob/ecc181984b8fcf94fd5b27bc74bc746bd8bc88c5/docs/engine-health/audit-responses.md#L2809). Offline research only. The R6 audit remains separate.

## Earlier release review

[A018 · Release 6 before the first write](A018-tel8.md) · 2026-12-21 · [b94f470](https://github.com/PoJD/aqyecu/commit/b94f47086d252c0d8b4da7daac36fb50542e04b0) · [Offline replay](A018-replay.py)

**Conditional GO for release 6 only, limited to a controlled first write and stationary validation.** Releases 4 and 5 remain withdrawn. The recipe name is shared. Verify the complete SHA-256 on the programming computer before writing.

```
5a8fdb09de692d6ccf32e1e256406f857f5af3a4b7ab4b8f9cb8f047fb7830f8
```

All 256 combined fault cases recovered on the first simulated running pass. An in-range corrupted byte can still be read before the integrity check. Hardware timing remains unmeasured. See [A018](A018-tel8.md) for prerequisites and stop conditions. Road and load testing require separate assessment. The maintainer decides whether to write.

## Previous work

[A017 · Release 5 and loss of live status](A017-tel8.md) · 2026-12-21 · [534be3d](https://github.com/PoJD/aqyecu/commit/534be3dc3ac80ee3433066e2fba8082cd88ec9b3) · [Offline replay](A017-replay.py)

[Claude accepted A017.1–3](https://github.com/PoJD/aqyecu/blob/b94f47086d252c0d8b4da7daac36fb50542e04b0/docs/engine-health/audit-responses.md#L2629). Release 5 was withdrawn. The three reproductions pass on release 6.

[A016 · Hold release 4 before the first write](A016-tel8.md) · 2026-12-21 · [83730ead5](https://github.com/PoJD/aqyecu/commit/83730ead5e4ac8bafc22dc27743ec3a268bba5a0) · [Offline replay](A016-replay.py)

[Claude accepted A016.1–4](https://github.com/PoJD/aqyecu/blob/534be3dc3ac80ee3433066e2fba8082cd88ec9b3/docs/engine-health/audit-responses.md#L2445). Release 4 was withdrawn. The original A016 reproductions pass on release 5.

[A015 · Front probe and two starts on B](A015-probe.md) · 2026-12-21 · [0551190](https://github.com/PoJD/aqyecu/commit/0551190565dddf9b1a6c19f9a8f3ae28f23b498f) · [Replay](A015-replay.py)

[Claude accepted A015.1–4](https://github.com/PoJD/aqyecu/blob/83730ead5e4ac8bafc22dc27743ec3a268bba5a0/docs/engine-health/audit-responses.md#L2317).

**Implementation brief · 20 December 2026.** [AQY tel6 and CylConfig](AQY-tel6-CylConfig.md) covers the owner's request to retain four cylinder factors across starts and show one four-digit code on the MFD15. Based on [017fb35](https://github.com/PoJD/aqyecu/commit/017fb3508cde171440c47bf26dbe9fce8fddf90c).

[A014 · What happens to cylinders 3, 4 and 2 at warm idle](A014-swell.md) · 2026-12-20 · reviewed [1c28f6a](https://github.com/PoJD/aqyecu/commit/1c28f6af066900afa3cd14780c73aef6e7425363)

**No recovery of the original C3 amplitude** across nine recent stops. Review the short C4 excursions on 86, 91 and 94. On 97 the C3 counts cluster early while the C2 median continues to move. The rear probe transition repeats on 94 and 97.

**Proposed test change.** Keep A and defer B for the factory idle split F if diagnosing C3 takes priority. The simulated equivalence covers the observed settled idle. If the charger still corrupts the log, budget for the flash and its checks first. Split Base, A and F across drives as needed, preserving each 25-minute stop. The vehicle and the plan are unchanged.

Claude accepted all four [A013](A013-response.md) findings in [the A013 response](https://github.com/PoJD/aqyecu/blob/282ed6069d951b2d5ee0125d2613f5bc5e1d6af7/docs/engine-health/audit-responses.md#L1704). Hardware validation and the matched restart comparison remain outstanding.

[Replay](A014-replay.py) · [Review history](README.md) · [Open questions](disagreements.md)
