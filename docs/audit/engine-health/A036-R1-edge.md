# A036 · Round 1 · P0016

[Response at 9fbfd4af](https://github.com/PoJD/aqyecu/blob/9fbfd4afcda4387050289c6075fb0b9de18a8a21/docs/engine-health/audit-responses.md#L4744-L4772) · [Gate and public tree checked at f549d0f5](https://github.com/PoJD/aqyecu/tree/f549d0f5838b2ff110189b745afb59e25a7286c4) · [Original findings](A036-belt.md)

**A036.1 · Diagnostic correction verified.** The [reader](../../../tools/faultwords.py#L148-L156) and [plan](../../engine-health/plan.md#L695-L701) separate the discrepancy from its possible causes. Keep the [existing precaution](../../engine-health/plan.md#L134-L137). A minute of normal samples at an eligible speed can prompt investigation. It cannot prove healing was due. With simulated factory returns, the [hook](../../../ecu/m59try.py#L1248-L1275) withheld HEAL for 750 observations at 105°, speed byte 20, `C0F8` bit 1 set, then requested it once the bit cleared. The [filing clock](../../../ecu/m59tel.py#L3691-L3695) resolves six minutes. Use captured transitions for closer timing.

**A036.2 · Bus check implemented, verification remains open.** [Format 20](../../../ecu/preflash.py#L2987-L3032) schedules 16 reads across ±6 half teeth, two speeds, present and healed states, each before and after a retained restart with the crank still. The [new helpers](../../../ecu/preflash.py#L2888-L2931) accepted assembled pages for seeded present/123° and sporadic/105° records. Removing any one part or all page 11 samples failed. The helpers rejected 112 of 120 single-bit changes in page 6 bytes 3–7 across the three parts, including every change to code, state, filing count and stored speed/load.

- All eight escapes changed [part 1 byte 7](../../../ecu/m59tel.py#L749-L758), the duration in RAM byte 4. The comparison covers 12 RAM bytes (0–2 and 7–15). Bytes 3, 5 and 6 never travel. Qualify “byte for byte” and compare duration at transmission if claimed.
- Zero records in all three headers passed with one filing. The only page 11 could arrive 1,080 ms after the final part and still pass. Validate totals and retain timestamps. The gate checks each stage independently. Matching RAM and bus with first filing time changed from `1234` to `1235` hex also passed the restart comparisons. Check invariant fields across stages.
- [R20’s saved verdict](../../../ecu/preflash.json#L5449-L5453) is still format 19. `refusal()` rejects it. The [pointer description](../../../ecu/README.md#L3297-L3300) now distinguishes entries 54 and 56 hex. The matching image’s pointers and completed format 20 run remain unverified here.

**A036.3 · Rule verified.** The [README](../../../ecu/README.md#L3280-L3290) gives the directional limits, mixed sides and variable timing correctly. All 256 values per input passed separately. Twelve 93°/120° pairs then 120° requested late filing on observation 25. The [plan’s two seconds](../../engine-health/plan.md#L693-L694) fits idle only. The previous run reports 4.2 s at 2,600 rpm. Tooth size remains assumed.

**A036.4 · Counts verified.** With the preceding RPM sample under 100 ms old, 165–166 gave 9,474/10,127 at 105° from 500 through 6,000 rpm (93.6%, rounded to 94%). On 167, 244 selected lamp-on frames ended 2,442 ms after the first ≥520 rpm frame, consistent with the startup test. All 12,328 fault pages on 167–168 were empty.

## Offline replay

From the repository root with Z1 fixtures 165–168, 12 unit tests passed and both replays completed.

```sh
python3 -IB tools/test_faultwords.py
python3 -IB ecu/test_m59try.py TheBelt
python3 -IB ecu/test_preflash.py TheImage.test_the_check_is_one_of_the_verdicts
python3 -IB docs/audit/engine-health/A036-belt.py
python3 -IB docs/audit/engine-health/A036-R1-edge.py
```

The [focused replay](A036-R1-edge.py) uses public message objects, synthetic RAM and simulated timestamps. The injected discrepancies test coverage only. No private image, factory filing, actual restart, full gate run or vehicle access.
