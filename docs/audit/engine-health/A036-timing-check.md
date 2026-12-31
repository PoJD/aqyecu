# A036 · Page 13 timing · Resumed check

Checked `c7d47824` and `b3cf19ca` as present at [33211fbe](https://github.com/PoJD/aqyecu/commit/33211fbe63db44231280b60815efe87acd1acb8d) against the [response](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/audit-responses.md#L4789-L4821) and [round 1 cases](A036-R1-rise.md). Round 2 missed a substantive reader change.

## A036.5 · P2 · Boundary fixes verified, conflicting records still open

All 19 targeted tests passed, including the [500 seeded pairing cases](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/tools/test_ecuframe.py#L920-L957). The original synthetic replay now withholds the 0.53 s rise even with the first page removed and the 3.13 s rise after a gap. The 0.90 s control stays assigned. Dropping the 1.56 s page still leaves one record missing in 1.04–2.08 s. The adjacent equal-count conflict now flags 0.52–62.92 s.

[The reader](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/tools/ecuframe.py#L2387-L2406) compares repeated numbers only with the immediately preceding page. [The queue](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/frames.md#L331-L336) shows two records at a time. The [new replay](A036-timing-check.py) starts empty, injects classified rises and simulates a second queue after a 62.4 s gap. The last pre-gap page and the first post-gap page have no common record number. Earlier pages do.

| Page time (s) | Count | Record numbers | Levels |
|---|---:|---|---|
| 0.00 | 0 | — | — |
| 0.52 | 6 | 1, 2 | 31, 32 |
| 1.04 | 6 | 3, 4 | 33, 34 |
| 63.44 | 6 | 1, 2 | 41, 42 |
| 63.96 | 6 | 3, 4 | 43, 44 |
| 64.48 | 6 | 5, 6 | 45, 46 |

The reader reports six records, zero missing and no silence. **It gives levels 45 and 46 the pre-gap rises at 0.16 and 0.17 s.** With synthetic rises spaced 40 ms apart the same two records get 0.20 and 0.24 s. A continuous queue correctly recovers levels 31–36. Compare repeated records across the gap against the retained history or withhold the association. Preserve the two missing pre-gap records and flag the discontinuity. The count across it remains unknown.

## A036.6 · P3 · Formatter verified, interpretation partly corrected

The mixed pair still prints 0.0–1.0 s and 1 of 2. [C87](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/proposals.md#L279-L281) hedges the cause, the [working summary](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/open.md#L136-L141) calls it likely, and [S17 evidence](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/evidence.md#L5505-L5508) labels spacing an estimate from sampled retard and speed. [D21](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/refuted.md#L7045-L7051) and the [plan](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/plan.md#L674-L679) now use 1.25 s for both cylinder 3 bursts, consistent with the earlier 1.246 and 1.249 s bounds.

The [S17 summary](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/open.md#L269-L277) still calls them “false knocks” and claims cycle-to-cycle loudness. D21 and the plan extend one-to-three-cycle spacing to all three runs. The [earlier replay](A036-R1-rise.md) found **zero of three** unique associations for 33/32/33. Limit the timing argument to the four associated rises for 31/32/31/34 and qualify even that spacing as an estimate. Keep resonance a hypothesis in the summary too.

## Reproduce

From the repository root with the public canfuel sibling at `e06f788a`. The first two commands exited 0. The third exited 1 on both versions of the nonadjacent conflict after both controls passed.

```sh
python3 -IB -c 'import sys,unittest; sys.path[:0]=["tools","ecu"]; unittest.main(module=None)' test_ecuframe.TheKnockControlsOwnCounts test_ecuframe.Knocks
python3 -IB -c 'import runpy; runpy.run_path("docs/audit/engine-health/A036-R1-rise.py")["synthetic"]()'
python3 -IB docs/audit/engine-health/A036-timing-check.py
```

Offline host reader and prose only. This check uses the previously published capture results and makes no finding about the physical source of the noise or the installed vehicle.
