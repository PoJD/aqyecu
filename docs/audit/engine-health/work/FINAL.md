# Independent review draft · tel8 R6 and C14

**Keep the current research baseline.** The logged selections and several cylinder work contrasts reproduce. Neither a benefit from learning nor a case for a new controller is established. The strongest implementation concern is a simulated learning error that survives restart with valid status. Prioritize checking the working sums and the freshness of displayed data before drawing conclusions about trim performance. Its physical frequency is unknown. This draft grants no vehicle approval.

## Scope and pinned inputs

[Manifest](MANIFEST.json) `tel8-r6-20261222` pins aqyecu snapshot 012cae4, recording blobs 97–114, R6 source 6554ea7 and publication registry b94f470. Converter and display 6 sources are 8bb74b2 and 139c174 respectively, distinct from canfuel 1fb8c8f and mfd15 60c6274 snapshots. The [registry digest](results/S02.json) agrees with [A018](../A018-tel8.md). Installed identity remains unknown. Only the review history below uses later context. No results transfer to newer releases or tools.

## Change coverage and exclusions

[S01](results/S01.json) counted 107 distinct paths in 90 commits after A012 through the snapshot. Six exclusions cover contributor guidance, two rendered charts and three screenshots. [V02](results/V02.json) traced all 197 assignments to completed owners. Of 101 assigned paths, 17 have history review, 21 source review, seven table checks, 17 capture checks, 12 model checks, one selected test run and three incidental uses. **23 lack a documented direct check** including 13 tests, eight tools, proposals and the cylinder-share table. See the [path ledger](scripts/V02.py). Overlapping desk cases, missing historical fixtures and uncertain test discovery prevent a suite-wide conclusion.

## Measured evidence by operating regime

[Measurement synthesis](results/V01.json) reconciles 5,499,652 filtered frames in 104–114. All 188,403 comparisons on 57,918 sampled target frames agreed. All 59,264 received statuses were intact, yet 3,903 of 59,253 within-file intervals exceeded 240 ms. Neither the five-second running alarm nor a valid checksum establishes continuity.

| Regime | Observation | Decision limit |
| --- | --- | --- |
| Start and cold idle, 104–106 | [R01](results/R01.json) found 1,555 IMAGE B reports, no observed FALLBACK. 104 and 106 show B before positive rpm. 105 joins running. | Missing intervals, starts and physical recovery remain open. No warm minimum in the learning gate. |
| Held B versus learning, 107–108 | [R02](results/R02.json) found TEMP B in 107. All 11 paired changes in IMAGE 108 fit the expected direction. Four and eight changes by 8 and 25 minutes trail the projected 5–10 and about 20. | C3 at its lower limit spans 938.993 s, with at most 26.558 s continuously supported at ≤240 ms spacing. Preserve the reported ten-minute limit miss with this uncertainty. |
| Warm stationary C14, 109–114 | B, 2−3, 1−4, pairs, F, B. All 24 diary work values reproduce. Minutes 2–10 retain 96/151 half-minutes and 221 weak strokes in 76,651. Against both Bs, 110 C2 rises and C3 falls, 111 C1 rises and C4 falls. F C3 has 26 ECU increments per 3,194 strokes versus 1/3,189 and 0/3,198. | One ordered sequence. No intermediate set matches first B at the same age within 1.5 °C intake. B-to-B C2 shifts −6.58 points. Preserve 110's unresolved original on-axis scores. Separate weak strokes from ECU counts. |
| Diagnostic coverage | Cylinder increments total 152 across captures, 148 held warm, 146 on grids and 87 in common windows. All 101,820 grid gate samples were active. | Strict support covers only 99,179/120,550 reconstructed strokes. The inherited throttle change can affect load, spark and recognition together. |
| Between releases | [R03](results/R03.json) matched 7.5 minutes at B in 101/103/107 under broad conditions. F in 100/113 shows similar C3 deficits across 14 broad pairs. | One main stop per release. No regression or equivalence inference. 108 lacks settled fixed B. |
| Motion, part load and full load | [E07](results/E07.json) reports for 109 at full throttle, 4,800–<5,900 rpm, one classified event in 25.8 s at 20–<30 °C and zero in 18 s at ≥30 °C. Three part-throttle events fall outside that table. | The hot row falls short of 40 s. Even an illustrative constant-rate Poisson upper 95% bound is 1.66 per 10 s versus target 0.3. Clustering, missing temperatures, gear, load and high-speed exposure limit inference. No sustained heat or road conclusion. |

