# A034 · Feasibility of changes beyond idle

30 December 2026 · [Review and evidence](A034-R18.md) · [Capture and model replay](A034-replay.py) · [Project proposals](../../proposals.md)

These are design assessments requested with A034. Only the three numbered findings in the review need verdicts. The maintainer chooses whether to pursue any study. Claude can merge selected work into the existing proposal register, reusing C75, C79, C81, A1, E6, E7, E12 and F15 where they already cover it. D21 and H24 stay closed. None of the following changes a prediction, a road procedure or the release plan.

## Start with the laptop

### Shift points at equal road speed

**A first useful output would be a graph of the force gained or lost on each completed upshift.** Use the saved [torque models](../../../lab/pull-net.json), [curve and network evaluation](../../../lab/pull.py#L132-L183) and [gearing](../../../lab/road.py#L49-L54). The two fits learned from the same 18 captures across 91–134 and held out 136, 137, 140, 144 and 146. Both predate R18. They share data and sources of error.

Take the measured rpm per km/h in the next gear divided by the current one as `q`. At the same road speed, the engine changes from `n` to `n × q`. With equal transmission efficiency, the fractional change in tractive force at full throttle is `q × T(n × q) / T(n) − 1`. A positive value favours the higher gear. The replay scans 4,500–6,350 rpm at 15 °C intake air, then bisects each upward crossing. Values below are rounded.

| Shift | Equal force, curve | Equal force, network | Change at 5,200 rpm, curve / network | Change at 5,800 rpm, curve / network |
|---|---:|---:|---:|---:|
| 2 → 3 | 6,130 rpm | 6,292 rpm | −30.6% / −29.6% | −19.2% / −15.5% |
| 3 → 4 | 5,910 rpm | 5,780 rpm | −16.5% / −15.4% | −3.6% / +0.7% |
| 4 → 5 | 5,798 rpm | 5,565 rpm | −10.3% / −8.9% | +0.04% / +5.8% |

At 5,200 rpm in third, fourth would start near 3,956 rpm. Both models predict a material loss. At 5,800 rpm they disagree even on the sign. **Show an uncertainty band there.** Only [five held-out pulls](../../../lab/README.md#L1457-L1462) reached above 6,000 rpm. The 2 → 3 crossing has particularly weak support. These are steady force estimates. Shift duration, interruption of torque, wind, grade, gear losses, rev limits and transients matter to actual acceleration.

**Test** on unseen recordings with stable gear assignments. Compare predicted and measured acceleration in the two gears over shared speeds and similar conditions. Omit unsupported speeds, show how much coverage remains and withhold a recommendation if the sign changes between fits. Keep the output in the post-drive report. The owner declined a shift light and pop-ups.

### Rev matching and clutch slip

Both analyses need [gear ratios](../../../lab/road.py#L49-L54), time alignment and a reliable speed. In faster acceleration the [road-speed lag](../../../lab/README.md#L1290-L1293) was about 0.2 s. The expected [clutch bit](https://github.com/PoJD/canfuel/blob/498b784a909fa77807f9a592b8bae53ff719b65e/docs/firmware/can-decoding.md#L634-L640) has never asserted here. Estimate the delay from each recording and test a range around it.

- **Downshift review.** Infer stable gears on either side first. At a constant 60 km/h, fourth to third is 2,262 → 2,973 rpm, a 711 rpm difference. Compute target rpm at the speed around re-engagement, then compare the last free engine speed with that target. Give a range across plausible engagement times. Scoring after lock would erase the error. Skip unclear events. Compare with manually labelled clean shifts, including the unblipped cases behind [S14](../../engine-health/evidence.md#L5443-L5456). No automatic throttle action.
- **Slip screening.** Establish normal residuals `rpm − speed × ratio` by gear on stable runs, with a separate calibration for tyre circumference and lag. Look for sustained positive residuals under load that vanish on unloading. Exclude shifts, wheelspin, braking, traction interventions, stale or invalid speed and mismatched wheels. Compare individual [wheel speeds where recorded](https://github.com/PoJD/canfuel/blob/498b784a909fa77807f9a592b8bae53ff719b65e/docs/firmware/can-decoding.md#L114-L128). Check false alarms on healthy runs and recovery of a synthetic slip ramp injected only into a copy of the data. A residual alone cannot diagnose the clutch.

### Comparing releases

- **Virtual road dynamometer.** Build on [road.py](../../../lab/road.py), [pull.py](../../../lab/pull.py) and [slope.py](../../../lab/slope.py). Compare acceleration or time over identical speed windows in the same gear. Match grade, direction, payload, tyres, intake and oil temperatures, wind and learned state. Pair runs by outing, keep an entire outing for validation, and report repeat-to-repeat spread before a release difference. Block a power claim when it is smaller than the within-release scatter. Motored coast-down combines engine and road losses. An independent drag estimate is needed for absolute power.
- **Fuel efficiency.** Compare fuel per unit of estimated delivered work at equal useful power, across rpm and load. Align windows and stratify by temperature, grade and gear. Separate idle, fuel cut and acceleration. Keep the raw counter and any experimental estimate side by side. [A034.2](A034-R18.md) gates interpretation. Reserve absolute brake-specific fuel consumption for calibrated fuel mass and brake work. Discard conclusions that reverse with a plausible change of calibration.
- **Offline map comparison.** Replay the same supported rpm, load, temperature and state samples against the original, the June 2018 remap, R18 defaults and R18 with the verified kept terms. Compare map lookup, air and cylinder corrections, guards and final commands separately. Show a missing image as unavailable. Check same-image replay against telemetry first. Keep private inputs local. A recorded air charge and learned state belong to the run that produced them, so fixed-input differences cannot establish a change in power or combustion.
- **Long-term use.** Derive histograms of time by oil and coolant temperature, load, speed and rpm, plus observed cold starts, warm-up times and loaded minutes before warm-up. Deduplicate overlapping logs, reject gaps and split keys. Validate totals against covered time and count unknown starts separately. Label the result *recorded use* and expose coverage. No ECU hour counter or EEPROM writes. This could feed E6 if selected.

## Questions that need stronger measurement

### Earlier fuel cut only under confirmed braking

**Evaluate the opportunity on recordings first.** The [warm delays](../../../ecu/README.md#L1279-L1294) are 1.2 s in gears 1–3, 1.0 s in fourth and 0.8 s in fifth. [R9](../../../ecu/README.md#L1308-L1323) requires the closed flag and A6 ≤ 22 together. Keep every other enable, speed, temperature, restart and protection condition. The [brake indication](https://github.com/PoJD/canfuel/blob/498b784a909fa77807f9a592b8bae53ff719b65e/docs/firmware/can-decoding.md#L609-L616) is 0x1A0 b1 bit 3. That establishes a recorded signal. Its availability, age and integrity inside the ECU would require separate evidence.

For each confirmed stock cut, find the intersection of continuous valid braking, stable in-gear deceleration and the already qualified delay. Compare shorter waits in replay only. End the estimate at the actual cut, a release or any uncertainty. Sum positive modulo-32,768 increments of 0x480 in the displaced window and divide by 1,000 for nominal mL. Report this as an upper estimate of the recorded command in the window. Net savings require accounting for restart fuel, changed deceleration and A034.2.

Reject shifts, a clutch ambiguity, held pedal, ordinary coasting, wheel slip, ABS or ASR action, speed dropout and stale inputs. Count false triggers against those controls and the 38 held-pedal examples used to check R9. Stop if ordinary coasting or a shift would change, or benefit falls inside measurement error. Earlier cut can change deceleration and reapplication of torque. No change to a delay, a monitor or vehicle behaviour follows from this analysis.

### Crank and cam phase

The original uses G40's level at the G28 gap to identify the half-cycle ([0x0DCD7–0x0DD8E](../../../ecu/README.md#L475-L480)). A level can stay the same as the edge moves. The [emulator](../../../ecu/m59ecu.py#L692-L721) generates the edge at a chosen half-tooth. First establish whether a real, timestamped edge exists with sufficient resolution. Inject known phase shifts and speed ramps into an offline signal model, including dropouts and jitter. Require repeatable tracking against a separately measured reference. If only a level is observable, report synchronisation confidence and withhold any timing trend. This supplies no evidence of a belt fault.

### Relative compression on fuel cut

**Of the exploratory diagnostics, this is the one worth testing first in simulation.** It extends [A1](../../proposals.md#L103-L118). During an established, in-gear, fuel-free interval compare the change in short G28 tooth times on each side of compression TDC. Use G40 for cylinder identity and an independently checked angular reference. Match C3 to C2 and C1 to C4 over the same physical wheel sectors on successive revolutions. Remove overall deceleration and stratify by speed, gear and temperature.

The existing 180° segments cannot separate the two sides of TDC. During fuel cut the [wheel adaptation](../../../ecu/README.md#L2316-L2343) learns in four speed bands and stores raw segment time. Roughness can therefore carry wheel geometry. The [cranking test over CAN](../../proposals.md#L513-L518) already lacked resolution at −3 ± 7 rpm.

**Pass condition.** In synthetic tooth timing, wheel eccentricity, quantisation, changing drag, drivetrain oscillation and a phase error alone must produce no persistent weak cylinder. A planted asymmetric compression loss must identify the right cylinder and reverse when labels are exchanged. Reject mis-synchronised segments, cut entry, fuel return, braking changes and shifts. Check repeatability across independent runs and agreement with mechanical compression or leak-down evidence before interpreting an engine. If tooth timing is unavailable, stop at feasibility. This cannot produce bar, identify a valve or justify a board revision.
