# A036 · R20 knock decisions and the times assigned to them

Reviewed `PoJD/aqyecu` at `850f945d3a575bbe5bfe2bdadf2c3db416e64cc4`. Capture 167 contains all 39 new decision records. The reader associates 19 with retard rises. **The two findings affect host reporting and the interpretation of timing.**

## A036.5 · P2 · A missing record can shift later rise times

[The reader](../../../tools/ecuframe.py#L2335-L2366) uses the first page 13 count as a baseline. It then takes the earliest unused rise on that cylinder from 4 s before to 0.1 s after record delivery. Earlier rises remain eligible even when an intervening count observation excludes them.

[Four synthetic C1 decisions](A036-knock.py#L148-L161) have levels 31–34 and rises at 0.25, 1.20, 1.40 and 1.80 s. Counts at 0.52 s intervals starting at zero are 0, 1, 1, 3, 4, 4. The intact replay matches all four.

| Change | Levels returned | Assigned times (s) | Injected times for those levels (s) |
|---|---|---|---|
| Start page 13 at 0.52 s | 32, 33, 34 | 0.25, 1.20, 1.40 | 1.20, 1.40, 1.80 |
| Omit the 1.56 s page | 31, 33, 34 | 0.25, 1.20, 1.40 | 0.25, 1.40, 1.80 |

In the first case count 1 still holds at 1.04 s. The second decision cannot belong at 0.25 s. In the second case the report says three knocks despite four advances. Removing only the stale or orphaned rise restores the remaining times in each case.

**Request.** Retain the interval in which the counter advanced separately from the page that delivered each record. Constrain associations to plausible intervals with sampling tolerance, and flag ambiguity. Show advances, records recovered and gaps. Missing pages, ring overwrite and an undrained queue can all leave gaps. A restart or 256 advances cannot be resolved from the count alone. Eight [nominal page periods](../../../ecu/frames.md#L70-L79) take 4.16 s, so a fixed 4 s window cannot guarantee coverage.

## A036.6 · P3 · Mixed groups mislabel a rise as a page time

[The formatter](../../../tools/ecuframe.py#L2369-L2387) prints the first timestamp but adds `(the page's time)` if any group member lacks a rise. On 167, the global count advanced from 26 at 3305.618 s to 29 at 3306.137 s. All three decisions were on C2.

| Level / limit | First delivery (s) | Reader time (s) | Source |
|---|---:|---:|---|
| 33 / 29 | 3306.137 | 3305.797 | Rise |
| 32 / 30 | 3306.137 | 3305.877 | Rise |
| 33 / 31 | 3306.657 | 3306.657 | Page |

The line labels **3305.8 s** as page time. The same happens at 1671.3 and 1680.0 s on C3. Those groups span count advances of 4 + 4 and 12 + 2 respectively, with two rise associations each.

**Request.** Label the displayed time by its actual source and show association coverage, e.g. first rise, 2 of 3 associated. Qualify the [cycle timing](../../../ecu/README.md#L3207-L3215) and [resonance interpretation](../../engine-health/refuted.md#L7304-L7311). Page 13 establishes decision order and levels. Consecutive combustion cycles and the physical source of the signal require independent evidence.

## Reproduction and limits

From the reviewed root with [this script](A036-knock.py), public Z1 fixtures and the usual `../canfuel` sibling, both commands exited 0. Counterexamples are printed observations.

```sh
python3 -IB docs/audit/engine-health/A036-knock.py
python3 -IB docs/audit/engine-health/A036-knock.py --road
```

| Capture | Page 11 decisions C1–C4 | Live classified rises C1–C4 | Page 13 frames | Count | Recovered / rise-associated |
|---|---|---|---:|---|---|
| 165 | 0/0/0/0 | 0/0/0/0 | 0 | — | — |
| 166 | 1/15/6/0 | 1/12/6/0 | 0 | — | — |
| 167 | 0/16/23/0 | 0/15/5/0 | 9,744 | 0 → 39 | 39 / 19 |
| 168 | 0/1/0/0 | 0/1/0/0 | 2,540 | 39 → 40 | 1 / 1 |

An independent raw-frame scan confirmed page counts, levels and clock wraps. [Page 11](../../../tools/ecuframe.py#L2250-L2286) covers each slot's own observation interval. The [live classifier](../../../tools/livepage.py#L563-L627) was replayed on adapter timestamps through settlement. On 167 the [offline classifier](../../../tools/ecuframe.py#L2205-L2247) counted 20 rises as knocks, including C2 +0.75° at 4655.687 s while four surrounding counts stayed at 36. On 168 the C2 level was 17/15 with a rise at 745.648 s. Classifier differences alone do not demonstrate firmware loss.

The [isolated replay](A036-knock.py#L65-L147) ran the [decision](../../../ecu/m59try.py#L664-L704) and [page](../../../ecu/m59try.py#L1365-L1391) routines separately. It recovered 301 of 302 positives, with one expected overwrite in a 17-decision burst. Both positive paths, equality, slot mapping, stack balance, counter rollover, repeated pages, a 16-entry drain and the [age 15/16 boundary](../../../ecu/m59bus.py#L267-L278) passed. Page 13 alone added no raw rise and its cached count expired after five seconds.

The [preflash comparison](../../../ecu/preflash.py#L2476-L2522) checks page content on its baseline run. It does not check host timestamps. This review used no private image and did not verify image identity, pre-start frames, concurrent execution or hardware behavior. It grants no release, vehicle or calibration approval.
