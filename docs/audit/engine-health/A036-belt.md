# A036 · Release 20 · C85 and P0016

[Reviewed revision 850f945d](https://github.com/PoJD/aqyecu/tree/850f945d3a575bbe5bfe2bdadf2c3db416e64cc4) · [Offline replay](A036-belt.py)

**Keep the [existing P0016 precaution](../../engine-health/plan.md#L134-L137).** The assembled hook met the tested thresholds. The diagnostic wording overstates what a stored code and a separately sampled edge establish.

## A036.1 · P2 · A normal edge can accompany a fault record

[The plan](../../engine-health/plan.md#L694-L696) interprets P0016 beside 105° or 108° as a program fault. [The reader](../../../tools/faultwords.py#L148-L152) and [its test](../../../tools/test_faultwords.py#L61-L65) identify a jumped belt. The hook detects a cam/crank discrepancy. It cannot identify its mechanical cause.

[Page 11](../../../ecu/frames.md#L177-L183) reads the last recorded edge from `D3EB`. [The page does not indicate freshness](../../../tools/ecuframe.py#L2331-L2332). [Page 6](../../../ecu/m59tel.py#L885-L924) reports a stored record. In two separate tests, the assembled page code received one **synthetic** record and a fixed edge of 155 counts (105° after reduction). Page 11 showed 105° at burst indices 93 and 145. At 125, page 6 emitted `6f01000016510101` for the seeded present state and `6f01000016110101` for the seeded sporadic state. Both decoded as P0016. This demonstrates the representation. The tests supplied the states directly.

The hook independently requested healing on one eligible normal observation. At speed byte 75 a normal observation left the simulated active bit set. **Report status, timestamps and eligibility separately.** Describe a belt jump as a possible cause. Investigate a persistent contradiction using time-aligned evidence.

## A036.2 · P3 · The filing check misses the transmitted record

[`moved()`](../../../ecu/preflash.py#L2888-L2964) promises a bus page check. It inspects RAM and [looks up the code in flash](../../../ecu/preflash.py#L1253-L1262). Its bus assertion reads the lamp on `0x480`. A wrong P0016 page could escape that check.

**Extend the configured simulation** to decode actual `0x6B6` page 6 after filing, recovery and a retained-RAM restart, alongside time-stamped page 11. Verify code, state, count and stored fields. The [patch](../../../ecu/m59try.py#L177-L190) sets both code rows to `0016161616` but leaves the [record-cell pointers](../../../ecu/m59tel.py#L3697-L3733) untouched. Check entries `0x54` and `0x56` against the matching image before relying on the [claimed P0321 equivalence](../../../ecu/README.md#L3290-L3294).

## A036.3 · P3 · The tolerance depends on direction

[The description](../../../ecu/README.md#L3277-L3285) allows 12–15° either way. The [hook](../../../ecu/m59try.py#L1248-L1289) accepts 94–119° inclusive. From 105°, −12° reaches 93° (early) and +12° reaches 117° (accepted). From 108°, −12° reaches 96° (accepted) and +12° reaches 120° (late). Both ±15° moves fall outside from either baseline.

All 256 values per input passed, one input varied at a time. Eligibility required speed byte 13–74, `A9` equal to `55` or `AA` hex, `C0F8` bits 0–1 clear and `88` bit 2 clear. Ineligibility reset the partial count. Twelve pairs of 93° and 120° followed by 120° requested late filing on observation 25. Another 93° while active did not refile. **Document consecutive eligible outliers of either side** and variable elapsed time. The [stored test](../../../ecu/preflash.json#L6107-L6110) reports 2.1 s at 820 rpm and 4.2 s at 2,600 rpm. [Tooth size remains an assumption](../../../ecu/changelog.md#L114-L118).

## A036.4 · P3 · Capture counts and the startup lamp

The replay paired page 11 and lamp samples with the latest `0x280` less than 100 ms old. Angles are `3 × (b7 mod 60)` in °CA. Page 6 counts cover all frames, each with record count 0 and index 255.

| Z1 | 520–<3,000 rpm, 105° / 108° | ≥3,000 rpm, 105° / 108° | Empty page 6 | Lamp on / off at ≥520 rpm |
|---|---:|---:|---:|---:|
| 165 | 55 / 47 | 0 / 0 | 117 | 46 / 1,209 |
| 166 | 6,473 / 587 | 3,031 / 20 | 10,129 | 0 / 504,726 |
| 167 | 7,139 / 959 | 1,639 / 5 | 9,788 | 244 / 523,359 |
| 168 | 1,813 / 93 | 663 / 0 | 2,540 | 0 / 42,596 |

For 165–166, 105° accounted for **9,474/10,127 (93.6%)** at 500–6,000 rpm inclusive and 9,559/10,213 (93.6%) at ≥520 rpm. Reconcile [98%](../../engine-health/plan.md#L687-L689) with an explicit selection. On 167 the last lamp-on sample came 2,442 ms after the first ≥520 rpm frame, consistent with the startup test. Qualify [“out from the start”](../../engine-health/plan.md#L662-L665).

On 167–168 all 12,311 selected edge samples were 105° or 108°, 10,004 in the approximate speed band. All 12,328 fault pages were empty. These observations cannot establish eligibility flags, unsampled edges or sensitivity to a real fault.

## Reproduction and limits

From the repository root with Z1 fixtures 165–168 present, run

```sh
python3 -IB docs/audit/engine-health/A036-belt.py
```

Public sources and captures only. The hook run simulated factory FILE and HEAL returns. The separate page run used in-memory message objects. Factory record contents, full memory, restart behavior and the complete gate were not independently tested. No private ROM, vehicle connection, firmware write or calibration change. This review grants no vehicle or calibration approval.
