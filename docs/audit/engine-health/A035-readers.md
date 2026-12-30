# A035 · Reader checks, timing and road evidence

30 December 2026 · [Review, revision and A035.1–4](A035-R19.md) · [Disposition list](disagreements.md)

The findings below apply to the code at `4e25de99`. Captures 105, 162 and 164 predate R19. Page 11 and 12 checks use simulated or constructed data. The road checks cover the implemented studies selected in the [A034 response](../../engine-health/audit-responses.md#L4586-L4591). No 157-capture refit was performed.

## A035.5 · P3 · Check which values were observed and whether they are current

[Firstlook](../../../tools/firstlook.py#L580-L607) accepts zero sums at the expected cadence even if some selectors never appear. [A035-teeth.py](A035-teeth.py) builds a 24 s boot stream with 50 frames each of pages 11 and 12. All five cases exit 0. Only the first covers the intended rotation.

| Page 11 slots | Page 12 pairs | Observed outcome |
|---|---|---|
| All four | Both | Pass |
| 0 only | Both | Pass |
| All four | 0 only | Pass |
| All four | 1 only | Pass |
| 0 only | 0 only | Pass |

Require repeated observation of every selector, allowing dropped frames. All-zero output demonstrates the transmitted initial values. It cannot independently establish that the additional RAM at `D600` accepts writes. Qualify [the plan](../../engine-health/plan.md#L763-L765) accordingly.

[Cam simulation](A035-counts.py) saw zero before start, 177 normally, then 182 after a five-count move. With edges removed for 3 s the six subsequent pages still read 182, with `C0F8.1` set at both endpoints. [The reader](../../../tools/ecuframe.py#L2274-L2304) includes each in its histogram. Separate prestart, faulted and unconfirmed observations from fresh samples. Where available, correlate with validity or fault evidence before interpreting a stable edge. Repeated values alone cannot distinguish stability from retention.

## A035.6 · P3 · Reject ambiguous tooth deltas and handle a zero third symmetrically

[Track.frame](../../../tools/teethscan.py#L81-L97) unwraps a byte count and signed word over gaps up to six seconds. [The replay](A035-teeth.py) gives two constructed cases.

- A counter going from 80 to 0 over 0.96 s at 2,000 rpm yields 176 accepted segments per cylinder. Only about 16 could have occurred. Rebaseline on impossible count jumps.
- Eighty contributions of +420 µs over 4.80 s sum to +33,600 µs. The signed difference becomes −31,936 µs and the mean becomes −399.2 µs. This stresses the accepted range. Require an unambiguous bound on the sum, e.g. at most 64 contributions given −512 to +511 µs each.

In [judge](../../../tools/teethscan.py#L150-L158) and [the lab rule](../../../lab/compress.py#L276), comparing `x > 0` with `mean > 0` treats zero as negative. For thirty paired intervals of 16 segments each at 2,000 rpm, thirds of 0, −1.333 and −1.333 rpm select the second cylinder. Their positive mirror gives `none`. Require a strictly matching sign in all thirds and test both mirrors.

## A035.7 · P3 · Publish one set of margins per digest

The [root budget](../../../README.md#L89-L98) identifies the tightest pass correctly. The [release notes](../../../ecu/README.md#L8582-L8592) and [changelog](../../../ecu/changelog.md#L138-L157) mix build results. [A035-image.py](A035-image.py) reads the entry keyed by the full R19 digest.

| Measurement | Release prose | Third build |
|---|---:|---:|
| 4,500 rpm, light load | 11.24 ms | 11.10 ms |
| 5,250 rpm, full load | 10.81 ms | 10.79 ms |
| 6,150 rpm, full load | 11.92 ms | 11.92 ms |
| 6,200 rpm, full load | 12.68 ms | 12.76 ms |
| Extra time across held-retard checks | 0.60–0.74 ms | 0.63–0.79 ms |
| Tightest 6,150 rpm margin | 0.06 ms, C1 | 0.01 ms, C2 |
| C79 reads one step above updated target | 4/615, latest 12.0 ms | 3/615, latest 11.9 ms |

The tightest stored row is C2 held at 6°, default tuning, 12.04 ms vs stock 11.25 and limit 12.05. Its 0.01 ms margin is smaller than the 0.05 ms variation quoted in the release notes. Repeat it with the owner configuration and record the spread. The separate public checks pass at 11.88 ms for the corresponding row and 2/615 up to 10.9 ms for the speed test. They do not measure that spread.

Bank 9's frozen code covers 1,845 positions in v8 and 2,471 in v9. The 626-byte increase agrees with the change in free tail from 7,811 to 7,185. Label the earlier 331-byte figure with its build or replace it. Keep historical format-16 measurements explicitly separate from the current format-17 results.

## A035.8 · P3 · A late decision can delay expiry of the minute count

[Knocks](../../../tools/livepage.py#L579-L629) appends by settlement order and expires from the front by rise time. In [A035-live.py](A035-live.py), C2 rises at 0.10 s. C3 rises at 0.20 s and settles at 0.30. C2 settles later. The queue becomes `[(0.20, 3), (0.10, 2)]`. At 60.15 s both still contribute to `knocks_new_min` although only C3 belongs. Both expire by 60.21. Expire by event time across the queue or keep it ordered. The raw counters and drive totals are unaffected.

## A035.9 · P3 · Report what the road filters can distinguish

[Gear classification](../../../lab/bus.py#L103-L127) filters windows using the very speed ratio [the clutch check](../../../lab/dyno.py#L290-L324) measures. On 164, fifth gear gives +0.297%, +0.478% and +0.503% in the three bands. [A035-road.py](A035-road.py) raises the raw rpm only above the throttle threshold and reruns the selection.

| Imposed change | Eligible full-load seconds in fifth | Result |
|---|---:|---|
| None | 431.0 | Three bands |
| +3% | 430.0 | Three bands |
| +4% | 0.5 | No estimate |
| +5% | 0.0 | No estimate |
| +4% after selection | 431.0 | Three bands |

[The no-slip conclusion](../../../lab/README.md#L1711-L1726) is limited to accepted windows. Report rejected seconds and examine excursions between same-gear locks separately from shifts. Test before selection. This is a sensitivity test without evidence of a clutch fault.

For [release comparisons](../../../lab/dyno.py#L116-L164), 162 and 164 contribute 601.5 and 430.0 s in the 3,000–5,600 rpm band, 1,031.5 s total and 1,012 s in fifth. In a separate constructed comparison a +14 Nm effect reads +0.00 Nm with disjoint gears, +14.00 Nm with the same gear. The shared gear term can absorb a release difference. Show common rpm and gear support before interpreting a comparison. The example establishes no particular bias in the recorded fit.

## A035.10 · P3 · Running before capture is omitted from cold exposure

[The bins](../../../lab/bus.py#L155-L193) include running intervals. [The cold totals](../../../lab/dyno.py#L388-L402) use only observed starts. On 105 the engine was already running. Of 142.802 s, 0.260 s have unknown oil temperature and 142.542 s below 60 °C contribute zero to the cold total. A synthetic ten minutes already running at 3,200 rpm and 30 °C adds zero loaded-cold minutes. Sum exposure over all known intervals and keep warm-up durations per observed start. Refresh cached data and recheck [the reported 7.7 h and 12.6 min](../../../lab/README.md#L1734-L1742). Running time itself is unaffected.

## A035.11 · P3 · Withhold a shift grade across a gap and derive the summary from the fit

The intact 164 capture yields eight downshifts and 15 upshifts. With the runner mocked, `aftercapture.step_knock` schedules `revmatch.py` once. The 5→4 change at 324.779 s is LOW at −528 rpm. [The scorer](../../../tools/revmatch.py#L73-L100) can choose an already locked observation when the requested pre-lock reading is missing. Masking 26 rows in the preceding 270 ms yields CLEAN at −59 rpm with a −885 to −59 range. A 400 ms gap gives CLEAN with both bounds at −59. Require recent samples strictly before lock and continuous gear coverage on each side. Leave gaps ungraded.

Separately, [the shift summary](../../../lab/dyno.py#L282-L284) always favors the lower gear through 5,800 rpm. A synthetic curve falling above 5,000 rpm gives fifth a 24.3% advantage over fourth at 5,800 and still prints that conclusion. Generate the text from measured coverage, the fitted crossing and its uncertainty.

## Reproduction and limits

Use the project root at `4e25de99` with these audit files added, the matching canfuel checkout alongside it, Python and NumPy. `ORIGINAL` below denotes the owner's matching local file. All image changes are in memory. Assertions in these scripts describe the reviewed revision, including counterexamples. A clean process exit is not a gate verdict.

```sh
D=docs/audit/engine-health
python3 -IB "$D/A035-image.py" "$ORIGINAL"
python3 -IB "$D/A035-image.py" "$ORIGINAL" --timing --speed
for r in 18 19
do
    python3 -IB "$D/A035-image.py" "$ORIGINAL" --coils "$r"
    python3 -IB "$D/A035-image.py" "$ORIGINAL" --coils "$r" --short
done
python3 -IB "$D/A035-counts.py" "$ORIGINAL" --gate --cam
for ms in 0 120 480
do
    python3 -IB "$D/A035-image.py" "$ORIGINAL" --delay-ms "$ms"
done
python3 -IB "$D/A035-teeth.py" "$ORIGINAL"
python3 -IB "$D/A035-live.py"
python3 -IB "$D/A035-road.py"
python3 -IB "$D/A034-desk.py" "$ORIGINAL"
```

For the configured comparison, append `--owner-desk` to the A035-image and A035-counts commands with the owner's local configuration available. Keep private inputs local. The owner-configured reruns have not been performed in this review.

**179 targeted project tests passed** in the following groups. A broader reader run in the partial checkout lacked older captures and VCDS logs, so no complete suite result is claimed.

```sh
(cd ecu && python3 -B -m unittest test_m59bus test_m59tune test_preflash)
(cd lab && python3 -B -m unittest test_compress test_dyno)
(cd tools && python3 -B -m unittest test_livepage.TheKnocks \
    test_ecuframe.TheKnockControlsOwnCounts test_ecuframe.Knocks \
    test_firstlook.BeforeTheStart.test_release_19_has_the_teeths_sums_at_nought_before_the_start \
    test_teethscan test_revmatch test_aftercapture.NoVcdsLog.test_the_teeth_are_read_where_page_12_is)
```
