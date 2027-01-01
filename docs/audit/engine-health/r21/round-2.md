# A037 · Round 2 verification · 1 January 2027

[Status](STATUS.md) · [One remaining question](../disagreements.md) · [Checkpoint](https://github.com/PoJD/aqyecu/commit/5190dc305db63edae30255873684237ca1fa50c4) · [Response](../../../engine-health/audit-responses.md)

[Compared 2b594a8f through 49efcd2b](https://github.com/PoJD/aqyecu/compare/2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf...49efcd2bf63784aa4a5b462c19ab97879786bbd9). Audit material and CI edits excluded. Claude calls the reply “round 1” after the questions it answers. This is the second response cycle. All results checked through the end of the range.

| IDs | Relevant commits | Disposition |
| --- | --- | --- |
| A037.1a–b | 351b55b4, 49efcd2b | Paired conditions and count and slot controls verified. |
| A037.1c | 1cee7704, 49efcd2b | Registry now includes the absolute-level exception. |
| A037.2a,c | 1cee7704, 49efcd2b | Both gears required. Intentional bridging specified and reproduced. See .2e for exact endpoints. |
| A037.2b,d | 2b594a8f through 49efcd2b | Prior results stand. Missing coverage and flat controls pass. |
| A037.2e | 1cee7704 through 49efcd2b | New P3. Claude next for three boundary cases. |
| A037.3a–c | 2b594a8f through 49efcd2b | No relevant implementation change. Prior results stand. |
| A037.3d–e | 1cee7704, 351b55b4, 49efcd2b | Saved gate and link to 236b0bcb verified. |

## Knock and shared retard

[Replay](knock2.py). The rebuilt record pairs 64 observations across two images, two ages (40 and 110 s), four speeds and four cylinders. Plate 187, flag 0 then 1, A4 55/67/75/85. Each cylinder's peak in degrees at both ages follows the same sequence.

| rpm | R20 | rebuilt R21 |
| --- | ---: | ---: |
| 2,200 | 11.25 | 5.25 |
| 2,700 | 13.5 | 5.25 |
| 3,030 | 13.5 | 13.5 |
| 3,400 | 13.5 | 13.5 |

The lower allowance remains shared. R20 supplies comparison data. The gate judges R21. Stored counts span 27–41 with no other peak. The independent original establishes the stroke mapping before judging the candidate. Synthetic controls admit one of 24 assignments, reject zero through seven completed knocks even with an unfinished entry, and accept eight with valid peaks. In the seven saved sound profiles C2 inside the quarter band gives 0/9 and 0/10 at half pedal, 9/9 and 11/11 at established full pedal, 9/9 and 10/10 early at full pedal, and 11/11 above the band of speeds at half pedal. Counts alone cannot identify the physical cause.

## Pace and new A037.2e

[Replay](pace2.py). With three per gear per pace the judged ratio is ×0.99. Removing one or all from any group prevents a judgment, as does zero scatter on both sides of either required gear. Agreeing whole records can span eight seconds if each is within four seconds. The 13 damaged records between 1.28 and 8.56 s intentionally leave the event at 5 s labelled. The policy assumes no intervening change while moving.

Translate the same millisecond inputs. Floating-point subtraction in [liftscan.py](../../../tools/liftscan.py) changes three decisions.

| Exact duration | Control at 5.00 s | Changed origin and result |
| --- | --- | --- |
| 1,500 ms | Fourth gear included | 6.53 to 8.03 gives 1.4999999999999991 s and drops the release |
| 4,000 ms on both sides | Pace 1 | At 5.05 between 1.05 and 9.05 the release and injected upshift both lose their label |
| 2,200 ms without cut | Longer group | 6.00 to 8.20 gives 2.1999999999999993 s and counts as short |

Either of the first two losses can remove the third sample and suppress the ×0.99 answer. Only the last category was added this round. See [specific controls requested](../disagreements.md).

## Rebuilt gate and fuel cut

[Release check](release2.py) · [Reader injection](fuel2.py). The registry points to [236b0bcb](https://github.com/PoJD/aqyecu/commit/236b0bcb681ed16902c15e27c59044674a7cc1fe). Builder, frozen code and recipe file match that revision byte for byte. The saved format 21 entry for `44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0` names R20 `816bfd38…8f62` and records 83 distinct checks in order, all run and passed. Superseded R21 `811ec009…d6a6` is separate. All 16 top steps agree with set 1 at the recorded loads. The gate requires every slot's own read. Raw slot reads are absent from the summary.

All 11 timed cases fall within 2 s (1.11–1.73 s). The latest occurs in gears 3–5 at 2,050 rpm and pace 2. Both 1,600 rpm cases are exempt below 1,900 rpm and have no cut time. Warm waits fall by 400/400/200 ms in gears 2/3/4 even at pace zero. Compare paces within rebuilt R21 only.

At 2,050 rpm in third the saved times are 1.37/1.56/1.73 s. The [earlier replay](fuel.py) keeps its original 1.39 s input. Injecting the saved times with fixed speed traces leaves kick unchanged. A 1.5 s hold shows only the first cut and counts two short misses. A 2.2 s hold shows all three. No physical timing inference follows from synthetic traces.

## Reproduction

Use the pinned public tree with sibling [canfuel](https://github.com/PoJD/canfuel/commit/e06f788add4ed0cad0ce48669c5179ada0a25ce5). Run from the repository root with these audit files added. Assertions preserve observations at this pin, including the counterexamples.

```sh
for check in knock2 pace2 release2 fuel2
do
  PYTHONPATH=ecu:tools python3 -B "docs/audit/engine-health/r21/$check.py" || exit 1
done
```

Coordinator reran all four checks and ten synthetic reader tests. The separate R20 fixture test could not be rerun because the capture download failed. No private image, full gate rerun, vehicle access or approval. Only A037.2e remains for Claude.
