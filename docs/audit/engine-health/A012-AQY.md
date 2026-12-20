# A012 · Fuel balance, WOT4 and the first drive on cyl2860

**20 December 2026 · Independent review for PoJD/aqyecu**

Reviewed [aqyecu 9c0291c](https://github.com/PoJD/aqyecu/tree/9c0291c72e6c0582963569c6e8b80cdaefce192d) and the related interfaces in [canfuel f520c7d](https://github.com/PoJD/canfuel/tree/f520c7daf37495544081db158c31b5ce4691d23a). Evidence spans captures 85–97. All four-number results use **physical cylinders 1, 2, 3, 4**, except where explicitly labeled.

**Recommendation.** Keep the current calibration as the reference for the next warm stop. Capture 97 supports the direction of redistribution. It does not settle whether the engine runs more smoothly. The largest late deficit is on cylinder 2, while cylinder 3 still leads both weak strokes and ECU misfires. Keep WOT spark changes separate. The proposed volatile adjustment and readback are specified in **A012-CAN.md**. This review changes no firmware or settings.

## A012.1 · Compare the same minutes and keep the counters separate

The following windows start at `run.T[1]` of a continuous named warm stop, with the engine oil at least as warm as the project threshold. No pause is stitched to a later stop. Level is the stroke-work estimate relative to the four-cylinder mean. A weak stroke is the project's speed-based event. The ECU column counts positive counter increments on the continuous signal, assigned to the window by time. A DTC is a separate observation.

| Capture and window | Level by cylinder, % | Weak / 1,000, pooled | ECU increments |
|---|---|---:|---|
| 85 first stop, 0–25 min | +8.17 / −10.81 / +0.97 / +1.68 | 4.239 | No 0x6B0 |
| 86 first stop, 0–25 | −1.12 / +1.57 / −0.65 / +0.20 | 2.657 | No 0x6B0 |
| 86 second stop, 0–25 | −1.83 / +1.07 / −3.43 / +4.19 | 3.307 | No 0x6B0 |
| 88, 0–25 | −1.49 / +2.86 / −3.63 / +2.27 | 3.713 | No 0x6B0 |
| 97, 0–25 | +2.54 / −2.77 / +0.66 / −0.43 | 3.356 | 0 / 5 / 9 / 6 |
| 94, 0–20 | −0.99 / −0.37 / −0.92 / +2.28 | 3.043 | 12 / 0 / 11 / 1 |
| 97, 0–20 | +2.33 / −2.13 / +0.63 / −0.84 | 3.473 | 0 / 3 / 9 / 6 |
| 97, full 29.76 | +3.01 / −3.69 / +0.79 / −0.11 | 3.115 | 0 / 5 / 10 / 7 |

- **85 → 86.** In the first 25 minutes, weak events per 1,000 on pair 2/3 fell from 7.07 to 2.16. Pair 1/4 rose from 1.40 to 3.16. At the second stop on 86, pair 2/3 was already back at 4.66. The original improvement is real in its chosen window. Other simultaneous changes on 86 prevent attributing the whole result to fuel.
- **94 → 97.** The common 20 minutes have 97/31,879 versus 111/31,959 weak strokes, yet 24 versus 18 ECU increments. Cylinder 1 accounts for a drop of 12 ECU events while cylinders 2 and 4 together add eight. The ECU counted in 99.90% and 100% of sampled page-0 frames respectively. Comparing all of 97 to the shorter 94 obscures the difference. Neither drive isolates one intervention.
- **97 full stop.** There were 148 weak strokes in 47,517 opportunities, split 37 / 19 / 57 / 35. The ECU logged 22 increments, including 10 on cylinder 3. Its fault page stayed empty. Agreement on which cylinder leads does not make the two detection methods interchangeable.

### The late change on cylinder 2

| Window on 97 | C2 level | C2 mean ECU roughness | C2 weak strokes | C2 ECU increments | Pooled weak / 1,000 |
|---|---:|---:|---:|---:|---:|
| First five minutes | +1.00% | −0.12 | 9 | 2 | 5.977 |
| Minutes 15–20 | −3.93% | +0.35 | 0 | 0 | 1.881 |
| Minutes 20–25 | −5.35% | +0.43 | 4 | 2 | 2.885 |
| Final five minutes | −8.42% | +0.75 | 4 | 0 | 1.881 |

The last two rows overlap by about 15 seconds. Do not add them. The last five minutes contain two ECU increments, on 3 and 4. Cylinder 2's worsening relative contribution is corroborated by the ECU's roughness signal. Its late behavior alone does not establish a lean misfire. The work estimate is relative, so stronger work on another cylinder also moves it.

**The earlier image already drifted.** From minutes 0–5 to 15–20, cylinder 2 moved from +2.83 to −3.37 on 94, a fall of 6.20 points. The same comparison on 97 is +1.00 to −3.93, a fall of 4.93 points. There is no matching final half hour on 94. On 97 the common lambda controller's detrended standard deviation was 0.759% at the start and 0.739% at the end. That signal cannot assign a lambda to cylinder 2. The whole-stop detrended figure (0.733%) and the raw pooled `changecheck` standard deviation (0.86%) use different definitions.

**Next evidence.** Keep the planned gentle `calm1` profile separate from post-pull stops. If the stop reaches 30 uninterrupted minutes, retain 0–5, 15–20, 20–25 and 25–30 separately alongside the fixed 0–25 result. Record the oil temperature, 032, learned state, counting coverage, accessory changes and the driver's own rating. The last five minutes of a short stop should never substitute for minutes 25–30. One gentle drive tests repeatability under that condition. It cannot by itself isolate the effect of prior high load.

## A012.2 · The forecast and the published comparison start from different baselines

[The plan immediately before the analysis](https://github.com/PoJD/aqyecu/blob/b5fae0da82b40d9bbfe20d02cf65d6d721b2dd0d/docs/engine-health/plan.md) fixed a prediction before the result. Refit with all 31 earlier stops and exclude 97 entirely. The six stops on the old bytes are weighted by `min(minutes / 20, 1)`. The historical table also supports a different comparison by capture.

| Quantity | C1 | C2 | C3 | C4 |
|---|---:|---:|---:|---:|
| Six-stop base used by the fit | −1.13 | +1.10 | −2.19 | +2.22 |
| Prediction for 97 | +0.95 | −0.61 | −0.49 | +0.15 |
| 97, continuous stop | +3.01 | −3.69 | +0.79 | −0.11 |
| Observed minus six-stop base | +4.14 | −4.79 | +2.98 | −2.33 |
| Five-capture base in predictions.csv | −1.27 | +2.04 | −2.12 | +1.35 |
| 97, pooled half-minute windows | +2.99 | −3.64 | +0.80 | −0.15 |
| Observed minus five-capture base | +4.26 | −5.68 | +2.92 | −1.50 |

The direction is stable. For cylinder 2 the predicted move was −1.71 points. Against the model's own base the observed move is **−4.79**, about 2.8 times the prediction. The commonly quoted −5.7 uses the other reference. Omitting one earlier capture at a time gives C2 predictions between −0.98 and −0.14. This is a sensitivity check on the model, not an interval for a new drive.

[The project summary](https://github.com/PoJD/aqyecu/blob/9c0291c72e6c0582963569c6e8b80cdaefce192d/docs/engine-health/open.md#L112-L126) cites `changecheck.py check 97`. That invocation selects 96, which has no qualifying warm stop. The published shifts require the explicit five-capture reference below. All four shifts stay below the project's absolute 2.0 threshold. Preserve both the base IDs and the window definition with each prediction.

```sh
python3 tools/changecheck.py check 97 --before 86-88,91,94
```

The forecast of roughly 12% fewer weak strokes averages fitted per-cylinder rates with a half-event regularization and logarithmic averaging. The observed pooled 3.1 versus 3.3 uses different weighting. Preserve the verdict **improvement unconfirmed** and report like-for-like rates before assigning a numerical prediction error.

## A012.3 · Preserve the telemetry version when a recording is renamed

**Reproduced data-quality defect.** [ecuframe.vcds_log](https://github.com/PoJD/aqyecu/blob/9c0291c72e6c0582963569c6e8b80cdaefce192d/tools/ecuframe.py#L575-L607) selects `tel3` by checking the first two filename characters against 92–95. Under that version, the relevant byte does not represent VCDS 003.4 at standing idle. Renaming a file should not change the decoded spark.

With identical bytes from `94_wot4tel3_z1.txt`, default 0.3 s sampling, 1,810–3,050 s inclusive, all three cases produced 10,265 group-003 rows over the file.

| Name or override | Nonblank 003.4 values in the interval | Median |
|---|---:|---:|
| Original name | 0 | — |
| Same file via `copy_wot4tel3_z1.txt` | 4,133 | 12.0° |
| Same alternative name, explicit `tel3=True` | 0 | — |

The published result for canonical 94 is unaffected. The problem also matters for raw recordings and future version changes. `knockscan.read_capture` and `loadaxis` use the same prefix convention. `altfactor.log_date` truncates an ID to two characters, so ID 100 would be looked up as 10. The latter is a prospective issue.

**Requested correction.** Resolve one explicit capture ID and telemetry version across readers. Prefer verified recording metadata, with a compatibility table for canonical older files. If the version is unknown, leave 003.4 unavailable and warn. Cover a renamed 94, a renamed 96, a three-digit ID and an unknown recording. Bind the actual selected four-byte calibration to that same metadata. A file with no confirmed selection cannot be considered a known RAM experiment.

**Scope of the VCDS comparison.** On 96, 003.4 agrees in 95.1% of 1,256 aligned samples versus 83% at other times. 003.2 reaches only 78.7%, with a median difference of one count. The aligned means and spark gain have their own tests. The change to telemetry for captured drives can stand with those qualifications. Keep source and sampling windows visible. The 003.4 result does not validate every 003 field or every absolute sample.

## A012.4 · WOT4 has one measured improvement in fifth gear

Only the 4,800–5,300 rpm band in fifth is compared here. The estimator changes across the series. Use the ECU's classified rises where available. A restored previous value is excluded. Without 0x6B0 the bus estimate is a proxy.

| Capture | Estimator | Seconds | Events | Per 10 s if ≥40 s |
|---|---|---:|---:|---:|
| 85 | Proxy | 94.012 | 3 | 0.319 |
| 86 | Proxy | 8.453 | 3 | — |
| 87 | Proxy | 1.551 | 0 | — |
| 88 | Proxy | 24.238 | 2 | — |
| 91, WOT3 | ECU | 87.278 | 9 | 1.031 |
| 94, WOT4 | ECU | 65.835 | 1 | 0.152 |
| 97, WOT4 | ECU | 0 | — | — |

Across all of 91 the ECU recorded 13 rises, including one restored value. Across 94 it recorded five, including two restored values. All three remaining events on 94 were on cylinder 2. Capture 97 had no classified event in 16 pulls, but added **zero seconds** to this fifth-gear comparison. It cannot confirm the 94 result at that operating point. The raw-rise and bus-proxy reports should never be pooled with classified events.

The observed reduction versus 91 supports the present decision to hold WOT4. A single event in 65.835 s leaves considerable uncertainty. As a sensitivity calculation, at a constant underlying 0.30 event per 10 s the probability of at most one event is `exp(−1.97505) × (1 + 1.97505) ≈ 41%` under a Poisson model. Events within a pull can cluster. There is no basis here to extrapolate to warm ambient conditions or to add spark. WOT changes remain flash-only by owner decision.

## A012.5 · What changed in the binary and what a CAN override must preserve

The two images below were rebuilt offline from the owner's original, SHA-256 `4b7b4682e54b42b218525de32c5785ceea13eb08f4ed27d0e72572b7d330ca8f`. Recipe verification passed for each. The 20 December write was reported with a matching checksum and no readback. The hashes identify rebuilt images.

| Recipe prefix, both ending in `-adv8-swing6-throttle-gate-wot4-tel4` | SHA-256 |
|---|---|
| fuel34b | `12c9196bbf0b5e7d4e771a8ff8cb3902e9404ade8bd7b283f49f96fea3b2f1a5` |
| cyl2860 | `8f975bc14054b18e9020b6d57188d6b90eb2da4441faeca32acf78fbc37d4f33` |

- **Zero ignition-table cell differences** between those two builds. The enabled low rows changed from 128 / 128 / 134 / 134 to **130 / 128 / 136 / 134**. Their mean increased from 131 to 132. C2 stays at 128 while its share relative to the mean moves from −2.29% to −3.03%. That is arithmetic under common correction. It does not measure cylinder AFR.
- **The new per-cylinder lookup is not byte-identical to fuel34b above idle.** The old enabled path cleared the low bit after lookup. The new path retains the interpolated result. At or above 1,480 rpm, 47,232 of 56,064 input pairs match exactly and 8,832 differ by one count at most across the four cylinders. At 5,000 rpm and A6 = 100, C3 and C4 move from 130 to 131. At A6 = 130 both remain 132. These are grid counts, not a fraction of driving time. The 1,040–1,440 rpm transition can differ by three counts including the intended row changes.
- **The reference for a RAM override is today's cyl2860.** Its 1,480 rpm row and above must remain identical for every load. A one-time write to the four output cells will be overwritten by the next lookup. Store the selected calibration separately and return it before start. The proposed host formula passed 524,288 scalar checks. No target RAM allocation or executable patch has been validated.

See **A012-CAN.md** for the proposed pre-start transaction, exact interpolation, status and acceptance tests. The selection must work without clearing faults, must not reset 032 and must lock before the first crank. An implementation needs one initial firmware update.

## A012.6 · Diagnostic history and project split

| Evidence | Decision |
|---|---|
| 86–88 | The 25-minute comparison on 86 reproduces the large initial change. The second stop and 88 bound what can be claimed about repeatability. Capture 87 supplies only about five minutes. Keep the 014 load-gate evaluation separate from changes in combustion. |
| 89–91 | First-frame recordings only. 89 tests the pre-start path, 90 the running path, 91 gives the WOT3 reference. Missing 0x6B1 provides no evidence of an empty fault memory. |
| 92–93 | The deliberate injector-4 test on 92 went from zero records to one and then three. On 93 the initial P0300, P0304 and P1240 were followed by empty memory between 3.03 and 3.19 s, with the clear counter at 1. These codes belong to the documented test. |
| 94–97 | Each capture's confirmed fault-count history was empty. 95 records the pedal input with the engine stopped. It does not itself record the later successful pedal clear, which the owner observed on the display. 96 tests the revised spark field. On 97 the first band was learned at 511.552 s, well before the stop at 1,535.859 s. |

The absence of a code during 97 does not address the unrecorded period before the write. Keep the before/after adaptation and diagnostic observations in the project plan. The latest owner decisions on skipping routine 098 and deferring unrelated communication codes to the next VCDS visit are reflected in the reviewed revision. No change to those decisions is proposed.

The filtered 97 starts after the reported charger interference ended. It cannot identify the electrical cause. A cleaner capture after a wiring change can support an association. It cannot isolate the cause without controlling power, timing and the recorder. Preserve the unfiltered evidence separately.

**Closing A011.** The [project response](https://github.com/PoJD/aqyecu/blob/9c0291c72e6c0582963569c6e8b80cdaefce192d/docs/engine-health/audit-responses.md#L1163-L1492) addressed 1, 2 and 4–6. On 3 the owner chose the combined write. Keep the resulting limitation on attribution. The old review index still shows these points awaiting a reply.

## Reproduction and restart

Use the pinned repositories as siblings and run from the aqyecu root with Python 3. The original image stays private. No serial interface is used. Without the image, omit `--original` to run the capture and prediction sections only. Use complete Git fixtures without numbered transport fragments. A capture number with no matching fixture should stop the run.

```sh
python3 -I /path/to/A012-replay.py --original /private/Beetle_AQY_original.bin
python3 -I /path/to/A012-replay.py 85 86 87 88 > early.log
python3 -I /path/to/A012-replay.py 89 90 91 92 93 > telemetry.log
python3 -I /path/to/A012-replay.py 94 95 96 97 > current.log
python3 tools/changecheck.py check 97 --before 86-88,91,94
```

For the name-dependence test, use a temporary second name for the same bytes and count nonempty fields with the following code from the repository root.

```python
from pathlib import Path
import statistics, sys, tempfile
sys.path.insert(0, "tools")
import ecuframe
src = Path("test/fixtures/94_wot4tel3_z1.txt")
with tempfile.TemporaryDirectory() as folder:
    other = Path(folder) / "copy_wot4tel3_z1.txt"
    other.symlink_to(src.resolve())
    for path, version in [(src, None), (other, None), (other, True)]:
        rows = ecuframe.vcds_log(str(path), tel3=version)["003"]
        points = [float(v[3]) for t, v in rows if 1810 <= t < 3050 and v[3]]
        print(len(points), statistics.median(points) if points else "missing")
```

**Scope.** The replay used the 13 complete captures 85–97, checked against the Git blob IDs. The audit used selected project modules and test inputs. The full historical fixture corpus, unfiltered release archives, physical vehicle, target timing and converter hardware were outside this verification. Keep the audit and its script together. The next session can start with A012.3, the proposed CAN design and commits after the two reviewed revisions. No need to reload past raw captures unless an input or the estimator changes.

**Test accounting.** In `ecu`, `python3 -B -m unittest discover -v` ran 219 tests, 218 passed and the optional stored spark-recipe test skipped because the revision has no `spark_recipes.json`. All 209 selected tool tests below passed after retrieving their inputs. An exploratory wider run had failures and errors with historical files absent from this partial checkout. That run does not establish a repository regression or a full-suite pass.

```sh
cd tools
python3 -B -m unittest -v test_aftercapture test_ecuclear test_ecuframe \
  test_faultwords test_loadaxis test_minutetable test_vcdslabels \
  test_changecheck.SecondFrameTest test_changecheck.NoVcdsLogTest \
  test_knockscan test_knockbus.ByGear \
  test_knockbus.Against020.test_86_the_one_missed_is_at_the_top_of_the_advanced_map \
  test_knockbus.Against020.test_88_every_pull_with_a_retard_and_none_without
```
