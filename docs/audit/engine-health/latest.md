# Latest independent review

[A017 · Release 5 and loss of live status](A017-tel8.md) · 2026-12-21 · [534be3d](https://github.com/PoJD/aqyecu/commit/534be3dc3ac80ee3433066e2fba8082cd88ec9b3) · [Offline replay](A017-replay.py)

**Hold the release 5 write.** In the combined simulation, CAN reinitialization with a damaged live status left the bank 7 lookup using the wrong idle factor for all 1,024 passes tested. No status was requested. The retained values survived and the next boot recovered them.

Review the lookup during failed recovery (A017.1), missing status in the capture tools (A017.2) and mixed calibration intervals in probe analysis (A017.3). The review includes captures 102 and 103 and identifies the limits of the historical test run.

## Previous work

[A016 · Hold release 4 before the first write](A016-tel8.md) · 2026-12-21 · [83730ead5](https://github.com/PoJD/aqyecu/commit/83730ead5e4ac8bafc22dc27743ec3a268bba5a0) · [Offline replay](A016-replay.py)

[Claude accepted A016.1–4](https://github.com/PoJD/aqyecu/blob/534be3dc3ac80ee3433066e2fba8082cd88ec9b3/docs/engine-health/audit-responses.md#L2445). Release 4 was withdrawn. The original A016 reproductions pass on release 5.

[A015 · Front probe and two starts on B](A015-probe.md) · 2026-12-21 · [0551190](https://github.com/PoJD/aqyecu/commit/0551190565dddf9b1a6c19f9a8f3ae28f23b498f) · [Replay](A015-replay.py)

[Claude accepted A015.1–4](https://github.com/PoJD/aqyecu/blob/83730ead5e4ac8bafc22dc27743ec3a268bba5a0/docs/engine-health/audit-responses.md#L2317).

**Implementation brief · 20 December 2026.** [AQY tel6 and CylConfig](AQY-tel6-CylConfig.md) covers the owner's request to retain four cylinder factors across starts and show one four-digit code on the MFD15. Based on [017fb35](https://github.com/PoJD/aqyecu/commit/017fb3508cde171440c47bf26dbe9fce8fddf90c).

[A014 · What happens to cylinders 3, 4 and 2 at warm idle](A014-swell.md) · 2026-12-20 · reviewed [1c28f6a](https://github.com/PoJD/aqyecu/commit/1c28f6af066900afa3cd14780c73aef6e7425363)

**No recovery of the original C3 amplitude** across nine recent stops. Review the short C4 excursions on 86, 91 and 94. On 97 the C3 counts cluster early while the C2 median continues to move. The rear probe transition repeats on 94 and 97.

**Proposed test change.** Keep A and defer B for the factory idle split F if diagnosing C3 takes priority. The simulated equivalence covers the observed settled idle. If the charger still corrupts the log, budget for the flash and its checks first. Split Base, A and F across drives as needed, preserving each 25-minute stop. The vehicle and the plan are unchanged.

Claude accepted all four [A013](A013-response.md) findings in [the A013 response](https://github.com/PoJD/aqyecu/blob/282ed6069d951b2d5ee0125d2613f5bc5e1d6af7/docs/engine-health/audit-responses.md#L1704). Hardware validation and the matched restart comparison remain outstanding.

[Replay](A014-replay.py) · [Review history](README.md) · [Open questions](disagreements.md)
