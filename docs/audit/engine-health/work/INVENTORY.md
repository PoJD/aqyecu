# Recovery inventory · 22 December 2026

This inventory covers committed files visible on aqyecu main through
`012cae4`. No capture was decoded and no old replay was run during setup.

| Recoverable material | Where to resume |
|---|---|
| A001–A011 | [Review history](../README.md#history) and the scripts next to the reports. Reuse earlier observations only within their original scope. |
| A012–A015 | [AQY](../A012-AQY.md), [CAN](../A012-CAN.md), [response](../A013-response.md), [swell](../A014-swell.md), [probe](../A015-probe.md), their replay scripts and the [tel6 brief](../AQY-tel6-CylConfig.md). |
| Release 4 and 5 holds | [A016](../A016-tel8.md) and [A017](../A017-tel8.md) with their replays. Preserve the withdrawal history. |
| Last published review | [A018](../A018-tel8.md) and [offline replay](../A018-replay.py), published in `7bba014` against `b94f470`. Conditional first write and stationary validation only. |
| Open issues and responses | [Disagreements](../disagreements.md) and [maintainer responses](../../../engine-health/audit-responses.md). Reconcile in S03. |
| Later evidence, pending independent review | `20ea56a` adds 104–114. `9b8c69b` registers them. `1c66b65`, `ef44578` and `17e6d65` record interpretations and observations. `012cae4` updates tool conventions. |
| Companion projects | canfuel 6.0 and mfd15 6.0 source and later snapshots are pinned separately. X01–X04 cover their interfaces with this investigation. |

No independent report or partial checkpoint after A018 was found in the
audit directory at this revision. Prior conversation progress without a
recoverable artifact receives no completion credit. The maintainer's notes
are evidence to check independently. Work IDs such as P01 are separate
from published A-series IDs. No new release or operating decision is recorded.
