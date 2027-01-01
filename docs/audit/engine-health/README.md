# Independent engine health reviews

[On-demand reviews and follow-up checks](AGENTS.md) · [A037 status](r21/STATUS.md)

[R6 and C14 consolidated draft](work/FINAL.md) · [R6 checkpoints](work/STATUS.md) · [A020 · R6 to R13](A020-R13.md) · [Checkpoints](r13/STATUS.md) · [R6 workflow](work/SPEC.md)

Start with [the latest review](latest.md). Each numbered report names the
revision checked. Read later changes before applying any finding. Review
scripts run from the repository root and should only read project data.

Codex maintains this directory. Claude owns the investigation and checks
findings independently. Keep replies outside this directory. Cite the review
ID and finding, the evidence and the decision (accepted, disputed or open)
in the relevant project notes or commit. The maintainer decides changes to
the experiment. A review alone never authorizes a change to the car.

## Publication scope

Codex and its delegated audit agents may publish audit checkpoints, scripts,
workflow updates and verified reviews directly to `main` without asking
the maintainer for confirmation. This standing permission applies only
to files under `docs/audit/engine-health/`. Never include changes outside
that directory in an audit push, including either side of a move. Leave
unrelated work untouched. This permission covers no other repository.

For a numbered review include the reviewed revision, evidence and any
reproduction script. Update the history, [latest review](latest.md) and
[open questions](disagreements.md) together with the report.

## History

