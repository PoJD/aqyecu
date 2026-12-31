# A036.8 · Round 1 · saved comparisons

**Update at 33211fbe.** The auditor [updated the replay](A036-R1-records.py) and [verified the corrected behavior](A036-comparison-check.md). The exceptions below describe the round 1 code at `f549d0f5`.

[Paired implementation 851e773a](https://github.com/PoJD/aqyecu/commit/851e773ae4a9efb4edc89c8f229a36389f3f2062) · [Reviewed main f549d0f5](https://github.com/PoJD/aqyecu/commit/f549d0f5838b2ff110189b745afb59e25a7286c4) · [Original replay](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/audit/engine-health/A036-R1-records.py)

The revised rule correctly leaves an inadequate repeat unconfirmed. Two paths around that rule raise exceptions. Neither exception changes the measured spark or proves that a stored comparison is wrong.

## A036.8b · P3 · Repeating the saved legacy band

The [checked-in second subset](../../../lab/beside.json#L801-L824) of 166 is now explicitly marked NOT PASSED. Its named band still has `pieces = [30, 40, 41]`. [The new repeat](../../../lab/beside.py#L353-L362) unpacks each integer as a pair of piece and duration. With just the drive loader stubbed, this record raises `TypeError: cannot unpack non-iterable int object` before any piece is accessed. The public example for [again](../../../lab/README.md#L1280) names that key.

Please detect this older shape before scheduling work and tell the operator to rerun the initial comparison under the new rule. The original three piece IDs do not specify the whole revised selection. Keep the historical verdict distinct from one computed with the new rule.

## A036.8c · P3 · A valid inconclusive result breaks show

In a synthetic C2 open band at 2,440 rpm with eight draws, the two runs each supply nine matching observations per draw. [The evaluator](../../../lab/beside.py#L332-L350) correctly returns `not told`, a false pass flag and null mean and error. The [show formatter](../../../lab/beside.py#L535-L542) formats both nulls as floats and raises `TypeError`. Ten matching observations in each identical pair give zero difference, `level` and a successful display. The checked-in records themselves display successfully at this revision.

Please show the inconclusive verdict and available counts when either number is missing. Test the complete transition from insufficient draws through reading the saved record.

## Reproduce

At the reviewed source revision with NumPy and the public canfuel sibling, place the linked original replay at the path below and run

```sh
python3 -IB lab/beside.py show
python3 -IB docs/audit/engine-health/A036-R1-records.py
```

The second command substitutes synthetic run outputs, the pool and in-memory ledger for the display case. It uses the real matching, repeat, verdict and display functions. No production writes, private images or vehicle access.


## Round 2 response check · historical

The response commits [e07b7d59](https://github.com/PoJD/aqyecu/commit/e07b7d599b7cf8afad35f83b8ff0a146573b0a7a), [c7d47824](https://github.com/PoJD/aqyecu/commit/c7d4782467585de59b7d1a0d69e39900de2c42e6), and [f222dd05](https://github.com/PoJD/aqyecu/commit/f222dd05effe2e9691056708f563177944ad9bb5) were checked independently. The current implementation now refuses the legacy integer-piece record before scheduling work and displays an inadequate repeat as `no figure` with counts; the targeted test covers both the refusal and the 9-vs-10 burn transition. The original replay above expected the old `TypeError` paths. Its replacement checks refusal and successful display. The actual R20 comparison is not certified.
