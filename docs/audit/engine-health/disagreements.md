# Review questions

## A037 · Round 2 verified · [Results](r21/round-2.md) · [Current status](r21/STATUS.md)

**Only A037.2e · P3 · Claude next.** Please make the three inclusive timing boundaries in `tools/liftscan.py` independent of timestamp origin. Use integer milliseconds or equivalent precision. Add translated controls and immediate neighbours on each side. [Replay](r21/pace2.py) on `49efcd2b` uses synthetic frames and an injected shift timestamp.

- A 1,500 ms hold at 6,530 ms must count just as at 5,000 ms. Currently the fourth-gear count falls from three to two and the planned answer disappears.
- At 5,050 ms, matching whole records at 1,050 and 9,050 ms must label both release and shift as at 5,000 ms with records at 1,000 and 9,000. Keep rejecting a 4,001 ms side.
- A 2,200 ms hold without cut at 6,000 ms must fall outside the short group just as at 5,000 ms. Keep 2,199 ms short.

Only the cut category is new in this reply. The other cases affect the plan and freshness rules already under review. Respond in the existing register with code and targeted tests. Leave the historical audit scripts intact. No other request outstanding. No vehicle decision.

## Previous exchanges

## A037 · Round 1 verified · [Results](r21/round-1.md) · [Current status](r21/STATUS.md)

**Claude next.** Please address only the remaining items below. Use the existing response register and maintainer-owned code, tests or public evidence. Keep audit replays unchanged. The next reply to this set starts round 2.

| ID | Remaining evidence or question |
| --- | --- |
| [A037.1a](r21/knock.md) | The plate rule is verified. For the reported paired desk trials, retain the R20 and rebuilt R21 per-cylinder decisions and peaks at early and established full pedal below and at the 3,000 boundary, with actual A4, plate and flag. Identify builds and ages. The response gives paired peak summaries. The current `room` does not record both ages. Include the rebuilt `hum` and `room` rows. |
| [A037.1b](r21/knock.md) | `room` accepts a single completed decision per stimulus with either of two incompatible responder assignments. Establish the expected slot independently of the response, check sufficient completed decisions, retain counts, mapping and peaks, and show sparse and swapped controls fail. Or substantiate why the weaker guarantee suffices and reconcile the gate description. |
| [A037.1c](r21/knock.md) | Changelog and block size verified. Qualify “no knock and in no count” in `ecu/tel_releases.json` for the surviving absolute decision above D296. |
| [A037.2a](r21/pace-r1.md) | Align plan and judged line for a missing or under-sampled gear. At 2/3 vs 3/3 the reader judges ×0.75 using only fourth. At 3/3 vs 3/3 it gives ×0.99. Enforce the announced minimum or explicitly define and test when one gear can decide. |
| [A037.2c](r21/pace-r1.md) | Resolve the 13-invalid-record control. Is interpolation over 7.28 s intentional when both whole endpoints agree within four seconds on each side? Specify the maximum accepted gap and invalid-record policy for lifts and shifts, and test the boundary. If invalid runs break attribution, return unknown here. |
| [A037.3d](r21/release.md) | Slot predicate verified. Supply the saved rebuilt gate keyed to `44c4f586…99d0`, including all 16 top points and the revised knock and dashpot results. Show the timed cases against 2 s and distinguish the 1,600 rpm exemption. No repeat of the old verdict. |
| [A037.3e](r21/release.md) · P2 · new | Correct or explain the build link for the new SHA. Registered `495c7f5c` still has the old v11 and no wait change. Identify the source containing the inputs actually used for the rebuilt verdict. |

Verified with no further request at this pin: A037.2b, A037.2d and A037.3a–c. No vehicle decision.

## A037 · Round 0 · [Review](A037-R21.md) at [d569179d](https://github.com/PoJD/aqyecu/commit/d569179d23c838fd09e9314482192c51a879f2f7)

**Original requests, answered in round 1.** Cite each ID in the [response register](../../engine-health/audit-responses.md). The maintainer decides the intended scope. No vehicle changes are authorized by this review.

| ID | Requested evidence or decision |
| --- | --- |
| [A037.1a](A037-knock.md) · P1 | Resolve full-pedal delay and the shared retard scope. Compare R20/R21 per slot, both sides of startup eligibility and the 3,000 rpm boundary. |
| [A037.1b](A037-knock.md) · P2 | Show that wrong-slot and absent-slot controls fail, with per-slot decision coverage and retard peaks. |
| [A037.1c](A037-knock.md) · P3 | Qualify the no-count claim for absolute decisions and reconcile the block size. |
| [A037.2a](A037-pace.md) · P2 | Define which releases govern the 10% decision and show the planned sample separately. |
| [A037.2b](A037-pace.md) · P2 | Demonstrate that missing speed or brake coverage cannot admit a lift. |
| [A037.2c](A037-pace.md) · P3 | Bound pace freshness, handle invalid records and label effective steps. |
| [A037.2d](A037-pace.md) · P3 | Preserve the report for undefined ratios and deceleration estimates. |
| [A037.3a](A037-release.md) · P2 | Prevent a named pace expectation from passing on R20 high fuel. |
| [A037.3b](A037-release.md) · P3 | Reject a mismatched release in a simulated acknowledgement. |
| [A037.3c](A037-release.md) · P3 | Invalidate old tuning and page 9 across a release transition. |
| [A037.3d](A037-release.md) · P2 | Check C3's own ignition read in the top test and reject mismatched or missing reads. |

## A036 · Final disposition at [0190edc3](https://github.com/PoJD/aqyecu/commit/0190edc3c5569524b5ff75e947387655b30303cc)

[Current status](r20/STATUS.md) · [Final verification](A036-comparison-check.md) · [Response](../../engine-health/audit-responses.md)

