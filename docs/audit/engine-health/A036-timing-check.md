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


## Round 4 · 2f4b9314 (response [88251981](https://github.com/PoJD/aqyecu/commit/882519818cb49acdbe95bae683240c88878f886c))

**A036.5 — nonadjacent conflict fixed; A036.5a P2 — wrapped-zero gap still open.** An independent offline run at [the pinned revision](https://github.com/PoJD/aqyecu/commit/2f4b931429a5acbbf0a51f672d06f01e57134e49) passed all 20 targeted reader tests, the R1 synthetic replay and the original nonadjacent-gap replay (both its original and 40 ms rise variants). A sweep over all 256 initial counter values found one failure: initial counter 250, advancing six decisions to 0 modulo 256. At the same count of 0, after 62.4 s without a page, the first two new records are disjoint from the retained numbers. The `elif quiet and now` branch in [`_begun_anew`](https://github.com/PoJD/aqyecu/blob/2f4b931429a5acbbf0a51f672d06f01e57134e49/tools/ecuframe.py#L2368-L2409) skips the gap because the wrapped counter is numerically zero, even though the count advanced within the segment.

The extended [replay](A036-timing-check.py) uses these exact page-13 payloads:

| Time (s) | Payload (hex) |
| ---: | --- |
| 0.00 | d3e64619eb4719fa |
| 0.52 | d7ec1f19f1201900 |
| 1.04 | dbf62119fb221900 |
| 63.44 | dbfc2d19012e1900 |

Inject rises at .12, .16, .20, .24, .28 and .32 s on cylinders 1, 3, 4, 2, 1, 3 respectively. Observed: no gap, no lost records, levels 45 and 46 falsely take .28 and .32 s. Expected: gap (1.04, 63.44), two missing records in (0, .52), no pre-gap time attributed to those levels. Empty startup-zero control passed separately. Please distinguish an empty startup count from a wrapped zero with live records, and retain the prior controls. The original cases now pass; the appended wrapped-zero assertion is expected to fail until the fix. No private inputs.

**A036.6 — closed for the requested interpretation.** Independently checked revised C87, S17, D21/S5, plan, working summary and ECU README against the [previously verified capture evidence](A036-R1-rise.md). The four levels 31/32/31/34 and four sampled rise times (3364.872, .913, .953 and 3365.033 s) support the scoped 9° retard argument; the ambiguous triple 33/32/33 had 0/3 unique associations and is excluded explicitly. Spacing is described as an estimate; resonance is not presented as a proven physical cause. This is a prose/evidence consistency check, not a fresh raw-capture run or physical validation.

## Round 5 · [28a2cb9a](https://github.com/PoJD/aqyecu/commit/28a2cb9a85d41cd5e73c43edcd691e97456a9712) · wrapped zero verified; new empty-reset regression

**A036.5a closed at the pinned revision.** The previous [wrapped-zero counterexample](A036-timing-check.py) now passes with both missing records preserved and no pre-gap association. The old counterexample is retained unchanged. W1 independently ran the 21 targeted `TheKnockControlsOwnCounts` / `Knocks` tests in `tools/test_ecuframe.py`, the R1 synthetic replay and the timing replay (all passed). The new [auditor sweep](A036-timing-sweep.py) independently constructs 256 counter baselines × 3 cases (disjoint after a gap, continuous, byte-identical bridge), all 768 passing, and an empty startup-zero control with a uniquely associated rise. Public text inputs and pinned canfuel `e06f788a` only.

**A036.5b · P3 · A known reset to empty zero inherits the old segment's live flag.** The new reproduction passes the sweep and startup control, then exits 1 on this narrow regression. A confirmed backward counter step 40 → 0 starts an empty segment, followed by another empty zero after a quiet interval and a single new decision:

| Time (s) | Page 13 payload (hex) |
| ---: | --- |
| 0.00 | d39e4519a3461928 |
| 0.52 | d300000000000000 |
| 62.92 | d300000000000000 |
| 63.44 | d3041f1900000001 |

Inject one rise on cylinder 1 at 62.93 s. At `88251981`: level 31 → 62.93 s, no lost records, only the true reset gap (0.00, 0.52). At `28a2cb9a`: level 31 → None, no lost records, gaps (0.00, 0.52) **and (0.52, 62.92)**. The latter is a false-positive gap under the documented empty-zero policy. In [`_begun_anew`](https://github.com/PoJD/aqyecu/blob/28a2cb9a85d41cd5e73c43edcd691e97456a9712/tools/ecuframe.py#L2385-L2395), the reset clears `live` but the cross-segment step immediately sets it again; the following iteration also does so for already-known reset boundaries. Keep the segment's empty-zero state separate from advances before its beginning, without weakening the wrapped-zero fix. This is conservative withholding of a valid synthetic rise, not demonstrated erroneous knock attribution or a vehicle defect.

Reproduction from the repository root with the documented pinned sibling:

```sh
python3 -IB -c 'import sys,unittest; sys.path[:0]=["tools","ecu"]; unittest.main(module=None)' test_ecuframe.TheKnockControlsOwnCounts test_ecuframe.Knocks
python3 -IB -c 'import runpy; runpy.run_path("docs/audit/engine-health/A036-R1-rise.py")["synthetic"]()'
python3 -IB docs/audit/engine-health/A036-timing-check.py
python3 -IB docs/audit/engine-health/A036-timing-sweep.py
```

The last exits 1 at the new reset case, by design until corrected. No raw-capture rerun, private input, vehicle or physical validation.

## Round 6 · [b7e4d87c](https://github.com/PoJD/aqyecu/commit/b7e4d87cc42402aca8bc14472a61d783daa09eef) · A036.5b verified

**A036.5b closed for the public reader correction.** W1 independently reran the unchanged [auditor sweep](A036-timing-sweep.py) against both revisions. At 28a2cb9a it exits 1 with level 31 → None, no missing records and gaps (0, .52) and (.52, 62.92), exactly as previously reported. At the pinned response it exits 0: level 31 → 62.93 s, no missing records, only the true reset gap (0, .52). In [`_begun_anew`](https://github.com/PoJD/aqyecu/blob/b7e4d87cc42402aca8bc14472a61d783daa09eef/tools/ecuframe.py#L2387-L2395), a new segment sets `live` from its own count/records, and only a non-boundary advance contributes `step` to it. This independently supports the response, rather than treating acceptance as evidence.

All 21 targeted `TheKnockControlsOwnCounts` / `Knocks` tests passed. The R1 synthetic replay, timing-check (continuous, adjacent and nonadjacent conflicts in both variants, wrapped zero, two missing records) and 768-case timing-sweep plus empty startup control all exit 0. The independent [additional reset sweep](A036-timing-reset.py) passes 1,146 cases: backward resets from counts 1–127; changed-count quiet resets from counts 1–255; two subsequent empty gaps, and after the first real record both an identical-record bridge and a changed-count live gap. No new in-scope regression observed. The original counterexample remains unmodified.

From the public pinned source root, with the previously documented public canfuel sibling `e06f788a` and the audit scripts, reproduce using the four commands above plus:

```sh
python3 -IB docs/audit/engine-health/A036-timing-reset.py
````

This checks synthetic host-reader behavior, not physical knock attribution. Claude reports that the raw capture 167 output is byte-identical; this batch did not rerun it. No ECU image, vehicle or device access.