## Implementation evidence and simulation limits

- [E01](results/E01.json) accounts for 6,068 code positions. The predicted 2,746 changes from R3 outside the balance block and possible 23 balance changes are consistent with A018. Image bytes, independent readback and interruption recovery remain unverified. R3 SAVED B depends on retained state.
- [E02](results/E02.json) matched 18,816 integer decisions over 392 learned tuples. [E03](results/E03.json) found that partial sums can survive a pause. The [V03](results/V03.json) challenge reproduced **20/64 synthetic working-sum bit changes producing a changed, retained IMAGE tuple**. This fraction describes designed cases only.
- [E04](results/E04.json) found expected prior or committed settings in 130 simulated restarts. [E05](results/E05.json) tested 192 combined recovery cases separately from A018's 256. In V03 the C3 wrapper could return 130 instead of 138 at 800 rpm before validation. Lost objects led to whole FALLBACK by burst 3, valid objects still allowed 130 then and recovered by burst 8. At 1,480 rpm the wrapper dispatched to the map. FALLBACK uses image maps. Shared models establish neither hardware timing nor delivery.
- [E06](results/E06.json) distinguishes stationary learning eligibility from broader application through the low-speed blend, including possible motion or open loop. Common lambda feedback and adaptation leave actual mixture unknown. [E08](results/E08.json) supports two probe contrasts only. The fitted C2−C3 estimate moves from −1.291 to +0.046 steps excluding 100/113. Individual mixtures, H0/H20 and circuit causes remain unresolved.

## Findings, severity, evidence, impact and action

40 findings · 27 medium, 10 low, 3 info, zero high or critical. Severity concerns the decision impact. Confidence is strongest for recorded arithmetic and conditional model behavior, weakest for causes, incidence and physical consequences. Links give source locations, methods and limits.

