# A014 · What happens to cylinders 3, 4 and 2 at warm idle

20 December 2026 · Independent review of [aqyecu 1c28f6a](https://github.com/PoJD/aqyecu/tree/1c28f6af066900afa3cd14780c73aef6e7425363) with [canfuel f520c7d](https://github.com/PoJD/canfuel/tree/f520c7daf37495544081db158c31b5ce4691d23a). All vectors below use **physical cylinder order 1, 2, 3, 4**. All time offsets start at the first timed step of the named stop, run.T[1].

**Recommendation.** Keep A for cylinder 2. If the question is what starts cylinder 3's swell, give B's slot to **F**, the factory split at warm idle. Retain the old B for a later comparison of where to put two fuel steps. F changes the mean and three individual factors. It tests whether the pattern returns. It cannot identify a faulty component. This is a proposal for the maintainer. The existing plan, ECU and vehicle are unchanged.

## A014.1 · The large C3 recovery is absent even without an absolute threshold

A higher baseline could hide a swell from a fixed −15% rule. I therefore also searched every qualifying stop for the **largest rise in relative contribution over 30, 60 or 90 seconds**, starting at any level. The two endpoints are full 30-second averages. Every intermediate window must qualify. This borrows the project's 8-point recovery and 90-second horizon from [swellscan.py](https://github.com/PoJD/aqyecu/blob/1c28f6af066900afa3cd14780c73aef6e7425363/tools/swellscan.py) and drops the absolute starting threshold for this second check only. A recovery alone is a screening flag.

| Capture and stop | Eligible half-minutes | Minimum C3, % | Largest C3 rise, points | Largest C4 rise, points |
|---|---:|---:|---:|---:|
| 65, factory reference | 57 | −22.31 | 18.67 | 4.62 |
| 66, factory reference, first long stop | 52 | −22.70 | 17.52 | 4.67 |
| 85, first | 90 | −3.03 | 3.94 | 3.24 |
| 85, second | 32 | −10.66 | 2.43 | 2.19 |
| 86, first | 63 | −2.14 | 2.73 | 11.53 |
| 86, second | 64 | −5.39 | 3.66 | 3.20 |
| 87 | 10 | −2.79 | 1.50 | 3.02 |
| 88 | 85 | −6.28 | 2.19 | 2.44 |
| 91, tel2 | 18 | −4.66 | 2.01 | 14.43 |
| 94, tel3 | 42 | −3.54 | 3.59 | 7.46 |
| 97, cyl2860 tel4 | 59 | −4.08 | 3.27 | 2.83 |

Replayed raw captures 65, 66 and 85–97. Selected cam-named runs lasting ≥240 seconds, average oil ≥90 °C in each window, A/C flag on in <5% of its samples, no cut in the window. The short second stop of 66 adds 12 qualifying windows with no swell. The second stop on 85 includes exposure that the project's pooled table filters differently. Here every eligible window counts individually.

**Result.** Across nine recent stops, **0/463** half-minutes met −15%, including 0/119 with running high-rate telemetry. The largest C3 rise was 3.94 points. Shifting window boundaries 15 seconds gave at most 4.93, versus 18.83 and 16.39 on the two positive controls. In those controls the troughs that start the largest recovery were at 21:30 and 20:30. This is evidence against an equally large hidden sawtooth in the observed periods. The windows are correlated. These are nine stops, only one on cyl2860. Captures 65 and 66 were selected for a known signal, so they establish detectability, not prevalence.

## A014.2 · C4 has a short, reversible deficit on the earlier fuel split

| Stop | Start times of the compared half-minutes | C4 contribution | C4 after trimming | Mean ECU 202.4 |
|---|---|---:|---:|---:|
| 86 first | 1:30 → 3:00 | −10.24 → +1.29% | −9.89 → +0.67% | unavailable |
| 91 | 2:30 → 3:30 | −9.44 → +4.99% | −9.37 → +4.57% | +1.24 → −0.41 |
| 94 | 10:30 → 11:30 | −3.98 → +3.48% | −3.88 → +3.01% | +0.55 → −0.35 |
| 97 | 13:30 → 15:00 | −1.69 → +1.14% | −1.07 → +1.32% | +0.12 → −0.14 |

On 91 C4 had **zero** project weak strokes in the low half-minute. Its single warm ECU increment came at +184.541 s in the intervening window, with a 202.4 value of 4.230. On 94 the single C4 increment came at +277.946 s, far from its excursion. Removing steps with absolute residual ≥10 rpm, one step before and two after, leaves the large changes intact. With a 15-second shift, the largest C4 rises on 86 first, 91, 94 and 97 were 10.46, 13.21, 9.06 and 3.41 points. The shifted maximum on 86 is at a different episode. The 94 flag is sensitive to window position.

**Implication for the experiment.** C4 can move substantially while its nominal byte is fixed. Retain all four trajectories and the pair comparisons. On 91 C1 and C2 lost 8.46 and 7.34 points while C4 recovered. The four estimates sum to zero. ECU roughness offers a second algorithm on the same crank signal. Neither measurement identifies absolute cylinder pressure. On 94 the purge command rose from 7.5% to 18.4% between the windows, together with a load change. The larger event on 91 predates 0x6B1, and other ramps on 97 lack this large recovery. No case here establishes purge causality, a second valve fault or a migration of C3's swell.

## A014.3 · C3 has isolated losses early, C2 shifts across ordinary cycles

| 97 warm idle | C3 contribution | C3 weak strokes | C3 per 1,000 | ECU C3 | C2 contribution | ECU C2 | Median 202.2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0–10 min | +0.01% | 30 / 4,002 | 7.50 | 8 | −0.43% | 3 | −0.016 |
| 10–20 | +1.26% | 17 / 3,988 | 4.26 | 1 | −3.84% | 0 | +0.305 |
| 20–29:45.37 | +1.11% | 10 / 3,889 | 2.57 | 1 | −6.88% | 2 | +0.543 |

In the same first and second ten minutes on 94, C3 had 23/3,978 and 14/3,991 weak strokes with 7 and 4 increments. On 97 the first ten minutes account for 8 of 10 C3 increments despite a mean contribution near zero. **C2's median moves**, including in the absence of counted events. On 94 and 97 from 0–5 to 15–20 min it moves from −0.47 to +0.29 and from −0.17 to +0.32. On 97, intake temperature averaged 13.8, 35.3 and 41.8 °C in 0–5, 15–20 and 20–25. The final 285.37 seconds reached a mean of 48.2 °C and C2 −8.48%. Intake temperature and time rose together. A restart can remove most of the cool intake range. A flat trace after restart therefore cannot by itself credit A.

**Align the counters to the strokes.** Each of the 22 warm increments on 97 had a same-cylinder weak stroke 120–320 ms earlier, versus 0 in the adjacent 320–520 ms control. On 91 and 94 the first interval covered 8/9 and 23/26 respectively. Across the three stops this covers **24/25 C3 increments**. The interval was chosen after looking at the data. Treat it as a candidate for the next run. Do not equate 57 weak strokes on C3 with ten ECU increments or any stored DTC. On 94 the sampled aggregate 014 signal has 25 rises of 12 against 26 individual increments. Prefer the individual counts for this comparison.

**What moved around weak C3 strokes.** The 97 stop delivers about 46.4 lambda-controller readings/s, 23.2 counter readings/s and roughly 6.65 cylinder evaluations/s. For each weak stroke with seven seconds of context on both sides, subtract the mean of the means 2–5 seconds before and after. Compare 350–50 ms before the stroke against 50–150 ms after. Only available observations enter a window. The averages are descriptive.

| C3 signal | 91 before | 94 before | 97 before | 97 after |
|---|---:|---:|---:|---:|
| Common lambda correction, points | +0.124 | −0.404 | −0.146 | −0.098 |
| Load A6, counts | +0.025 | −0.058 | −0.023 | +0.157 |
| ECU supply, V | — | +0.005 | +0.012 | −0.002 |
| Air, g/s | — | +0.007 | +0.007 | −0.026 |
| Reported spark, degrees | — | — | −0.40 | +2.38 |

The lambda comparison covers 25, 38 and 57 weak C3 strokes. Supply covers 55 before and 42 after on 97. Spark covers 57 and 54. Tel3's idle spark is excluded. On 97 reported spark rose above local baseline after weak strokes of all four cylinders (+2.27 / +2.09 / +2.38 / +1.90°). The time order is consistent with a shared idle response. No repeatable common lambda or voltage drop before C3 emerges. There were 9 and 15 supply excursions under 13 V on 94 and 97, grouped with a three-second gap. No C3 increment fell within two seconds of an onset. A voltage at an injector, its current and individual delivered fuel remain unobserved.

## A014.4 · S29 repeats on two longer stops

| Capture | First rear ≤0.45 V after minute 1 | Rear SD, 1–7 min | Rear SD, 15–20 min | Correlation at 0.56 s, 1–7 → 15–20 min |
|---|---:|---:|---:|---:|
| 91 | 7:20 | 0.024 V | — | 0.10 → — |
| 94 | 7:59 | 0.019 V | 0.252 V | 0.11 → 0.89 |
| 97 | 7:50 | 0.024 V | 0.256 V | 0.19 → 0.90 |

For each rear sample use the front sample closest to 0.56 s earlier, at most 65 ms away. A descriptive search of 0–1 s by 20 ms at 15–20 minutes peaks at **0.52 s on 94 and 0.56 s on 97**. Initial rear variation is small. The late relation on 97 persists to the end. Both heater flags stayed on, both sampled loop states stayed at 3 and the recorded rear integrator was constant within each stop. This transition occurred twice without any C3 swell. It deserves its own timeline. It does not diagnose the catalyst or give an individual cylinder's mixture.

**Other checks.** No recorded faults on 94 or 97. The P0300/P0304/P1240 records on 92–93 belong to the deliberate injector test and follow-up. No learned first wheel band on 96, where C3 still contributed 27/41 cold weak strokes. Capture 89 lacks running telemetry, 90 has no qualifying warm stop, and 95 has no engine run. Outside the 97 long stop, eight counter increments (3 / 0 / 1 / 4) appeared at 1,080–2,315 rpm and A6 28–40 at reporting time. No high-rpm cluster. The project classifies 12 knock events on 91, three on 94, all three on C2, and none on 97. The fifth-gear 4,800–5,300 rpm exposure was 87.3 / 65.8 / 0 seconds. A clean reading on 97 adds no evidence in that cell.

## A014.5 · Use F for a diagnostic comparison if tel5 is validated

| Condition | C1 | C2 | C3 | C4 | Sum | Purpose |
|---|---:|---:|---:|---:|---:|---|
| Base | 130 | 128 | 136 | 134 | 528 | Repeat 97 |
| A | 128 | 130 | 136 | 134 | 528 | C2 level and slope |
| B, deferred | 128 | 128 | 138 | 134 | 528 | Small additional C3 enrichment |
| F, proposed | 130 | 128 | 128 | 130 | 516 | Return the original split at settled idle |

**Verified scope.** The original has mask 0x05 on firing order 1–3–4–2. I compared the actual factor routines from the verified original and the project-built tel5 in memory, using the project's interpreter with the factor branch enabled. All **962/962** combinations of speed input 0–25 (40 rpm units) and load 0–36 agree. On 91, 94 and 97 from ten seconds into the stop all 12,597 / 28,429 / 40,201 A6 observations, paired to nearest bus rpm, were inside that rectangle. These are observed samples. The test with F has yet to take place.

Only **5,678/65,536** combinations agree across the entire input grid. At 800 rpm and A6 37, the original gives 128/128/128/128. F still gives 130/128/128/130. At 1,040 rpm and A6 30, C1 already differs by one count. The current spark, lambda control, load gate and higher-speed maps remain. A full factory reproduction is outside this selector's scope. Since the reviewed revision, [the A013 response](https://github.com/PoJD/aqyecu/blob/282ed6069d951b2d5ee0125d2613f5bc5e1d6af7/docs/engine-health/audit-responses.md#L1704) records changes to pre-start attribution, cam-based scoring and readback. The hardware questions remain open. This review used no adapter or vehicle.

**Why change B.** The mean nominal factor falls from 132 to 129 (−2.27%). Relative to that mean, C3 moves from +3.03% to −0.78%, a change of −3.81 points. Compare measured controller correction, adaptations and load. On the 32-stop fit through 97 the C3 level moves from −1.92 to −10.05% under F and to +1.30% under B. Weak rates move from 3.50 to 13.42 or 2.05 per thousand respectively. Excluding historical original and advance8 rows gives −6.98% under F, now extrapolated. Neither fit predicts swell timing. Eight historical stops of ≥20 minutes on the factory split had median C3 −11.85% and 1,361/89,786 weak strokes. They span different calibrations. F is a larger diagnostic contrast with a real possibility of rougher running.

**Allow separate drives for laptop battery life.** On 97 the log contained malformed and duplicate lines with the charger connected. That observation alone does not establish a CAN bus fault. Use the one-minute charger check in [the current plan](https://github.com/PoJD/aqyecu/blob/282ed6069d951b2d5ee0125d2613f5bc5e1d6af7/docs/engine-health/plan.md#L43-L109) before relying on it. If corruption returns, use battery power for recording and keep the affected interval out of the comparison. Record power source and any changeover times.

- Reserve power for the complete flash, verification and the immediate pre-drive checks first. If the remaining charge is uncertain, recharge before starting the protocol drive. A later drive on the same verified image needs no repeat flash.
- On the first protocol drive, prioritize a complete Base recording through the 25-minute stop. A and F can each follow a comparable drive on a different charge. Warm up on Base. Keep each selection for the stationary restart only, with the owner's explicit approval for that selection. After an ignition cycle, verify the state again.
- Keep one continuous 25-minute stop per condition. Never join two partial stops. Record the preceding drive, key-off time, oil and intake temperatures, adaptation values and power source. Distinguish the first Base stop at the end of a drive from a Base stop after a warm restart.

**Proposed comparison across the captures.**

1. Keep tel4 as the vehicle reference until the outstanding checks in [A013](https://github.com/PoJD/aqyecu/blob/1c28f6af066900afa3cd14780c73aef6e7425363/docs/audit/engine-health/A013-response.md) are resolved. Preserve the existing pre-drive acceptance and reset checks. No change while running. Keep an unambiguous pre-start record and matching host log for each run. Exclude ambiguous status or resets.
2. Keep the order Base → A → F whether the stops fit in one session or span several drives. Aim for 25 minutes each while conditions remain normal. Reserve F for stationary warm idle. Retain the early segment for event timing. Compare 15–20 and 20–25 minutes with matched intake temperature, A6, adaptations and rear-probe state. No overlap means no matched estimate. Keep actual tails separate. End the diagnostic run for abnormal vibration, flashing MIL, a new misfire DTC or sustained escalation. Preserve the evidence.
3. For each stop, report the −15% half-minute criterion and the largest 30–90 s recovery separately. A crossing followed by ≥8 points of recovery is stronger evidence of the old waveform than a static deficit. Verify direction in 202.3. Keep C2 and C4 in view. Around every candidate event retain 120 s either side of raw frames, including both probes, 032, spark, load, air, voltage, purge and individual counts.
4. **If one more stop is available, repeat Base after the same restart history.** For a cleaner replicate compare F and Base after equivalent prior drives, with F selected only for the stationary restart. A negative F result after prolonged idling is inconclusive. A repeatable return under F with disappearance on Base supports sensitivity to fuel distribution on the current calibration. It cannot distinguish an injector driver, mixture distribution or valve sealing.

## Reproduction

From the repository root with sibling canfuel, Python 3.10+ and the fixtures at the pinned revision, run [the replay](A014-replay.py).

```sh
python3 -I docs/audit/engine-health/A014-replay.py
python3 -I docs/audit/engine-health/A014-replay.py --lookup-only --original /private/original.bin
```

The replay checks fixture SHA-256 values against the project manifest. The second command verifies both image hashes and compares the routines offline. No private binary is included. This review changes only the independent audit directory.
