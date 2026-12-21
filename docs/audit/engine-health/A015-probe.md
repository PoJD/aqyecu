# A015 · What the front probe can tell us about C3

21 December 2026 · PoJD/aqyecu [0551190](https://github.com/PoJD/aqyecu/commit/0551190565dddf9b1a6c19f9a8f3ae28f23b498f) · [Replay](A015-replay.py)

**Keep 101 as evidence for B.** The F stop supports lowering the priority of a persistent, large fuel deficit relative to air on C3. I would retain fifth place for H4 as the owner's working order. The evidence leaves the injector circuit open and does not discriminate H0 from H20. No change to the car or experiment is implied.

## Replay of the four tel6 stops

All four local captures matched their Git blob IDs. The replay used the repository's phase, work and probe algorithms plus a separate count of the status fields. The seven-stop calibration uses the published rows for 91, 94 and 97. The figures below come from the new raw captures.

| Capture | ECU source | Expected CylConfig | Front mV | C3 work vs mean, % | Weak C3 strokes | C2 minus C3 work, points |
|---|---|---:|---:|---:|---:|---:|
| 98 Base | IMAGE | 2154 | 62.16 | +0.29 | 21 / 10,158 | +0.05 |
| 99 A | SAVED | 1254 | 50.49 | −1.93 | 41 / 10,253 | +5.23 |
| 100 F | TEMP | 2112 | 19.55 | −8.55 | 145 / 10,122 | +11.91 |
| 101 B | SAVED | 1164 | 63.71 | +1.15 | 20 / 10,910 | −2.59 |

At 20.079 and 589.533 s on 101, the starts were followed by 2,975 and 13,594 locked, CRC-valid release 2 SAVED reports respectively. All said 128/138/134/128 in firing order, or 128/128/138/134 in physical order. These filtered logs contain no 0x607. They verify the ECU data and expected code only. B's mean looks balanced, but C2 minus C3 changed from +2.07 to −7.68 points between minutes 5–10 and 20–25. The stop alone does not establish that B improves on Base.

## A015.1 · High · A pair contrast cannot determine four individual offsets

[The interpretation](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/docs/engine-health/open.md#L1479-L1484) assumes an equal mean for the two pairs. Even fixing the four-cylinder mean at zero leaves a free offset. In physical order, both (−4.35, −5.60, +5.60, +4.35) and (+1.65, −11.60, −0.40, +10.35) steps have mean zero and give B's same rounded contrasts (−8.7, −11.2). C3 even changes sign relative to the overall mean. Report the two contrasts and label any split around the mean as conditional. The data do not establish that C3 and C4 are each about 4% rich of the overall mean.

## A015.2 · Medium · Separate the F observation from injector delivery

[Open S1](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/docs/engine-health/open.md#L1470-L1478) and [H4](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/docs/engine-health/open.md#L4038-L4046). Under the published conversion, F gives −1.44 steps C2 minus C3, with all five windows negative (−1.70 to −0.79). That is evidence against a large sustained relative lean signal. The estimated 1.12% enrichment is comparable to the stated 1.5-step resolution. The common-byte repeats 97/98 differ by 1.67 steps in this contrast. On 99 the net estimate is +0.56, above the literal half-step claim.

With all seven stops the fitted intrinsic C2 minus C3 is −1.34 steps. Omitting F changes the gain from 4.52 to 6.03 mV/step and the fitted intrinsic contrast to +1.48. Projecting the held-out F observation through that gain still yields −0.80. These are different quantities. F supplies leverage and the fed sets alone do not pin down the sign. Neither contrast measures absolute delivered fuel. A proportional change in fuel and air can preserve their ratio. Repeat F independently and retain C14's separate contrast changes if the owner elects to test the calibration.

## A015.3 · Medium · A bad status can validate a restart

[Selection](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/tools/ecuframe.py#L829-L856) checks version, source and tuple after the first start. It counts any status in a later interval as evidence. With valid B before start one and one matching message after start two, flipping only the latter CRC bit leaves settled=True and used=B. Changing only the release to 3 with a valid CRC also passes. [The live page](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/tools/livepage.py#L345-L351) renders the tuple without checking whole. Count only CRC-valid reports consistent with the baseline release and selection. Flag a valid release change, retain the multi-start positive test and add both negative cases. Do not present an invalid tuple as confirmed. No such defect appeared in the 101 reports.

## A015.4 · Medium · Windowed output can duplicate or remove calibration data

[Span creation](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/tools/probecyl.py#L413-L418) and [table replacement](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/tools/probecyl.py#L456-L471). A synthetic five-minute stop with a six-minute window is appended twice as a whole stop. Writing it to a temporary table yields two calibration rows. A subsequent write with unknown factors removes the old rows and inserts none. The published seven rows have unique capture/start keys. Separate whole and window rows explicitly, validate positive finite durations (negative minutes move the loop backwards), and replace only validated complete records. Test both cases on a temporary table.

## Reproduction

Run `python3 -I docs/audit/engine-health/A015-replay.py` from the repository root with canfuel at [3560d3b](https://github.com/PoJD/canfuel/commit/3560d3b5a3e372a77084d60dd415ff266d581056) available for shared modules. Use `--quick` for the table and synthetic cases. The review ran 26 probecyl tests and two selection tests successfully. The synthetic cases above exercise paths outside those tests. A014.1–4 were accepted in the [response](https://github.com/PoJD/aqyecu/blob/0551190565dddf9b1a6c19f9a8f3ae28f23b498f/docs/engine-health/audit-responses.md#L1851). The F comparison requested in A014.5 was recorded as 100.
