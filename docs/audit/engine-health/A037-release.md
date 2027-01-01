# A037.3 · R21 compatibility, C89/C90 and gate identity

Base `65e545cadb102da3d2f8ce601ca119e3329f5c35`, target `d569179d23c838fd09e9314482192c51a879f2f7`. From the target root run `python -B docs/audit/engine-health/A037-release.py` with sibling PoJD/canfuel at `e06f788add4ed0cad0ce48669c5179ada0a25ce5`. [Replay](A037-release.py) exits 0 when the observations including the counterexamples reproduce. Uses synthetic frames and the project's fake port.

## Open findings

- **A037.3a · False verification on one stable release.** In `tools/ecutune.py` (86–99, 281–286, 420–430), unpinned `--expect pace=1` becomes cell 12. On R20 with only `fuel 1 high +1` it exits 0, AS EXPECTED. Pinning R21 returns 1. Neither sends. Validate named expectations against the heard release or require a release for ambiguous names. Preserve ordinary unambiguous checks.
- **A037.3b · Mixed-release acknowledgement.** The preflight release check works. But `ecutune.verdict` (245–263) accepts a reply from a different release. Switching the simulated responder from R21 to R20 at the write boundary, a request for pace +1 returns 0, ACCEPTED for fuel 1 high +1. Require matching releases before accepting an acknowledgement. This is a deliberately inconsistent session, with no evidence of an in-car switch.
- **A037.3c · Cached data reinterpreted.** In one `livepage.State`, a whole R20 record with fuel 1 high +2 followed by a valid R21 status, before another record, shows pace 2 and a +2 fuel step simultaneously at 5,880 rpm/load 140, with lost false. Reverse direction shows high fuel +2 with zero step. Page 9 from R11 survives a change to R21 as [131,127,136,134] instead of [129,127,138,130]. Invalidate release-specific state on a valid transition (`tools/livepage.py` 830–840, 962–963, 1126–1167, 1385). Applies to mixed streams or reused state. Steady R20 and R21 controls agree.
- **A037.3d · Ignition evidence gap.** `ecu/preflash.py:3152–3177` compares the four stored bytes by slot, but tests the ignition read against *any* slot. With expected bytes [0,2,0,0], reads [2,0,0,0] satisfy that predicate despite slot 1 (C3) reading zero. Check the indexed slot and missing reads explicitly. This synthetic predicate test establishes a gap in the gate's evidence only. No wrong real ignition read was observed.

## Verified scope

- Existing release, recipe and frozen-code entries match the base. The R21 recipe points to R20, uses code 11 and keeps idle and set 1. All 10,304 assembled address/byte pairs match the freeze, with the three-byte wrapper call accounted for separately. The registered build commit `495c7f5c` precedes the target by six commits. Gate code and records changed afterward, with no recipe or frozen-code change. Registry SHA `811ec009…d6a6` selects the same recipe, R20 predecessor, format 21 and 80/80 marked run and passed.
- **C90** changes nine of 192 cylinder fuel table bytes, only C4 at 2,000/3,000/4,000 rpm by +3/+3/+1 at loads 36/43/50. **C89** agrees with a separate integer rule in 288 R21 synthetic desk passes and both release models, across speed bytes 146–148, eight loads including 109/110, six cell values and both guard states. A negative C3 cell rounding to zero gets two later steps from 147/110 in R21 and none in R20.

The focused suite passed 35/35 via `PYTHONPATH=tools:ecu python -B -m unittest test_ecutune test_livepage.TheFour test_livepage.TheTuning`.

No private image, rebuilt image hash, full gate rerun, hardware interaction, physical conclusion or vehicle approval.
