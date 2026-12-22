# R6 and C14 · resume here

Snapshot `tel8-r6-20261222` · 15/32 completed · 2 in progress · 1 blocked.

Read [SPEC.md](SPEC.md) before resuming. Run from the repository root.

`python3 -I docs/audit/engine-health/work/scripts/queue.py check`

`python3 -I docs/audit/engine-health/work/scripts/queue.py next`

**In progress · R03 · Assess comparability with earlier runs** · started 2026-12-22 15:59:44 CET

**In progress · E03 · Review eligibility and reset logic** · started 2026-12-22 16:03:24 CET

**Next: E07 · Review spark, temperature and protection paths**

Map active spark and intake temperature changes, interpolation edges, knock evidence and remaining safeguards. Identify unsupported load or temperature claims.

**E04 blocked** · Obtain an authorized, independently verified offline review of E04 acceptance criteria before resuming dependent work.

[Task definitions](tasks/queue.json) · [Inputs](MANIFEST.json) · [Findings](findings/INDEX.md) · [Prior work](INVENTORY.md)

| ID | State | Scope | Requires |
|---|---|---|---|
| [P01](results/P01.json) | done | C14 pilot: verify the recording windows | — |
| [I01](results/I01.json) | done | Idle stability with fewer ECU flashes | P01 |
| [S01](results/S01.json) | done | Account for the change set | P01 |
| [S02](results/S02.json) | done | Identify the release and the installed evidence | S01 |
| [S03](results/S03.json) | done | Reconcile earlier reviews | S01 |
| [D01](results/D01.json) | done | Check the telemetry decoder | P01 |
| [D02](results/D02.json) | done | Check capture boundaries and time alignment | D01 |
| [D03](results/D03.json) | done | Check recognition and denominators | D02 |
| [C01](results/C01.json) | done | Reconstruct the C14 sequence | D02 |
| [C02](results/C02.json) | done | Compare C14 on matched windows | C01, D03 |
| [C03](results/C03.json) | done | Challenge the C14 interpretation | C02 |
| [R01](results/R01.json) | done | Check first start and restart | D02, S02 |
| [R02](results/R02.json) | done | Check held B and trim transitions | R01 |
| R03 | **in progress** | Assess comparability with earlier runs | R02, D03 |
| [E01](results/E01.json) | done | Trace image and calibration differences | S02 |
| [E02](results/E02.json) | done | Review trim arithmetic and limits | E01 |
| E03 | **in progress** | Review eligibility and reset logic | E02, R02 |
| [E04](results/E04.json) | blocked | Review retained factors and startup ordering | E01, S03 |
| E05 | waiting | Review CAN recovery and timing | E04 |
| E06 | waiting | Review fuel and lambda interactions | E03 |
| E07 | ready | Review spark, temperature and protection paths | E01 |
| E08 | waiting | Review front probe and calibration evidence | E05 |
| E09 | waiting | Review offline write and rollback checks | S02, E04 |
| X01 | waiting | Verify converter compatibility | D01, E05 |
| X02 | waiting | Review the brake gesture and trim state | X01, E03 |
| X03 | waiting | Verify display semantics end to end | X01 |
| X04 | waiting | Check live reporting and regression coverage | X02, X03 |
| X05 | waiting | Review host confirmation and diagnostic evidence | S01, E05 |
| V01 | waiting | Reconcile recorded evidence | P01, D01, D02, D03, C01, C02, C03, R01, R02, R03 |
| V02 | waiting | Reconcile implementation and interfaces | S01, S02, S03, E01, E02, E03, E04, E05, E06, E07, E08, E09, X01, X02, X03, X04, X05, I01, V01 |
| V03 | waiting | Independent challenge | V01, V02 |
| F01 | waiting | Prepare consolidated review | V03 |
