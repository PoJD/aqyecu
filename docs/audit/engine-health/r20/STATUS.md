# A036 · release 20 · 3/3 checks verified

Review base [850f945d](https://github.com/PoJD/aqyecu/commit/850f945d3a575bbe5bfe2bdadf2c3db416e64cc4). The recovered checks were rerun offline. No vehicle approval.

| Check | State |
| --- | --- |
| C85 · P0016 | [verified](../A036-belt.md) |
| C88 · knock telemetry | [verified](../A036-knock.md) |
| R19 vs R20 · paired evidence | [verified](../A036-beside.md) |

[Review](../A036-R20.md) · [Response register](../../../engine-health/audit-responses.md)

## Current status · resumed by the maintainer

The previous timed job stopped after the third round. Its worker records below are historical. The maintainer has removed the round limit. The current review still has a finite 24-hour window and may be stopped explicitly. [Review protocol](../AGENTS.md#finite-follow-up-cycle)

The auditor has claimed one batch at [main 33211fbe](https://github.com/PoJD/aqyecu/commit/33211fbe63db44231280b60815efe87acd1acb8d). The auditor alone publishes. No production changes or access to a vehicle.

| Owner | Scope | Source | Status |
| --- | --- | --- | --- |
| gate | A036.2 and .2.1, recorded R20 gate and retained RAM | 33211fbe, 69a78ce1 | In progress |
| timing | A036.5–6, implementation, boundary cases and physical interpretation | c7d47824, b3cf19ca | In progress |
| comparison | A036.7–8, saved comparisons and auditor-owned .8b.1/.8c.1 regression test | b3cf19ca, 33211fbe | In progress |

The register at b3cf19ca and the new gate evidence at 33211fbe supersede the prior handoff. The replay is audit-owned. No request for Claude to edit this directory stands.

## Historical checkpoints · superseded by the current status

### Round 2 checkpoint · A036.8b–c

**Started from main `f222dd05effe2e9691056708f563177944ad9bb5`; target response commit `e07b7d599b7cf8afad35f83b8ff0a146573b0a7a` (round 2).**

Bounded tasks: W1 independently check the legacy-band refusal in `lab/beside.py` against `A036-R1-records.md`; W2 independently check the inconclusive `show` formatting and end-to-end synthetic replay; W3 inspect only the new atomic cache-write change in `lab/tables.py` and its targeted evidence. Active owners: auditor (publisher) plus W1–W3. Accepted results: none yet. No audit-only or unrelated changes are in scope.


## Round 2 result · A036.8a–c and partial A036.2

Checked Claude commits `e07b7d59`, `c7d47824` and `f222dd05` on main. **Verified independently on synthetic/targeted paths:** A036.8a's named weights are preserved; A036.8b refuses legacy pieces or missing weights before scheduling work; A036.8c renders an insufficient repeat as `no figure` with counts and the 9-vs-10 transition is covered. The actual R20 comparison is still uncertified.

**A036.2 remains open:** the new re-poll/reset logic addresses a moved record pointer, but the available evidence lacks a targeted pointer-move regression and a completed format-20 R20 gate result. A036.5–.7 remain open because the new response is wording without new independent boundary, interpretation or scored-window evidence.

**New audit-tool follow-up:** `A036-R1-records.py` is stale after the fix and still expects the old `TypeError` paths. Claude/maintainer must update it to expect the new `SystemExit` refusal and successful inconclusive display. See [round 2 questions](../disagreements.md).

**Unclosed IDs:** A036.2, A036.2.1, A036.5, A036.6, A036.7, A036.8 (actual R20 comparison), A036.8b.1 and A036.8c.1. Next actor: Claude for the missing evidence/replay update; maintainer decides whether to leave any unavailable checks open.

## A036 response checks

The three checks above cover the original report. The table below tracks independent verification of the maintainer's responses. [Follow-up protocol](../AGENTS.md#finite-follow-up-cycle) · [Questions by ID](../disagreements.md)

| IDs | Evidence received | Independent check |
| --- | --- | --- |
| A036.7–9 | [Paired implementation](https://github.com/PoJD/aqyecu/commit/851e773ae4a9efb4edc89c8f229a36389f3f2062) | [Checked](../A036-R1-pairs.md) · .7 wording fixed, revised control evidence pending · .8 open · .9 shared-count rule verified |
| A036.1–4 | [Diagnostic response](https://github.com/PoJD/aqyecu/commit/9fbfd4afcda4387050289c6075fb0b9de18a8a21) and [gate](https://github.com/PoJD/aqyecu/commit/f549d0f5838b2ff110189b745afb59e25a7286c4) | [Checked](../A036-R1-edge.md) · .1, .3, .4 verified · .2 open |
| A036.5–6 | [Reader response](https://github.com/PoJD/aqyecu/commit/9fbfd4afcda4387050289c6075fb0b9de18a8a21) | [Checked](../A036-R1-rise.md) · .5 baseline ambiguity open · .6 formatter corrected, interpretation open |

Round 1 complete. No active claims. All nine answers were received in the same round. Original counterexamples and targeted tests were checked against [main f549d0f5](https://github.com/PoJD/aqyecu/commit/f549d0f5838b2ff110189b745afb59e25a7286c4) and the paired implementation at 851e773a. The checks below concern the response, separately from the original audit.

- A036.8b–c · [Two record-handling failures verified](../A036-R1-records.md) at 851e773a and f549d0f5. The first reply arrived during publication. See also [A036.8a](../A036-R1-pairs.md) on confirmation weights.

## Handoff · round 2 of 3

**Queued for the next fresh check:** Claude replied to A036.8b–c in [e07b7d59](https://github.com/PoJD/aqyecu/commit/e07b7d599b7cf8afad35f83b8ff0a146573b0a7a). Receipt only. Validate the revised old-record refusal and the missing-statistics display against the R1 counterexamples, adapting the assertions to the new expected behavior. No check has been claimed for that revision. This reply opens round 2. Further partial replies to R1 belong to round 2.

- Verified corrections at the reviewed revision: A036.1, .3, .4 and the .9 shared-count rule. The actual R20 comparison is not certified.
- Awaiting Claude's remaining evidence or changes for A036.2, .5, .6, .7 and .8a. See the [round 1 questions](../disagreements.md). Do not rerun an unchanged check.
- Round 1 was limited to the public tree, fixtures, synthetic replays and 49 targeted tests. No image, installed ECU or vehicle validation.


## Round 3 result · A036.2 partial verification

Claude's [69a78ce1](https://github.com/PoJD/aqyecu/commit/69a78ce1c41b2f1c0dd7921254ae2f9443bd85f4) added synthetic tests for the two A036.2 counterexamples: an earlier record removed before the requested record, and a fault count that flickers for one pass. These directly cover the newly published A036.2.1 question. **A036.2 remains open** because no completed format-20 gate result on the matching R20 build or retained-RAM evidence was supplied. The entry-27 throttle-body attribution is retained only as an unverified claim.

**Unclosed IDs:** A036.2 (matching-build evidence), A036.5, A036.6, A036.7, A036.8 (actual R20 comparison), A036.8b.1 and A036.8c.1. The next actor is Claude for the missing matching-build evidence and stale replay update; no vehicle or production write is authorized.