| ID | Severity | Evidence | Impact | Follow-up |
| --- | --- | --- | --- | --- |
| [S02.1](results/S02.json) | low | Embedded registry points to R5 parent | Wrong source attribution | Cite both corrected registry and build pin |
| [S03.1](results/S03.json) | medium | 114 running maximum 635 ms vs 111 at 1,276 ms | Evening maximum understated | Separate phase, clock and file |
| [P01.1](results/P01.json) | info | 114 last B 629.754 s, IMAGE from 632.110 s for 449 statuses | Whole file mixes states | Exclude gap and stopped tail |
| [D01.1](results/D01.json) | low | 167 wraps lose 167 ms in framecheck | Joins can shift | Use decoder's 60,001 ms wrap |
| [D01.2](results/D01.json) | info | Seven apparent skips in 3 ms in 112 | Loss count uncertain | Pair counter and elapsed time |
| [D02.1](results/D02.json) | medium | Seven of eight stops lack 900 s history | Prior load confounded | Report covered seconds |
| [D02.2](results/D02.json) | low | Nine expected zero-cut omissions flagged | False registration alerts | Check membership separately |
| [D02.3](results/D02.json) | info | 110–113 lead status by 15–45 ms | Unsupported early labels | Clip leading samples |
| [D03.1](results/D03.json) | medium | 113 weighted rises 62 vs 64 cylinder rises | Two C3 increments missed | Use cylinder cells and flag drops |
| [R01.1](results/R01.json) | medium | 104 pre-start gap 960 ms despite no five-second running alarm | Unobserved intervals remain | Mark breaks and require fresh evidence |
| [R02.1](results/R02.json) | medium | 108 live count opens 5.478 s early | Initial window biased | Require current loop bit |
| [R03.1](results/R03.json) | medium | 15 B triples at 5 °C, none at 3 °C | Release effect unstable | Match age and show thermal sensitivity |
| [C01.1](results/C01.json) | medium | Only 109 has qualifying pre-start statuses | Five labels depend on later joined rule | Limit attribution to observed segments |
| [C01.2](results/C01.json) | medium | Bs span 13.5–19.5 vs 22.5–27 °C with adaptation drift | Carry-over plausible | Keep Bs separate |
| [C01.3](results/C01.json) | low | 7,199 F reports contradict commit order | Wrong contrast | Use 130/128/130/128 in 1/3/4/2 order |
| [C02.1](results/C02.json) | medium | 110 C1 work +0.77/−5.56 points and weak direction reverses | Reference decides sign | Leave direction open |
| [C03.1](results/C03.json) | medium | First B departure 1.67 vs 1.5 steps at ten minutes | Retrospective stability miss | Reconcile original timing and recheck |
| [C03.2](results/C03.json) | medium | Same C4 byte, 12 vs 1 rises per 3,195 strokes | Own-byte cause unproven | Compare cylinder exposures against both Bs |
| [V03.1](results/V03.json) | low | Full-run separation 71.72° with first B alone | Escapes 70° miss but below 75° floor | Report window and both references |
| [I01.1](results/I01.json) | medium | Reported 108 weak rate 4.2 vs 1.6 per thousand on three B stops despite roughness target | Possible burden shift | Score independent work, tails and comfort |
| [E02.1](results/E02.json) | medium | Changed factors survive restart in 20/64 sum trials | Valid status can conceal learning error | Assess sum and counter integrity before accepting a window |
| [E02.2](results/E02.json) | low | Integer and floating decisions diverge both ways | Replay may invent or miss steps | Check quantization and 1,229-count threshold |
| [E03.1](results/E03.json) | medium | Paired live pages use changes 32–287 vs 33–288 for C4/C2 | Can cross dead band | Bind both halves to one window |
| [E03.2](results/E03.json) | low | Live estimator retains 255 counts across a simulated session break | Early apparent completion | Distinguish restart from pause |
| [E06.1](results/E06.json) | medium | Fixed sum 528, applied sums −3 to +1 counts vs B in blend | Fuel neutrality unproven | Include blend in parity checks |
| [E07.1](results/E07.json) | medium | Full-throttle report omits air correction at all speeds, 26.25° vs 20.25° example | Advance overstated | Label components and include air separately |
| [E07.2](results/E07.json) | medium | Zero hot events in 18 s on 109 | Rate target unresolved | Separate loads and exposure bands |
| [E08.1](results/E08.json) | medium | Synthetic six-second change accepted as constant | Mixed calibration possible | Check exact spans before rounding |
| [E09.1](results/E09.json) | medium | Conflicting success and cancellation can yield success | False completion possible | Mark conflicts inconclusive |
| [E09.2](results/E09.json) | low | Internal log lacks expected wrapper verdict | Watcher may wait indefinitely | Test both log endings |
| [X01.1](results/X01.json) | medium | Learn still indicates trim at 980 ms status age | Expired selection appears current | Require independent freshness |
| [X01.2](results/X01.json) | medium | Cached air, probe and fault bytes reappear on partial refresh | Stale fields appear new | Track age by source page |
| [X02.1](results/X02.json) | medium | Gesture gate accepts 1,020 ms status and lacks independent rpm/brake ages | Stopped state or selection uncertain | Test age and presence for each input |
| [X03.1](results/X03.json) | low | Manual logger keeps unknown −100.78 | False extreme adaptation | Normalize both precision variants |
| [X04.1](results/X04.json) | medium | Trim label persists through six seconds of status loss | Progress misleading | Separate eligibility, freshness and counting |
| [X04.2](results/X04.json) | medium | Cached minute values remain after 61 s without inputs | Missing data look current | Expire fields at snapshot |
| [X04.3](results/X04.json) | medium | Synthetic malformed line stops reader while server remains | Silent reporting loss | Count rejected lines and signal failure |
| [X04.4](results/X04.json) | low | Damaged prefix routes and child failure can leave zero exit | Incomplete checks appear complete | Validate page coverage and individual outcomes |
| [X05.1](results/X05.json) | medium | One stale reply with a bad checksum can yield “not taken in”. A different format can interrupt reporting | Verdict unreliable | Verify schema, integrity and freshness first |
| [X05.2](results/X05.json) | medium | Repeated fault count can lack record details | Lost diagnostic history irrecoverable | Flag incomplete records and separate reset intervals |

## Counterevidence, uncertainty and dissent

