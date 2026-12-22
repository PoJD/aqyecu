# R6 and C14 · resume here

Snapshot `tel8-r6-20261222` · 1/31 completed · 0 in progress · 0 blocked.

Read [SPEC.md](SPEC.md) before resuming. Run from the repository root.

`python3 -I docs/audit/engine-health/work/scripts/queue.py check`

`python3 -I docs/audit/engine-health/work/scripts/queue.py next`

**Next: I01 · Idle stability with fewer ECU flashes**

Produce a ranked, evidence-linked design review for the AQY M5.9.2 at warm idle. Compare current fuel trim and no change with dynamic global and per-cylinder spark correction analogous to fuel trim, temporary shortening of the lean phase of lambda feedback when one cylinder runs rough, and at least one other independent option. Check actual actuator granularity, signal timing, shared probe delay, cylinder attribution, cause versus effect, loop interactions, knock, emissions, catalyst, misfire detection and fallback to stock behavior. Separate changes needing a new flash from reversible runtime parameter experiments, shadow logging, bounded presets, persistence and rollback. Estimate flashes saved under stated assumptions. Cite source locations, distinguish observed from hypothetical and identify conflicting evidence. Propose the smallest falsifiable offline comparison with baselines, metrics, rejection criteria and unresolved data needs. No live changes, protection bypass or flash instructions. Have V02 reassess proposals against subsequent measured evidence.

First resume: verify the remote P01 result and its counter before starting the next task.

[Task definitions](tasks/queue.json) · [Inputs](MANIFEST.json) · [Findings](findings/INDEX.md) · [Prior work](INVENTORY.md)

| ID | State | Scope | Requires |
|---|---|---|---|
| [P01](results/P01.json) | done | C14 pilot: verify the recording windows | — |
| I01 | ready | Idle stability with fewer ECU flashes | P01 |
| S01 | ready | Account for the change set | P01 |
| S02 | waiting | Identify the release and the installed evidence | S01 |
| S03 | waiting | Reconcile earlier reviews | S01 |
| D01 | ready | Check the telemetry decoder | P01 |
| D02 | waiting | Check capture boundaries and time alignment | D01 |
| D03 | waiting | Check recognition and denominators | D02 |
| C01 | waiting | Reconstruct the C14 sequence | D02 |
| C02 | waiting | Compare C14 on matched windows | C01, D03 |
| C03 | waiting | Challenge the C14 interpretation | C02 |
| R01 | waiting | Check first start and restart | D02, S02 |
| R02 | waiting | Check held B and trim transitions | R01 |
| R03 | waiting | Assess comparability with earlier runs | R02, D03 |
| E01 | waiting | Trace image and calibration differences | S02 |
| E02 | waiting | Review trim arithmetic and limits | E01 |
| E03 | waiting | Review eligibility and reset logic | E02, R02 |
| E04 | waiting | Review retained factors and startup ordering | E01, S03 |
| E05 | waiting | Review CAN recovery and timing | E04 |
| E06 | waiting | Review fuel and lambda interactions | E03 |
| E07 | waiting | Review spark, temperature and protection paths | E01 |
| E08 | waiting | Review front probe and calibration evidence | E05 |
| E09 | waiting | Review offline write and rollback checks | S02, E04 |
| X01 | waiting | Verify converter compatibility | D01, E05 |
| X02 | waiting | Review the brake gesture and trim state | X01, E03 |
| X03 | waiting | Verify display semantics end to end | X01 |
| X04 | waiting | Check live reporting and regression coverage | X02, X03 |
| V01 | waiting | Reconcile recorded evidence | P01, D01, D02, D03, C01, C02, C03, R01, R02, R03 |
| V02 | waiting | Reconcile implementation and interfaces | S01, S02, S03, E01, E02, E03, E04, E05, E06, E07, E08, E09, X01, X02, X03, X04, I01, V01 |
| V03 | waiting | Independent challenge | V01, V02 |
| F01 | waiting | Prepare consolidated review | V03 |
