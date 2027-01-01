# A037.3 · Round one · R21 compatibility and rebuild identity

Compared `d569179d23c838fd09e9314482192c51a879f2f7` with `2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf`. Tool changes in `b34ac845`, gate and rebuild in `236b0bcb`. [Original observations](../A037-release.md) and [original replay](../A037-release.py) remain pinned to the first build.

## Findings

The [response](../../../engine-health/audit-responses.md) accepts all four. Independent results from [release.py](release.py) follow.

- **A037.3a verified.** In `ecutune.session`, unpinned `pace=1` on R20 fuel 1 high +1 now returns 1, as does a mismatched pin. Pinned R20 fuel, unpinned R21 pace and a shared name on R20 return 0. No sends.
- **A037.3b verified.** A synthetic responder switching between R20 and R21 in either direction at the send boundary produces ODD and exit 1. Both stable controls succeed. Five spare or out-of-range requests still send nothing.
- **A037.3c verified.** In one live state per case, R20 ↔ R21 and R11 → R21 discard the record, first half and page 9 on a valid change. Same-release and corrupt statuses preserve them. The recipe supplies [129,127,138,130], an isolated page 8 yields no record, and a fresh pair restores the correct pace or fuel step at 5,880 rpm and load 140.
- **A037.3d predicate verified, image evidence pending.** `preflash.top` now calls `read_as` after the stored-byte comparison. Of 625 patterns combining missing, empty, zero, two and mixed reads for each slot, only the four singletons matching [0,2,0,0] pass. The response reports 16 points on the image. No matching saved run is available at this pin.
- **A037.3e new, open · stale build commit.** `ecu/tel_releases.json:147–148` associates SHA-256 `44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0` with `495c7f5c`. The register is meant to identify the build commit (`ecu/README.md:6156`). That commit's recipe and freeze files are identical to the first build's at `d569179d`. They lack the new cut waits and differ from the current code 11 at 148 shared addresses, with two more addresses in the new freeze. **Which commit reproduces the rebuild?** Please correct the register and publish the completed verdict keyed to this SHA with R20 as predecessor, including the slot and cut checks. The revised public inputs first appear at `236b0bcb`.

## Regression scope

The response and registry describe a gate in progress. At this pin `ecu/preflash.json` has no verdict for the rebuilt SHA or its recipe. The earlier 80/80 belongs to `811ec009…d6a6` only. All 10,306 current assembled address/byte pairs match the freeze, plus the separate three-byte wrapper call. Earlier registries, idle and set 1 are unchanged. C89 passes the original 288 synthetic desk cases and both arithmetic models. C90 changes the same nine of 192 bytes.

**Fuel-cut timing.** Six warm wait bytes at AE01–02, AE06–07 and AE0B–0C now select 40 counts. This shortens the nominal wait even at pace zero by 0.4 s in gears 2 and 3 and 0.2 s in 4. The dashpot routine models load with `LET_GO = (11, 37)`. Eleven of 13 cases enforce the two-second deadline across gears 2–5. Both 1,600 rpm cases are exempt. Injecting synthetic falls and times into the actual gate accepts 1.73 and 2.000 s and rejects 2.001, 2.13 and missing cuts. This tests the decision only. The reported change from 2.13 to 1.73 s and the recording-based fit remain unverified here.

## Replay

Run from the target root with sibling PoJD/canfuel at `e06f788add4ed0cad0ce48669c5179ada0a25ce5` and the audit script available. The optional directory enables the build comparison. The run here used both public JSON files fetched at the registered commit. Exit 0 means these observations reproduced, including the missing verdict. The focused suite passed 40/40.

```sh
prior=$(mktemp -d)
for name in tune_recipes tel9_code; do
  git show "495c7f5c33d31b18b10380dace504193f1462ad2:ecu/$name.json" > "$prior/$name.json"
done
python -B docs/audit/engine-health/r21/release.py "$prior"
PYTHONPATH=tools:ecu python -B -m unittest test_ecutune test_livepage.TheFour test_livepage.TheTuning \
  test_preflash.TheImage.test_a_slot_reads_its_own_byte test_m59img.StageZ.test_the_fuel_cuts_wait_by_gear
```

Public inputs and fake port only. No private image, recording, full gate rerun, vehicle action or approval.
