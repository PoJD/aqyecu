# A037.2 · round 1 · Pace and cut timing

[Round 0](../A037-pace.md) at `d569179d23c838fd09e9314482192c51a879f2f7` → [source](https://github.com/PoJD/aqyecu/commit/2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf) `2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf`. [Progress](STATUS.md). The [response](../../../engine-health/audit-responses.md#L4965-L4982) accepts all four. Public offline checks follow.

- **A037.2a · P2 · partly verified.** [The reader](../../../../tools/liftscan.py#L301-L311) now judges the planned sample at **0.950 ± 0.044** (60), with **0.635 ± 0.014** (66) for context. RPM and hold boundaries pass. [The plan](../../../engine-health/plan.md#L691-L694) says fewer than three a gear at either pace gives no answer. [The ratio](../../../../tools/liftscan.py#L237-L252) skips just that gear. With 2 / 3 lifts in 3rd / 4th at step 1 against 3 / 3 at 0, the judged line says **×0.75** (6). Adding one lift in 3rd gives **×0.99** (12), reversing the 10% decision. Does either qualifying gear suffice? Please align the plan, output and sparse-sample test, withholding judgment if both are required.
- **A037.2b · verified.** [The 0x1A0 check](../../../../tools/liftscan.py#L144-L148) rejects the original 1.82 s hole, complete loss and missing coverage at either edge including speed lag. The full braked control stays excluded. This checks the 0.12 s tolerance. Shorter losses can still hide events. The reported 53-capture totals were not independently replayed.
- **A037.2c · P3 · partly verified.** The original stale case, a step transition, raw 3–7 and R20 all return unknown for the lift and injected upshift. [Filtering before lookup](../../../../tools/liftscan.py#L99-L114) drops invalid records. Matching whole step-1 records at 1.28 and 8.56 s, with 13 invalid records between, label both events at 5 s as **1**. This meets four seconds each side but conflicts with the unqualified gap claim. Is interpolation across that loss intended? Please document and test the permitted gap or withhold the label. This synthetic case establishes no actual command change.
- **A037.2d · verified.** Ten constant-speed lifts and two triples of equal nonzero kicks return unavailable. The report retains counts and completes.

## Related fuel-cut change · evidence pending

[The recipe](../../../../ecu/tune_recipes.json#L1339-L1352) resolves to six warm-column changes at AE01–02, AE06–07 and AE0B–0C. The waits shorten by 0.4 / 0.4 / 0.2 s in 2nd / 3rd / 4th at **all** paces including 0. [The gate](../../../../ecu/preflash.py#L3207-L3274) replaces immediate load 14 with 11 + 37 times the capped cell fraction. Of 13 runs, 11 enforce the 2 s limit. Injecting only the cut time into synthetic traces at 2,050 rpm, 3rd, pace 2 accepts 1.73 and 2.000 s and rejects 2.001, 2.13 and missing.

The old gate saved 1.57 s at 2,500 rpm, pace 2. [The new 2.13 → 1.73 s claim](../../../../ecu/README.md#L1457-L1460) is consistent with the wait delta. The rebuilt [R21 hash](../../../../ecu/tel_releases.json#L145-L150) is absent from [preflash.json](../../../../ecu/preflash.json) at this pin. Check the matching dashpot rows when published. No independent engine timing, private inputs, vehicle test or approval.

## Replay

From the target root with [round 0's sibling and fixture](../A037-pace.md#replay-and-limits), run [the new replay](pace-r1.py) alongside the unchanged original.

```sh
PYTHONPATH=tools:ecu python3 -B -m unittest test_liftscan test_m59img.StageZ.test_the_fuel_cuts_wait_by_gear
PYTHONPATH=tools:ecu python3 -B docs/audit/engine-health/r21/pace-r1.py
```

The original replay reproduced all four counterexamples against the base. At the target, 10 tests passed. The public hook with stub lookups passed 4,096 cases. Fixture 168 retained 29 releases, 11 in gear, 15 into clutch, 24 graded upshifts, ten light and one planned, all pace unknown.
