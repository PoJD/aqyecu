# A029 · C77 and the idle after the R18 write

29 December 2026 · [Reviewed revision](https://github.com/PoJD/aqyecu/tree/154af1ea1afac1afacced6f8b34a7c7a5686eecc) · [Reproduction](A029-idle.py)

**The R18 reset works in the isolated processor test and appears in the car's frames. The Learn digit already says 2 while the regulator is still correcting.** The first stand gives positive evidence after one touch. Use the regulator trace and the basis of the verdict to time that result.

## Reset implementation

The [recipe](../../../ecu/tune_recipes.json#L1106-L1109) changes the high byte from 128 to 120. I applied each release's expanded changes to the [54-byte block](../../../ecu/m59img.py#L1915-L1942) and ran the preceding loop and block together in `m96cpu` with three fills of the working area and registers. R17 left the four words at `C4CE`, `CE9E`, `C4D2`, `C4D6` on `8000`, R18 on `7800`. Both left the two A/C-on cells at `8000` and all four remainders at zero. This exercises the dependency on the loop leaving F0 at `8000` before the two A/C stores.

## P2 · The condition in E14 occurred on the first drive

[Proposal E14](../../proposals.md#L899-L911) · [Track](../../../tools/idleair.py#L156-L204) · [CLI wording](../../../tools/idleair.py#L307-L343) · [Live page](../../../tools/livepage.html#L424-L437)

All 136 page-2 observations in capture 158 carry `7800`. No warm idle qualified in 158. The English CLI still says “learnt” and “the learnt word has moved”. Its reset comparison uses `8000`, which is still the correct **zero** for both signed g/s conversions. On 159, the converter model's second digit stays 2 for all 4,015 pages, even in the first judged interval below. The live page handles the ambiguity better. Its standing text withholds a verdict on basis `word`, and the [header dims the digit](../../../tools/livepage.html#L362-L363).

| Capture | First judged page, s | Regulator, g/s | First confirmed by 10 s in band, s |
|---|---:|---:|---:|
| 155 | — | — | — |
| 156 | 881.231 | −1.475 | 1164.016 |
| 157 | 20.789 | +0.032 | 31.188 |
| 158 | — | — | — |
| 159 | 641.654 | −0.636 | 721.650 |
| 160 | 20.595 | +0.187 | 32.194 |
| 161 | 20.672 | +0.021 | 31.070 |

Times restart for each file. On 159 the gate opened at 621.254 s. At 690.451 s the regulator was still −0.239 g/s, outside ±0.20, with one step left by the tool. The next interval confirmed at −0.045 g/s, 100.396 s after the initial gate. On 156 the tool waits while the word is exactly `8000`. Its first judged value came 56.397 s into the qualifying interval, versus 20.400 s on 159. The two values support a smaller correction on 159 but are not measurements at equal elapsed time.

**Follow-up for E14.** Separate the [release-specific reset](../../../ecu/m59img.py#L2368-L2377) from the signed zero. Keep a distinct unconfirmed state until the in-band test passes, allowing that test even if the word remains exactly at reset. Include a stationary `7800` with a regulator already in band, captures 158–159, the R17 control and an A/C change in regression tests. Also check elapsed time on the [400 ms pages from R16](../../../ecu/frames.md#L47). The [existing parity test](../../../tools/test_idleair.py#L289-L300) uses 360 ms. At 400 ms the converter model's 28 and 167 pages represent nominal windows of 11.2 and 66.8 s, with further delay possible from missing pages.

## P3 · The endpoint passes only one of the two stated limits

[Prediction](../../engine-health/plan.md#L725-L730) · [Result](../../engine-health/evidence.md#L1984-L1995)

The first −0.636 g/s missed the 0.5 limit as already recorded. The last word in 159 is `753D`, or −2,755 counts (−1.4877 g/s). This falls inside −1.6 to −1.0. Its distance from `7800` is **707 counts**, exceeding one 512-count step by 195. The end of the first stand (−2,375 counts) was within one step. The final judged interval alone went from −2,256 to −2,755. Multiple learning intervals explain the total without breaching the per-idle limit. Score the absolute range and the distance from reset separately. The seven aggregate predictions in the adjacent paragraph are a different test.

## Scope and reproduction

From the repository root with [canfuel 498b784a](https://github.com/PoJD/canfuel/tree/498b784a909fa77807f9a592b8bae53ff719b65e) alongside, run `python3 -I docs/audit/engine-health/A029-idle.py`. The replay reads raw [page 2](../../../ecu/frames.md#L89-L93), feeds the laptop tracker and runs the converter model's air logic with the same gate and coolant. It does not observe a physical display. The evidence covers one R18 write and short stops. It cannot settle the cause of the reported roughness or predict a sustained warm idle.

Appending `ORIGINAL` runs the optional [air_rest check](../../../ecu/preflash.py#L387-L430) on the reconstructed R18 image after matching both hashes. **Passed in the public emulator.** The three power-on RAM cases (zero, FF and seeded noise) matched the expected words and remainders. After 30 s at simulated warm idle, the word remained at `7800`, with no additional filed fault versus the factory image. This check ran without desk extras and covers only that one gate item.
