# A037.1 · C87 knock decision and retard

Public comparison from `65e545cadb102da3d2f8ce601ca119e3329f5c35` to `d569179d23c838fd09e9314482192c51a879f2f7`. Run `python3 -B docs/audit/engine-health/A037-knock.py` at the target, from the repository root. [Replay](A037-knock.py) uses the frozen v10 and v11 hooks and routines, the public CPU emulator and an independent rule. The v11 routine matches the assembler. The script checks the R21 record keyed by `811ec009…d6a6` against its stated R20 predecessor `816bfd38…8f62`. All 80 format-21 rows say run and passed.

**9,704 paired trials agreed with the flag-based rule.** All slots, both flag states and every A4 byte at the quarter boundary, then all 256 reference bytes at A4 49/50/75/76 with equality, over-limit, saturation and absolute-level controls. Forced counter and ring wrap. Of these synthetic trials, 1,020 changed from relative decision to none and 994 from relative to absolute. These synthetic counts do not estimate incidence.

## A037.1a · P1 · Resolve the full-throttle exception before relying on C87

[Intent](../../ecu/README.md#L1458-L1474) and [D22](../../engine-health/refuted.md#L7305-L7313) exclude full throttle. [The hook](../../ecu/m59try.py#L668-L750) tests slot 3, A4 50–75 inclusive (nominally through 3,039 rpm) and bit 0 of 0x88. For F1=32, F5=40, FA=D296=179, R20 decides a knock. R21 suppresses it with the flag clear, even at A4=75, and retains it with the flag set. There is no independent plate or load condition. The [documented startup delay](../../ecu/README.md#L1660-L1674) can leave that flag clear at full pedal for up to ten seconds during the first 100 s at these speeds with intake air below 50°C. The changelog acknowledges this while also saying full throttle is unchanged. The gate's `hum` forces 110 s.

Separately, [the shared table](../../ecu/m59img.py#L2083-L2110) changes 0xA1F0/1 from 12/14 to 6/6 without a cylinder or throttle selector. This limits deviation from the mean. The 6° estimate assumes the other three stay at zero. The 3,000 rpm row remains 14 even though the decision includes A4=75. At full pedal the saved R21 maxima are 5.25° at 2,200 and 2,700 and 13.5° at 3,400. The README reports 11.25° and 13.5° for R20 at the first two points.

Reconcile the startup exception and shared reduction with the owner's scope. Preserve the full-throttle protection where required. Provide paired desk decisions and per-slot retard at early and established full pedal and around 3,000 rpm, recording actual A4, plate and flag. [The plan](../../engine-health/plan.md#L694-L703) recognizes that a genuine knock could be suppressed. A quiet counter cannot distinguish resonance from knock.

## A037.1b · P2 · Two gate checks can pass without the stated coverage

[Gate predicates](../../ecu/preflash.py#L3262-L3355) on synthetic events with the same stimulus configuration.

- `room` accepts a sole response in **any** of slots 0–3, at 7/7/18 steps across the three speeds. +2 steps fails. It samples every 50 ms and checks the largest two of the four sampled maxima. It neither ties the maximum to the stimulated slot nor excludes intervening peaks.
- `hum` passes with just two comparisons each for slots 3 and 0 per profile, none in 1 or 2. Inverted decisions fail. The other slots are pooled. [Saved evidence](../../ecu/preflash.json#L6922-L6931) gives C2 counts 0/3, 3/3, 8/8 but no support by other slot.

Identify the stimulated decision slot, check all four at each update, and require completed decision pairs and boundary support per slot and profile. Save their counts. These counterexamples concern the predicates only. They do not establish a wrong cylinder or absent events in the original run.

## A037.1c · P3 · Correct the release notes

[Changelog](../../ecu/changelog.md#L120-L134) omits the absolute fallback in the no-count claim. In the example above, changing FA to 180 still decides a knock with the flag clear. The absolute counter advances and the ring records 40/40. Qualify suppression by FA ≤ D296. The frozen 0xFD80 blocks in `ecu/tel9_code.json` are 124 and 173 bytes (+49, printed by the replay), versus +45 claimed.

No original image, full gate rerun, independent raw-capture classification, physical knock diagnosis or vehicle approval.
