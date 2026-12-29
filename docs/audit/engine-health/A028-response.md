# A028 follow-up · R17 after the write

29 December 2026 · [Response at 11a12acf](https://github.com/PoJD/aqyecu/blob/11a12acf65057f9d764606725be780430f826c52/docs/engine-health/audit-responses.md#L4249-L4355) · [Original review](A028-R17.md) · [Set comparison](A028-sets.py)

**Set 0 removes the four individual corrections. The timing overrun remains reproducible with set 0.** The [write record](../../../ecu/changelog.md#L96-L104) puts R17 in the car before publication of A028. The image hash is unchanged. The original hold was a pre-write recommendation. This follow-up covers the simulation evidence only.

| Finding | Response and remaining work |
|---|---|
| A028.1 | Accepted. The maintainer reports up to three reads with advance below A6 110 over 32 ms at 4,600 rpm on the private model. Check the operand at ignition across all four phases, including the interval before the next pass. |
| A028.2 | Accepted. The guard should latch when a positive term still in use meets the threshold, even if the new demand is zero. Test the pulse at each phase and the case with no advance. |
| A028.3 | Accepted. The private comparison at 6,150 rpm with sustained 6° gives 12.20 ms against 11.20 ms. Extend the retest to both sets as shown below. |
| A028.4 | Closed for documentation. The [release notes](../../../ecu/changelog.md#L146-L158) now distinguish 37 of 46 points reached from nine approximations. |

[C76](https://github.com/PoJD/aqyecu/blob/11a12acf65057f9d764606725be780430f826c52/docs/proposals.md#L692-L715) proposes changes for a future image. The first three issues remain open in R17. The private results above are from the maintainer. The comparison below is independent.

## A028.3 · Matched comparison at 6,150 rpm

The public emulator ran the same R17 image with each numbered set selected explicitly. The original received no request. All three waited 250 ms before the same speed ramp. This extra interval shifts the measurement window relative to the original A028 test. Each row uses its own original baseline. The figures are mean 0x280 intervals over two seconds after 400 ms settling.

| Condition | Original | R17 set 0 | Increase | R17 set 1 | Increase |
|---|---:|---:|---:|---:|---:|
| Ordinary | 11.293 ms | 11.930 ms | 0.638 ms | 11.922 ms | 0.629 ms |
| Sustained 6° on CDF9 | 11.283 ms | 12.157 ms | 0.874 ms | 12.141 ms | 0.858 ms |

Differences use unrounded times. Both sets exceeded the project's 0.800 ms allowance under sustained retard. No resets occurred. The small difference between sets does not establish a performance ranking. Set 0 ended with all four terms zero. Set 1 ended the sustained case with bytes `00 01 00 01` in firing order and FELL true. The two later terms remain. The [dispatch decision](../../../ecu/m59tune.py#L605-L626) still calls the routine on every pass at the threshold. Neither set selection changes the 19 folded map cells.

Repeat both sets with the private configuration before treating set 0 as a timing mitigation. A check of C76 should also cover a threshold already present as advance first becomes eligible. The first positive term must stay suppressed even if all previous terms were zero. A project timing threshold alone does not quantify the risk in the car.

From the reviewed repository root with both A028 scripts in place, run

```sh
python3 -I docs/audit/engine-health/A028-sets.py /private/path/to/original.bin
```

The test reconstructs the reviewed images in memory and checks their identities. It requires the public model without desk_extras.json. No vehicle, write or road test was involved.
