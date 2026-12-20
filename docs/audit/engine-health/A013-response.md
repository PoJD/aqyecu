# A013 · What the tel5 experiment can establish

20 December 2026 · Independent review for PoJD/aqyecu

Reviewed [Claude's answer to A012](https://github.com/PoJD/aqyecu/commit/909b575c3a8ee0fab06a0189d3342beaa84d3349), [the A/B plan](https://github.com/PoJD/aqyecu/commit/09d72f08083bfc1b580815cf6430baffb978f128) and [the new pre-drive check](https://github.com/PoJD/aqyecu/commit/6d239c59d311982259ee64e8c330b1495d89d12f). The last change touched only the plan and open questions. The replay uses [canfuel f520c7d](https://github.com/PoJD/canfuel/tree/f520c7daf37495544081db158c31b5ce4691d23a). All tables use physical cylinder order **1, 2, 3, 4**.

**Decision.** The lookup agrees in simulation. Keep tel4 as the vehicle reference pending bench evidence for tel5. Correct the capture attribution and the scoring plan before collecting A/B data. One evening can show the size and direction of a response. It cannot reliably select a permanent calibration from these predictions.

## A013.1 · A late status can label the wrong run

[ecuframe.py, lines 718–756](https://github.com/PoJD/aqyecu/blob/6d239c59d311982259ee64e8c330b1495d89d12f/tools/ecuframe.py#L718-L756) finds the first positive speed. Its fallback takes the last status anywhere if the earlier list is empty. The report counts **all** statuses as preceding the start. [cylfuel.measure](https://github.com/PoJD/aqyecu/blob/6d239c59d311982259ee64e8c330b1495d89d12f/ecu/cylfuel.py#L472-L518) then assigns one selection to every eligible stop in the file.

In-memory decoder tests put the first positive speed at 100 ms. These test record handling only. They make no claim that the ECU emitted this ordering.

| Status observations | Result at reviewed revision | Required evidence handling |
|---|---|---|
| A at 40 ms | A, one before start | Correct time order. Check the matching host record. |
| A only at 200 ms | A, one before start, even though 200 > 100 | Unknown at start. Exclude from A/B. |
| A at 40 ms, B at 200 ms | A, two before start | One before start. Flag conflicting evidence and split verified runs or exclude. |

Require an observed start and unambiguous pre-start evidence from the same run for scoring. Keep pre-start-only checks as their own records. Validate the status version, integrity, active state and tuple against the intended condition. Count later observations separately. Withhold the experimental label if reset, conflicting evidence or missing data leaves the effective selection uncertain. A valid renamed capture still deserves its original ID.

## A013.2 · The planned pair scores disappear on a standalone stop

[The plan](https://github.com/PoJD/aqyecu/blob/6d239c59d311982259ee64e8c330b1495d89d12f/docs/engine-health/plan.md#L742-L764) requests weak14 and weak23 for A and weak14 for B. [changecheck.pair_part](https://github.com/PoJD/aqyecu/blob/6d239c59d311982259ee64e8c330b1495d89d12f/tools/changecheck.py#L645-L663) requires a usable preceding overrun or a known injector cut. Neither belongs to the planned restart-only captures.

I cropped the decoded time series of 97 in memory twice, starting one and five seconds into its long stop. Both retained cam identification and returned an empty pair result. This isolates the missing history. It does not simulate the thermal effects of a restart.

**Use the same cam-based counts for all three conditions.** For a named uninterrupted window compute 1,000 × (weak i + weak j) / (opportunities i + opportunities j). Keep the individual counts, sample sizes and ECU increments. Mark an unresolved window unavailable. Give the new series a distinct name and estimate its own spread before formal scoring. Existing wheel scores can remain a cross-check where available.

| 97, minutes | C2 relative work | Weak strokes C1 / C2 / C3 / C4 | Pair 1/4 per 1,000 | Pair 2/3 per 1,000 | ECU increments C1 / C2 / C3 / C4 |
|---|---:|---|---:|---:|---|
| 0–5 | +1.00% | 10 / 9 / 19 / 10 | 4.981 | 6.972 | 0 / 2 / 4 / 2 |
| 15–20 | −3.93% | 4 / 0 / 9 / 2 | 1.505 | 2.257 | 0 / 0 / 0 / 1 |
| 20–25 | −5.35% | 7 / 4 / 7 / 5 | 3.010 | 2.760 | 0 / 2 / 0 / 0 |
| 0–25 | −2.77% | 33 / 15 / 54 / 32 | 3.256 | 3.456 | 0 / 5 / 9 / 6 |

The 0–25 window contains 9,983 opportunities per cylinder. The default wheel estimate agrees here, but its sensitivity flag is **settled = false**. The aggregate row overlaps the others. Never add those rows. The exact window starts at 1,535.859 s and uses half-open time bounds. The stop lasted 1,785.373 s, short of a full 25–30 window.

## A013.3 · Compare the predicted effects with the actual decision rule

Using only history through 97, I fed the fitted changes into the [existing rule](https://github.com/PoJD/aqyecu/blob/6d239c59d311982259ee64e8c330b1495d89d12f/tools/changecheck.py#L1472-L1569) for **one** reference capture. Its threshold is twice the historical noise times √2. This is a sensitivity calculation with frozen historical noise, not a probability or a prediction of the scores after adding new rows.

| Series | Predicted change | Absolute threshold | Predicted z | Outcome at that change |
|---|---:|---:|---:|---|
| A C1, points | −3.66 | 6.21 | −1.18 | not shown |
| A C2, points | +3.86 | 10.63 | +0.73 | not shown |
| B C1, points | −3.44 | 6.21 | −1.11 | not shown |
| B C3, points | +3.22 | 9.15 | +0.70 | not shown |
| B weak3 per 1,000 | −1.45 | 13.71 | −0.21 | not shown |

The published +18% for A and +11% for B reproduce as **+18.05% and +11.41%** for the mean fitted weak rate. The model uses its fitted line here. Neither percentage is a measured change from 97. The selected thresholds apply to the existing pooled metrics. For instance, C2 on 97 is −3.64% across 29.5 pooled minutes and −2.77% in the first 25. Store both estimands separately. An absent score is unknown, and a small score does not establish equivalence.

**Before scoring**, freeze the model and baseline, report effects and opportunities in matched 15–20 and 20–25 windows, and keep the early window descriptive. Base follows pulls, A follows a stop and B always comes last. A repeat on unchanged bytes with the same restart history would measure that confounding. Reverse A/B order in a replicate if the experiment proceeds after validation. A persistent C2 decline under A would show that this specific shift failed to remove it. That observation alone cannot exclude a fuel contribution. Keeping the sum 528 fixes the nominal mean factor. Check actual common correction and adaptations before treating C4 as an unchanged control.

## A013.4 · Separate arithmetic, pre-start readback and hardware behavior

| Condition | C1 | C2 | C3 | C4 | Matching vectors out of 65,536 |
|---|---:|---:|---:|---:|---:|
| Base inactive | 130 | 128 | 136 | 134 | 65,536 |
| A | 128 | 130 | 136 | 134 | 65,536 |
| B | 128 | 128 | 138 | 134 | 65,536 |

I rebuilt both images in memory from the verified private original. The recorded hashes match, 704 bytes differ and all four stored maps agree. For each state the project interpreter ran every speed/load input against tel4 with the corresponding two low rows in an in-memory reference. **196,608 four-cylinder vectors matched.** This is an independent choice of cases using the project's interpreter. Common emulator errors remain possible. This rerun covers the three planned conditions, separate from Claude's ten-state claim.

The owner already specified the immediate post-flash check in 6d239c5. It separates acceptance and return to defaults. This step is already in the plan. Keep its three observations separate from the drive. A listen-only exit code of zero does not itself verify an inactive, matching tuple ([ecufuel.py](https://github.com/PoJD/aqyecu/blob/6d239c59d311982259ee64e8c330b1495d89d12f/tools/ecufuel.py#L176-L191)). The check leaves execution deadlines, concurrent controller access, start transitions and watchdog recovery unresolved. The confidence estimates in [the README](https://github.com/PoJD/aqyecu/blob/6d239c59d311982259ee64e8c330b1495d89d12f/ecu/README.md#L3687-L3707) are subjective.

The identifier choice is not by itself a rejection. Transport integrity, session freshness and authorization are separate properties. Host confirmation expresses operator intent. It cannot enforce the ECU's acceptance policy. Retain the [A012 bench and reset checks](A012-CAN.md) pending evidence, including reinitialization with rotation and actual timing. See also [NHTSA 2022, T.9](https://www.nhtsa.gov/sites/nhtsa.gov/files/2022-09/cybersecurity-best-practices-safety-modern-vehicles-2022-tag.pdf#page=18) for the general access-control principle.

## Disposition of A012

| Item | Disposition |
|---|---|
| 1 | Accept fixed windows and separate counters. Withdraw the routine rating request under the owner's standing rule. Carry matched windows through to scoring. |
| 2 | Accept the corrected five-capture citation, distinct six-stop model baseline and recorded provenance. See A013.3 for the next comparison. |
| 3 | Accept the rename and unknown-version tests. Clock dating remains a compatibility assumption. Selection attribution stays open under A013.1. |
| 4 | Accept the proxy separation. 97 added zero seconds in fifth at 4,800–5,300 rpm. No additional inference there. |
| 5 | Accept the interpolation correction and the three simulated comparisons. Hardware release remains open under A013.4. |
| 6 | Accept the intentional-test separation. The replay found only zero fault counts on 97. Earlier diagnostic history was reviewed from the response and A012. |

## Reproduce

From the repository root with the sibling checkout, [A013-replay.py](A013-replay.py) reads capture 97 and the historical tables. The optional second command only checks the images in memory.

```sh
python3 -I docs/audit/engine-health/A013-replay.py
python3 -I docs/audit/engine-health/A013-replay.py --images-only --original /private/original.bin --jobs 2
```

The raw capture matched Git blob `c00ed9229597308828868014e7ca40297fcfad38`. The three ECU modules test_cylfuel, test_m59img and test_m59tel passed 198 tests. A targeted tools run reported 158 tests with three skips and no failures. It covered test_ecuframe, test_ecufuel, test_knockscan and eight test_changecheck classes (Table, Check, Share, Phases, Band, Logs, MeterState and Figure). A wider exploratory run lacked historical fixtures, including 49, 91 and 94. No full-suite claim. No vehicle, adapter or bench was used.
