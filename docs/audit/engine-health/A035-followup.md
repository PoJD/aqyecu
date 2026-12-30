# A035 follow-up · R19 build 3

30 December 2026 · [Reviewed revision 654517c6](https://github.com/PoJD/aqyecu/tree/654517c62130128219b2fb317f79513b71696d05) · [A035](A035-R19.md) · [Response register](../../engine-health/audit-responses.md)

**For the next R19 comparison, include 225 and 481 passes off fuel cut.** Both can produce a false tooth measurement even when the settling delay works. The paired ignition replay also identifies the limit writes that precede the first difference in retard. Both checks concern the implemented C82 and C83 features. The A035 finding IDs and the recommendation for this digest stand.

The [manifest](../../../ecu/tel_releases.json) still points to [85392586](https://github.com/PoJD/aqyecu/commit/85392586a16c7e526933ab36da3812e47c773a3a). Rebuilding from the matching original gave 262,144 bytes and SHA-256 `5588b504565bbcd9f2665c449305631e222876d92d0dae2a041614e2e3cba582`. The [register at the reviewed revision](https://github.com/PoJD/aqyecu/blob/654517c62130128219b2fb317f79513b71696d05/docs/engine-health/audit-responses.md#L4586-L4623) ends at A034.3. No disposition of A035 is inferred here.

## A035.2 · Two independent continuity checks

The [caller](../../../ecu/m59tune.py#L608-L614) skips the tooth routine off cut. The [routine](../../../ecu/m59try.py#L1042-L1090) uses separate byte differences for the last call (`TE_CALLED`) and the last usable partial (`TE_PASS`). The time since the last usable partial includes the time spent waiting for the cut to settle.

In the [compiled replay](A035-reentry.py), the last valid pass is 44. After 225 passes off cut, pass 270 resets the wait. Passes 271–300 count to 30. The first usable pass is 301. Its distance from pass 44 is 257, which reads as **one** in a byte. For the 19,365 µs ring, a partial from segment 24 can now take a stamp from segment 156. The corresponding 481-pass interruption gives a distance of 513.

| Passes off cut | Wait on return | First increment on return¹ | C1 at 19,365 µs | C1 at 21,300 µs |
|---:|---:|---:|---:|---:|
| 224 / 226 | 0 | 33 / 33 | 0 | 0 |
| 225 | 0 | 32 | +276 µs | +96 µs |
| 256 | 30 | 1 | +276 µs | +96 µs |
| 481 | 0 | 33 | 0 | +192 µs |
| 512 | 30 | 2 | 0 | +192 µs |

¹ At 19,365 µs per half turn, counting the first pass back as 1. Each synthetic ring has a zero net by construction. The stale offsets are `132 × 19,365 − 39 × 65,536 = 276` and `120 × 21,300 − 39 × 65,536 = 96`. The latter doubles after a second wrap of the pass counter.

Of 144 deliberately selected cases, **18 failed**. Six counted too early after the cut resumed, 15 gave a nonzero sum and three did both. Nine of the nonzero sums followed an interruption in valid sampling with the cut still set. Those cases isolate the speed byte below or above the band or a pointer at the mark while the synthetic ring continues. The counts describe test coverage. They give no estimate of occurrence on the car.

A fresh wait and a fresh partial are separate requirements. Check both after a new cut, and discard stale partials after interruptions in sampling. Retain the accumulated totals across those gaps. The replay also checks that measurement resumes.

## A035.1 · The limit changes on opposite sides of decision 284

The [paired replay](A035-limit.py) runs [the project's stimulus](../../../ecu/preflash.py#L2258-L2357) on R19 and on an in-memory copy with the two original counting sites restored. Times below are relative to the beginning of the steady interval, without an added delay. Indices start at zero.

| Observation | R19 | Control |
|---|---:|---:|
| Write of the upper limit used at 284 | 619.062 ms | 1,701.179 ms |
| Decision 284, positive on slot 1 | 1,709.709 ms | 1,709.678 ms |
| Active upper limit `D2B7` | 8 | 15 |
| Slot 1 retard at the next decision | 8 | 12 |
| Next write of the limit | 1,809.392 ms | 2,417.322 ms |

At `0x119B4` the original program stores the integer mean (`D2B9`) plus a table term, capped at 255. In this window the term is 8. The control reads 4, 8, 8, 8 at two-byte intervals from `CDEE`, giving 7 + 8 = 15. R19 still has 0 + 8 = 8. Its corresponding update arrives **108.213 ms later** than the control's, reading 8, 8, 8, 8 and giving 16. The four live retards at decision 284 are a different set of bytes. They are all 8 in both runs. The same requested increment of four is therefore clipped in R19 and allowed in the control.

| Sensor delay | Positive decisions in each run | Unequal retard vectors / 498 | Ordered sparks over 0.4° / 502 | Without a same-slot match within 80 ms, forward / reverse |
|---:|---:|---:|---:|---:|
| 0 ms | 12 | 213 | 236 | 211 / 223 |
| 120 ms | 51 | 14 | 32 | 8 / 9 |
| 480 ms | 31 | 0 | 24 | 8 / 11 |

All 1,161 slot and decision pairs match within each comparison. At zero delay, the first unmatched spark predates the retard difference. This localizes the clipping event only. Why the writes move, and whether the effect persists with the owner's configuration, remain open. The public model cannot issue a gate verdict.

## Reproduction

From the repository root with the matching original available locally, run

```sh
D=docs/audit/engine-health
for ms in 0 120 480
do
    python3 -IB "$D/A035-limit.py" "$ORIGINAL" --delay-ms "$ms" --verify-observer
done
python3 -IB "$D/A035-reentry.py" "$ORIGINAL" --require-fixed
```

With the owner's local configuration, append `--owner-desk` to the limit command. The observer check repeats each run without instrumenting writes. Decisions, restores, retards, coil events, CAN output, final memory, resets and processor counts agreed in all six public runs. The re-entry command deliberately exits 1 on this digest. Both scripts print the digest they rebuild and compare it with the manifest.

The [179 targeted project tests](A035-readers.md#reproduction-and-limits) passed again with [canfuel at ad951ce1](https://github.com/PoJD/canfuel/tree/ad951ce16922b540b9d87a4197948cbb891884ec). They cover different inputs from the two replays above. The stored gate record, firmware, calibration and vehicle were untouched.
