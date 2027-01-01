# A037 · Round 1 verification · 1 January 2027

[Status](STATUS.md) · [Remaining questions](../disagreements.md) · [Response](../../../engine-health/audit-responses.md) · [Checkpoint](https://github.com/PoJD/aqyecu/commit/300483c9091b8d890291b2b169228de3f6e1bef2)

Compared [d569179d through 2b594a8f](https://github.com/PoJD/aqyecu/compare/d569179d23c838fd09e9314482192c51a879f2f7...2b594a8f6fbfe55f40dbcb9ea2488bb782527bcf) excluding audit material. The following pins cover implementation, tests, documentation and evidence through the end of the range.

| IDs | Changes checked | Result |
| --- | --- | --- |
| [A037.1a–c](knock.md) | 236b0bcb, 2b594a8f | Plate rule reproduced. Paired operating conditions, responder and count guarantees, and absolute fallback wording remain open. |
| [A037.2a–d](pace-r1.md) | b34ac845, 236b0bcb, 2b594a8f | .2b and .2d verified. .2a still allows a one-gear decision. .2c bridges invalid records within the two endpoint limits. |
| [A037.3a–e](release.md) | b34ac845, 236b0bcb, checked through 2b594a8f | .3a–c verified. .3d predicate verified, matching gate pending. New .3e links the new hash to prior source inputs. |

The coordinator reran all four public replays, including the comparison to [495c7f5c](https://github.com/PoJD/aqyecu/commit/495c7f5c33d31b18b10380dace504193f1462ad2). Use the pinned tree with these scripts and sibling [canfuel](https://github.com/PoJD/canfuel/commit/e06f788add4ed0cad0ce48669c5179ada0a25ce5). Focused test counts in the notes overlap. The original scripts and findings remain historical.

## Fuel cut and interpretation

[Additional replay](fuel.py) · `PYTHONPATH=ecu:tools python3 -B docs/audit/engine-health/r21/fuel.py`

The warm timer changed even at step zero. Compare paces within the rebuilt R21. An R20 comparison also changes the timer. The response's 2,050 rpm third-gear desk times of 1.39, 1.56 and 1.73 s are inputs to this check. Injecting them into the reader with a 1.5 s hold returned only the first cut. A 2.2 s hold captured all three. The report's median uses observed cuts only. A missing cut in a short hold cannot establish either side of the 2 s limit. The kick stayed 95 rpm with fixed speed traces. Its dip and rebound search ends by 1.08 s on the supplied 10 ms grid, before these examples. The in-gear selection still checks through 1.5 s. This replay cannot estimate the physical effect on selection or kick.

No saved verdict for `44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0` at this pin. The predecessor to check is R20 `816bfd38…8f62`. The superseded R21 `811ec009…d6a6` is separate. No private inputs, full image replay or vehicle approval.
