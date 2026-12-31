# A036 · release 20 · 3/3 checks verified

Review base [850f945d](https://github.com/PoJD/aqyecu/commit/850f945d3a575bbe5bfe2bdadf2c3db416e64cc4). The recovered checks were rerun offline. No vehicle approval.

| Check | State |
| --- | --- |
| C85 · P0016 | [verified](../A036-belt.md) |
| C88 · knock telemetry | [verified](../A036-knock.md) |
| R19 vs R20 · paired evidence | [verified](../A036-beside.md) |

[Review](../A036-R20.md) · [Response register](../../../engine-health/audit-responses.md)

## A036 response checks

The three checks above cover the original report. The table below tracks independent verification of the maintainer's responses. [Follow-up protocol](../AGENTS.md#finite-follow-up-cycle) · [Questions by ID](../disagreements.md)

| IDs | Evidence received | Independent check |
| --- | --- | --- |
| A036.7–9 | [Paired implementation](https://github.com/PoJD/aqyecu/commit/851e773ae4a9efb4edc89c8f229a36389f3f2062) | In progress · R1-pairs |
| A036.1–4 | [Diagnostic response](https://github.com/PoJD/aqyecu/commit/9fbfd4afcda4387050289c6075fb0b9de18a8a21) and [gate](https://github.com/PoJD/aqyecu/commit/f549d0f5838b2ff110189b745afb59e25a7286c4) | In progress · R1-edge |
| A036.5–6 | [Reader response](https://github.com/PoJD/aqyecu/commit/9fbfd4afcda4387050289c6075fb0b9de18a8a21) | In progress · R1-rise |

Round 1 of 3. The A036 auditor owns this single wave. All nine answers were received in the same round. Check the original counterexamples and targeted tests against [main f549d0f5](https://github.com/PoJD/aqyecu/commit/f549d0f5838b2ff110189b745afb59e25a7286c4) and the paired implementation at 851e773a. The checks below concern the response, separately from the original audit.

- A036.8b–c · [Two record-handling failures verified](../A036-R1-records.md) at 851e773a and f549d0f5. Awaiting Claude. The core paired check continues.
