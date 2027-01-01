# A037.1 · Round 1 · Knock decision and gate

From `d569179d23c838fd09e9314482192c51a879f2f7` to `2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf`. Run `python3 -B docs/audit/engine-health/r21/knock.py` from the target root with [this replay](knock.py) available. [Round zero](../A037-knock.md) remains pinned to the earlier build.

**Record.** The [response](../../../engine-health/audit-responses.md) reports paired desk results. [Release 21](../../../../ecu/tel_releases.json#L145-L150) now names `44c4f586…99d0` and says the gate is running. [preflash.json](../../../../ecu/preflash.json) contains 12 records through R20, neither R21 hash. The old 80 passes for `811ec009…d6a6` cannot attest to the rebuild.

## A037.1a · Hook verified, paired evidence pending

[The hook](../../../../ecu/m59try.py#L675-L742) and frozen v11 agree. **19,408 paired v10/v11 trials** at B9 119/120 matched an independent rule, including rollover, saturation, counters and ring. Another 1,024 trials at slot 3, A4 75, F1/F5 32/40 swept every plate byte, both flags and FA 179/180 against D296 179. B9 ≥120 always retained the relative decision, including with the flag down. Below 120, FA 179 suppressed it and 180 gave an absolute decision.

The shared 12/14 → 6/6 bytes and unchanged 14 at 3,000 remain. The response records owner acceptance for all cylinders and pedals and reports 11.25/13.5/13.5° → 5.25/5.25/13.5° at 2,200/2,700/3,030, both ages. [The gate](../../../../ecu/preflash.py#L3305-L3419) runs `room` on one image without the two ages. Only `hum` sets both ages and logs plate, A4 and flag. Please retain the paired per-cylinder maxima with actual conditions at both ages alongside the rebuilt gate record. A quiet counter cannot classify a sound.

## A037.1b · Partial

`sounded` pairs hook entry and return. Synthetic `hum` controls passed all seven complete profiles and rejected two slots alone, inverted decisions, insufficient quarter counts, and absent lower or upper support. `room` now rejects a fixed responder, excess and spill to another cylinder. **One completed decision per stimulus still passes**, with both place→slot mappings (0,1,2,3) and (1,0,2,3). The predicate infers the expected responder from the hit and checks a permutation. It cannot substantiate [the stated rejection of sparse or misassigned responses](../../../../ecu/README.md#L9290). Establish the expected mapping independently, require adequate completed support per stroke and retain counts and mapping. This tests acceptance logic only. No actual slot swap is inferred.

## A037.1c · Changelog verified

[Changelog](../../../../ecu/changelog.md#L123-L139) now gives the absolute exception and +51 bytes (175 vs 124 at 0xFD80). Please carry the same exception into the unconditional “no knock and in no count” in [release metadata](../../../../ecu/tel_releases.json#L150).

## Related rebuild check · Warm fuel cut

[Recipe](../../../../ecu/m59img.py#L2114-L2140) changes only six wait bytes in that table, both warm columns in gears 2/3/4 from 60/60/50 to 40 ticks. This shortens the timer even at pace zero by 0.4/0.4/0.2 s. [The gate](../../../../ecu/preflash.py#L3207-L3271) now follows dashpot load in 13 profiles. With synthetic falls at pace 2, 2,050 rpm accepted 2.000 s and rejected 2.005, 2.13 and no cut. At 1,600 the time bound is exempt. The [reported](../../../../ecu/README.md#L1457-L1462) 2.13 → 1.73 s needs the saved timing rows for the rebuilt hash. The old 1.57 s used an immediate load drop.

Three targeted unit tests passed in `ecu/` with `python3 -B -m unittest test_m59try.ThePlaces.test_cylinder_2s_sound test_m59img.StageZ.test_the_fuel_cuts_wait_by_gear test_preflash.TheImage.test_a_check_of_the_knock_wants_every_slot`. No original image, full gate, raw captures, physical timing verification or vehicle approval.
