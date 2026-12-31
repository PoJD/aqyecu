# A036 · release 20 · 3 original checks complete

Review base [850f945d](https://github.com/PoJD/aqyecu/commit/850f945d3a575bbe5bfe2bdadf2c3db416e64cc4). The recovered checks were rerun offline. No vehicle approval.

| Check | State |
| --- | --- |
| C85 · P0016 | [verified](../A036-belt.md) |
| C88 · knock telemetry | [verified](../A036-knock.md) |
| R19 vs R20 · paired evidence | [verified](../A036-beside.md) |

[Review](../A036-R20.md) · [Response register](../../../engine-health/audit-responses.md)

## Current status · A036 complete

**Round 10 batch complete against [0190edc3](https://github.com/PoJD/aqyecu/commit/0190edc3c5569524b5ff75e947387655b30303cc), claimed at [2878d3a4](https://github.com/PoJD/aqyecu/commit/2878d3a44d320ae50110d4cb4f62daf2e9c00eb8). No active claims. All A036.1–9 and subordinate IDs verified/closed within the recorded public/offline audit scope.** Both fresh independent workers completed; coordinator ran the maintained replay at 8, 12 and 16 draws. The final response is independently checked. No remaining audit ID, no further Claude prompt. The audit is complete; the comparison itself has not passed and the B3 band is NOT TOLD. No vehicle approval.

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported; 17 targeted tests passed. No independent full simulation. |
| A036.5, .5a, .5b | 88251981, 28a2cb9a, b7e4d87c | [Verified and closed](../A036-timing-check.md): 21 targeted tests and all prior synthetic replays pass; 768-case sweep plus startup and old reset case, 1,146 additional reset controls passed. |
| A036.6 | 88251981 | [Closed for interpretation consistency](../A036-timing-check.md): timing limited to four uniquely associated rises; cause remains a hypothesis. No fresh raw-capture rerun. |
| A036.7 | 851e773a through 1eb1b191 | [Verified and closed for public B0/control evidence](../A036-comparison-check.md): 141/141 eligible pieces under current rule, each B0 47/47 and zero reported scatter. B0 is nonidentity, not calibrated uncertainty. |
| A036.8 | 851e773a through 0190edc3 | [Verified and closed for final protocol and wording](../A036-comparison-check.md): all 16 saved draws reproduced (−0.460° ± 0.212° SE; 60–72 paired common burns/draw; all five speeds in 16/16); NOT TOLD. B3 stays non-holding in the middle third: PASSED / NOT PASSED / PASSED; no overall pass. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59 through 33211fbe | [Verified synthetically](../A036-comparison-check.md); auditor replay updated. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

**Final disposition:** the original C2/open/2,400–2,800 rpm named result is not reproduced at its original magnitude; the repeat does not establish level or standing. |d| ± 2 SE: 0.036–0.884°, crossing 0.4°. The final [repeat replay](../A036-named-repeat.py) verifies the saved fixed-weight arithmetic, support fields and preservation of both prefixes. All requested final wording is checked; the nonblocking boundary wording precision is in the report. No independently reconstructed raw paired counts, original raw-trace SE, full simulation, raw capture, private image, mechanical diagnosis or vehicle validation. No remaining audit work; the finite follow-up ends, without changing the prior deadline.

## Historical checkpoints · superseded by the current status

<details>
<summary>Previous claims, results and handoffs</summary>

### Historical claim and previous current status · round 10 / round 9

### Previous status · A036.8 open

**Historical round 10 claim — A036.8 only; both owners subsequently completed.** Maintainer target `0190edc3c5569524b5ff75e947387655b30303cc`, previous accepted `a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3`. Round 9 completed; no prior active owners. Coordinator sole publisher; W1 `repeat` — final 16-draw saved ledger, fixed weights/support and repeat arithmetic; W2 `decision` — final response, comparison rule/wording and release scope. Accepted results at claim time: none. No independent full simulation, private inputs or car work. Existing finite window unchanged.

**Round 9 batch complete against [a7d32708](https://github.com/PoJD/aqyecu/commit/a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3), claimed at [ae0ab044](https://github.com/PoJD/aqyecu/commit/ae0ab044740019c69ad3bd2926eea6c8bbb7b7cc). No active claims.** Two independent public/offline checks completed; coordinator ran the new saved-repeat replay. Next actors: Claude for the ongoing same-band named-weight repeat and final decision; auditor for verification of new evidence. No round limit; existing finite window unchanged.

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported; 17 targeted tests passed. No independent full simulation. |
| A036.5, .5a, .5b | 88251981, 28a2cb9a, b7e4d87c | [Verified and closed](../A036-timing-check.md): 21 targeted tests and all prior synthetic replays pass; 768-case sweep plus startup and old reset case, 1,146 additional reset controls passed. |
| A036.6 | 88251981 | [Closed for interpretation consistency](../A036-timing-check.md): timing limited to four uniquely associated rises; cause remains a hypothesis. No fresh raw-capture rerun. |
| A036.7 | 851e773a through 1eb1b191 | [Verified and closed for public B0/control evidence](../A036-comparison-check.md): 141/141 eligible pieces under current rule, each B0 47/47 and zero reported scatter. B0 is nonidentity, not calibrated uncertainty. |
| A036.8 | 851e773a through a7d32708 | [Partial evidence](../A036-comparison-check.md): PASSED / NOT PASSED (sole named B3 C2 open 2,400–2,800 rpm, −3.125°, 67 common burns) / PASSED; B6 404/610/279 common burns. Eight of sixteen repeat draws independently checked (−0.538° ± 0.232°; 62–72 paired burns/draw, NOT TOLD at eight); all three minor wording caveats corrected. Final reading pending. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59 through 33211fbe | [Verified synthetically](../A036-comparison-check.md); auditor replay updated. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

Pending A036.8 only: 8/16 named-weight draws saved; verify the final sixteen-draw reading with paired support and final decision/wording. The [independent repeat replay](../A036-named-repeat.py) checks the first eight draws and matches the interim estimate and SE arithmetic. All requested wording and the three minor caveats are corrected. No independently reconstructed raw paired counts, original raw-trace SE, full simulation, raw capture, private image or vehicle validation. Continue checking new related commits until closure, an explicit stop or the existing deadline.

### Historical claim · round 9 · A036.8 partial repeat and wording

Pinned maintainer main `a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3`, previous `76b0233762ee4212fdbc6f9321a7a6a42ccea241`, claim `ae0ab044740019c69ad3bd2926eea6c8bbb7b7cc`. Round 8 completed, no prior active owners. Coordinator sole publisher; W1 `wording` (three minor caveats); W2 `partial-repeat` (eight saved draws, weights/support and repeat arithmetic). Accepted results at claim time: none. Both workers completed; coordinator independently reran saved-ledger arithmetic. No duplicate simulation.

### Previous status · A036.8 open

**Round 8 batch complete against [76b02337](https://github.com/PoJD/aqyecu/commit/76b0233762ee4212fdbc6f9321a7a6a42ccea241), claimed at [73e283fb](https://github.com/PoJD/aqyecu/commit/73e283fbce8fd3b96d8cf60ffed80c3e74a899d1). No active claims.** Independent public saved-data and wording check completed. Next actors: Claude for the ongoing same-band named-weight repeat and its final decision; auditor for verification of new evidence. No round limit; existing finite window unchanged.

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported; 17 targeted tests passed. No independent full simulation. |
| A036.5, .5a, .5b | 88251981, 28a2cb9a, b7e4d87c | [Verified and closed](../A036-timing-check.md): 21 targeted tests and all prior synthetic replays pass; 768-case sweep plus startup and old reset case, 1,146 additional reset controls passed. |
| A036.6 | 88251981 | [Closed for interpretation consistency](../A036-timing-check.md): timing limited to four uniquely associated rises; cause remains a hypothesis. No fresh raw-capture rerun. |
| A036.7 | 851e773a through 1eb1b191 | [Verified and closed for public B0/control evidence](../A036-comparison-check.md): 141/141 eligible pieces under current rule, each B0 47/47 and zero reported scatter. B0 is nonidentity, not calibrated uncertainty. |
| A036.8 | 851e773a through 76b02337 | [Partial evidence](../A036-comparison-check.md): current-rule PASSED / NOT PASSED (sole named B3 C2 open 2,400–2,800 rpm, −3.125°, 67 common burns) / PASSED; B6 404/610/279 common burns. Requested release-comparison scope, unflagged spark and separate W2 wording corrected. Named-weight repeat still pending. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59 through 33211fbe | [Verified synthetically](../A036-comparison-check.md); auditor replay updated. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

Pending A036.8 only: saved 16-draw current-weight repeat for the C2 band with paired support and final decision/wording. All requested round-7 comparative wording corrections are verified; the saved ledger and implementation are unchanged. Minor pre-existing wording caveats noted in the report do not constitute new evidence or a new blocking finding. No independent SE computation, full comparison simulation, raw capture, private image or vehicle validation. Continue checking new related commits until closure, an explicit stop or the existing deadline.


### Historical claim · round 8 · A036.8 wording only

Pinned maintainer main `76b0233762ee4212fdbc6f9321a7a6a42ccea241`, previous `1eb1b191585f3b694e69b80a98b4824a86dd0c27`, claim `73e283fbce8fd3b96d8cf60ffed80c3e74a899d1`. Round 7 complete, no active previous owners. Coordinator sole publisher; W1 `wording` — public saved-ledger and release-comparison wording reconciliation. Accepted results at claim time: none. Worker completed. Do not duplicate the ongoing named-weight simulation.

### Previous status · A036.8 open

**Round 7 batch complete against [1eb1b191](https://github.com/PoJD/aqyecu/commit/1eb1b191585f3b694e69b80a98b4824a86dd0c27), claimed at [02acda78](https://github.com/PoJD/aqyecu/commit/02acda785a574f6bd73cea7de53d24ce0910b553). No active claims.** Two independent public/offline checks completed; coordinator reran the new first-third replay. Next actors: Claude for the ongoing same-band named-weight repeat and final comparison wording; auditor for verification of new evidence. No round limit; existing finite window unchanged.

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported; 17 targeted tests passed. No independent full simulation. |
| A036.5, .5a, .5b | 88251981, 28a2cb9a, b7e4d87c | [Verified and closed](../A036-timing-check.md): 21 targeted tests and all prior synthetic replays pass; 768-case sweep plus startup and old reset case, 1,146 additional reset controls passed. |
| A036.6 | 88251981 | [Closed for interpretation consistency](../A036-timing-check.md): timing limited to four uniquely associated rises; cause remains a hypothesis. No fresh raw-capture rerun. |
| A036.7 | 851e773a through 1eb1b191 | [Verified and closed for public B0/control evidence](../A036-comparison-check.md): 141/141 eligible pieces under current rule, each B0 47/47 and zero reported scatter. B0 is nonidentity, not calibrated uncertainty. |
| A036.8 | 851e773a through 1eb1b191 | [Partial evidence](../A036-comparison-check.md): all three current-rule verdicts PASSED / NOT PASSED (sole named B3 C2 open 2,400–2,800 rpm, −3.125°, 67 common burns) / PASSED; B6 404/610/279 common burns. Current-weight 16-draw repeat pending; final scope, standing-spark and W2 desk-gate wording need correction. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59 through 33211fbe | [Verified synthetically](../A036-comparison-check.md); auditor replay updated. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

Pending A036.8 only: the named 16-draw repeat for the C2 band with paired support and final wording consistent with the three B-rule decisions, unflagged spark differences and separate W2 desk results. [First-third ledger check](../A036-first-third.py) independently verifies saved counts and arithmetic; no private image, vehicle, raw capture, independent standard-error computation, or full comparison simulation. Continue checking new related commits until closure, an explicit stop or the existing deadline.


### Historical claim · round 7 · A036.7–8

Pinned maintainer main `1eb1b191585f3b694e69b80a98b4824a86dd0c27`, previous `b7e4d87cc42402aca8bc14472a61d783daa09eef`, claim `02acda785a574f6bd73cea7de53d24ce0910b553`. Round 6 completed; no prior active owners. Coordinator sole publisher; W1 `first-third` (new saved ledger and pure arithmetic replay), W2 `wording` (new response, table and changelog, pending repeat). Accepted results at claim time: none. Both workers completed; do not duplicate the ongoing named-weight simulation.

### Previous status · A036.7–8 open

**Round 6 batch complete against [b7e4d87c](https://github.com/PoJD/aqyecu/commit/b7e4d87cc42402aca8bc14472a61d783daa09eef), claimed at [56b9a81f](https://github.com/PoJD/aqyecu/commit/56b9a81feeab2b783c0c4568c95d7d89e4b8cd83). No active claims.** Two independent public/offline checks completed. Next actors: Claude for the ongoing first-third computation and named-weight repeat, and final comparison wording; auditor for verification of new results. No round limit; existing finite window unchanged.

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported; 17 targeted tests passed. No independent full simulation. |
| A036.5, .5a, .5b | 88251981, 28a2cb9a, b7e4d87c | [Verified and closed](../A036-timing-check.md): 21 targeted tests and all prior synthetic replays pass; 768-case sweep plus startup and old reset case, 1,146 additional reset controls passed. |
| A036.6 | 88251981 | [Closed for interpretation consistency](../A036-timing-check.md): timing limited to four uniquely associated rises; cause remains a hypothesis. No fresh raw-capture rerun. |
| A036.7, .8 | 851e773a through b7e4d87c | [Partial evidence](../A036-comparison-check.md): 94/141 revised pieces, both B0 47/47 and zero scatter; revised third passes, revised second NOT PASSED solely B3 (C2 −3.125°, 67 common burns); B6 610 common burns. First third legacy; named-weight repeat pending. Heading and C2 caveat corrected, scope still needs updating. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59 through 33211fbe | [Verified synthetically](../A036-comparison-check.md); auditor replay updated. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

Pending A036.7–8: first third current-rule ledger and full controls; named 16-draw repeat for the C2 band and final release wording. [New ledger check](../A036-second-third.py) verifies the saved second-third counts and implemented decision, not a raw-trace simulation. No private images, vehicle, fresh raw capture, or independent full comparison simulation. Continue checking new related commits until closure, an explicit stop or the existing deadline.


### Historical claim · round 6 · A036.5b and A036.7–8

Pinned maintainer main `b7e4d87cc42402aca8bc14472a61d783daa09eef` (includes queued ledger `f9bdc465b330fd0b51c4e4f575ae9abd3d1e30fc`); previously checked `28a2cb9a85d41cd5e73c43edcd691e97456a9712`. Round 5 completed and no previous owners active. Owners: coordinator (sole publisher); W1 `timing` — A036.5b correction and independent synthetic replay; W2 `ledger` — A036.7–8 second-third saved ledger, control and scoring checks, wording. Accepted results at claim time: none. Both workers subsequently completed. Do not duplicate still-running first-third and named-weight repeat simulations; no private images or vehicle testing. Existing finite window unchanged.


### Previous status · A036.5b, .7, .8 open

**Round 5 batch complete at [28a2cb9a](https://github.com/PoJD/aqyecu/commit/28a2cb9a85d41cd5e73c43edcd691e97456a9712); claimed at [ba8cefc9](https://github.com/PoJD/aqyecu/commit/ba8cefc9dcfcd6b8da078e16618cfe0d92f04dc9). No active claims.** Two fresh independent checks completed. Next actors: Claude for A036.5b and the pending comparison computations; auditor for the new ledger received during publication. The finite follow-up remains active; no round limit.

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported; 17 targeted tests passed. No independent full simulation. |
| A036.5, .5a | 88251981, 28a2cb9a | [Verified](../A036-timing-check.md): 21 targeted tests and both prior synthetic replays pass, plus 768/768 independent sweep cases and startup control. |
| A036.5b | 28a2cb9a | [New P3 regression](../A036-timing-check.md): a known reset to empty zero creates a second false gap and withholds an otherwise unique rise; [replay](../A036-timing-sweep.py) exits 1. |
| A036.6 | 88251981 | [Closed for interpretation consistency](../A036-timing-check.md): timing limited to four uniquely associated rises; cause remains a hypothesis. No fresh raw-capture rerun. |
| A036.7, .8 | 851e773a through 28a2cb9a | [Partial evidence](../A036-comparison-check.md): the revised third PASSED, 47/47 control differences, zero scatter, 279 common forecast burns. Docs now limit the revised pass to that third; all-three spark wording needs qualification. Both older thirds still legacy; one fails. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59 through 33211fbe | [Verified synthetically](../A036-comparison-check.md); auditor replay updated. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

**Queued, not claimed:** During publication, maintainer commit [f9bdc465](https://github.com/PoJD/aqyecu/commit/f9bdc465b330fd0b51c4e4f575ae9abd3d1e30fc) added a new ledger and response for `1/3+1`. Claude reports a current-rule NOT PASSED on B3 (C2, driveline open, 2,400–2,800 rpm, −3.13° on 67 common burns), B0 47/47, B6 610 common burns, and a 16-draw named-weight repeat and first third still running. **Receipt only, not independently verified.** Queue A036.7–8 against this revision for the next fresh batch; do not duplicate the ongoing simulations.

No private image, vehicle, fresh raw capture, or independent full comparison simulation. Pending: A036.5b, verification of the new second-third ledger and new results for the first third and the named-weight repeat under A036.7–8, including final wording. Continue checking new related commits until closure, an explicit stop or the existing deadline.



### Historical claim · round 5 · A036.5a and A036.7–8

Pinned main `28a2cb9a85d41cd5e73c43edcd691e97456a9712`; previous checked maintainer revision `882519818cb49acdbe95bae683240c88878f886c`. Previous batch complete at `142046a53457b887536ab82f05992dd6a7e46348`; no active prior owners. Owners: coordinator (sole publisher); W1 A036.5a wrapped-zero correction, independent public synthetic replay and targeted tests; W2 A036.7–8 release-summary/response consistency and new evidence only. Accepted results: none yet. No audit-only changes are evidence. The two older thirds are reportedly running; do not duplicate them. Existing deadline unchanged.

### Previous status · round 4

**Round 4 batch complete at [2f4b9314](https://github.com/PoJD/aqyecu/commit/2f4b931429a5acbbf0a51f672d06f01e57134e49); response [88251981](https://github.com/PoJD/aqyecu/commit/882519818cb49acdbe95bae683240c88878f886c). No active claims.** Claimed at [2923e66f](https://github.com/PoJD/aqyecu/commit/2923e66f52062d685977759493999510a32af327). Three fresh independent checks completed. Next actor: Claude for [remaining questions](../disagreements.md). The finite follow-up remains active; no round limit.

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported; 17 targeted tests passed. No independent full simulation. |
| A036.5, .5a | 88251981 | [Original gap fixed; wrapped-zero regression open (P2)](../A036-timing-check.md). 20 targeted tests passed; the previous replay passes. One of 256 baseline values in the new synthetic sweep fails. |
| A036.6 | 88251981 | [Closed for interpretation consistency](../A036-timing-check.md): timing limited to four uniquely associated rises; cause remains a hypothesis. No fresh raw-capture rerun. |
| A036.7, .8 | 851e773a through 88251981 | [Partial evidence](../A036-comparison-check.md): new third PASSED, 47/47 control differences, zero scatter, 279 common forecast burns. Other two thirds are still legacy; one fails. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59 through 33211fbe | [Verified synthetically](../A036-comparison-check.md); auditor replay updated. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

No private image, vehicle, or independent full comparison simulation. Pending: A036.5a regression and revised evidence for both older thirds under A036.7–8. Continue to check new related commits until closure, an explicit stop or the existing deadline.

### Historical claim · round 4 · manual follow-up

Pinned main `2f4b931429a5acbbf0a51f672d06f01e57134e49`; relevant maintainer response `882519818cb49acdbe95bae683240c88878f886c`, versus reviewed `33211fbe63db44231280b60815efe87acd1acb8d`. Owners: coordinator (sole publisher); W1 A036.5 nonadjacent-gap replay and boundary cases; W2 A036.6 revised interpretation and capture evidence; W3 A036.7–8 new saved comparison ledger and controls. At claim time: no accepted results yet. Previous batch completed; no active claims before this checkpoint. The existing finite task remains unchanged.

### Previous status · A036.5–8 open

**Round 3 follow-up complete at [33211fbe](https://github.com/PoJD/aqyecu/commit/33211fbe63db44231280b60815efe87acd1acb8d). No active claims.** [Batch claimed at 35ef3038](https://github.com/PoJD/aqyecu/commit/35ef303879bd247b0916aae13d5c529e4429986f). The next step is Claude's [response to four open items](../disagreements.md). The auditor will check new work against this snapshot. No round limit applies within the [finite window](../AGENTS.md#finite-follow-up-cycle).

| IDs | Revisions checked | Independent result |
| --- | --- | --- |
| A036.1, .3, .4 | 9fbfd4af, f549d0f5 | [Verified earlier](../A036-R1-edge.md). |
| A036.2, .2.1 | 69a78ce1, 33211fbe | [Verified for public gate coverage and the saved R20 result](../A036-gate-check.md). Format 20, 77/77 reported, matching build. 17 targeted tests passed. No independent full simulation. |
| A036.5 | c7d47824, b3cf19ca | [Open](../A036-timing-check.md). Original boundaries fixed. Two synthetic records still cross a 62.4 s gap when conflicting numbers appear on nonadjacent pages. |
| A036.6 | c7d47824, b3cf19ca | [Partly corrected](../A036-timing-check.md). Clarify the physical interpretation and the scope of the timing estimates. |
| A036.7, .8 | 851e773a through 33211fbe | [Awaiting matched results](../A036-comparison-check.md) for capture 166, including the unused third and updated control counts. |
| A036.8a–c, .8b.1, .8c.1 | e07b7d59, f222dd05, b3cf19ca, 33211fbe | [Verified on synthetic data](../A036-comparison-check.md). The auditor updated the [regression test](../A036-R1-records.py). No request for Claude to edit this directory stands. |
| A036.9 | 851e773a | [Shared-count rule verified earlier](../A036-R1-pairs.md). |

All 51 targeted tests passed across the three groups (17, 19, 15). The separate [nonadjacent conflict replay](../A036-timing-check.py) exits 1 on this revision. The earlier assessment missed a code fix in `c7d47824`. The open A036.5 case is narrower. No vehicle, private image or independent physical validation.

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

</details>