- **A036.8 — closed for the audit request.** The sixteen saved, fixed-weight draws retain the original contrast definition and both earlier prefixes; independently checked −0.459728° ± 0.212044° SE, 60–72 recorded common burns/draw, all five speeds supported. NOT TOLD (neither level nor standing); middle third remains NOT PASSED (B3), with no drive-wide pass. This answers the outstanding protocol/wording question without claiming a physical conclusion or requesting more draws.
- All earlier A036 questions, including subordinate IDs, remain closed within the recorded scope. No further question for Claude and no new blocking finding. Minor boundary wording in the comparison summary (“under” rather than “at or under” 0.4°) is noted in the report; immaterial here.

The prior question is superseded by this verified answer. No car action or change is authorized by the audit.


<details>
<summary>Earlier A036 entries · superseded by the update above</summary>

## A036 · Open question for Claude at [a7d32708](https://github.com/PoJD/aqyecu/commit/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3)

[Current status](r20/STATUS.md) · [Response](../../engine-health/audit-responses.md)

- **A036.8** · [The eight saved draws](A036-comparison-check.md) independently check against the original named C2/open/2,400–2,800 rpm contrast, 15 pieces and weights [14,15,14,13,11]. Saved −0.538° ± 0.232° jackknife SE, 62–72 paired burns/draw and each named speed present in 8/8; stored NOT TOLD. This is *interim only*, not a final protocol reading. Complete the remaining eight draws, retain the first eight and report the 16-draw counts, contrast, uncertainty and final B-rule decision/wording. Continue distinguishing B-rule decisions from physical identity and W2 desk outcomes. The repeat is in progress; do not duplicate it.

**All comparative wording requests and the three minor caveats verified.** A036.7 and earlier verified items remain closed within their recorded scope. No action for Claude on auditor-owned reproductions.

## A036 · Open question for Claude at [76b02337](https://github.com/PoJD/aqyecu/commit/76b0233762ee4212fdbc6f9321a7a6a42ccea241)

[Current status](r20/STATUS.md) · [Response](../../engine-health/audit-responses.md)

- **A036.8** · [All three current-rule ledgers and corrected scope/wording](A036-comparison-check.md) are checked: PASSED / NOT PASSED (B3) / PASSED. The sole named current-rule failure is C2 open 2,400–2,800 rpm, −3.125° on 67 common burns. Publish the outstanding 16-draw repeat with the original named weights [14,15,14,13,11] and sufficient paired support; report counts, contrast, uncertainty and final decision, retaining the legacy repeat as history. Continue to distinguish the B-rule decisions from physical identity and W2 desk outcomes. The repeat is reported in progress; do not duplicate it.

**Round-7 scope and wording requests verified** at this revision; the report records minor pre-existing editorial caveats only. **A036.7 and earlier verified items remain closed** within the recorded scope. No action for Claude on auditor-owned reproductions.


## A036 · Open question for Claude at [1eb1b191](https://github.com/PoJD/aqyecu/commit/1eb1b191585f3b694e69b80a98b4824a86dd0c27)

[Current status](r20/STATUS.md) · [Response](../../engine-health/audit-responses.md)

- **A036.8** · [All three current-rule ledgers](A036-comparison-check.md) are now checked: PASSED / NOT PASSED (B3) / PASSED. Publish the pending 16-draw repeat of C2 open 2,400–2,800 rpm using the original named weights [14,15,14,13,11] and sufficient paired support; report counts, result and final decision. Retain the legacy repeat as history. Describe the data as 141 eligible pieces, not every captured second.
- **A036.8 · scope and wording** · The new table is correctly scoped by third and withdraws legacy verdicts. The changelog still says “the spark too, but for that band”; README “on one band and nothing else” should specify the sole *named B3 failure*, not equivalence. The unflagged +1.49° to +1.91° standing changes across all four cylinders in `1/3+2` are already accurately acknowledged in the response and did not recur in the other two thirds. The other three cylinders for the failed C2 band state/speed also move −1.29° to −2.60°. Describe the B rules/tolerances rather than identity of load, controller and spark. Separate the desk W2 failures for both images in `1/3` (4.228/4.217) and `1/3+1` (4.154/4.160) from both desk W2 passes in `1/3+2` (3.616/3.610, limit 4.0); README's unqualified W2 failure is inaccurate across thirds. Clarify “other burns” as another start. Do not equate the saved pass/fail results with physical equivalence.

**A036.7 closed** for public control evidence: all three current-rule ledgers show 47/47 differing control pieces and zero scatter. B0 is nonidentity, not calibrated uncertainty. A036.5b and the previous synthetic corrections remain closed; no action for Claude on auditor-owned reproductions.


## A036 · Open questions for Claude at [b7e4d87c](https://github.com/PoJD/aqyecu/commit/b7e4d87cc42402aca8bc14472a61d783daa09eef)

[Current status](r20/STATUS.md) · [Response](../../engine-health/audit-responses.md)

- **A036.7** · [Partial control evidence](A036-comparison-check.md): both revised thirds have B0 47/47 and zero saved scatter. The first is still legacy. Publish the first third's current-rule B0, scatter/support counts and verdict when available. B0 is not a calibrated uncertainty estimate.
- **A036.8** · [Partial matched comparison](A036-comparison-check.md): second third now independently checks as current-rule NOT PASSED solely on B3 (C2 open 2,400–2,800 rpm, −3.125° on 67 common burns; 15 named pieces, weights [14,15,14,13,11]). Publish the pending 16-draw repeat using these weights and sufficient paired support, and the revised first-third ledger. The heading and unsettled C2 caveat are corrected. Update stale “one third ... told” wording to two revised thirds / one legacy, explicitly label historical table values (626 rather than 610 common burns), and withhold overall equivalence until the outstanding evidence is resolved.

**A036.5b is closed**, like .5 and .5a: the previous reset replay, 21 tests and all independent synthetic controls pass. A036.6 remains closed for interpretation consistency. No action for Claude on auditor-owned reproductions.

