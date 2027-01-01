# A037.2 · R21 pace, C91 / S33 / F32

Public offline comparison of `65e545cadb102da3d2f8ce601ca119e3329f5c35` to `d569179d23c838fd09e9314482192c51a879f2f7`. The new reader can describe historical releases. **Do not use its pooled figure alone to decide the planned 10% reduction.**

## Open findings

- **A037.2a · P2 · Which releases decide?** [Plan](../../engine-health/plan.md#L133-L138) and [criterion](../../engine-health/plan.md#L688-L692) specify light lifts in 3rd/4th, 2,000–2,800 rpm, 1.5 s. [Reader](../../../tools/liftscan.py#L194-L221) includes 5th, 1,800 to below 3,200 rpm and holds from 1.2 s. In a synthetic control, 15 lifts in each planned gear per setting give step 1 / 0 = **0.950 ± 0.044** (60). Adding just three 5th-gear lifts per setting at 1,962 rpm for 1.3 s gives **0.635 ± 0.014** (66) through inverse-variance weighting. The printed 0.64 clears the criterion with neither planned gear clearing it. These are the reader's errors. Keep the historical view, report the planned subset and counts separately and state which estimate governs.
- **A037.2b · P2 · Missing road speed and brake.** [The gap test](../../../tools/liftscan.py#L122-L156) checks 0x280 times. [The input](../../../tools/tipinscan.py#L85-L108) carries the last 0x1A0 speed forward. Remove only 0x1A0 from 4.80 through 6.60 s (1.82 s between frames) around a 5 s release. The known brake from 5.25 to 5.45 s disappears. An excluded release enters the light sample as unbraked 4th, **64.4 rpm** kick. Require independent 0x1A0 coverage for speed including lag correction and the brake interval. Withhold the classification on unknown coverage.
- **A037.2c · P3 · Stale or out-of-range pace.** [Paces](../../../tools/liftscan.py#L82-L97) drops invalid records and keeps a change indefinitely for [lifts](../../../tools/liftscan.py#L153-L155) and [upshifts](../../../tools/liftscan.py#L285-L292). A valid 1 at 0.24 s, nine invalid records and a valid 2 at 5.44 s put a lift at 5.00 s under 1. Its actual step is unknown. CRC-valid 3–7 also create distinct labels although the hook applies 2. Bound freshness using full records, mark gaps unknown and flag nonstandard steps. The planned separate captures reduce transition exposure. No claim that normal commands send 3–7.
- **A037.2d · P3 · Report can abort.** [Half](../../../tools/liftscan.py#L183-L191) divides by zero with ten constant-speed releases. [Ratio](../../../tools/liftscan.py#L208-L221) does so with three identical nonzero kicks per side. Return unavailable with counts for undefined estimates and keep the rest of the report.

## Replay and limits

Run from the target root with sibling canfuel (`tools/canlog.py` blob `6ac64b34a3017bab30fd9e9d8db31a710497265a`) and the [audit script](A037-pace.py).

```sh
python -m unittest -v tools/test_liftscan.py
python docs/audit/engine-health/A037-pace.py
```

All five tests passed. R20 fixture 168 (blob `a88a987fcb3dc29cfd736835ecd68c07561bc494`) gave 29 releases, 11 in gear, 15 into clutch, 24 graded upshifts and no pace. Ten lifts met the broad light filter, one the planned subset. Synthetic status plus pages 7/8 distinguished R20 from R21 for all eight raw settings. The public assembled hook matched independent share arithmetic and restored the stack in **4,096/4,096** cases (256 speed bytes × two A/C states × eight steps, stubbed lookups). No private lookup, full ECU run, full 53-capture baseline, R21 road result, causal attribution or vehicle approval.
