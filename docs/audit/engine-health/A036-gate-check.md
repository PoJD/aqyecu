# A036 · P0016 gate on release 20

[Source 33211fbe](https://github.com/PoJD/aqyecu/tree/33211fbe63db44231280b60815efe87acd1acb8d) · [Response](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/docs/engine-health/audit-responses.md#L4755-L4777) · [Earlier counterexamples](A036-R1-edge.md)

**A036.2.1 verified.** The [pointer and count tests](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/test_preflash.py#L956-L986) passed. Removing an earlier record forces fresh assembly at slot 0. Old parts alone fail. A transient second record can justify the middle header, but the same count in the final header fails. The entry-27 attribution remains the maintainer's account.

**A036.2 verified for public gate coverage and the matching saved verdict.** The [R20 ledger](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/tel_releases.json#L131-L143) and [verdict dated 31 December](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/preflash.json#L5449-L5458) agree on the recipe and SHA-256 `816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62`. The predecessor matches R19. Format 19 describes the original gate. The new result is format 20. All 77 names match the current list once each, in order. All 77 have `run` and `passed` true. `refusal()` returns `None`.

The [saved P0016 result](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/preflash.json#L6106-L6111) reports 16 reads. [The gate](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/preflash.py#L3061-L3085) covers ±6 half teeth at 820 and 2,600 rpm, present and healed, each before and after a simulated restart with retained RAM and the crank still. It compares 13 transmitted record bytes against nearby RAM samples, checks page 11 and compares invariant fields across stages. Bytes 3, 5 and 6 never travel.

**Timing limit.** [The comparison](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/preflash.py#L2927-L2940) accepts a matching sample from 20 ms before a part through the first poll at or after it. For a part at 730 ms, a synthetic duration step from 6 to 7 at 715 ms allowed both values. At 705 ms only 7 passed. Treat agreement as sampled. The [reported maximum](https://github.com/PoJD/aqyecu/blob/33211fbe63db44231280b60815efe87acd1acb8d/ecu/preflash.py#L3109-L3114) rounds to tenths. Our 1.04 s span also prints as 1.0 s. A strict one-second bound and exact RAM values at transmission remain unverified.

## Public replay

From the repository root with the public canfuel sibling at `e06f788a`, 17 targeted tests passed. The [replay](A036-gate-check.py) rejected all 120 payload flips and 24 record-total flips, zero totals, the delayed page 11 and a changed first filing time across stages.

```sh
python3 -IB ecu/test_preflash.py TheRecordOnTheBus TheStored TheImage.test_the_check_is_one_of_the_verdicts TheVerdict TheChecksNotRun
python3 -IB docs/audit/engine-health/A036-gate-check.py
```

The verdict stores a summary. Independent verification of the private build's cell pointers and retained contents would require further evidence such as per-stage RAM and frame traces. No private image, full gate rerun, vehicle access or certification.