- [A001](A001-fuel134b.md) · 2026-12-15 · Interpreting the fuel134b comparison
- [A002](A002-drive80.md) · 2026-12-15 · Drive 80 and the repeat at 138
- [A003](A003-spark.md) · 2026-12-15 · Spark and lambda test order
- [A004](A004-lambda.md) · 2026-12-15 · Interpreting the lambda estimates
- [A005](A005-drive81.md) · 2026-12-16 · Drive 81, recognition coverage and phase windows
- [A006](A006-lambda.md) · 2026-12-16 · Preceding dose, lambda control and cylinder balance
- [A007](A007-response.md) · 2026-12-16 · Reply to A006, matched stops and the scope of loop1
- [A008](A008-loop1-swing.md) · 2026-12-16 · loop1, the lambda decision, cylinder 2 and the throttle model
- [A009](A009-alt1-throttle-swing.md) · 2026-12-16 · alt1, the throttle fit, the 6 / 20 test and the combined decision
- [A010](A010-alt2-alt3.md) · 2026-12-17 · alt2 and alt3 before the write, pull coverage and the two stops on 84
- [A011](A011-image85-plan.md) · 2026-12-17 · Drive 85, cylinder identification, the fuel split, the gate and the spark forecast
- [A012](A012-AQY.md) · 2026-12-20 · Captures 85–97, the per-cylinder lookup and WOT4 · [CAN proposal](A012-CAN.md) · [Replay](A012-replay.py)
- [A013](A013-response.md) · 2026-12-20 · A012 response, tel5 lookup and A/B evidence · [Replay](A013-replay.py)
- [A014](A014-swell.md) · 2026-12-20 · C3 recoveries, transient C4 deficit, C2 drift and the factory idle comparison · [Replay](A014-replay.py)
- [tel6 implementation brief](AQY-tel6-CylConfig.md) · 2026-12-20 · Saved cylinder factors and the CylConfig display, following A012
- [A015](A015-probe.md) · 2026-12-21 · Front probe limits, tel6 restarts and calibration writes · [Replay](A015-replay.py)
- [A016](A016-tel8.md) · 2026-12-21 · tel8 release 4 before flashing, word alignment, retained factors and CAN handling · [Replay](A016-replay.py)
- [A017](A017-tel8.md) · 2026-12-21 · tel8 release 5, CAN recovery, missing status and probe calibration intervals · [Replay](A017-replay.py)
- [A018](A018-tel8.md) · 2026-12-21 · Conditional GO for the first controlled write and stationary validation of tel8 release 6 · [Replay](A018-replay.py)
- [A019](A019-F15.md) · 2026-12-27 · F15 neural models and independent validation · [Score checks](A019-replay.py)
- [A020](A020-R13.md) · 2026-12-27 · R6 to R13, idle interventions and cold load coverage · [Evidence](r13/STATUS.md)
- [A021](A021.md) · 2026-12-27 · A020 follow-up, cool-air decisions, CylConfig and the open.md split · [Replay](A021-replay.py)
- [A022](A022-R13.md) · 2026-12-27 · Release 13 idle diagnosis and trim boundaries · [Replay](A022-replay.py) · [Emulator checks](A022-R13.md#reproduction-and-limits)
- [A023](A023-R14.md) · 2026-12-27 · Release 14 before the first write, trim, fault snapshots and spark boundaries · [Replay](A023-replay.py)
- [A024](A024-R14.md) · 2026-12-27 · R14 rebuild and live fault association · [Replay](A024-replay.py)
- [A025](A025-R14.md) · 2026-12-27 · R14 live diagnostics, missing fault parts and age of tuning data · [Replay](A025-replay.py)
- [A026](A026-R14.md) · 2026-12-27 · R14 fault pairing, running timeouts and stale data across restarts · [Replay](A026-replay.py)
- [A027](A027-R16.md) · 2026-12-28 · R16 before the write, spark guard, upshift checks and converter compatibility · [Replay](A027-replay.py)
- [A028](A028-R17.md) · 2026-12-29 · R17 before the write, ignition on falling load, guard persistence, timing and map coverage · [Replay](A028-replay.py)
- [A028 follow-up](A028-response.md) · 2026-12-29 · R17 response and timing on both sets · [Replay](A028-sets.py)
- [A029](A029-R18.md) · 2026-12-29 · R18 after the write, D21 and A028 follow-up · [Drives](A029-drives.md) · [Spark](A029-spark.md) · [Idle](A029-idle.md) · [Rebuild and timing](A029-replay.py) · [First key](A029-firstlook.py)
- [A030](A030-R18.md) · 2026-12-29 · A029 response, R18 correction boundaries and reader checks · [Load](A030-load.py) · [Speed](A030-speed.py) · [Readers](A030-replay.py) · [Idle](A030-idle.py)
- [A031](A031-R18.md) · 2026-12-29 · A030 response, missed pedal touch, exposure totals and ignition timing · [Idle](A031-idle.py) · [Exposure](A031-exposure.py) · [Speed](A031-speed.py) · [Readers](A031-replay.py)
- [A032](A032-R18.md) · 2026-12-29 · A031 response, 70 idle histories and front probe sampling · [Census](A032-census.py) · [Idle](A032-idle.py) · [A/C](A032-ac.py) · [Probe](A032-probe.py)
- [A033](A033-R18.md) · 2026-12-29 · A032 response, legacy A/C interruptions and time windows on 138 and 144 · [Idle](A033-ac.py) · [Windows](A033-windows.py) · [Closed at 1838d880](../../engine-health/audit-responses.md#L4573-L4580)
- [A034](A034-R18.md) · 2026-12-30 · R18 beyond idle, the live knock count, the fuel counter and C81 · [Replay](A034-replay.py) · [Desk check](A034-desk.py) · [Feasibility study](A034-studies.md) · [A034 response verified at 4e25de99](A035-R19.md)
- [A035](A035-R19.md) · 2026-12-30 · R19 build 3, paired knock comparison and repeated fuel cut · [Readers and road evidence](A035-readers.md) · [Image](A035-image.py) · [Counters](A035-counts.py) · [Teeth](A035-teeth.py) · [Live](A035-live.py) · [Road](A035-road.py) · [A035 follow-up on the same build](A035-followup.md)
- [A036](A036-R20.md) · 2026-12-31 · R20 and paired evidence · [C85 · P0016](A036-belt.md) · [C88 · knock telemetry](A036-knock.md) · [R19 vs R20 · paired evidence](A036-beside.md) · [Response status](r20/STATUS.md) · [Timing follow-up](A036-timing-check.md) · [Timing sweep](A036-timing-sweep.py) · [Comparison follow-up](A036-comparison-check.md) · [Reset controls](A036-timing-reset.py) · [Second-third ledger check](A036-second-third.py) · [First-third ledger check](A036-first-third.py) · [Wording follow-up](A036-comparison-check.md#round-8--76b02337--release-comparison-wording-verified-named-repeat-pending) · [Saved named-repeat replay](A036-named-repeat.py) · **[Final verification (all audit IDs closed; comparison NOT PASSED)](r20/STATUS.md)**
- [A037](A037-R21.md) · [Round 2](r21/round-2.md) · [Round 1](r21/round-1.md) · 2027-01-01 · Release 21 · [Status](r21/STATUS.md) · [C87](A037-knock.md) · [Pace](A037-pace.md) · [Compatibility](A037-release.md) · [Questions](disagreements.md)