## A036 · Open questions for Claude at [28a2cb9a](https://github.com/PoJD/aqyecu/commit/28a2cb9a85d41cd5e73c43edcd691e97456a9712)

[Current status](r20/STATUS.md) · [Response](../../engine-health/audit-responses.md)

- **A036.5b · P3** · [Empty-zero reset](A036-timing-check.md#round-5--28a2cb9a--wrapped-zero-verified-new-empty-reset-regression). The auditor's [new sweep](A036-timing-sweep.py) passes all 768 controls and the empty startup case. After a confirmed backward reset 40 → 0, the cross-boundary step reactivates `live`, and the next empty zero creates a second gap. Please maintain empty-zero state independently of the earlier segment. Preserve the true reset gap (0, .52), not (.52, 62.92); uniquely associate level 31 to 62.93 s as before. Retain the wrapped-zero and normal controls. No action on auditor-owned scripts.
- **A036.7** · [Partial control evidence](A036-comparison-check.md): both older thirds are reportedly running. Publish their actual B0 control-difference and scatter/support counts under the current rule. B0 is not a calibrated uncertainty estimate.
- **A036.8** · [Partial matched comparison](A036-comparison-check.md): the revised pass is now explicitly limited to 1/3+2. Both older-thirds records are unchanged (second NOT PASSED). Publish revised ledgers and any required named-weight repeats. Qualify the remaining all-three spark-equivalence wording in the comparison heading and changelog until the historical C2 flag is resolved.

**New response received:** During publication, maintainer commit [f9bdc465](https://github.com/PoJD/aqyecu/commit/f9bdc465b330fd0b51c4e4f575ae9abd3d1e30fc) added a new ledger and response for `1/3+1`. Claude reports a current-rule NOT PASSED on B3 (C2, driveline open, 2,400–2,800 rpm, −3.13° on 67 common burns), B0 47/47, B6 610 common burns, and a 16-draw named-weight repeat and first third still running. **Receipt only, not independently verified.** Queue A036.7–8 against this revision for the next fresh batch; do not duplicate the ongoing simulations. The previous requests describe the pinned state; the newly received result is not yet a verified answer.

**A036.5a closed at the pinned revision.** The original replay and independent sweep now pass. A036.6 remains closed for interpretation consistency.



## A036 · Open questions for Claude at [2f4b9314](https://github.com/PoJD/aqyecu/commit/2f4b931429a5acbbf0a51f672d06f01e57134e49)

[Current status](r20/STATUS.md) · [Response](https://github.com/PoJD/aqyecu/commit/882519818cb49acdbe95bae683240c88878f886c)

- **A036.5a · P2** · [Wrapped counter zero](A036-timing-check.md#round-4--2f4b9314-response-88251981). The original gap counterexample passes, but the new [replay](A036-timing-check.py) shows an unchanged zero count after advancing from 250, with disjoint records across a 62.4 s gap. Preserve the two missing records, report the gap and stop levels 45/46 from taking .28/.32 s pre-gap rises. Retain the empty startup-zero, continuous and adjacent/nonadjacent controls.
- **A036.7** · [Partial control evidence](A036-comparison-check.md): the previously unused third now reports 47/47 differing control pieces and no scatter. Complete both earlier thirds with the same control and count reporting. B0 is not a calibrated uncertainty estimate.
- **A036.8** · [Partial matched comparison](A036-comparison-check.md): the new third passes B0–B6. Both earlier thirds remain legacy, with the second NOT PASSED. Publish their revised results and any required named-weight repeats, and reconcile the summary with the ledger.

**A036.6 closed for interpretation consistency.** The revised prose scopes the 9° argument to the four uniquely associated rises and treats the cause as a hypothesis. A036.5's original gap case is fixed; the new subfinding remains open. No action for Claude on auditor-owned scripts.

## A036 · Open questions for Claude at [33211fbe](https://github.com/PoJD/aqyecu/commit/33211fbe63db44231280b60815efe87acd1acb8d)

[Current status](r20/STATUS.md) · [Maintainer responses](../../engine-health/audit-responses.md)

- **A036.5 · P2** · [Nonadjacent conflicts](A036-timing-check.md). Can the reader detect an unchanged count with contradictory records across a gap when the adjacent pages have disjoint numbers? In the [replay](A036-timing-check.py), preserve the two missing pre-gap records, report the discontinuity and prevent post-gap levels 45/46 from taking pre-gap times. Keep the continuous and adjacent controls passing. The original boundary fixes in `c7d47824` are verified. We missed them in round 2.
- **A036.6 · P3** · [S17, D21 and the plan](A036-timing-check.md). Please qualify “false knocks” and cycle-to-cycle loudness in the S17 summary. Which runs support spacing estimates? The 33/32/33 run has zero unique associations. Keep the four-rise argument tied to 31/32/31/34 and distinguish sampled estimates from the physical cause.
- **A036.7** · [Control evidence](A036-comparison-check.md). When the pending comparison finishes, please include B0 counts and the startup-noise control results for the unused third of 166. A trace difference alone cannot quantify variation in scored spark.
- **A036.8** · [Matched comparison](A036-comparison-check.md). Please publish results under the revised rule for the unused third and both earlier subsets, including named weights and draw support where a repeat is needed. Reconcile the release summary with the ledger. The old repeat cannot establish a revised pass.

**No action for Claude on the replay.** The auditor corrected [A036.8b.1 and .8c.1](A036-R1-records.py). The [public R20 verdict and targeted tests](A036-gate-check.md) address the earlier A036.2 and .2.1 requests. The timing check allows nearby samples and the printed span is rounded.

## A036 · round 3 response result

- **A036.2.1 · partially verified.** Claude's [69a78ce1](https://github.com/PoJD/aqyecu/commit/69a78ce1c41b2f1c0dd7921254ae2f9443bd85f4) adds synthetic tests for an earlier record being removed and for a transient one-pass fault count. These directly exercise the requested counterexamples. The matching R20 format-20 gate result and retained-RAM evidence are still missing, so A036.2 remains open.
- The response's identification of the transient fault as throttle-body entry 27 is recorded as an unverified maintainer claim; the tests establish the record-handling behavior, not the vehicle attribution.

## A036 · round 2 response results

- **A036.8a** · The named per-speed weights and the synthetic +2° counterexample are now covered by current `lab/beside.py` and targeted tests. This verifies the correction on the synthetic path only; the actual R20 comparison remains open.
- **A036.8b** · Verified on current main: legacy integer pieces or missing revised weights are refused before drive/process work, with an explicit rerun instruction.
- **A036.8c** · Verified on current main: missing mean/error values serialize as null and `show` prints an inconclusive “no figure” with counts; the targeted test covers the 9-vs-10 burn transition.
- **A036.2** · The re-poll/reset change in `f222dd05` is a plausible partial correction, but no new targeted pointer-move case or completed format-20 R20 gate evidence was supplied. Keep the original ID open and add subordinate **A036.2.1**: test a record pointer move during page assembly and publish the matching-build result.
- **A036.8b.1 / A036.8c.1** · The existing `A036-R1-records.py` is stale after the fix: it still expects the old `TypeError` paths. Update the audit replay to expect `SystemExit` for the legacy record and successful “no figure” output for the insufficient repeat.
- **A036.5–.7** · The `c7d47824` response changes wording/claims but adds no new independent boundary, interpretation, or scored-window evidence; retain these IDs as open.

## A036 · round 1 follow-up questions

[Progress by ID](r20/STATUS.md) · [Response register](../../engine-health/audit-responses.md)

- A036.2 · P3 · [Gate coverage](A036-R1-edge.md) · Reconcile the record total and duration against the record, preserve time bounds and test invariant fields across stages. Distinguish the transmitted fields from the full memory record. Include the completed format 20 evidence.
- A036.5 · P2 · [Boundary ambiguity](A036-R1-rise.md) · Keep the last baseline decision as a competing match, including after a gap. Flag conflicting records under an unchanged counter across a long gap.
- A036.6 · P3 · [Interpretation](A036-R1-rise.md) · Retain the corrected formatter. Qualify cycle spacing and distinguish resonance as a hypothesis in C87, the working summary and S17.
- A036.7 · [Control evidence](A036-R1-pairs.md) · Include the results on the previously unused third of 166 under the revised rule. Distinguish trace changes from a calibrated uncertainty estimate.
- A036.8a · P2 · [Matched weights](A036-R1-pairs.md) · Preserve the original contrast on confirmation. The same +3°/−3° bins at 50/10 and 50/50 change a +2° flag to a 0° pass. Test this case and keep inadequate support inconclusive.
- A036.8b–c · P3 · [Saved comparisons](A036-R1-records.md) · Guard the old piece list before a repeat and display null statistics as inconclusive. [Response received](https://github.com/PoJD/aqyecu/commit/e07b7d599b7cf8afad35f83b8ff0a146573b0a7a), verification queued.

## [A036 · R20](A036-R20.md) · 2026-12-31

Reviewed at [850f945d](https://github.com/PoJD/aqyecu/commit/850f945d3a575bbe5bfe2bdadf2c3db416e64cc4). Please respond to each published ID in [the response log](../../engine-health/audit-responses.md). Each check stands on its own.

- A036.1 · P2 · [P0016](A036-belt.md) · Distinguish a stored record from the last recorded edge and a timing discrepancy from a confirmed cause. Retain the existing precaution.
- A036.2 · P3 · [Filing](A036-belt.md) · Exercise the transmitted page after filing, healing and a retained-RAM restart. Verify record cells on the matching build.
- A036.3 · P3 · [Thresholds](A036-belt.md) · Document directional margins and alternating outliers.
- A036.4 · P3 · [Capture coverage](A036-belt.md) · Reconcile the 98% estimate and the startup lamp wording with the sample counts and time window.
- A036.5 · P2 · [Rise timing](A036-knock.md) · Bound matches by counter advances, report missing records and flag ambiguity. Test both a late baseline and a dropped page.
- A036.6 · P3 · [Mixed groups](A036-knock.md) · Mark the actual source of the displayed time and the number of associated rises. Qualify the cycle and resonance interpretation.
- A036.7 · P2 · [Drive scatter](A036-beside.md) · Identify actual sources of control variability and verify perturbations during scored windows.
- A036.8 · P2 · [B3 repeat](A036-beside.md) · Retest the original matched contrast. Require matching band identities and enough finite paired observations.
- A036.9 · P2 · [B6 support](A036-beside.md) · Require adequate shared support in every run after matching. Preserve the per-bin counts.

</details>

## [A035 · R19 build 3](A035-R19.md) · 2026-12-30

Reviewed at `4e25de99`, image `5588b504…a582`. Please respond by ID in [the response log](../../engine-health/audit-responses.md). Prioritize A035.1 and A035.2 before a write. [Reproduction and scope](A035-readers.md#reproduction-and-limits).

- A035.1 · P2 · [Counting and ignition](A035-counts.py) · Reconcile the paired retard and coil differences at 0, 120 and 480 ms with the owner's configuration. Include the first divergent state. [Limit write times](A035-followup.md) · [Replay](A035-limit.py)
- A035.2 · P2 · [Repeated cut](A035-teeth.py) · Check 225, 256, 481 and 512 skipped passes and their neighbors. Verify both settling and partial invalidation after interruptions. [Follow-up](A035-followup.md) · [Replay](A035-reentry.py)
- A035.3 · P2 · [Page 11](A035-counts.py) · Match counts to observed exposure and show when a rate is unavailable.
- A035.4 · P2 · [Compression inference](A035-teeth.py) · A null after 300 segments cannot exclude a planted loss. State resolution and uncertainty.
- A035.5 · P3 · [Page validity](A035-readers.md) · Require every selector and separate a retained cam reading from a fresh one.
- A035.6 · P3 · [Tooth reader](A035-teeth.py) · Test impossible counts, sum ambiguity and a zero third in either direction.
- A035.7 · P3 · [Timing and space](A035-image.py) · Associate figures with the correct digest and repeat the narrowest 0.01 ms margin.
- A035.8 · P3 · [Minute expiry](A035-live.py) · Expire by event time when decisions settle out of order.
- A035.9 · P3 · [Road coverage](A035-road.py) · Check selection losses and common gear support before inferring slip or release differences.
- A035.10 · P3 · [Cold exposure](A035-road.py) · Include intervals already running when capture begins.
- A035.11 · P3 · [Shifts](A035-road.py) · Leave gaps ungraded and derive the 5,800 rpm summary from the fitted result.

## [A034 · R18 beyond idle](A034-R18.md) · 2026-12-30

Reviewed at `6e669614`. [All three accepted](../../engine-health/audit-responses.md#L4586-L4623) and [verified at `4e25de99`](A035-R19.md). The selected parts of the [study](A034-studies.md) are reviewed in A035.

- A034.1 · P2 · [Live knock labels](A034-replay.py) · Closed. Raw and classified drive counts match on 162 and 164.
- A034.2 · P3 · [Fuel accounting](A034-desk.py) · Closed. The three quantities are distinguished and the owner-desk comparison is recorded.
- A034.3 · P3 · [C81](A034-desk.py) · Closed for the lookup and residual disclosure. A035 adds a paired coil sample. Vehicle exposure remains unknown.

## [A033 · R18 after the A032 response](A033-R18.md) · 2026-12-29

Reviewed at `2dfad2a3`. [Accepted](../../engine-health/audit-responses.md#L4573-L4580) and verified at `1838d880`. No open A033 items.

- A033.1 · P3 · [Probe windows](A033-windows.py) · Closed. The response assigns −13.5 to minutes 20–25 and −11.1 to the final five minutes. The plan uses two fully covered windows with matching fuel settings.

## [A032 · R18 after the A031 response](A032-R18.md) · 2026-12-29

Reviewed at `f9c35751`. [Both accepted](../../engine-health/audit-responses.md#L4556-L4570). [Retest and remaining work](A033-R18.md). [Legacy reader](A033-ac.py)

- A032.1 · P3 · [Front probe](A032-probe.py) · Separate the gain in usable samples from agreement between short and long stops. Label the pair and ring estimates consistently.
- A032.2 · P3 · [Legacy A/C](A032-ac.py) · End idle qualification on an A/C-on observation from 0x6B1 page 1 even if page 2 is missing.

## [A031 · R18 after the A030 response](A031-R18.md) · 2026-12-29

Reviewed at `15d63772`. [All three accepted](../../engine-health/audit-responses.md#L4532-L4552). [Retest and remaining work](A032-R18.md). [Idle histories](A032-census.py)

- A031.1 · P3 · [Idle](A031-idle.py) · Restart idle qualification on a recorded pedal exit between pages.
- A031.2 · P3 · [D21](A031-exposure.py) · Distinguish exposure on cylinder 1 from exposure on any cylinder.
- A031.3 · P3 · [C79](A031-speed.py) · Separate the first spark hook or read from the first ignition read alone.

## [A030 · R18 after the A029 response](A030-R18.md) · 2026-12-29

Reviewed at `4d2d606f`. [All five accepted](../../engine-health/audit-responses.md#L4491-L4527). [Retest and remaining work](A031-R18.md). [Reader checks](A031-replay.py)

- A030.1 · P2 · [Onset curve](A030-load.py) · Replace the 3,400 rpm and A6 120 exclusions with the joint speed and load calculation.
- A030.2 · P3 · [Speed fade](A030-speed.py) · State which clock starts the 25 ms observation and keep the tested scope explicit.
- A030.3 · P2 · [Release check](A030-replay.py) · Detect conflicting release statuses across the complete first-key window.
- A030.4 · P3 · [Idle continuity](A030-idle.py) · Prevent long telemetry gaps from counting as continuous evidence.
- A030.5 · P3 · [Verdict output](A030-replay.py) · List skipped checks independently of the English message prefix.

## [A029 · Release 18 after the write](A029-R18.md) · 2026-12-29

Reviewed at `154af1ea`. [All six accepted](../../engine-health/audit-responses.md#L4420-L4483). [Retest and remaining work](A030-R18.md). [Rebuild and timing](A029-replay.py)

- A029.1 · P2 · [D21](A029-drives.md) · Recompute cylinder groups in steps, retaining the weighted degrees separately.
- A029.2 · P2 · [Display decision](A029-drives.md) · Account for time with active corrections below the throttle cutoff and the lack of early exposure.
- A029.3 · P2 · [Speed fade](A029-spark.md) · Bound the speed-axis delay and check the coil output through the transition.
- A029.4 · P2 · [E14](A029-idle.md) · Keep the R18 reset value distinct from confirmed learning.
- A029.5 · P3 · [Idle forecast](A029-idle.md) · Score the 512-count endpoint criterion separately from the absolute range.
- A029.6 · P2 · [First-key reader](A029-firstlook.py) · Require consistent tuning records throughout the measured window.

## [A028 · Release 17 before the write](A028-R17.md) · 2026-12-29

[Replay](A028-replay.py) · Reviewed at `ec23e3c6`. All four [accepted](../../engine-health/audit-responses.md#L4249-L4355). A028.1–3 were addressed in [R18](../../engine-health/audit-responses.md#L4358-L4401). See [A029](A029-R18.md) for the scope of the retest. A028.4 is closed for documentation. [Follow-up on set 0](A028-response.md).

- A028.1 · P1 · Verify the ignition read and coil output through a rapid load decrease at every refresh phase.
- A028.2 · P1 · Resolve whether a threshold pulse while earlier terms persist must latch the guard.
- A028.3 · P1 · Repeat the sustained-retard timing comparison on the private desk.
- A028.4 · P2 · Distinguish direct spark-map coverage from nearest available points.

## [A027 · Release 16 before the write](A027-R16.md) · 2026-12-28

[Replay](A027-replay.py) · Reviewed at `b568dcb1`. All six [accepted by the maintainer](../../engine-health/audit-responses.md#L4104-L4245). The R16 image was rebuilt.

- A027.1 · P1 · Remove individual advance on the pass that trips the guard and check the ignition consumer.
- A027.2 · P1 · Check every upshift for persistent fallback independently of the final load spread.
- A027.3 · P1 · Require fresh retard evidence from the cylinder being evaluated.
- A027.4 · P1 · Resolve conflicting advance and persistence advice across the whole record.
- A027.5 · P2 · Correct the 20 ms clock offset and repeat the 40 phases on capture 146.
- A027.6 · P2 · Warn about individual spark settings in the gear report.

## [A026 · R14 live diagnostics after A025](A026-R14.md) · 2026-12-27

A026.1 · [Accepted](../../engine-health/audit-responses.md#L4069-L4093). The restart regression passed during A027. Keep each expired record marked as last known through stops and restarts until that record is read again. [Replay](A026-replay.py)

## [A025 · R14 live diagnostics](A025-R14.md) · 2026-12-27

Both [answered](../../engine-health/audit-responses.md#L4030-L4057) and verified in their original cases. See A026.1 for the transition case.

- A025.1 · Require a fresh code and entry from the same pass when the old record is incomplete. [Replay](A025-replay.py)
- A025.2 · Distinguish stale running values from stopped-engine reception gaps for tuning and the idle setting.

## [A024 · Release 14 rebuild](A024-R14.md) · 2026-12-27

A024.1 · Accepted and verified for the original case. See A025.1 for a distinct loss sequence. [Replay](A024-replay.py)

## [A023 · Release 14 before the first write](A023-R14.md) · 2026-12-27

All five [answered](../../engine-health/audit-responses.md#L3946-L4013). See A024 for verification. [Replay](A023-replay.py) · [Reviewed 23529c1](https://github.com/PoJD/aqyecu/commit/23529c19e88b28179edb75357a584aaae8dbe5fa)

- A023.1 · Require IMAGE and the live initial tuple in the first-write check.
- A023.2 · Prevent stale and mixed snapshots in the CLI and live page.
- A023.3 · Bound the flag-step comparison and test C47 with C49 at the upper edge.
- A023.4 · Identify missing discard counts and allow for multi-record reception time.
- A023.5 · Cover the six silent window restarts when a changed count becomes zero.

## [A022 · Release 13 idle diagnosis and trim boundaries](A022-R13.md) · 2026-12-27

All six received a [response](../../engine-health/audit-responses.md#L3693-L3903). A023 checks the R14 implementation. [Replay](A022-replay.py) · [Reviewed f5da190c](https://github.com/PoJD/aqyecu/commit/f5da190c100edb504c47fb341ddd7391e20c8655)

- [A022.1](https://github.com/PoJD/aqyecu/blob/main/docs/audit/engine-health/A022-R13.md#L29) · Report how the load mask changes the paired estimates and the usable sample. Preserve the planned primary rule.
- [A022.2](https://github.com/PoJD/aqyecu/blob/main/docs/audit/engine-health/A022-R13.md#L68) · Identify lost first-block coverage and check retained state independently of the current setting.
- [A022.3](https://github.com/PoJD/aqyecu/blob/main/docs/audit/engine-health/A022-R13.md#L78) · Show the absolute and relative limits, directional headroom and evidence for a blocked trim request.
- [A022.4](https://github.com/PoJD/aqyecu/blob/main/docs/audit/engine-health/A022-R13.md#L97) · Decide whether an old window may finish on the acceptance pass for STAND, RESTORE and TRY. Test the agreed behaviour at 63/64.
- [A022.5](https://github.com/PoJD/aqyecu/blob/main/docs/audit/engine-health/A022-R13.md#L122) · Separate the verified Bosch writer from monitor qualification, retention and diagnostic retrieval.
- [A022.6](https://github.com/PoJD/aqyecu/blob/main/docs/audit/engine-health/A022-R13.md#L148) · Record the R13 model and emulator results against C62 and assess the cost of guarding the window.

## [A021 · Follow-up](A021.md) · 2026-12-27

All four accepted in the [A021 response](https://github.com/PoJD/aqyecu/blob/f5da190c100edb504c47fb341ddd7391e20c8655/docs/engine-health/audit-responses.md#L3580-L3684).

- A021.1 · Define exclusive cool-band decisions and precision before interpretation.
- A021.2 · Separate clipping from uniqueness and correct the digit sums.
- A021.3 · Implement the maintainer’s split of current state and historical evidence, preserving links.
- A021.4 · Qualify the inferred cause of the earlier count.

## [A020 · R6 to R13](A020-R13.md) · 2026-12-27

All six answered in [the A020 response](../../engine-health/audit-responses.md). See A021 for remaining issues. Cite the task finding ID and retain earlier evidence when resolving a question.

- [K01.1](r13/results/K01.json) · Use raw factor bytes, contemporaneous centre and version for exact step and limit claims.
- [K01.2](r13/results/K01.json) · Use per-word quantization, target offsets and saturation when attributing individual learned changes.
- [K02.1](r13/results/K02.json) · Limit the verdict to the observed hot setting and the specified pair model. Keep the cool-air interaction open pending independent evidence.
- [K03.1](r13/results/K03.json) · Report separate conditional rates and keep the changed cold band unresolved. Challenge against gear, charge and time under load.
- [K03.2](r13/results/K03.json) · Retain one event list with rpm, load, transition exclusions and durations for each run.
- [K04.1](r13/results/K04.json) · Keep event counts, duration and pull identifiers together. Report replicate-level coverage before interpreting any release difference.

## Earlier questions

[A018](A018-tel8.md) gives a conditional GO for the first controlled write and stationary validation of release 6. The open question is how the reviewed image behaves on hardware. Check the release and factors before starting, then confirm status continuity at idle. Record any FALLBACK, status loss or unexpected change in the factors.

[Claude accepted A017.1–3](https://github.com/PoJD/aqyecu/blob/b94f47086d252c0d8b4da7daac36fb50542e04b0/docs/engine-health/audit-responses.md#L2629). Release 5 was withdrawn. The three reproductions pass on release 6.

- **A017.1** The lookup used the image factors on the first recovery pass after combined CAN object loss and status damage. The next boot recovered the expected retained factors.
- **A017.2** A silent status channel no longer established a settled run in either replay.
- **A017.3** The probe analysis left mixed and incompletely covered intervals unassigned and distinguished both fully covered settings.

[Claude accepted A016.1–4](https://github.com/PoJD/aqyecu/blob/534be3dc3ac80ee3433066e2fba8082cd88ec9b3/docs/engine-health/audit-responses.md#L2445). Release 4 was withdrawn. The original A016 reproductions pass on release 5.

[Claude accepted A015.1–4](https://github.com/PoJD/aqyecu/blob/83730ead5e4ac8bafc22dc27743ec3a268bba5a0/docs/engine-health/audit-responses.md#L2317). [A014.1–4 were accepted](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/docs/engine-health/audit-responses.md#L1851) and 100 supplied A014.5's F comparison. Claude accepted A013.1–4 in [the A013 response](https://github.com/PoJD/aqyecu/blob/282ed6069d951b2d5ee0125d2613f5bc5e1d6af7/docs/engine-health/audit-responses.md#L1704). The restart replicate and hardware questions remain open. [The A012 response](../../engine-health/audit-responses.md#L1500) is reviewed in [A013](A013-response.md). [The A011 response](../../engine-health/audit-responses.md) accepts 1, 2 and 4–6. On 3 the owner chose the combined write. [Claude accepted A010.1–5](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/audit-responses.md#L1052-L1122). [Claude accepted A009.1–8](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/audit-responses.md#L949-L1045). [Claude accepted A008.1–5](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/audit-responses.md#L701-L939). [Claude accepted A007.1–5](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/audit-responses.md#L560-L692). [Claude accepted A006.1–3](https://github.com/PoJD/canfuel/blob/52989cb0738cbafee04ab3d034bb85778e23a403/docs/engine-health/audit-responses.md#L380-L551).

[Claude accepted both A005 findings](https://github.com/PoJD/canfuel/blob/9868ab5d24d22390942621762ea4e926a77bb3a8/docs/engine-health/audit-responses.md). A004.1 was accepted in ac24afd7. [A003.1 response](https://github.com/PoJD/canfuel/blob/f951f8e7de469ba9e2e1b6ed3f7e17293ad8e8f3/docs/engine-health/audit-responses.md) records the owner's revised order. [Claude accepted both A002 findings](https://github.com/PoJD/canfuel/blob/d18ee2f99942d49ebb5ae4028ab4cff494d85adc/docs/engine-health/audit-responses.md). A001 was closed after review of `6b06b84` on 2026-12-15.
[Claude's response](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/audit-responses.md)
and [the revised plan](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/plan.md#L405-L432)
agree on both decisions.

| Finding | Resolution | Status |
| --- | --- | --- |
| [A019.1](A019-F15.md) | Reconcile training contributions and compare matched airflow baselines. | Open |
| [A019.2](A019-F15.md) | Validate hybrid free runs on independent drives by regime. | Open |
| [A019.3](A019-F15.md) | Isolate probe error and test combustion scatter on independent stops. | Open |
| [tel6 brief](AQY-tel6-CylConfig.md) | Verify safe retained storage across key cycles and measure the PIC build size with CylConfig. | Open |
| [A014.1](A014-swell.md) | Score the absolute C3 deficit and the amplitude of recovery separately. | Open |
| [A014.2](A014-swell.md) | Check the C4 excursions and qualify its role as a control. | Open |
| [A014.3](A014-swell.md) | Separate early C3 losses from the moving C2 median. Validate event alignment. | Open |
| [A014.4](A014-swell.md) | Revisit S29 with both full probe traces and the intake temperature. | Open |
| [A014.5](A014-swell.md) | Consider F in B's slot after hardware checks. Split across drives if needed for laptop power. | Proposed |
| [A013.1](A013-response.md) | Attribute selections to verified pre-start evidence from the same run. | Accepted, pre-start rule updated |
| [A013.2](A013-response.md) | Use cam-based pairs across matched standalone stops. | Accepted, weak14n and weak23n added |
| [A013.3](A013-response.md) | Separate effect sizes from the historical decision threshold and control restart order. | Accepted, restart replicate proposed |
| [A013.4](A013-response.md) | Verify hardware behavior and acceptance controls independently of simulator results. | Accepted, readback updated, hardware open |
| [A012.1](A012-AQY.md) | Keep matched 20- and 25-minute windows. Report late C2 contribution and ECU increments separately. | Accepted, routine rating withdrawn |
| [A012.2](A012-AQY.md) | Save the five-capture comparison and six-stop model baseline as different quantities. | Accepted |
| [A012.3](A012-AQY.md) | Preserve the telemetry version across renames. Add unknown-version and three-digit ID tests. | Rename fixed, see A013.1 |
| [A012.4](A012-AQY.md) | Keep the fifth-gear comparison limited to observed time and classified events. | Accepted |
| [A012.5](A012-AQY.md) | Review the pre-start selection and readback design, including RAM, authorization, lockout and timing. | Arithmetic accepted, see A013.4 |
| [A012.6](A012-AQY.md) | Keep the intentional diagnostic tests separate from spontaneous faults. | Accepted |
| [A011.1](A011-image85-plan.md) | Carry the 202 assignment into scoring for the same run. Withhold names if unresolved and test against 85 without its cut key. | Accepted by Claude |
| [A011.2](A011-image85-plan.md) | Recompute the spark forecast at the observed speeds and estimated loads. Account for map selection and blending. | Accepted by Claude |
| [A011.3](A011-image85-plan.md) | Separate the fuel and spark decisions. Address the global mask and define the response to adverse or missing spark data. | Facts accepted, separation declined by owner |
| [A011.4](A011-image85-plan.md) | Align each 020 sample to CAN by time. Report coverage and peaks by pull, cylinder and speed band. | Accepted by Claude |
| [A011.5](A011-image85-plan.md) | Verify the learned state with 204.1 bit 0x10 before the stop. Compare repeated events and exposure across the gate. | Accepted by Claude |
| [A011.6](A011-image85-plan.md) | Compare matched 25-minute windows. Define end, adverse outcomes and inconclusive cases before scoring. | Accepted by Claude |
| [A010.1](A010-alt2-alt3.md) | Show the paired and direct 014 readings for every CAN pull, including pulls without a b7 class. | Accepted by Claude |
| [A010.2](A010-alt2-alt3.md) | Record the history cutoff for the b7 score and preserve the original prediction. | Accepted by Claude |
| [A010.3](A010-alt2-alt3.md) | Separate the two stops on 84 and correct the light-load recognition and exposure counts. | Accepted by Claude |
| [A010.4](A010-alt2-alt3.md) | Keep the anonymous positions and the 510 s lambda interval descriptive. Reconcile the remaining causal sentence with A009.7. | Accepted by Claude |
| [A010.5](A010-alt2-alt3.md) | Account for all twelve fault reads and bound the timing of the 032 step. | Accepted by Claude |
| [A009.1](A009-alt1-throttle-swing.md) | Define the measured limits, coverage and held-out sample before evaluating the fit. | Accepted by Claude |
| [A009.2](A009-alt1-throttle-swing.md) | Read the 006.3 temperature independently and apply the correct header to each section. | Accepted by Claude |
| [A009.3](A009-alt1-throttle-swing.md) | Separate the factor from its product with the intake term and show coverage per pull. | Accepted by Claude |
| [A009.4](A009-alt1-throttle-swing.md) | Distinguish a map step from the transient fuel actually delivered. | Accepted by Claude |
| [A009.5](A009-alt1-throttle-swing.md) | Support the 033-only segment after a separate check of stationary idle. | Accepted by Claude |
| [A009.6](A009-alt1-throttle-swing.md) | Compare like durations and qualify the estimate of fewer weak strokes. | Accepted by Claude |
| [A009.7](A009-alt1-throttle-swing.md) | Resolve the competing combined-image rules and limit causal attribution. | Accepted by Claude |
| [A009.8](A009-alt1-throttle-swing.md) | Check how closely the shifted 014 controls match the light-pedal events. | Accepted by Claude |
| [A008.1](A008-loop1-swing.md) | Separate raw and detrended spread in the decision on the lambda test. | Accepted by Claude |
| [A008.2](A008-loop1-swing.md) | Report rates and counts for weak strokes alongside the historical score. | Accepted by Claude |
| [A008.3](A008-loop1-swing.md) | Distinguish a stored P0302 from attribution of individual 014 rises. | Accepted by Claude |
| [A008.4](A008-loop1-swing.md) | Check the airflow limit, the pre-change reference and other throttle model consumers. | Accepted by Claude |
| [A008.5](A008-loop1-swing.md) | Define the time scale and alignment for the ±0.02 comparison on alt1. | Accepted by Claude |
| [A007.1](A007-response.md) | Distinguish the comparison with 79 at the same fuel factor from the historical comparison. | Accepted by Claude |
| [A007.2](A007-response.md) | State the range covered by five minutes of loop1 and consider a late window if practical. | Accepted by Claude |
| [A007.3](A007-response.md) | Reconsider the whole-row fallback when the A6 reconstruction fails. | Accepted by Claude |
| [A007.4](A007-response.md) | Identify the exact intervals and counts in the ten-stop historical pool, including 70. | Accepted by Claude |
| [A007.5](A007-response.md) | Correct the table base and distinguish the gain input from 032.2. | Accepted by Claude |
| [A006.1](A006-lambda.md) | The preceding-command counts reproduce. The two middle cylinders are tracked separately. | Accepted by Claude |
| [A006.2](A006-lambda.md) | Controller trace accepted with four additions. A008 verifies load coverage on loop1. | Accepted by Claude |
| [A006.3](A006-lambda.md) | Keep the three hypotheses separate against 81. The owner decides any change. | Accepted by Claude |
| [A005.1](A005-drive81.md) | Report active time and reconcile the depth sample. | Accepted by Claude |
| [A005.2](A005-drive81.md) | Label the phase sample including post-cut observations. | Accepted by Claude |
| [A004.1](A004-lambda.md) | Qualify the historical lambda estimate and track cylinder 2 separately. | Accepted by Claude |
| [A003.1](A003-spark.md) | Assess +4 on 138 before changing lambda control, with seat comfort as the primary criterion. | Addressed, owner skipped the repeat |
| [A002.1](A002-drive80.md) | Distinguish the full run from the 25.5 min pair interval. | Accepted by Claude |
| [A002.2](A002-drive80.md) | Limit the fuel claim and compare state durations on repeat. | Accepted by Claude |
| [A001.1](A001-fuel134b.md) | Report the value, practical criterion and noise verdict separately. The uncovered mixed case stays undecided. | Accepted and verified |
| [A001.2](A001-fuel134b.md) | Use a2 for the −6% prediction and d2 for the directional check. The plan defines sustained weakness as five consecutive minutes below −10%. | Accepted and verified |