- **Probe sensitivity.** [C03](results/C03.json) puts both intended responses within 8±2 steps, but 110's off-axis response exceeds two. Common windows give 58.02–61.55° separation. [V03](results/V03.json) gives 71.72°, 66.32° and 60.64° from rounded full runs against first, mean and last B respectively. Only the first escapes the explicit miss. None reaches target. The diary's exact 59° aggregation remains unresolved.
- **Retention and attribution.** [X02](results/X02.json) found the same 129/134/138/127 tuple after the 114 gap as at the end of 108. Three stopped brake-bit runs show no observed change. A separate display account fits FIX and RESTORE, but 5555 identifies B across sources. Neither intervention nor uninterrupted persistence follows. ECU locks remain separate from converter freshness.
- **Historical decisions.** [S03](results/S03.json) tracks 26 A012–A017 items and ten tel6 responses against [disagreements](../disagreements.md). The skipped spark repeat, manual pull coverage, changed cells and owner choice to combine changes (A003.1, A010.1, A011.2–3) leave independent spark effects, fifth-gear exposure, cap and peaks open. Preserve A012's withdrawn routine rating, distinct historical baselines and separation of intentional diagnostics. A013's matched unchanged restart and hardware acceptance remain outstanding.
- **Swell and probe questions.** A014.1–4 responses were accepted while the table remains open. Separate C3 depth from 30–90 s recovery, qualify C4 excursions and purge, distinguish early C3 losses from C2 drift with lag controls, and revisit S29 with both probes, intake and loop state. Capture 100 supplied A014.5's F comparison with B retained. Factory equivalence is idle-limited. A015's accepted contrasts and table guards leave calibration, mixed starts and incomplete-table preservation open.
- **Recovery.** R4 and R5 remain withdrawn. Accepted A016/A017 reproductions and A018's first-pass recovery coexist with earlier unchecked consumption, delayed validation with valid objects and independent working-sum corruption. Silence and interval guards still have the limits above. The tel6 storage and PIC size questions remain open for these pins. The 5.0 size report cannot establish 6.0 margin. Independent authorization was declined. Host intent, ECU authorization, reset identity, diagnostic isolation and clear-message length remain separate concerns.
- **Later context only.** At checkpoint 31200fa0 [latest](../latest.md) separates F15. A019.1–3 remain listed open despite [response acceptance](https://github.com/PoJD/aqyecu/blob/ecc181984b8fcf94fd5b27bc74bc746bd8bc88c5/docs/engine-health/audit-responses.md#L2809). Airflow training coverage, independent free runs and probe/scatter validation belong to that review.

## Unresolved checks and decision boundaries

1. Prioritize retained-window integrity and pre-check exposure separately. RAM ownership, supply loss, watchdog and start races, interrupt stack, timing, bus delivery, FIFO and paired display behavior lack physical confirmation. Close the 23 path gaps beginning with timing, load, thresholds, weak-event context and test discovery. Regress stale inputs and ambiguous verdicts end to end offline.
2. Keep [I01](results/I01.json)'s ranking, reaffirmed by V02. First keep the existing baseline with held B as reference. Next compare existing fuel states and score a shadow veto on risky transfers, then examine common air/load disturbances. Global spark modeling ranks fourth given existing feedback. Defer cylinder spark for uncertain authority and firing alignment, then lean-phase shortening because shared delayed feedback may act on a consequence. No demonstrated gain warrants a new image or changes the owner's learning decision.
3. I01's matched test remains **unscored**. Compare five settled minutes of moving IMAGE 108 with 109 and 114 separately in the first ten minutes, matching age, A6 within one count, intake within 5 °C and idle adaptation within one step without reuse. Exclude ambiguous status, gaps over 240 ms, missing batches, pulls, the tail and unsupported recognition. Report unmatched exposure. Require gains beyond B-to-B variation against both references with independent work, per-cylinder tails, recognized misfire exposure, hunting and fuel. Test veto prediction on held-out B against shifted controls. Sparse matches leave benefit open. Comfort, torque, catalyst performance and emissions remain unverified.

[A018](../A018-tel8.md) was conditional on the specified R6 first controlled write and stationary validation only. Subsequent owner-reported use supplies observations without extending that decision. Draft completion and publication are separate from any maintainer decision. No new write, road, load or operating clearance follows.

## Reproduction commands and result IDs

From the audit checkout with the [SPEC](SPEC.md) layout, pinned siblings and Python 3.10+, check the register and ownership ledger. Expect 40 finding rows and 107 paths including 23 open. From the clean pinned aqyecu root, the last two commands reproduce the common-window analysis and independent challenge. C03 produces 22 lines, with exact counts and 0.01 display tolerance.

```sh
W="$PWD/docs/audit/engine-health/work"
python3 -IB "$W/scripts/queue.py" check
python3 -IB "$W/scripts/queue.py" findings
python3 -IB "$W/scripts/V02.py"
# From the manifest aqyecu root in the same shell
python3 -IB "$W/scripts/C03.py"
python3 -IB "$W/scripts/V03.py"
```

[Results](results/) contain commands, source references and limits for P01, I01, S01–03, D01–03, C01–03, R01–03, E01–09, X01–05 and V01–03. [F01](results/F01.json) consolidates these 31 records without a new vehicle or capture replay.
