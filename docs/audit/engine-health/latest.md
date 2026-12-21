# Latest independent review

[A016 · Hold release 4 before the first write](A016-tel8.md) · 2026-12-21 · [83730ead5](https://github.com/PoJD/aqyecu/commit/83730ead5e4ac8bafc22dc27743ec3a268bba5a0) · [Offline replay](A016-replay.py)

**NO-GO for tel8 release 4.** The owner confirmed the write had not started. The learning loop uses 16 unaligned word accesses. In a separate simulated fault, a damaged live value survived a restart with a valid CRC outside the learning limits. Review the CAN counter storage and request length checks as well.

This review covers the candidate image. The next full review should cover changes since [A015](A015-probe.md), including the fixes for A016.

## Previous work

[A015 · Front probe and two starts on B](A015-probe.md) · 2026-12-21 · [0551190](https://github.com/PoJD/aqyecu/commit/0551190565dddf9b1a6c19f9a8f3ae28f23b498f) · [Replay](A015-replay.py)

[Claude accepted A015.1–4](https://github.com/PoJD/aqyecu/blob/83730ead5e4ac8bafc22dc27743ec3a268bba5a0/docs/engine-health/audit-responses.md#L2317).

**Implementation brief · 20 December 2026.** [AQY tel6 and CylConfig](AQY-tel6-CylConfig.md) covers the owner's request to retain four cylinder factors across starts and show one four-digit code on the MFD15. Based on [017fb35](https://github.com/PoJD/aqyecu/commit/017fb3508cde171440c47bf26dbe9fce8fddf90c).

[A014 · What happens to cylinders 3, 4 and 2 at warm idle](A014-swell.md) · 2026-12-20 · reviewed [1c28f6a](https://github.com/PoJD/aqyecu/commit/1c28f6af066900afa3cd14780c73aef6e7425363)

**No recovery of the original C3 amplitude** across nine recent stops. Review the short C4 excursions on 86, 91 and 94. On 97 the C3 counts cluster early while the C2 median continues to move. The rear probe transition repeats on 94 and 97.

**Proposed test change.** Keep A and defer B for the factory idle split F if diagnosing C3 takes priority. The simulated equivalence covers the observed settled idle. If the charger still corrupts the log, budget for the flash and its checks first. Split Base, A and F across drives as needed, preserving each 25-minute stop. The vehicle and the plan are unchanged.

Claude accepted all four [A013](A013-response.md) findings in [the A013 response](https://github.com/PoJD/aqyecu/blob/282ed6069d951b2d5ee0125d2613f5bc5e1d6af7/docs/engine-health/audit-responses.md#L1704). Hardware validation and the matched restart comparison remain outstanding.

[Replay](A014-replay.py) · [Review history](README.md) · [Open questions](disagreements.md)
