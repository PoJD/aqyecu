# A036 · R19 and R20 on capture 166

31 December 2026 · [Reviewed revision 850f945d](https://github.com/PoJD/aqyecu/tree/850f945d3a575bbe5bfe2bdadf2c3db416e64cc4) · [Offline checks](A036-beside.py)

**Both records pass the implemented comparison. Equivalence outside the forecast remains unproven.** The stored C3 changes agree with the forecast within tolerance. The synthetic examples identify weaknesses in the comparison rules. Whether those weaknesses changed the R20 verdict remains unknown.

## What the public records support

The [two records](../../../lab/beside.json) identify the [R19 and R20 ledger hashes](../../../ecu/tel_releases.json#L131-L143). Each uses 47 pieces and no requested tune. Differences are R20 less R19. B6 expects −1.5° ± 0.4° on C3 at full throttle, 5,880 ≤ rpm < 6,600 and load ≥ 117.

| Stored result | Skip 0 | Skip 1 |
|---|---:|---:|
| B6 C3 change and R19 weight | −1.33° / 413 | −1.26° / 626 |
| B3 bands with details / total | 8 / 149 | 8 / 151 |
| B3 initial flags | None | C2 open, 2,400–2,800 rpm |
| Full-load mean absolute error against car, R19 / R20 (A6) | 4.228 / 4.217 | 4.154 / 4.160 |

The rounded summaries support B1, B2 and B4–B6. Both images fail [W2's full-load limit of 4.0](../../../lab/drive.py#L645-L669) in both subsets. W1 and W3–W5 hold. All reset and B5 counts are zero. B1 compares against both R19 runs. For example, [fault 39](../../../lab/beside.json#L268-L289) appeared in one R20 piece on skip 0. The two R19 runs recorded it in zero and three pieces respectively. The stored eight largest absolute differences per subset cannot reconstruct all B3 decisions.

## A036.7 · P2 · Drive seeds do not vary burn scatter

[The comparison](../../../lab/beside.py#L17-L20) attributes the R19 control difference to another draw of burn scatter. [Drive setup](../../../lab/drive.py#L309-L363) passes `still=True`, sets `quiet=True` and later releases only `free`. The [inherited scatter function](../../../ecu/m59loop.py#L273-L287) returns two zeros while quiet. Direct calls on the drive's Car class, 100 per seed for seeds 1–18, yielded **0/1,800 nonzero results**. Changing only the quiet flag yielded **1,800/1,800**.

[Startup meter noise](../../../ecu/m59loop.py#L485-L491) still depends on the seed until drive setup replaces the meter callback. Different initial conditions could produce real differences. The check cannot attribute B2–B4 variation or repeat uncertainty to burn scatter.

**Request.** Document which variation the comparison samples. Count actual perturbations during scored windows, verify controls and test the revised rule on untouched data before claiming equivalence. This finding does not prescribe an all-speed scatter model.

## A036.8 · P2 · B3 switches from matched bins to a pooled mean on repeat

[Initial B3](../../../lab/beside.py#L174-L213) removes forecast burns and weights common 80 rpm bins by R19 counts. [The repeat](../../../lab/beside.py#L247-L301) selects up to three pieces using unadjusted differences, pools a 400 rpm band without the exclusions and rounds each mean to 0.1° before testing.

In a synthetic C2 open band at 2,440 and 2,680 rpm, the baseline has 20 burns at 12° and 60 at 18°. The candidate has 60 at 15° and 20 at 21°. The difference is **+3° in both bins** and B3 flags the band. Six identical repeats average 16.5° on both sides. The verdict becomes PASSED with zero difference. Separately, zero draws, one draw and a nonfinite mean all yield an undefined standard error and `stands=False`. The verdict also accepts a C4 repeat for a C2 flag by count alone.

The [actual flag](../../../lab/beside.json#L993-L1002) was −3.34° with R19 weight 74 and reported error 0.73° against a 2.59° threshold. [All 16 repeats](../../../lab/beside.json#L1616-L1667) identify the right band and contain finite means on pieces 30, 40 and 41. Recomputing from the rounded means gives the following differences and standard errors (SE), all in degrees.

| Draws | R20 less R19 | Implemented SE | Paired SE | Implemented cutoff |
|---|---:|---:|---:|---:|
| First 6 | −1.25000 | 0.55262 | 0.60484 | 2.05786 |
| Last 10 | −0.60000 | 0.46311 | 0.56901 | 1.78932 |
| All 16 | −0.84375 | 0.36638 | 0.41683 | 1.49915 |

Pairing by seed also leaves the repeat unflagged. The [project account](../../../lab/README.md#L1304-L1315) acknowledges revising B3 after seeing the first subset.

**Request.** Repeat the original matched contrast with the same exclusions, retain unrounded paired differences and check band identities and finite sample sizes. Report inadequate evidence separately from equivalence.

## A036.9 · P2 · One shared candidate burn can satisfy B6

[Matching](../../../lab/beside.py#L199-L213) checks 50 burns per run before intersecting speed bins. It returns only the baseline count in shared bins. [B6](../../../lab/beside.py#L234-L243) accepts an in-tolerance value even if that count falls below 50.

In a synthetic C3 case all three runs have 50 qualifying burns. Each R19 run has 50 at 6,000 rpm and 24°. R20 has one there at 22.5° and 49 at 6,120 rpm and 24°. The result is **−1.5°, n = 50, PASSED**. Moving 49 burns in each R19 run to 6,280 rpm gives **−1.5°, n = 1, PASSED**. Both rely on one R20 burn. The saved R19 weights of 413 and 626 leave actual R20 overlap unknown.

**Request.** Keep per-run counts before and after matching, require sufficient shared observations in every run and retain per-bin evidence for all bands. The [burn labels](../../../lab/beside.py#L100-L107) use [sampled model speed and CA90/100](../../../lab/drive.py#L392-L397). Checking the exact [C3 trigger](../../../ecu/m59tune.py#L321-L339) requires the decision-time speed, load and cylinder slot.

## Coverage and reproduction

[Selection](../../../lab/drive.py#L419-L440) excludes 300 s cold or unknown, 510 s standing and 25.27 s in short remainders from 5,065.27 nominal series seconds. The two subsets cover 94 of 141 eligible pieces, or 2,820 s.
| Full-throttle input rows | Skip 0 | Skip 1 | Skip 2 (omitted) |
|---|---:|---:|---:|
| B6 speed range | 2,422 | 1,505 | 1,065 |
| Also load ≥ 117 | 2,422 | 1,369 | 1,065 |

The scored subsets cover 3,791 of 4,856 eligible rows (78.1%). None of the 4,856 rows reaches the [20 °C intake threshold](../../../tools/tunestep.py#L175). The three repeat pieces contain 123 of 458 open-band input rows across 13 skip-1 pieces. These are [reconstructed 10 ms input rows](../../../lab/series.py#L57-L78), including interpolation. Simulated burn distributions cannot be inferred from them.

Run from the repository root with NumPy and the public canfuel sibling.

```sh
python3 -IB lab/test_beside.py TheRule AMomentsChance TheKept
python3 -IB docs/audit/engine-health/A036-beside.py --capture
```

All 13 selected read-only tests passed on Python 3.12.16 with NumPy 2.3.5. The omitted restart test creates temporary files. The audit checks stored summaries, public fixture 166 and synthetic inputs. It does not rebuild images or replay the owner's simulation. The [newest-release test](../../../lab/test_beside.py#L134-L149) checks membership of the latest candidate hash without requiring its predecessor. The comparison is [advisory](../../../lab/README.md#L1274-L1276). The [write check](../../../ecu/flash_m59.py#L350-L355) remains separate. This review used no vehicle or private image and authorizes no write, calibration change or vehicle use.
