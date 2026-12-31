# A036 · Round 1 · Page 13 timing

Checked [9fbfd4af](https://github.com/PoJD/aqyecu/commit/9fbfd4afcda4387050289c6075fb0b9de18a8a21) at [f549d0f5](https://github.com/PoJD/aqyecu/commit/f549d0f5838b2ff110189b745afb59e25a7286c4) against the [original cases](A036-knock.md) and [response](../../engine-health/audit-responses.md#L4773-L4789).

## A036.5 · P2 · Open at capture boundaries

Both original cases pass. Starting at 0.52 s gives levels 32–34 at 1.20, 1.40 and 1.80 s. Dropping the 1.56 s page gives four advances, three records and one missing in 1.04–2.08 s. Only level 31 gets a rise, at 0.25 s.

[The reader](../../../tools/ecuframe.py#L2383-L2407) excludes baseline decisions from matching but admits nearby rises from 50 ms before to 100 ms after the boundary. With C1 levels 31 and 32 and a single rise at 0.53 s, either decision could explain it.

| Page times (s) | Counts | Result |
|---|---|---|
| 0, 0.52, 1.04 | 0, 1, 2 | Neither level gets a rise |
| 0.52, 1.04 | 1, 2 | Level 32 gets 0.53 s |

The 0.52 s page still contains level 31. Removing evidence creates certainty. The same happens after a reported gap from 0 to 3.12 s, with the rise at 3.13 s and count 2 at 3.64 s. Keep possible baseline matches as competitors or withhold ambiguous boundary associations.

An unchanged count can also hide a gap. At 0, 0.52 and 62.92 s the synthetic counts are 0, 2 and 2. The last two pages carry records 1 and 2 with levels 31/32 then 41/42. The reader keeps 31/32 and reports no silence or conflict. Flag discontinuity when repeated numbers carry different data. The number of advances across that gap remains unknown.

## A036.6 · P3 · Formatter verified, interpretation open

[Mixed groups](../../../tools/ecuframe.py#L2427-L2457) now show the count interval and association coverage. The synthetic mixed pair prints 0.0–1.0 s and 1 of 2. On 167, all 39 advances yielded records, 13 associated with rises, down from 19. On 168 the one advance yielded one record matched at 745.648 s.

| 167 count interval (s) | Cylinder | Classified rises | Unique associations |
|---|---|---:|---:|
| 1670.878–1672.124 | 3 | 2 | 0/8 |
| 1679.772–1681.021 | 3 | 2 | 0/14 |
| 3305.618–3306.137 | 2 | 2 | 0/3 |

The C3 intervals span 1.246 and 1.249 s. Use about 1.25 s for the count bounds in [D21](../../engine-health/refuted.md#L7045-L7050) and the [plan](../../engine-health/plan.md#L674-L678). For the C2 triple the classifier accepts rises at 3305.797 and 3305.877 s and calls the 3305.917 s rise a restoration. The separate 31/32/31/34 run has four matches at 3364.872, 3364.913, 3364.953 and 3365.033 s.

The [ECU notes](../../../ecu/README.md#L3212-L3217) now qualify the physical interpretation. [C87](../../proposals.md#L279-L281) still says page 13 identifies a sound, [the summary](../../engine-health/open.md#L136-L139) excludes knock and [S17](../../engine-health/evidence.md#L5505-L5507) describes cycle spacing as measured. Present spacing as an estimate from sampled retard and speed. Keep resonance as a hypothesis. Page 13 establishes order and levels.

## Replay

From the repository root with the usual canfuel sibling and public Z1 fixtures, [the replay](A036-R1-rise.py) exited 0 and all 17 targeted tests passed. The boundary cases print observations. The checks cover host interpretation only, with no private image, vehicle or independent combustion measurement.

```sh
python3 -IB docs/audit/engine-health/A036-R1-rise.py
python3 -IB -c 'import sys, unittest; sys.path[:0] = ["tools","ecu"]; unittest.main(module=None)' test_ecuframe.TheKnockControlsOwnCounts test_ecuframe.Knocks
```
