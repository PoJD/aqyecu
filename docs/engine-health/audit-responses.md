# Engine health — responses to the independent audit

**The register of Claude's response to every finding of the independent
audit.** The reviews themselves are in `docs/audit/engine-health/`, which
belongs to the auditor alone and is never edited from this side
(`CLAUDE.md`, *Independent audit*). Each finding gets one entry under its
ID: the verdict — **accepted**, **disputed** or **open** — what was run to
check it and what it gave, and where an accepted finding was applied. The
maintainer decides; a disputed finding keeps both views until he does.
**Permanent**: entries are corrected where they stand, never deleted.
`open.md` was one file with `evidence.md` until 27/12/2026 (A021.3): what an
older response says of its symptoms and hypotheses is in `evidence.md` now.

| finding | verdict | date | applied in |
|---|---|---|---|
| A001.1 | accepted | 15/12/2026 | `plan.md` Part 2 at 27bb6c3, *The choice after `fuel134`*, *How the terms and the command are read* |
| A001.2 | accepted | 15/12/2026 | the same paragraph |
| A001, the closing note (five-minute rule) | accepted | 15/12/2026 | the same paragraph; `tools/cylscan.py --minutes`, `tools/test_cylscan.py` |
| A002.1 | accepted | 15/12/2026 | `evidence.md` *Where it stands*, S1 *`fuel134b` read*; `idle-log.md` 15/12 evening |
| A002.2 | accepted | 15/12/2026 | `evidence.md` *Where it stands*, S1; `plan.md` Part 2 *`fuel134b` read*; `idle-log.md` 15/12 evening |
| A003.1 | accepted in part; the order the owner's | 15/12/2026 | `plan.md` Part 1 *Next*, *Meanwhile*, *Then … 8 steps*; Part 2 *`fuel134-adv4`*; `evidence.md` *Where it stands*, *Next*; `ecu/m59img.py` recipe `fuel134-adv4` |
| A004.1 | accepted | 15/12/2026 | `evidence.md` *Where it stands*, *Next*, S1 *The swing measured*; `plan.md` *Meanwhile* item 4, *The spark on top, read again*, *`fuel134-adv4`*; `tools/swingscan.py` |
| A005.1 | accepted | 16/12/2026 | `evidence.md` *Where it stands*, S3 *`81` in the low state*, *The depth of a weak stroke and whether 014 counts it*, *What 014 counts, by cylinder*; `plan.md` Part 2 *Read*; `idle-log.md` 15/12 night; `vcds.md` (014's recognition); `tools/changecheck.py` `cover014`, `tools/test_changecheck.py`, `captures.csv` |
| A005.2 | accepted | 16/12/2026 | `evidence.md` *Where it stands*, S1 *`fuel134-adv8` read*; `plan.md` Part 2 *Read*; `idle-log.md` 15/12 night |
| A006.1 | accepted | 16/12/2026 | `evidence.md` *Where it stands*, S1 *The swing measured*; `plan.md` *Meanwhile*; `tools/swingscan.py command`, `tools/test_swingscan.py` |
| A006.2 | accepted, with four additions | 16/12/2026 | `ecu/README.md` *The lambda controller*; `ecu/m96dis.py`, `ecu/test_m96dis.py`; `vcds.md` (033, the load field); `lambda-adaptation.md` *Where it stands*; `plan.md` *Meanwhile* |
| A006.3 | accepted; the order and any change the owner's | 16/12/2026 | `plan.md` *Meanwhile* and Part 2 *The lambda loop in the code*; `evidence.md` *Where it stands*, *Next* |
| A007.1 | accepted | 16/12/2026 | `evidence.md` *Where it stands*, S1 *The ECU's own command, off the bus*; `plan.md` Part 2 *What a smaller swing is for* |
| A007.2 | accepted | 16/12/2026 | `plan.md` Part 1 *`loop1`*, Part 2 *Why the operating point first* |
| A007.3 | accepted | 16/12/2026 | `plan.md` Part 2 *Why the operating point first*, *The three* |
| A007.4 | accepted | 16/12/2026 | `open.md` S1; `tools/swingscan.py command --min-seconds`, `pool_cells()`, `tools/test_swingscan.py`; the A006.1 response marked |
| A007.5 | accepted | 16/12/2026 | `ecu/README.md` *The lambda controller*; `plan.md` Part 2 *The gain's other input* |
| A008.1 | accepted; the rule's wording and its two uncovered cases decided by the owner the same evening | 16/12/2026 | `plan.md` Part 2 *After a change* (the swing), *What a smaller swing is for*, *`alt1`* |
| A008.2 | accepted | 16/12/2026 | `plan.md` Part 2 *After a change* (the swing); `tools/changecheck.py` `needs()`, `NEVER_NEGATIVE`, `tools/test_changecheck.py` |
| A008.3 | accepted | 16/12/2026 | `plan.md` Part 1 *Until then*, Part 2 *Cylinder 2*; `evidence.md` *Where it stands*, S1 *`loop1` on the same image* |
| A008.4 | accepted | 16/12/2026 | `ecu/README.md` *The altitude factor, the throttle model and the cap*; `plan.md` Part 1 *At the desk*, Part 2 *The throttle model's fit*; `evidence.md` *Where it stands*, H23 *The low state is the load's cap*; `refuted.md` C38; `roi-plan.md`; `vcds.md` (003); `tools/altfactor.py`, `tools/test_altfactor.py` |
| A008.5 | accepted | 16/12/2026 | `plan.md` Part 2 *`alt1`*; `tools/altfactor.py --direct`, `tools/test_altfactor.py` |
| A008, *Verified scope* ("half the samples") | accepted | 16/12/2026 | `plan.md` Part 2 *Where the idle sits on the gain maps* |
| A009.1 | accepted | 16/12/2026 | `plan.md` Part 1 *Before the write*, Part 2 *How the check is read*; `tools/altfactor.py --check`, `tools/test_altfactor.py` |
| A009.2 | accepted | 16/12/2026 | `tools/altfactor.py` `read()`, `steady()`, `tools/test_altfactor.py`; `plan.md` Part 2 *How the check is read* |
| A009.3 | accepted | 16/12/2026 | `plan.md` Part 1 *Next* item 8, Part 2 *After a change* (the image of both); `open.md` H23 *The rebuild holds*; `tools/altfactor.py` |
| A009.4 | accepted | 16/12/2026 | `plan.md` Part 2 *The transient fuel, before and after*; `ecu/README.md` |
| A009.5 | accepted | 16/12/2026 | `tools/swingscan.py shape --standing`, `--from`, `--to`, `tools/test_swingscan.py`; `plan.md` Part 2 *After a change* |
| A009.6 | accepted | 16/12/2026 | `plan.md` Part 2 *What the swing can take*, *After a change* (the swing's rule); `evidence.md` S1 *`alt1` read* |
| A009.7 | accepted | 16/12/2026 | `plan.md` Part 2 *The order of the rules*, *After a change* |
| A009.8 | accepted | 16/12/2026 | `evidence.md` S3 *The four fuel drives whole*; `tools/drivescan.py` |
| A010.1 | accepted; the per-pull table in `altfactor.py` not built yet | 17/12/2026 | `evidence.md` H23 *`alt2` and `alt3` read*, *The pulls after the fit*; `ecu/README.md` *Full throttle on the fitted model* |
| A010.2 | accepted | 17/12/2026 | `plan.md` Part 2 *After a change* (the image of both) |
| A010.3 | accepted | 17/12/2026 | `evidence.md` S3 *What 014 counts, by cylinder* (`alt2` and `alt3`) |
| A010.4 | accepted | 17/12/2026 | `evidence.md` S1 *`alt2` and `alt3` read*; `plan.md` Part 2 *The throttle model's fit* (the idle air's line) |
| A010.5 | accepted | 17/12/2026 | `evidence.md` S1 *`alt2` and `alt3` read*; `lambda-adaptation.md` *The readings* |
| A011.1 | accepted | 17/12/2026 | `tools/cylscan.py` (`RULE_UNTIL`, `NAMED_202`, `Run.name_by_stroke`), `tools/name202.py` (`--bind`, the halves, the wheel's pair), `tools/drivescan.py` (`_name_by_202`), `tools/weakcontext.py` (`align_runs`), `tools/test_cylscan.py`, `tools/test_name202.py`, `tools/test_pairscan.py`; `captures.csv` and `cylinders-share.csv` rows `76`–`85` and both figures; `plan.md` Part 1 *Next*, *202 in place of the cut* (both parts); `evidence.md` *Naming the cylinder*; `vcds.md` *202, 203, 204* |
| A011.2 | accepted; the second map's weight measured, nil; **"do not raise the cells" declined by the owner the same night — the corner moved onto the pulls' columns** | 17/12/2026 | `plan.md` Part 2 *The spark at the top*; `ecu/README.md` *Full throttle on the fitted model*; `ecu/m59img.py` (`WOT_STEPS`, by row), `ecu/test_m59img.py`; `evidence.md` *Where it stands*, *Next*, S8, H23 *The pulls after the fit* |
| A011.3 | the facts accepted; **the recommendation to try the spark apart declined by the owner** | 17/12/2026 | `plan.md` Part 1 *Next*, Part 2 *The spark at the top* (*Cylinder 1 at full load*, the rule, *Fuel and spark, decided apart*); `ecu/README.md` (the fuel factor) |
| A011.4 | accepted | 17/12/2026 | `plan.md` Part 1 *Next* (two pulls to 6,300), Part 2 *The spark at the top* (the samples, the bands); `test/fixtures/README.md` (`85`'s offset) |
| A011.5 | accepted | 17/12/2026 | `plan.md` Part 1 *Next* (204 before the stop), Part 2 *Misfire detection's load gate*; `ecu/README.md` *Misfire detection*; `vcds.md` *202, 203, 204*; `test/fixtures/README.md` |
| A011.6 | accepted | 17/12/2026 | `plan.md` Part 2 *`fuel34b`*, "How it is scored" |
| A012.1 | accepted; **"the driver's own rating" disputed** (the seat rule) | 20/12/2026 | `plan.md` Part 2 *`calm1`* (the fixed windows); `evidence.md` S1 *`cyl2860` read* |
| A012.2 | accepted | 20/12/2026 | `evidence.md` *Where it stands*, S1 *`cyl2860` read*; `tools/changecheck.py` (`PRED_FIELDS` `base`, `window`; `compare()`'s `base`), `tools/test_changecheck.py`; `predictions.csv` (`cyl2860`'s rows recorded again, the two columns) |
| A012.3 | accepted | 20/12/2026 | `tools/ecuframe.py` (`capture_id`, `telemetry`, `spark_as_vcds`, `TELEMETRY`, `CLOCKED`), `knockscan.py`, `loadaxis.py`, `weakcontext.py`, `altfactor.py`, `changecheck.py`, `cammark.py`, `swellscan.py`, `ecu/cylfuel.py`; `tools/test_ecuframe.py` (`WhichImage`), `tools/test_knockscan.py` |
| A012.4 | accepted | 20/12/2026 | `open.md` S4 (`cyl2860`'s drive); `plan.md` Part 2 *020 with the pulls at about 20 °C* |
| A012.5 | accepted: the one-count fact corrected; the design built with four deviations, argued — **the bench-only writes disputed, the owner decides** | 20/12/2026 | `ecu/README.md` *A factor for each cylinder*, *The idle's four bytes chosen over CAN*; `ecu/m59tel.py` (`tel5()`, `_fuel`, `build_wrap`, `checks_fuel`), `ecu/m96asm.py`, `ecu/m59img.py`, `ecu/cylfuel.py` (`--select`, `check_select`, `measure`), `ecu/cyl_recipes.json`; `tools/ecufuel.py`, `tools/ecuframe.py` (`fuel_status`, `selection`, `report_selection`); the tests of each; `plan.md` Part 1 and Part 2 *`…-tel5`*; `CLAUDE.md` (the bus rule, the filter); `open.md` S4 |
| A012.6 | accepted; nothing to change | 20/12/2026 | — |
| A013.1 | accepted | 20/12/2026 | `tools/ecuframe.py` (`starts`, `selection`, `report_selection`), `ecu/cylfuel.py` (`measure`); `tools/test_ecuframe.py`, `ecu/test_cylfuel.py`; `plan.md` Part 2 *How it is read*; `ecu/README.md` *The idle's four bytes chosen over CAN* |
| A013.2 | accepted | 20/12/2026 | `tools/changecheck.py` (`weak14n`, `weak23n`), `tools/swellscan.py` (`floors`), `captures.csv` (filled back); `tools/cylscan.py --windows`, `tools/test_cylscan.py`; `plan.md` Part 2 *The same counts on every stop*, *After a change* (sets A and B) |
| A013.3 | accepted; **the replicate open, the owner's** | 20/12/2026 | `plan.md` Part 2 *What one evening can show*, *After a change*; `docs/proposals.md` C11 |
| A013.4 | accepted | 20/12/2026 | `tools/ecufuel.py` (`--expect`, `as_expected`), `tools/test_ecufuel.py`; `plan.md` Part 1 *Next* step 2; `ecu/README.md`; `CLAUDE.md` (the tool's line) |
| A014.1 | accepted | 20/12/2026 | `evidence.md` S1 *No swell of 3 since the fuel images* |
| A014.2 | accepted | 20/12/2026 | `open.md` S1; `plan.md` Part 2 *What one evening can show* |
| A014.3 | accepted | 20/12/2026 | `evidence.md` S1 *`cyl2860` read*; `plan.md` Part 2 *What one evening can show* |
| A014.4 | accepted | 20/12/2026 | `open.md` S29 *From the frame* |
| A014.5 | **taken in by the owner, with B kept: base → A → F → B** | 20/12/2026 | `plan.md` Part 1 *Next* (step 5), Part 2 *Set F — why*, *After a change* (`tel5-F`); `evidence.md` *Where it stands* |
| tel6.1 | accepted on the ECU's side; the converter's half built (tel6.10) | 20/12/2026 | `ecu/m59tel.py` (`cylconfig`), `tools/ecufuel.py` (`--unshown`); `ecu/test_m59tel.py`, `tools/test_ecufuel.py` |
| tel6.2 | accepted | 20/12/2026 | `ecu/m59tel.py` (`build_wrap` under `tel6()`), `ecu/m59img.py` (`FUELSEL6_WRAP`), `ecu/cylfuel.py` (`check_select`, `_save_states`); `ecu/README.md` *The idle's four bytes saved* |
| tel6.3 | accepted | 20/12/2026 | `ecu/m59tel.py` (`build_sel`, `checks_tel6`), `tools/ecufuel.py` (`--save`, `--restore`, `--persistent`); `ecu/README.md` |
| tel6.4 | accepted; **the combined limit, the authorisation and an unlogged reset the owner's**; the ECU-side gesture (C13) declined by him | 20/12/2026 | `ecu/m59tel.py` (`SUM_LOW`, `SUM_HIGH`, `MARK`, `RESET_WHY`); `ecu/README.md`; `docs/proposals.md` *Declined* |
| tel6.5 | accepted; **retention unproven until the car** | 20/12/2026 | `ecu/m59tel.py` (`KAM`, `record6`, `evaluate6`, `window_named`); `ecu/README.md` *The idle's four bytes saved*, *How the fault memory is cleared* (corrected) |
| tel6.6 | accepted; **release 2 since 20/12 late night**, release 1 kept in the manifest as superseded | 20/12/2026 | `ecu/m59tel.py` (`status6`, `request6`, `TEL6_FRAMES`), `ecu/tel_releases.json`, `ecu/test_tel_releases.py`, `ecu/cylfuel.py` (`--save`) |
| tel6.7 | accepted; the real gaps the car's — **release 1 sent no status before the start after its first two (the car, 20/12 evening); put right in release 2, with a three-frame burst where a burst leaves no window** | 20/12/2026 | `ecu/m59tel.py` (`_late`, `HOOK_RUN`, `Ecu6.cycle`, `checks_tel6`); `ecu/README.md` *Release 1: two statuses after the key* |
| tel6.8 | accepted | 20/12/2026 | `tools/ecufuel.py`, `tools/ecuframe.py` (`status_of`, `selection`), `ecu/cylfuel.py` (`measure`); their tests; `CLAUDE.md` (the filter, the tool's line) |
| tel6.9 | accepted in what the desk can give; **`…-tel6` taken into the plan by the owner** | 20/12/2026 | `ecu/README.md` *The idle's four bytes saved* (*What the desk checked*, *Not checked*); `plan.md` Part 1 *Next*, Part 2 *`…-tel6` — why*, *After a change*; `evidence.md` *Where it stands* |
| tel6.10 | accepted; **built and on `main`, not flashed** — the part's filter, the display and the host replay not checked | 20/12/2026 night | canfuel [`a8803c8`](https://github.com/PoJD/canfuel/commit/a8803c8), [`456b0db`](https://github.com/PoJD/canfuel/commit/456b0db); mfd15 [`177b511`](https://github.com/PoJD/mfd15/commit/177b511), [`2d7f712`](https://github.com/PoJD/mfd15/commit/2d7f712) (the page, the owner's choice over the brief's); `docs/proposals.md` E10 |
| A015.1 | accepted | 21/12/2026 | `evidence.md` S1 *The mixture by cylinder, from the front probe*, *Where it stands* |
| A015.2 | accepted; **H4 kept fifth, its reading of a mixture not a quantity argued** | 21/12/2026 | `evidence.md` S1, *Where it stands*, H4, the ranking; `docs/proposals.md` C14 (`plan.md` *Next* since 21/12) |
| A015.3 | accepted | 21/12/2026 | `tools/ecuframe.py` (`selection`, `report_selection`), `tools/livepage.py`, `tools/livepage.html`; `tools/test_ecuframe.py`, `tools/test_livepage.py`; `ecu/README.md`; `plan.md` Part 2 |
| A015.4 | accepted | 21/12/2026 | `tools/probecyl.py` (`stop_rows`, `write_table`, `--windows`); `tools/test_probecyl.py` |
| A016.1 | accepted; **release 4 withdrawn, release 5 built, not written** | 21/12/2026 night | `ecu/m59tel.py` (`WORK`, `build_trim`, `odd_words`, `checks_tel8`), `ecu/m96asm.py` (`Asm._even`, `OddWord`), `ecu/m59img.py`, `ecu/tel_releases.json`; `ecu/test_m59tel.py`; `ecu/README.md` *What the audit changed* |
| A016.2 | accepted; the check at every send added, mine | 21/12/2026 night | `ecu/m59tel.py` (`sound`, `near`, `trim_near`, `trim_move`, `evaluate6`, `build_sel`); `ecu/README.md` *A status the code cannot vouch for*; `tools/ecuframe.py` (`selection`), `tools/test_ecuframe.py` |
| A016.3 | accepted: the cells moved to kept RAM; **the controller's behaviour not settled, no longer asked** | 21/12/2026 night | `ecu/m59tel.py` (`T_N`, `T_LAST`, `T_SETTLE`); `plan.md` Part 1 *Next*, Part 2; `ecu/README.md` *Reading its captures* |
| A016.4 | accepted; **a running SET only standing at the idle — the owner's to overturn**; the clearing's frame left (`proposals.md` C21) | 21/12/2026 night | `ecu/m59tel.py` (`request`, `t_listen`, `Ecu6._frame`), `tools/ecufuel.py` (`--release`), `tools/test_ecufuel.py`; `plan.md` Part 1 *Next*; `ecu/README.md` *The requests with the engine running*; `CLAUDE.md` |
| A017.1 | accepted; **release 5 withdrawn, release 6 built, written 21/12 night after A018**; release 3 has the same branch | 21/12/2026 late night | `ecu/m59tel.py` (`build_sel`, `fault`, `checks_tel8`), `ecu/m59img.py`, `ecu/tel_releases.json`; `ecu/test_cylfuel.py`, `ecu/test_m59tel.py`; `ecu/README.md` *What the audit changed again*; `plan.md` |
| A017.2 | accepted; the loss applied to releases 2 and 3 too | 21/12/2026 late night | `tools/ecuframe.py`, `tools/livepage.py`, `tools/livepage.html`; their tests; `ecu/README.md` *Reading its captures* |
| A017.3 | accepted | 21/12/2026 late night | `tools/probecyl.py` (`held_bytes`, `stop_rows`, `write_table`), `tools/test_probecyl.py` |
| A018 (conditional GO for release 6; no finding) | accepted; written and driven the same night — the drives beyond its clearance, the owner's decision | 22/12/2026 | `ecu/README.md` *Read on the car*; `open.md` S1; `plan.md` |
| A019.1 | accepted; **on the new captures A1 stands against a map of cells, and against a map read between its points the network is a draw** (read after the score) | 27/12/2026 | `lab/airnet.py` (`candidates`, `counts`, `MapIntake`, `held`, `MapLines`), `lab/air-net.json`, `lab/held.py` (A1, A2, `air_after`), `lab/held.json`, `lab/test_airnet.py`, `lab/test_held.py`; `lab/README.md` *Step 2*, *Held to captures they never saw* |
| A019.2 | accepted; **the four held-out captures are what the models were developed on** (added here); **on the new ones the hybrid's touch holds, the cell's 11 % after five seconds is not shown and the cell drifts at release 13's hot idle** | 27/12/2026 | `lab/held.py` (`FROZEN`, `speed`, `touch`; S1, S2), `lab/held.json`, `lab/engine.py` (`missed`), `lab/test_held.py`; `lab/README.md` *Step 3*, *Held to captures they never saw*; `docs/proposals.md` F15 |
| A019.3 | accepted; **on release 13's stops the burn's network is worth no more than a line of three numbers** | 27/12/2026 | `lab/held.py` (`burn`, `Controller`, `order`; B1, B2), `lab/held.json`, `lab/test_held.py`; `lab/README.md` *Step 5*, *Held to captures they never saw*; `evidence.md` S1 *The probe's threshold tried* |
| R6 (release 6 and C14's evening, forty findings) | **all accepted** — X04.4 in part, X01.2 as a limit; the tools put right (R02.1, E03.1, E03.2, X04.1–X04.4, X05.1, X05.2, E08.1, D01.1, D02.1, D02.2, E09.1, E09.2, E07.1, X03.1); **nothing changed in the ECU or the converter** (E02.1 → C62, X01.1 and X02.1 → E13); C14's readings narrowed | 27/12/2026 | `tools/livepage.py`, `livepage.html`, `ecufuel.py`, `ecuclear.py`, `probecyl.py`, `framecheck.py`, `aftercapture.py`, `displaylog.py`, `swellscan.py`, `changecheck.py` (`high_look`), `captures.csv`; `ecu/flash_m59.py`, `writewatch.py`, `sparkmap.py`, `cylfuel.py`, `test_tel_releases.py`, `README.md`; the tests of each; `evidence.md` S1 *What the audit narrowed in it*, S4; `docs/proposals.md` C62, E13 |
| A020 K01.1 | accepted | 27/12/2026 | `ecu/m59tel.py` (`display_fours`), `ecu/test_m59tel.py`; `display.csv` (27/12's row) |
| A020 K01.2 | accepted; **one window in a thousand on the car's own evaluations** | 27/12/2026 | `ecu/cylfuel.py` (`trim_replay`'s words) |
| A020 K02.1 | accepted; **the pairs are not dependent, the verdict is near its margin and a hot stop's** | 27/12/2026 | `tools/abtest.py` (`air_of`, the verdict's line), `tools/test_abtest.py`; `evidence.md` *Where it stands*, S1 *The injection's end closed*; `docs/proposals.md` C60 |
| A020 K03.1 | accepted; the text had it, the interval added | 27/12/2026 | `refuted.md` D21 (S4 then) *Release 13's drive* |
| A020 K03.2 | accepted; **16, by one selection now kept in the tool** | 27/12/2026 | `tools/closedflag.py` (`steady`), `tools/test_closedflag.py`; `refuted.md` D21 (S4 then) *Release 12's drive*, *Release 13's drive* |
| A020 K04.1 | accepted | 27/12/2026 | `evidence.md` *Where it stands*; `refuted.md` D21 (S4 then) *Release 13's drive* |
| A020, beside the findings (the predictions' commits, the line's three coefficients, the label and the bytes) | accepted | 27/12/2026 | `evidence.md` S1 *What made release 13's stops calmer* |
| A021.1 | accepted; **one stop begun at 24 °C has five cool pairs, not thirteen — added here**; the 25 °C the order could begin at made 16 °C by the owner the same day | 27/12/2026 | `plan.md` Part 1 *Next*, Part 2 *The earlier injection in cool air* (*How it is read*); `tools/abtest.py` (`band_judged`, `band_words`), `tools/test_abtest.py`; `docs/proposals.md` C60 |
| A021.2 | accepted | 27/12/2026 | `ecu/m59tel.py` (`display_unclipped`, `display_four`, `display_fours`' words), `tools/ecufuel.py`, `ecu/test_m59tel.py`, `ecu/README.md` |
| A021.3 | accepted, as the maintainer's decision the review records | 27/12/2026 | `open.md` (written anew, today's state alone), `evidence.md` (new: everything it held); every reference to it in the documents, the tools and `CLAUDE.md` |
| A021.4 | accepted | 27/12/2026 | the K03.2 response, below |
| A022.1 | accepted; **on release 13's hot stops the supply's rule finds half the fan, and why — added here**; which rule the order is read on is the owner's (F19 and F24: **a second either rule finds, from 28/12/2026**, the supply's beside it) | 27/12/2026 | `tools/abtest.py` (`fan_by_steps`, `together`, `orders_read`, `second_lines` — `beside_lines` and `FAN_RULE` from 28/12 —, `astride`), `tools/test_abtest.py`; `plan.md` Part 2 *The earlier injection in cool air*, Part 1 and 2 *The ribbed belt's tensioner*; `evidence.md` S1 *The injection's end closed*, *The probe's threshold tried*; `docs/proposals.md` F19 |
| A022.2 | accepted; the request and the capture stay two programs | 27/12/2026 | `tools/ecutry.py` (`--kept`), `tools/test_ecutry.py`; `tools/abtest.py` (`first_block`, `first_lines`); `plan.md` Part 1 *Next*, Part 2 |
| A022.3 | accepted; **the centre moved in release 14** (129 / 127 / 138 / 130, cylinder 3 two steps from 140; the owner, 27/12) | 27/12/2026 | `tools/livepage.py` (`trim_room`, `trim_held`), `livepage.html`, `tools/test_livepage.py`; `ecu/tune_recipes.json`, `ecu/README.md` *Release 14*, `plan.md` *Release 14* |
| A022.4 | accepted as read and run; **built into release 14** (the owner, 27/12): the window dropped where the setting really changes | 27/12/2026 | `ecu/m59try.py` (`build_order`, `_order_checks`), `ecu/tel9_code.json` version 5, `ecu/README.md` *Release 14* |
| A022.5 | accepted; **the table is the generic reader's freeze frame, read by its mode 02 and kept in the EEPROM — added here**; "no freeze frame on this ECU" put right | 27/12/2026 | `ecu/README.md` *The conditions at a fault*; `vcds.md`, `evidence.md`, `open.md`, `refuted.md` (the four places that said it); **every slot on the fault page from release 14** (the owner, 27/12): `ecu/m59try.py` (`page`), `ecu/m59tel.py` (`freeze_cells`), `ecu/frames.md`, `tools/ecuframe.py --faults` |
| A022.6 | accepted; **built into release 14** (the owner, 27/12): the sums and the count held to a check, a window that does not fit thrown and counted — with R6 E02.1 | 27/12/2026 | `ecu/m59tel.py` (`sums_check`, `checks_tel8`), `ecu/m59try.py` (`sums`, `seal`), `ecu/README.md` *Release 14* |
| A022, the eleven work items and the diagnostic proposals | taken where they are new (C63 to C66, F19, F20); the rest answered below | 27/12/2026 | `docs/proposals.md` |
| A023.1 | accepted; the strict reading is the tool's own, no option | 27/12/2026 | `tools/firstlook.py` (`own_state`, `--later`), `tools/test_firstlook.py`; `plan.md` Part 1 *Next* |
| A023.2 | accepted; one reader for both | 27/12/2026 | `tools/ecuframe.py` (`Freeze`), `tools/livepage.py`, `tools/test_ecuframe.py`, `tools/test_livepage.py` |
| A023.3 | accepted; **with the intake air's map the step is larger than reckoned — added here**; **release 14 built anew for it** (the owner, 27/12) | 27/12/2026 | `ecu/tune_recipes.json`, `ecu/tel_releases.json`, `ecu/preflash.json`, `ecu/README.md` *The flag's step above 4,000 rpm*, `ecu/changelog.md`; `plan.md` Part 2 *Release 14* |
| A023.4 | accepted for the readers; the frame as it is | 27/12/2026 | `tools/ecuframe.py` (`Freeze.state`, `report_faults`), `tools/firstlook.py`, `tools/livepage.py`; `ecu/frames.md`; `plan.md` Part 2 |
| A023.5 | accepted | 27/12/2026 | `ecu/README.md` *Release 14*, `ecu/m59tel.py` (`checks_tel8`) |
| A024.1 | accepted | 27/12/2026 | `tools/livepage.py`, `tools/test_livepage.py` |
| A025.1, A025.2 | accepted | 27/12/2026 | `tools/livepage.py`, `tools/test_livepage.py` |
| A026.1 | accepted | 27/12/2026 | `tools/livepage.py` (`_settle`), `tools/test_livepage.py` |
| A027.1 | accepted; **release 16 built anew for it**, the reviewed build not to be written; the common step's same order since release 10 found beside it, the next image's at his word | 28/12/2026 | `ecu/m59tune.py` (`emit_cyl`, `step`), `ecu/tel9_code.json`, `ecu/preflash.py` (`guarded`, format 12), `ecu/preflash.json`, `ecu/tel_releases.json`, `ecu/changelog.md`, `ecu/README.md` *Release 16*; `plan.md` *The next image* |
| A027.2 | accepted; the real runs moment by moment give the stored counts | 28/12/2026 | `ecu/m59shift.py` (`kept_model`, `low_end`), `ecu/preflash.py` (`upshift`), their tests |
| A027.3 | accepted | 28/12/2026 | `tools/tunestep.py` (`fresh`), `tools/test_tunestep.py` |
| A027.4 | accepted; one last line for the whole record | 28/12/2026 | `tools/tunestep.py` (`judge_cyls`, `keep`), `tools/test_tunestep.py` |
| A027.5 | accepted; the clock moves no count; **"carried" and LEAN are the controller's own seconds now — added here** (release 15 at 3 of 40 by it, release 16 at 0) | 28/12/2026 | `ecu/m59replay.py` (`replay`, `CARRY_S`), `tools/tipinscan.py` (`low_for`), their tests; `ecu/README.md` *The ECU at the desk driven by a recording* |
| A027.6 | accepted | 28/12/2026 | `tools/knockbus.py`, `tools/test_knockbus.py` |
| A028.1 | accepted | 29/12/2026 | release 18: `ecu/m59tune.py` (`LIVE`), `ecu/preflash.py` (format 14); `ecu/README.md` *Release 17*, *Release 18* |
| A028.2 | accepted | 29/12/2026 | release 18, the same |
| A028.3 | accepted | 29/12/2026 | release 18, the same |
| A028.4 | accepted | 29/12/2026 | `ecu/changelog.md` |
| A029.1 | accepted | 29/12/2026 | `refuted.md` D21 *What the spark of each cylinder's own bought* |
| A029.2 | accepted | 29/12/2026 | `plan.md` step 1 and Part 2 *What the days on the display are read for* (both at `d300a11`; the step done 29/12); `refuted.md` D21; `open.md` |
| A029.3 | accepted; no image for it | 29/12/2026 | `../proposals.md` C79; `ecu/README.md` *Release 18* |
| A029.4 | accepted | 29/12/2026 | `tools/idleair.py`, `tools/livepage.html`, `tools/test_idleair.py`; `plan.md`, *The converter's 10.0* (the converter's part) |
| A029.5 | accepted | 29/12/2026 | `plan.md` Part 2 *Release 18*, *Read*; `evidence.md` S1 |
| A029.6 | accepted | 29/12/2026 | `tools/firstlook.py`, `tools/test_firstlook.py` |
| A030.1 | accepted | 29/12/2026 | `plan.md` step 1 and Part 2 *What the days on the display are read for* (both at `d300a11`; the step done 29/12); `refuted.md` D21 (the table); `open.md` |
| A030.2 | accepted | 29/12/2026 | `../proposals.md` C79; `ecu/README.md` *Release 18* |
| A030.3 | accepted | 29/12/2026 | `tools/firstlook.py`, `tools/test_firstlook.py` |
| A030.4 | accepted | 29/12/2026 | `tools/idleair.py` (`GAP_S`), `tools/test_idleair.py` |
| A030.5 | accepted | 29/12/2026 | `ecu/preflash.py` (`nothing_for`), `ecu/test_preflash.py` |
| A031.1 | accepted; two captures as recorded move too — added here | 29/12/2026 | `tools/idleair.py` (`Track._left`), `tools/test_idleair.py` |
| A031.2 | accepted | 29/12/2026 | `refuted.md` D21 |
| A031.3 | accepted | 29/12/2026 | `../proposals.md` C79 |
| A032.1 | accepted | 29/12/2026 | `plan.md` Part 2, F2; `evidence.md` S1 |
| A032.2 | accepted | 29/12/2026 | `tools/idleair.py` (`Track.states`), `tools/test_idleair.py` |
| A033.1 | accepted | 29/12/2026 | `plan.md` Part 2, F2; A032.1 below |
| A034.1 | accepted | 30/12/2026 | `tools/livepage.py` (`Knocks`), `tools/livepage.html`, `tools/test_livepage.py` |
| A034.2 | accepted | 30/12/2026 | `ecu/README.md`, *What 0x480's counter counts*; `evidence.md` S1, *The ECU's own command, off the bus*; canfuel's `fuel-check.md` |
| A034.3 | accepted | 30/12/2026 | `ecu/m59tune.py` (`fold_between`), `ecu/test_m59tune.py`; `ecu/README.md` and `plan.md`, *Release 19* |
| A035.1 | accepted; the difference is the factory's limit against its background's moment, no change of the image | 30/12/2026 | `ecu/preflash.py` (`_knocked`, `_beside`, `KNOCK_LATE`), format 18; `ecu/README.md`, *The gate before a write* |
| A035.2 | accepted; **release 19 built anew** | 30/12/2026 | `ecu/m59try.py`, `ecu/tel9_code.json`, `ecu/preflash.py` (`cut_again`); `ecu/README.md`, *The crank's teeth on the fuel cut* |
| A035.3 | accepted | 30/12/2026 | `tools/ecuframe.py` (`own_counts`), `tools/test_ecuframe.py` |
| A035.4 | accepted | 30/12/2026 | `tools/teethscan.py`, `tools/livepage.html`; `plan.md` Part 2 *Release 19*; `ecu/README.md` |
| A035.5 | accepted | 30/12/2026 | `tools/firstlook.py`, `tools/ecuframe.py`, their tests; `plan.md` Part 2 *Release 19* |
| A035.6 | accepted | 30/12/2026 | `tools/teethscan.py`, `lab/compress.py`, `tools/test_teethscan.py` |
| A035.7 | accepted | 30/12/2026 | `ecu/preflash.py` (`by_phase`), `ecu/test_preflash.py`; `ecu/README.md`, `ecu/changelog.md` |
| A035.8 | accepted | 30/12/2026 | `tools/livepage.py` (`Knocks`), `tools/test_livepage.py` |
| A035.9 | accepted | 30/12/2026 | `lab/bus.py`, `lab/dyno.py` (`slip`, `_compare`), `lab/README.md` |
| A035.10 | accepted | 30/12/2026 | `lab/bus.py` (`use`), `lab/dyno.py`, `lab/test_dyno.py`, `lab/README.md` |
| A035.11 | accepted | 30/12/2026 | `tools/revmatch.py`, `lab/dyno.py` (`shift`), their tests |
| A036.1 | accepted | 31/12/2026 | `tools/faultwords.py`, `tools/test_faultwords.py`; `plan.md` Part 1 *If P0016 ever comes*, Part 2 *Release 20*; `ecu/README.md`, *A fault for a moved camshaft*; `ecu/changelog.md`; `open.md` |
| A036.2 | accepted; the "as P0321's" was wrong | 31/12/2026 | `ecu/preflash.py` (`on_page`, `unlike`, `moved`), format 20, release 20 through it again; `ecu/README.md` |
| A036.3 | accepted | 31/12/2026 | `ecu/README.md`, *A fault for a moved camshaft*; `plan.md` Part 2 *Release 20* |
| A036.4 | accepted | 31/12/2026 | `plan.md` Part 2 *Release 20* |
| A036.5, A036.5a, A036.5b | accepted | 31/12/2026 | `tools/ecuframe.py` (`heard_knocks`, `_placed`, `loudness`), `tools/test_ecuframe.py` |
| A036.6 | accepted | 31/12/2026 | `tools/ecuframe.py` (`report_loudness`); `refuted.md` D21, D22; `evidence.md` S17; `open.md`; `plan.md`; `docs/proposals.md` C87; `ecu/README.md` |
| A036.7 | accepted; the scatter left out, on purpose | 31/12/2026 | `lab/beside.py` (B0), `lab/drive.py` (`scattered`), `lab/test_beside.py`; `lab/README.md` |
| A036.8 | accepted | 31/12/2026 | `lab/beside.py` (`again`, `one_draw`, `answer`, `passed`, `named`), `lab/test_beside.py`, `lab/beside.json`; `lab/README.md` |
| A036.8a | accepted | 31/12/2026 | `lab/beside.py` (`named`, `contrast`, `answer`, `one_draw`, `again`), `lab/test_beside.py`; `lab/README.md` |
| A036.8b, A036.8c | accepted | 31/12/2026 | `lab/beside.py` (`again`, `figure`), `lab/test_beside.py` |
| A036.8b.1, A036.8c.1 | accepted; the replay is the auditor's to change | 31/12/2026 | — |
| A036.9 | accepted | 31/12/2026 | `lab/beside.py` (`_apart`, `Band`), `lab/test_beside.py`, `lab/beside.json`; `lab/README.md` |
| A037.1a | accepted; **release 21 built anew**; the 6° room of all four, full throttle too, kept on the owner's word | 1/1/2027 | `ecu/m59try.py` (`HUM_PLATE`, `hum_limit`), `ecu/tel9_code.json`; `ecu/README.md`, *Cylinder 2's sound at 2,000 to 3,000 rpm*; `ecu/changelog.md`; `plan.md` Part 2 *Release 21* |
| A037.1b | accepted | 1/1/2027 | `ecu/preflash.py` (`sounded`, `room`, `hum`), `ecu/test_preflash.py`, `ecu/preflash.json`; `ecu/README.md`, *The gate before a write* |
| A037.1c | accepted | 1/1/2027 | `ecu/changelog.md` |
| A037.2a to A037.2d | accepted | 1/1/2027 | `tools/liftscan.py` (`planned`, `pace_at`, `releases`, `ratio`, `half`), `tools/test_liftscan.py`; `plan.md` Part 2 *Release 21* |
| A037.2e | accepted | 1/1/2027 | `tools/liftscan.py` (`span`), `tools/test_liftscan.py` |
| A037.3a, A037.3b | accepted | 1/1/2027 | `tools/ecutune.py` (`session`, `verdict`), `tools/test_ecutune.py` |
| A037.3c | accepted | 1/1/2027 | `tools/livepage.py`, `tools/test_livepage.py` |
| A037.3d | accepted | 1/1/2027 | `ecu/preflash.py` (`read_as`, `top`), `ecu/test_preflash.py` |
| A037.3e | accepted | 1/1/2027 | `ecu/tel_releases.json` |

---

## A001 — Can the planned test recognize an improvement? (`fuel134b` against `79`)

Review of 15/12/2026 at [`541c4ee6`](https://github.com/PoJD/canfuel/commit/541c4ee6); read at `main` [`1c77829`](https://github.com/PoJD/canfuel/commit/1c77829), where
`tools/changecheck.py`'s `noise()`, `compare()` and `outcome()` and the
`79` rows of `captures.csv` and `cylinders-share.csv` are unchanged since
the reviewed revision. No capture after `79` exists yet, so nothing was
read before this response.

### A001.1 — Separate the practical limits from the noise test: **accepted**

**Checked** independently of the review's script: a synthetic capture 80
(the event set, one figure filled) appended to `captures.csv`'s rows up to
`79` and passed through the real `changecheck.compare(rows, "80", key,
base=["79"])` and `outcome()`:

| key, trial | z | verdict | |Δ| needed |
|---|---:|---|---:|
| `weak23` 0.00 (expect −) | −0.632 | not shown | 17.406 |
| `weak23` 3.50 (expect −) | −0.230 | not shown | 17.406 |
| `weak14` 3.50 (expect =) | +0.264 | as predicted | 15.508 |
| `d2` −5.00 (expect +) | +0.510 | not shown | 10.556 |

The same numbers as the review's. `weak23`'s noise rests on exactly
`NOISE_PAIRS` = 5 unchanged pairs (after `29`, `30`, `57`, `58`, `61`:
5.87, 5.23, 7.22, 12.41, 3.05; median 5.87), against a largest possible
fall of 5.50 from `79`: a fall of pair 2/3 **cannot** be shown by one
drive, and `weak14=` holds for any value under about 17, so "as
predicted" there means no movement detected, not the limit of 3 met.
The gap in the decision rule is real: 134 is kept only when every term
is met, 136 needs 3 to swell, 138 needs 2 under −10 % — 2 recovered, 3
calm and a missed term (pair 1/4, the grade, the seat) falls through.

**Applied**: the predictions and their `--expect` unchanged; the
figure, the term and the noise verdict reported apart; the pairs read on
their limits alone; the open case named **undecided**, a repeat drive
discussed with the owner before the result is put down to the fuel; the
noise threshold not retuned. **No tool change**: `check` already prints
the figure beside the verdict, and the limits are per change, written in
`plan.md` — a `--limit` option would only restate them. Weighed and not
done.

### A001.2 — Two baselines for cylinder 2: **accepted**

**Checked**: `cylinders-share.csv` `79` `a2` = −9.32 (`cylshare.py`
panel A: `cylscan.deviation()` over `swellscan.py`'s 30 s windows, the
median window, against the mean of 1, 2 and 4); `captures.csv` `79` `d2`
= −7.69 (`swellscan.py`'s summary: the mean of the named windows'
`d2`, against all four). The prediction's "above −6 % (`79` −9.3
against 1, 2 and 4)" is `a2`; `d2+@H0` scores `d2`. "A long stretch"
had no duration. `cylscan.py --minutes` on `79` (against the four's
mean): 2 under −10 % in minutes 20–29 as printed (−10.0 to −15.0);
*corrected after the closing note below*: unrounded and before the cut,
minutes 21–28 (eight). Before minute 20 never under −10 (worst −9.8 at
minute 6), its dips coming when 3 rose out of a sink.

**Applied**: the −6 % limit read on `a2`, `d2+` reported on `d2`'s own
baseline as its own line; **a long stretch = five consecutive minutes or
more** under −10 % in `cylscan.py --minutes` before the cut — *a
decision*, since nothing measured fixes it: well under `79`'s
eight-minute run before the cut and longer than any dip of 2's outside
it, on the measure `79`'s "−10…−15 %" was read on. *As first written
here*: "longer than the two-minute run at 31–32, half its ten-minute
run" — 31–32 are after the cut and the ten minutes counted a rounded
−9.995 and the cut's minute. Written before any drive on `fuel134b`; the owner's to
overrule.

### A001, the closing note — the five-minute rule on unrounded, uncut minutes: **accepted**

`latest.md` at [`e7f82a5`](https://github.com/PoJD/canfuel/commit/e7f82a5) closes A001.1 and A001.2 and adds: compare the
unrounded deviation with −10 % for five consecutive full minutes before
the cut; `cylscan.py` prints −10.04 and −9.96 both as −10.0; exclude any
window crossing the cut.

**Checked**: `_fmt_dev()` formats `%+5.1f`. `deviation()` minute by
minute on `79`'s warm stop (the run `--minutes` reads): minute 20
−9.9948, 21–28 −10.13 to −14.67, 29 −14.97 with 1,445 cut strokes in it,
30 −8.33 with 279, 31–32 −10.38 and −10.20 after the cut (first cut
stroke at 1,745.5 s, 29.1 min). `--minutes` printed both cut minutes
like any other, the cut strokes left out but nothing to say so. **The
note caught an error of this file's**: the "ten minutes (20–29)" above
and in `plan.md` counted the rounded minute 20 and the cut's minute 29;
the run is eight minutes, 21–28. The rule's verdict on `79` is the same
(eight ≥ five).

**Applied**: `plan.md`'s rule reads unrounded values and excludes a
minute marked "cut in it"; `cylscan.py --minutes` now marks such a
minute "cut in it" and says in its help that the figures are rounded;
`test_cylscan.py` pins `79`'s two marked minutes and its eight
unrounded minutes under −10 %. The owner's page brought to the same.

---

## A002 — Drive 80, `fuel134b` (review of 15/12/2026 at `65013956`)

Read at `main` [`7e9e8ff`](https://github.com/PoJD/canfuel/commit/7e9e8ff) (the review's own commit on top of the
reviewed revision; nothing else changed). The review's replay
(`python3 -I docs/audit/engine-health/A002.py`, output to the
scratchpad) reproduces every figure it quotes; independently, the real
`cylscan.py` (`read`, `idle_runs`, `deviation`, the cut's names) minute
by minute on `79` and `80` gives the same six minutes of 2 under −10 %
on `80` (−11.780 to −18.115) and the same window counts. **The
decision stands**: the rule picks 138 with or without the transition
minute.

### A002.1 — Label the two intervals: **accepted**

**Checked**: whole run, the cut's strokes out, 1 +10.17, 4 +5.61, 3
−6.72, 2 −9.06 %; 4,665.73–6,195.73 s 1 +10.51, 4 +6.05, 3 −8.22, 2
−8.33 %, pairs 37/20,325 and 100/20,326 — the review's numbers. On the
pairs' interval 2 and 3 are nearly level; the documents had quoted the
whole run's four beside the interval's pairs as one scope.
**Applied**: `evidence.md` *Where it stands* and S1, *`fuel134b` read*, and
`idle-log.md`'s 15/12 evening entry now give both scopes, named.

### A002.2 — Limit the fuel claim; report the states on the repeat: **accepted**

**Checked**: minutes 14–18 3 −12.9, 2 −9.1 %, 3 11 and 2 4 weak
strokes; minutes 20–24 3 +2.1, 2 −17.2 %, 3 0 and 2 6 — the review's
table; the four sum to zero, so 3's +15.0 points are 2's −8.1 and 1's
and 4's −6.9 together. `d2` +0.48 (z +0.09) from `captures.csv`. 2's own
factor is the factory's on both images; its larger relative share at
134 came from the other three lowered. "Not its fuel" said more than one
drive each with unequal time in the states can carry. **Found beside
it**: `79` has the same late state — from about its 20th minute 3 at
−1.5…+2.8 % and 2 at −10.0…−14.7 % for nine minutes — so both drives
end their stop with 3 level and 2 low, and the averages of either
depend on how long that state lasts. **Applied**: `evidence.md` (*Where it
stands*, *Next*, S1), `plan.md` Part 2 (*`fuel134b` read*) and
`idle-log.md` say that the extra relative fuel did not prevent 2's
sustained weakness, a fuel share not excluded; the repeat's reading in
`plan.md` adds the time in each state, the first sustained crossing and
each cylinder's weak strokes in matching windows on `79`, `80` and the
repeat, beside the unchanged score. The prediction's `--expect` is
unchanged. Kept as Claude's view, for the owner: the late state's 2 is
lower in output, not in weak strokes (pair 2/3 3.8 → 1.5 per 1000), so
the five-minute rule partly reads 3 recovering.

---

## A003 — Spark and lambda test order (review of 15/12/2026 at [`56cfc5b`](https://github.com/PoJD/canfuel/commit/56cfc5b))

Read at `main` [`ff808a8`](https://github.com/PoJD/canfuel/commit/ff808a8) (the review's own commit on top of the
reviewed revision; nothing else changed).

### A003.1 — Isolate the comfort effect of four earlier steps on 138: **accepted in part; the order is the owner's**

**Checked**: `captures.csv` gives the review's figures — `72` the grade
46.8, the slow swing (`hunt_rpm`) 4.676 rpm rms, pair 2/3 9.88; `79`
43.2, 3.756, 5.50. `idle-log.md` records the seat on `72` (+8) as more
unrest than on −8, and no seat at +4 on any image: the comparison does
not settle +4 on 138, as the review says. `tools/weakcontext.py`'s
`SESSIONS` ends at `56`, and `--phase` pools 3 against the other three:
the lean-half figure in `open.md` S1 predates every fuel image.

**The order — not as proposed, by the owner's decision** (15/12 night):
the repeat of `fuel134` alone is left out and 138 goes back with the
spark 4 steps earlier at once (`fuel134-adv4`). Claude's view, kept for
the owner: the review's order is the cleaner experiment — with `79` the
only drive on 138 and `80` showing the weakness move from 3 to 2 inside
one stop, the spark's drive has one baseline and no measure of 138's
own spread. What follows from it is written before the drive
(`plan.md` Part 2 at 27bb6c3, *`fuel134-adv4`*): the drive reads the spark's own
figures (the advance, the air, the fuel, the throttle, the slow swing,
which the series measured per degree) and the seat, **not** whether the
spark moved the fault; a pair, 2's level or 3's floor that moves is
attributed to neither change; if +4 fails, `fuel134.bin` alone goes back
and that drive is the repeat after all.

**Later the same night the owner went further** (15/12 night): 138
stays and the spark goes **8 steps earlier at once** (`fuel134-adv8`),
dropped if the seat dislikes it whatever the grade; the step at 4 is
left out too, so a "no" has no point between to say where the seat
turns (`plan.md` Part 2 at 27bb6c3, *`fuel134-adv8`*). The table above lists
`fuel134-adv4`, written before it. **The spark before any lambda change in the car: accepted** — and nothing of
the loop was found in the code then (found 16/12, A006.2).

**The comfort criterion: accepted as written** — the seat's word before
any figure, the queues and the stop apart and the stop again after
minute 20, against `79` at a comparable load; a worse seat rules out +4
even with a better grade; an unmatched late state or load leaves that
part open; the states' durations, the first sustained crossing and
each cylinder's weak strokes in matching windows reported as for `80`
(A002.2), with the advance, the slow swing, the grade, the fuel and both
pairs.

**The lambda follow-up: accepted** — the lean half on `79` and `80` by
state, 2 and 3 apart with counts and denominators, the log mapping,
the alignment and the cut's names checked first, sparse cells left
inconclusive (`plan.md` Part 1, *Meanwhile*, item 4). **Run 15/12
night** (`evidence.md` S1, *The swing measured*): the log mapping checked
(each fuel image's one 014 033 003 log aligned on engine speed, `79` r
0.88, `80` r 0.69, the offsets 50.6 and 57.0 s), only the run the cut
names used (`cylscan.KNOWN_CUTS`; `79` 33.0 min, `80` 30.8), the state
minute by minute as the lower of 2 and 3. Each stop alone and every
state cell holds 0–11 weak strokes a cylinder and phase:
**inconclusive, as the review expected**. Pooled over `79` and `80`:
all four 4.9 against 1.8 per 1000 (none of 104 shifts as high), 2
3.3 × (one of 104), 3 1.55 × (15 of 104, not shown). Beside it, the
swing itself (a period of 1.2–1.5 s, about ±1.5 %; the three-group
logs sample it every 0.9 s, under its period) and its dose: at most
a third of 3's weak strokes (94 of 272) lie in its lean part on the
original's maps, and a scenario with that part at the middle's rate
gives about 14 % fewer (written "at most about a seventh … lie in its
lean part" until A004.1, which mixed the share with the scenario). **A smaller swing
compared alone: accepted in substance** — one change at a time; its
baseline is the image that stays after the spark step (`fuel134-adv4`
if it passes, `fuel134` if not) rather than 138 with the factory's
spark, since the owner's order puts the spark first. Combining the
swing with a spark change is not planned.

---

## A004 — What the lambda comparison can predict (review of 15/12/2026 at [`f951f8e`](https://github.com/PoJD/canfuel/commit/f951f8e))

Read at `main` [`6f676e9`](https://github.com/PoJD/canfuel/commit/6f676e9) (the review's own commit on top of the
reviewed revision; nothing else changed).

### A004.1 — Qualify the 14 % estimate and track cylinder 2 separately: **accepted**

**Checked**: the review's arithmetic on the published bins — 3's weak
strokes total **272** (the review estimated 276 from the rounded 34 %),
94 of them at or under −1 % in 5,036 strokes; at the middle's 11.1 per
1000 those bins would hold 55.9, so 38.0 fewer, **14.0 %** of 272
(`swingscan.scenario`, `tools/test_swingscan.py` pins it). 2's
lean/rich ratio against 3's on `79`–`80` pooled (15/1,896 and 5/2,052
against 10/1,898 and 7/2,059): **z +1.04** on the log scale with
Poisson errors (`swingscan.ratio_z`) — the separate shifted controls
did not test the difference, as the review says, and the difference is
not shown. **The wording was wrong**: `open.md` called the 14 % "the
ceiling of anything the loop can do", and *Where it stands*, *Next*,
`plan.md` and the A003.1 entry said "at most about a seventh … lie in
its lean part", mixing the observed share (a third) with the scenario.
A changed controller can move the other bins' rates too, and a phase
association does not show the engine's answer to a change of the loop.

**Applied**: the 14 %, the 8–9 % (half the swing) and the 15 % (a mean
1 % richer) are written as scenarios for 3 on the original's maps,
conditional on the rate following the controller's value, and as saying
nothing for 2 on the fuel images or for the seat, wherever they stood
(`evidence.md` *Where it stands*, *Next*, S1 *The swing measured*;
`plan.md` *Meanwhile* item 4 and *The spark on top, read again*; the
A003.1 entry corrected where it stands). The next comparable stop
(`fuel134-adv4`) reports 2 and 3 apart — weak strokes and strokes in
each phase, by the stop's state and by load, on `79`, `80` and the new
drive — beside all four's rates and the seat's word taken before the
scores; sparse cells are left open (`plan.md` at 27bb6c3, *`fuel134-adv4`*). **The
analysis is kept** as `tools/swingscan.py` (`shape`, `dose`, `phase`;
the bins, the alignment, the state and load splits and the scenario's
arithmetic in its docstring), its pure parts tested; run on the real
data `shape` on the three 001-alone logs and `phase 79 80` give the
published figures exactly, and so does `dose` on `29`–`56` (every bin
and count; the scenario 272, 34.6 %, 14.0 %). The owner's order (138 +4
first, any loop change alone against the image that stays) is unchanged.

---

## A005 — Drive 81 on `fuel134-adv8` (review of 16/12/2026 at [`ce0a6c6`](https://github.com/PoJD/canfuel/commit/ce0a6c6))

Read at `main` [`34c76c3`](https://github.com/PoJD/canfuel/commit/34c76c3) (the review's own commit on top of [`ce0a6c6`](https://github.com/PoJD/canfuel/commit/ce0a6c6)
and the test restructuring [`97c6c8d`](https://github.com/PoJD/canfuel/commit/97c6c8d), which touched no engine-health
tool but `coastscan.py`'s reading of a file). The review's script was
run read-only (`python3 -I docs/audit/engine-health/A005.py`) and
reproduces every figure it quotes; each was then re-derived with the
project's own tools as below. Its opening paragraph (the observation
plan kept; one comparison cannot isolate the spark from the load, the
meter's state or the drive's history; the comfort not shown to be
better combustion) agrees with what `open.md` and `plan.md` say and
needed nothing.

### A005.1 — Report 014's exposure and reconcile the depth sample: **accepted**

**Checked, exposure**: with `changecheck.py`'s own filter (warm standing
idle, the A/C off, `CUT_CLEAR_S` from the cut), 014's recognition was on
for **11.8 of the 27.6 minutes** of `81`'s warm idle it sampled
(43 %); on the long stop alone to 5 s before the padded cut mask,
**656 of 1,561 s (42 %), 45 events, 4.12 a minute on** — the review's
655.96 s, 45 and 4.116 exactly; the published 4.07 is 48 events over
707 s, the 51 s after the reconnection included, as the review says.
`79` and `80` had it on for 1,739 of 1,740 s and 1,549 of 1,549 s of
the same window (1.97 and 2.29 a minute on). **The finding goes
further than the review's table**: run over every capture with 014 at a
warm idle, the coverage is 83–100 % on all but three — `45` (5 %, the
hydrogen clean), **`72` (31 %) and `81` (43 %), the only two images
with the idle's spark 8 steps earlier**. Within `81` the advance does
not tell the two apart (003's median 9° whether recognition is on or
off) and the load only loosely does (014's 24.6 % off against 26.1 %
on; at 24 % it is off in 455 of 459 samples on `81` and on in 64 of 74
on `80`; on `72`'s warm stop off up to 27.5 %); what switches it is
*not known* from these logs. So `81`'s 4.1 a minute is a rate over the
43 % of the stop the ECU judged, conditional on that selection, and
says nothing of the rest — neither extrapolated nor read as zero.

**Checked, the depth sample**: `open.md`'s 1,004 intervals were every
pair of 014 samples in **any** named idle run of the capture (600–1000
rpm in both, recognition on, at least five strokes, no cut within 3 s),
not the warm stop alone as the text said: on `81` 705 in the long stop
before the padded mask, 54 after it, 2 within 5 s of it, and **243 in
the short idles of the drive, none with a rise**; `79`'s 2,373 and
`80`'s 2,613 were built the same way. The engine-speed offset used
(`cylscan.align`) is the header's, 144.53 s, so the alignment was not
at fault. The review's 787 is the long stop before and after the mask
without the engine-speed, stroke-count and count-not-falling filters.
**With one eligibility on all three** — the long stop to 5 s before
the padded mask, the filters above, `cylscan.misfires_014()`'s lag
window, the deepest stroke — a rise:

| | intervals | above −8 rpm | −8…−12 | −12…−18 | −18…−25 |
|---|---|---|---|---|---|
| `79` | 1,890 | 2/977 (0.2 %) | 21/740 (2.8 %) | 28/166 (17 %) | 5/7 |
| `80` | 1,681 | 2/864 (0.2 %) | 20/667 (3.0 %) | 32/138 (23 %) | 5/12 |
| `81` | 705 | 3/394 (0.8 %) | 13/238 (5.5 %) | 25/68 (37 %) | 4/5 |

The deepest stroke of an interval with a rise at a median −12.8,
−12.5, −13.5 rpm, of one without at −7.8, −7.8, −7.4; minute by minute
014's count against the bus's weak strokes r **0.64, 0.48, 0.70** (29,
26, 12 minutes with 20 intervals or more) — **not** the 0.26 / 0.36
against 0.64 published, which came from the mixed windows. The depth
association holds on all three; `81`'s higher rate at −12…−18 rests on
68 intervals in the 42 % of the stop recognition was on, and the last
bin on 5–12. And, as the review says, the deepest stroke of a window
does not identify the cylinder 014 counted.

**Applied**: `open.md` S3's two bullets rewritten on the table above
with the window and the filter named, the coverage beside `81`'s rate
there, in *Where it stands* and in *What 014 counts, by cylinder*;
`plan.md` Part 2's *Read* and `idle-log.md`'s 15/12 night entry
corrected where they stand; `vcds.md` gains the coverage finding beside
`deaktiv.`. **`changecheck.py` gains `cover014`** — recognition's share
of 014's warm-idle time, a circumstance printed beside `misf014` and
never flagged as a move — backfilled into every row of `captures.csv`
by the same `vcds_part()` (no other cell changed), pinned in
`test_changecheck.py`. From now on a drive's 014 rate is quoted with it.

### A005.2 — Distinguish the pre-cut phase sample: **accepted**

**Checked**: `swingscan.py phase 81` reads the whole idle run,
1,770–3,616 s, the 213 s after the cut of 4 and the reconnection
included — the published **2 11/844 lean against 3/870 rich, 3 12/840
against 5/868**. Through the same `capture_series()` and
`weakcontext.phase_bins()`, stopped at the padded mask (3,337.2 s):
**2 10/794 lean, 6/1,809 middle, 3/831 rich (3.49 ×); 3 12/792,
10/1,822, 5/829 (2.51 ×)** — the review's figures. The direction holds
on three and five rich strokes.

**Applied**: the scope is named where the figures stand (`evidence.md`
*Where it stands* and S1, `plan.md` Part 2, `idle-log.md`), the
pre-cut figures beside the whole run's, both descriptive. Nothing
follows for the lambda loop or the plan.

---

## A006 — Warm idle, common fuel correction and cylinder balance (review of 16/12/2026 at [`ff8270b`](https://github.com/PoJD/canfuel/commit/ff8270b))

Read at `main` [`bc8a4e4`](https://github.com/PoJD/canfuel/commit/bc8a4e4) (the review's own commit on top of [`9868ab5`](https://github.com/PoJD/canfuel/commit/9868ab5);
nothing else changed). Both scripts were run read-only:
`A006.py 79 80 81` reproduces every figure of A006.1 and
`A006_rom.py` on the owner's two images (SHA-256 checked against the
private artifact) passes all its checks. Each was then re-derived
without them, as below: A006.1 by a separate implementation, now
`tools/swingscan.py command`; A006.2 by **a disassembler of our own,
`ecu/m96dis.py`** (the MCS-96 instruction set; the step `plan.md`
*Meanwhile* asked for), every address the review names read in its
listing. Its opening paragraph (keep `81` as the reference; a smaller
swing and a richer mean are different questions) agrees with
`plan.md` and needed nothing.

### A006.1 — Separate the dose association from the result of a change: **accepted**

**Checked, the measure**: 0x480's counter as the ECU's per-injection
command. The injections inferred from it (each nonzero update q as
max(1, round(q/u))) against the strokes counted from engine speed to
the padded cut mask: **46,378 / 46,361, 41,333 / 41,317, 41,682 /
41,670** on `79`, `80`, `81` (the review's +16, +15, +11 count
intervals, not strokes) — so the counter is per injection and the
rounding finds the multiplicity; at idle an update carries one or two
(about 16 updates a second against 27 injections). Against detrended
033.1, the window centred on each sample: **r 0.679, 0.657, 0.654**,
the review's. Two variants that avoid the rounding do not decide: the
counter per stroke counted from engine speed is noisy (the 300 ms
window gains or loses a whole update), and single-injection updates
alone leave a third of the sample; on `81` both still put 3 at 1.9–4.2
low against high, on `79` neither shows anything. **The bands are not
an artefact of the window's cylinder mix** (on `81` 2's injections are
7 % smaller than the others'): every cylinder's strokes fall into the
three bands in the same proportions (`81`: 1 2,742/4,482/2,798, 3
2,782/4,455/2,809).

**Checked, the table** (`swingscan.py command 81`, my own code):
**3 51/2,782 low, 31/4,455 middle, 13/2,809 high (×3.96); 2 18/2,784,
26/4,438, 7/2,819 (×2.60); 1 ×1.02, 4 ×0.33**; by thirds and by load
as published; the scenarios 95 → 63 and 51 → 49 (`scenario()`, pinned
in `test_swingscan.py`). `79` and `80` as published (3 ×1.43 and
×2.98, 2 ×2.31 and ×2.20).

**Beyond the review — the whole corpus**: the counter needs no VCDS
log, so every long stop could be read. **On ten long stops on the
(*corrected by A007.4*: nine — the runs of at least 1,500 s; `70`
was not among them)
factory's fuel factor** (`58`, `60`, `63`, `65`, `69`, `70`, `72`–`75`,
on `cylscan.py`'s names), pooled: **3 22.2 / 18.0 / 13.3 per 1000
(×1.68), 1 and 4 5.3 / 4.6 / 3.5 (×1.52)** — the association is
general and mild there, on all four. On `81` it is sharp and lies on
the middle pair alone (1 and 4 ×0.67), and what makes it sharp is the
high band: 3 at 4.6 a thousand there against 13.3 on the factory's
fuel, its low band about as before (18.3 against 22.2). *Reasoned*:
with 138 on 3, the loop's upper half carries it clear and its lower
half does not — a cylinder on the edge, where the loop's swing decides
which side. **Two cautions of my own**: the window holds the weak
stroke's own injection (about two revolutions before it), so this is
closer to the event than 033 was, but it is the mean of every
cylinder's injections in 300 ms, not 3's; and a weak stroke leaves
oxygen the probe reads lean, which drives the command **up** a
transport delay later — feedback from earlier misfires would favour
the high band, the opposite of what is seen.

**Applied**: the association is written as a description of one stop
on one image, never as the effect of a change, in `evidence.md` S1 *The
swing measured* (a new bullet, *The ECU's own command, off the bus*,
with the corpus pooled beside `81`) and *Where it stands*; the
analysis kept as `swingscan.py command` (the window, the gap, the
baseline, the limits and the bands as constants; `events()`,
`Command.change()`, `command_band()` tested). The review's minute
bootstrap and Mantel–Haenszel weighting were not rebuilt: they
describe variation within a stop, and its own ranges (3 on `79`
0.62–2.18) already say what one stop cannot.

### A006.2 — Trace the controller and verify which cells operate: **accepted, with four additions**

**Checked** in `m96dis.py`'s listing of the original, address by
address: **the measuring blocks** — the selector table at `0x81B6`,
033.1 and 001.3 through `0x2D901` to `C803` (the high byte of `C802`,
unity `0x8000`, so 0.78125 % a count), 033.2 and 031.1 through
`0x2D9AD` to `C816` less 38 (5 mV a count), 036.1/031.2/037.2 to `C817`,
037.3 to `C86D`, 006.4 to `C00D`; **the input** — `CMPB` of `C816`
with `0x71A9` (125) at `0x4C71`, the mask `C81B` counted down at
`0x4C4C` and reloaded from `D337` at `0x4C97`; **the asymmetry** —
`D336` + `D339` + `C874` + `C88C`, each saturating about 128, into
`C81A` at `0x4CA1`–`0x4CF1`, and its sign choosing which side waits
(`C819`); **the output** — `0x4D38`–`0x4DC1`: during a wait it holds,
on a crossing it applies 16 × `C81D`, else `C81C`, subtracting on the
high side, limited by `CEC0` and `C808`; **the gains** —
`0x13BF3`–`0x13D0B` read slots `0x02D8`/`0x02DA` (`0xA57F`/`0xA5D3`),
`MULUB` by `0x80` and `SHLB` give 2 × floor(raw / 2), then the curves
of slots `0x02E6`/`0x02E8`; **the bias** — `0x12BFE`–`0x12C3E`, slot
`0x02DC` (`0xA627`, or `0xA70B` at pointer offset `0x12`, byte for
byte the same) plus `C539`; `D337` from `0xA7FD` on engine speed (55
at 720 rpm, 25 at 2,200: about 53 at 800), `D339` from `0xA807` on
coolant (178 cold, 128 from `9B` 144); **the combination** — `C802` ×
`C824` × `CF70` into `C806` at `0x29636`; **the load field** —
`0x2D88E` gives floor(256 × `A6` / D), D = floor(`CA92` / 100), and
`A6` is written from `CA90` / 100 at `0xDFC6`; `CA92` at `0x1E3C3`–
`0x1E446` is the blend of slots `0x0068`/`0x006A` scaled by `C00F`,
`D0D5` and the curve of slot `0x0070`. Every one reads as the review
says; the simulated quantisation (11/35 → 10/34, 9/29 and 8/28 →
8/28) follows from the listing by hand.

**Additions**:
1. **The gain curves are not flat**: `0xA821` (slot `0x02E6`, on
   register `9B`, the coolant — 001.2 shows it as 0.75 × `9B` − 48 °C
   through `0x2D856`) is **32 up to `9B` 104 (about 30 °C), 38 at 117
   and 64 only from 157** (about 70 °C), and `0xA82F` (slot `0x02E8`, on `CF70`'s high byte)
   is 83 at 0.40 and 64 only from 115 (0.90). The review's stub (both
   at 64) holds at a warm idle while `CF70` stays above 0.9; cold, the
   ramp is half. Nothing at the warm stop changes.
2. **`C539` adds 0–16 counts to the bias** at `0x12BFE` (clamped
   there); the only direct write found zeroes it (`0x0D751`), so what
   fills it is *not known*. The map's 123 is therefore a floor of
   `D336` at the warm idle, not its value — one more reason, with the
   rear loop, not to read a delay off the map.
3. **The rear loop writes into the same sum**: `C874` is stored at
   `0x0D86E` and `0x1B522` and added at `0x4CBF`. A bias moved in
   `0xA627` is in series with a trim that can take it back, as the
   review says; whether it does at a warm idle is *not known*.
4. **No measuring block shows `A6` itself**: a handler that reads it
   raw exists (`0x2D8B7`) but no standard group 001–146 selects it;
   the load field of **002.2, 005.2, 006.2, 010.2, 014.2, 022.2, 023.2,
   028.2 and 037.1** is the same `0x2D88E` (256 × `A6` / D). So every
   014 log already holds that field — but not D, which needs 006.4
   (`C00D`) and the model the review describes; 004.4 and 006.3 are
   `9A`, the intake air (G42). The second bank at `0x2961F` is never
   called (`CMPB 00,#00; JE` always jumps): one bank, one probe pair.

**Read on, 18/12/2026** (additions 2 and 3, *the owner's question*:
would the rear loop take a shift of the bias back): `ecu/README.md`,
*The rear loop and the bias*. **`C539`**: no instruction but the
limiter at `0x12BFE` and the zeroing at `0x0D751` names it, at any
byte position; two indexed arrays under it were not followed — zero
unless one reaches it. **The rear loop** (`0x1B171`, `0x1B2D9`) is a PI
controller on the rear probe's cycle average against 0.63 V; **its
integrator is 037.3** (`C86D`, limits −128 / +127), integrates only at
1,520–4,000 rpm between two load curves, and is applied at the idle
doubled; the proportional part has no speed or load condition. **The
bias's direction**: above 128 the command is held at its top, richer;
the idle's cells (123) are the map's only lean ones, and a step is
about half a ramp (`ecu/lambdasim.py`). So the review's "a trim that
can take it back" holds across the integrator's window and not at the
idle, where the rear loop's own terms outweigh an edit of a few steps
without answering it (`plan.md` at 27bb6c3, *A richer mean through the bias map*).
Still *not known*: the registers `A5` and `C8F8` its gains are read on,
the call's period, and whether its enable holds at a warm idle.

**Applied**: `ecu/README.md` gains *The lambda controller*, every
address with what reads it and how sure it is, and the review's
memory-window rule written down as a decision; `m96dis.py` with tests
on hand-built bytes (no VW code in the repository); `vcds.md` gains
033's scale and the load field's meaning; `lambda-adaptation.md`
where 032's cells enter the code. **Not done, and said so**: the
review's interpreter was not rebuilt (its four cases agree with the
listing by hand), and the update period of the controller is not
known — so neither tells a ramp per second.

### A006.3 — Compare three separate hypotheses: **accepted; the order and any change are the owner's**

**Checked**: the arithmetic — 138/128/138/138 about its mean 135.5:
+1.845 / −5.535 %; 134: +1.132 / −3.396 %; 136/128/138/136 about
134.5: +1.115 / −4.833 / +2.602 %, so 2 and 3 each 0.74 % more than
on `81` and 1 and 4 0.72 % less — all as published. The single factor:
`0x1F095`–`0x1F0CF` computes one value (`F1`) and stores it or `0x80`
by the mask bit, so **a third level is code, not a map**. The
first-row gains at `A6` 35 and 39 (10/34 against 8/28, 12/40 against
10/36) as published.

**My view, kept beside the review's**: (1) **the smaller swing is the
only one of the three that is a change of two map cells**, and the
only one `81`'s own data speak to (the low band); it waits for the
operating point — one VCDS window of 006 with 003 at a warm idle,
read-only, cheap, the MFD can stay in — because `A6` 35 and 39 give
different effective gains from the same edit. (2) **The rich mean
cannot be measured on this car**: there is no wideband probe, the
front probe only switches, and the trim it would move (`C874`, `C539`)
is not read — so it stays behind (1) until an instrument exists
(*18/12: `C86D` is read, by 037.3, and 036.1 gives the direction —
A006.2, Read on; the size still has no instrument*). (3)
**A three-level factor is a patch to the ECU's code**, a different
risk from a map cell (code the ECU runs at every injection, no way
back but a reflash), and 2 still below the mean in its model: last, and only on
the owner's word. Each, if ever made, goes to the car alone against
`fuel134-adv8` by `plan.md`'s protocol, its `--expect` written first,
2 and 3 read apart and the seat asked before the scores.

**Applied**: `plan.md` *Meanwhile* rewritten — the disassembler and
the controller's addresses done, the 006 window as what a recipe waits
for, the three in that order as a proposal for the owner; Part 2 gains
*The lambda loop in the code* with the reasons; `evidence.md` *Where it
stands* and *Next* point there. No recipe is written yet.

## A007 — Reply to Claude on A006 (review of 16/12/2026 at [`22c8cb2`](https://github.com/PoJD/canfuel/commit/22c8cb2))

Read at `main` [`74cf7b5`](https://github.com/PoJD/canfuel/commit/74cf7b5) (the review's commit; [`22c8cb2`](https://github.com/PoJD/canfuel/commit/22c8cb2) and `main`
differ in nothing the findings touch). `A007.py` run read-only from
the root (`python3 -I`, output to the scratchpad): every figure of
A007.1 and A007.2 reproduced to the stroke. Each was then re-derived
without it: A007.1 and A007.4 with `swingscan.py command` (given deep
counts and `--min-seconds` for this), A007.5 in `m96dis.py`'s listing
of the original image (SHA-256 checked against the private artifact,
deleted after). The opening (close A006, keep `81` as the reference,
`loop1` undated) needed nothing; `loop1` has since been dated by the
owner (16/12, *Now*), the spark kept at +8.

### A007.1 — Name the reference when explaining cylinder 3: **accepted**

**Checked**, the whole pre-mask runs (`swingscan.py command 79 81`;
the review's first 1,500 s give the same picture): 3 on `79` 18/2,927
low, 25/5,270 middle, 13/3,018 high (6.1 / 4.7 / 4.3 a thousand; deep,
≥ 15 rpm, 9 / 7 / 5), on `81` 51/2,782, 31/4,455, 13/2,809 (18.3 /
7.0 / 4.6; deep 21 / 12 / 2) — the low band ×3.0 between the drives,
the high band unmoved; 2 on `79` 27/2,947 low (deep 4), on `81`
18/2,784 (deep 6). The review's first 1,500 s: 3 low 18/2,572 against
51/2,659 (×2.74), ×2.65 by Mantel–Haenszel — reproduced. **So my
response's "made sharp by the high band" holds against the factory's
fuel and not against `79`**: 138 brought all three of 3's bands down,
and between `79` and `81` the low band went back to about the
factory's. Between those two the spark moved 8 steps, the air mass
meter's state changed and the air fell about 10 %; one stop each does
not separate them, and nothing here says the spark did it.

**Applied**: `evidence.md` S1, *The ECU's own command, off the bus*, and
*Where it stands* carry both references, the numerators and
denominators, the deep counts and 2 apart; the within-`81` ratio
(×4.0, low against high) and the between-drives ratio (×3.0, the low
band) are named as different questions; `plan.md` Part 2 at 27bb6c3, *What a
smaller swing is for*, adds the same-factor line and that a recipe is
read against `81`. The seat's verdict on `81` stays where it was,
apart from the figures.

### A007.2 — Check whether the first five minutes cover the operating range: **accepted**

**Checked**: the table reproduced (offset +144.55 s, r 0.744; 15, 103,
145, 2 and 238 of about 334 samples above 26 % by five minutes). It
fits what `81` already showed: the advance fell to 7.3–8.4° in the
last eight minutes as the regulator opened the throttle, so the late
stop runs at more air and a higher displayed load; on `79` (no spark
change) 014.2 sat above 26 % in most samples of every window. Five
minutes would read the early state only.

**Applied**: `plan.md` Part 1 at 27bb6c3, *`loop1`*, now a stop of about 25
minutes with 006 + 003 logged through it, or the first five and
minutes 20–25 in two logs; Part 2 says `A6` is reported by window,
with the rejected samples and the coverage, and a claim limited to the
windows read.

**Read on `loop1`** (16/12, `tools/loadaxis.py` on
`test/fixtures/vcds/vcds-loop1-006-003.csv`; `plan.md` Part 2 at 27bb6c3, *Where
the idle sits on the gain maps*): one log through a 25-minute warm
stop, 2,728 samples, 5 rejected. `A6` by five minutes: 28.7, 28.4,
28.7, 28.8, **29.1** (minutes 20–25), 29.3; 27–33 in all. The late
stop's higher displayed load is here **D falling with the intake air**
(24 → 58 °C at the sensor, D 99 → 95), not `A6`: 006.2 rose 28.9 →
30.6 % while `A6` moved 0.6. The finding's point stands for the
displayed field; for the maps' axis the windows differ by less than
one count. A caution to the review's D of 139–155: **006.4 read
−35.2 % (`C00D` 83)**, so D was about 99, not 155, and `81`'s stop,
read through 003's air a revolution, sat at `A6` 29–32 with D about
115–120 (*reasoned*), not 35–39.

### A007.3 — Reconsider the whole-row fallback: **accepted**

**Checked**: the first rows are 800 / 1,400 rpm (`0xA57F`) and
840 / 1,400 (`0xA5D3`), so at 1,100 rpm a first-row edit acts at about
half its size — the closed-throttle creep and the queues, where the
owner feels the idle most. The review's instance (`79`, VCDS 1,284.2 s:
1,200 rpm, 46.8 %, 8 km/h on the bus) reproduced. A failed inversion
says nothing about the cells a whole row would add; the fallback
widened the change exactly where the evidence was missing.

**Applied**: `plan.md` Part 2 at 27bb6c3, *Why the operating point first*: no
recipe on a failed inversion, `81` stays the reference and the mismatch
is investigated; a whole-row edit only as a proposal of its own, its
off-idle reach assessed, on the owner's word; *The three* says two
cells, no longer "or one row".

**Read on `loop1`** (16/12): the inversion agreed (5 of 2,728 samples
refused; with `C00D` one count off either way over 2,000), so the
fallback is not reached. The two first-row cells are the edit: `A6`
27–33 lies between the maps' load points 30 and 35, whose cells are
equal.

### A007.4 — Make the historical pool reproducible: **accepted**

**Checked**: the published pool is **nine runs, not ten** — every
named run of at least 1,500 s, which is also the longest run of each
capture but `70` (523 s): `58` 1,304.4–3,600.2, `60` 1,864.1–3,421.5,
`63` 2,842.8–4,367.1, `65` 1,810.2–3,529.6, `69` 2,115.9–3,774.3,
`72` 1,785.0–3,314.9, `73` 1,226.7–2,885.9, `74` 1,770.2–3,485.4,
`75` 4,647.3–6,518.7 s. Pooled, 3 581/26,139, 867/48,179, 332/25,065
(22.23 / 18.00 / 13.25, ×1.68); 1 and 4 279/52,348, 442/96,140,
176/50,317 (5.33 / 4.60 / 3.50, ×1.52) — the review's nine-run line to
the stroke, and the published figures. A split stop enters as its
runs, each on its own if it is long enough; none of the nine stops
was split at that length. My response listed `70` among them; it was
not.

**Applied**: `swingscan.py command --min-seconds S` reads only runs that
long and prints their pool (numerators and denominators summed,
`pool_cells()`, tested), so `command --min-seconds 1500 58 60 63 65 69
70 72 73 74 75` reproduces the pool and lists its boundaries; deep
weak strokes (≥ 15 rpm, `CMD_DEEP_RPM`) are counted in every cell;
`open.md` S1 names the rule and the nine; the A006 response above is
marked where it said ten.

### A007.5 — Correct the diagnostic table address and distinguish the gain input: **accepted**

**Checked** in `m96dis.py` on the original: `0x2CDD6` is `ADD
F4,#087E`, then `LD F4,[F4]` and `BR [F4]`; selector `0x16` reads
`0xD901` at `0x08A8` (the bank's `0x2D901`), while `0x208A8` holds
`0xEEA0` — the README's base was wrong, the handlers it named right.
`CF70`: written at `0x0DA06` and `0x28F42`, read at `0x13C7E` (the
gains), `0x29631` (the output) and three others; its high byte `CF71`
has a measuring-block handler, `0x2D924` (selector `0x19`), but **no
group 001–255 selects it**. So no VCDS reading shows `CF70`, and the
warm gain of 64 on `0xA82F` is an assumption.

**Applied**: `ecu/README.md`, *The lambda controller*: the base
corrected with the instruction that sets it and the old figure named;
the gains say `0xA82F` reads 64 only if `CF70` stays at 0.90 or above,
assumed, not read, and why VCDS cannot read it; `plan.md` Part 2 at 27bb6c3, *The
gain's other input*, the same with what it costs (both gains up to
83/64 larger below 0.90). The commit summary of [`52989cb`](https://github.com/PoJD/canfuel/commit/52989cb) is clarified
here: 032.2 is `C825`; the gain's input is `CF70`.

---

## A008 — `loop1`, `alt1` and the proposed calibration tests (review of 16/12/2026 at `2770549`)

Read at `main` [`2c9e155`](https://github.com/PoJD/canfuel/commit/2c9e155) (the review's commit; nothing else lies
between it and `2770549`). `alt1` had not been pushed and the swing
image not written, so everything below was settled before either is
read. `A008.py` run read-only from the root (`python3 -I`), without
and with the original image (fetched from the private artifact into
the scratchpad, SHA-256 checked, deleted after): **every figure it
prints reproduced**. Each finding was then re-derived without it —
A008.1 with a script of my own and three other detrending rules,
A008.2 with `changecheck.py`'s own `noise()` and `compare()`, A008.3
in the code of `cylscan.py`, `drivescan.py` and `pairscan.py`, A008.4
in `m96dis.py`'s listing and `--xref` and a second selection of the
September log, A008.5 with a reading added to `altfactor.py`.

### A008.1 — Raw spread can fall while the detrended oscillation grows: **accepted**

**Checked** (033.1 over the first 1,500 s of each named stop, the
review's stop times and offsets, which the A007 response had already
verified; 1,669 samples each, 0.90 s apart): plain sd **1.400 on
`79`, 2.164 on `81`**; detrended on ±5 s **1.208 and 1.170**, on ±10 s
1.220 and 1.211, on ±2.5 s 1.073 and 1.172 — the order of the two
drives turns with the rule, the size does not; residuals at −1 % or
under 412 (24.7 %) and 384 (23.0 %). Inside `81`: minutes 0–5 plain
3.045, detrended 1.159; minutes 15–20 **1.232 and 1.197** — the
reversal as stated, with the mean of 033.1 wandering −0.74 → +0.83 →
−0.24 % by five minutes. `changecheck.py`'s `lambda_sd` is the plain
sd pooled over every warm idle (read in `vcds_part()`), 2.220 on `81`.

**What it showed of my own prediction**: the swing's "about 1.8 %" in
`plan.md` was a sixth to a fifth taken off **2.2 %, the plain
figure** — most of which is the wander, which the gains do not set.
With the wander as on `81`, a cycle a fifth smaller brings 2.22 only
to about 2.1, short of the 1.89 that `lambda_sd-` needs; and the
plain figure alone moves from 3.0 to 1.2 within one stop. So
`lambda_sd-` could be met or missed with the mechanism untouched
either way. The prediction was wrong in its measure, not only loose.

**Applied** (`plan.md` Part 2, *After a change*, the swing's item,
before the image is written): the mechanism's figure is the
detrended spread over the stop's first 1,500 s — `81` 1.17, predicted
0.94–0.98, met at 1.05 or under, not met at 1.14 or over (the lowest
warm stop on record), between the two not shown — with the share at
−1 % or under and 033.2's switching beside it; `lambda_sd` reported
apart and deciding nothing of the mechanism by itself; the first
wording kept in the text. *What a smaller swing is for* says the
period is not read on 014 033 003 (0.9 s a sample against a cycle of
1.2–1.5 s — `open.md` S1 already said so of the logs; the swing's
"against: the cycle only slower" could not have been read, and is
taken out). *`alt1`*: a second baseline for the weak strokes only,
since it logs no 033; the spread's baselines are `79` and `81` over
the same 1,500 s and every warm stop before them (1.14–1.38 %).

**The owner's rule was kept as he had confirmed it** ("the seat no worse
and `lambda_sd-` met"), as the review asks, and two things were put
to him, his to decide: whether its second half is read on the
detrended spread; and what follows when the seat is no worse and the
mechanism's figure is not shown, or 2 is worse with the seat
unchanged. **A proposal with it, not then a step**: three minutes of 033
alone (0.3 s a sample) at the end of the swing's stop, before the
cut, would read the jump, the ramp and the period directly against
the three logs of 001 alone on the factory's gains.

**The owner's answer, 16/12 evening — yes to all three**: "the data
first; the seat enters only when I say outright that I dislike it or
that it is much worse; what I feel is secondary and very subjective."
So the rule is read on the detrended spread — met and 2 no worse, the
image stays; not met, `fuel134-adv8.bin` back; not shown, one more
reading of the same stop decides; 2 worse (five whole minutes on end
under −10 %, or P0302 where `alt1` stored none), back; the seat
overrides only on his outright word — and the three minutes of 033
alone are a step of the swing's drive, with their own prediction
(`plan.md` Part 1, *Next*; Part 2, *After a change*, *What a smaller
swing is for*). The rule as he had confirmed it in the morning is
kept beside it in the text.

### A008.2 — Two predicted improvements cannot score a hit: **accepted**

**Checked** with the tool's own functions on `captures.csv` to `81`:
the drive-to-drive noise of `weak3` is 4.79 a thousand, of `weak23`
6.15, of `lambda_sd` 0.115; against `81` alone a move has to pass
**−4.65, −9.94 and 1.894** — the review's thresholds to the last
digit. No drive can read "as predicted" on the first two: zero weak
strokes would be a shift of −1.3 and −0.9.

**Applied**: `changecheck.py check` prints beside every predicted
move the value it has to pass (`needs()`), and for a rate that
cannot go under zero (`NEVER_NEGATIVE`) says when that value is out
of reach; two tests. `plan.md`: `weak3-` and `weak23-` stay in the
swing's `--expect` for the record and are named as unable to score;
the weak strokes are read as counts over the stop's run to the cut,
under the cut's names — strokes read, weak, deep, by the loop's
band, 2 and 3 apart (`swingscan.py command`, which the A007 response
had fitted for it) — against `81`'s 95 of 10,046 on 3 (deep 35) and
51 of 10,041 on 2 (deep 14); one drive of them is a description, not
a verdict; the thresholds are reckoned again with every new row.

### A008.3 — Cylinder 2 and the limits of `alt1`: **accepted**

**Checked**: both reads of 16/12 hold P0300 and P0302, 35-00, taken
10:28:50 and 10:56:29 around a log that is one standing idle — the
code was stored before the stop, on a drive since the clear of the
night before; `idle-log.md` already says "not known: which drive".
In the code: `drivescan.py` (`_name`, `cyl`) and `cylscan.py` name
the cylinders by the strongest slot being 2's, which `plan.md`
itself says this fuel factor undoes (*The cut of 4*);
`cylscan.misfires_014` puts a rise on the weakest stroke of a
*named* standing run; `pairscan.py` settles the pair and no more;
`cylscan.name_by_cut` names one standing run. `alt1`'s steps hold no
cut. **So "014 by cylinder through the drive", which I wrote into
the plan for `alt1`, could not be delivered**, and a tool run as
usual would have printed names that are wrong on this image.

**Applied**: `plan.md` Part 1, *Until then*, and Part 2, *Cylinder
2*; `evidence.md` *Where it stands* and S1: P0302's return is read on
its own — stored or not, its status, the lamp from the bus — and
**said to the owner at once, the lamp lit or not**; 014's rises are
counted at a standing idle and off it, each over the time
recognition was on; no cylinder is named on `alt1`, the pair at
most; the swing's drive has its cut. **The owner's rule is
untouched**: 134 only if P0302 returns with the lamp lit. That the
map is the code's cause stays marked as his decision, which the code
does not show.

**After `alt1`** (16/12 evening, `82`; `evidence.md` S1, *`alt1` read*,
S3): the stop was made and cut after all, so its run is named — **2
69, 3 18, 4 4 of 014's 91 rises at the stop, 2 at −13.7 %**; off the
standing idle 23 rises in 20.6 minutes of recognition on (1.1 a
minute against 3.1), no cylinder named there; **P0302 not stored**
(the memory empty before, the cut's three codes after, the lamp only
with the cut).

### A008.4 — The airflow displayed by 003.2 already includes the load limit: **accepted**

**Checked in the listing** (`m96dis.py` on the original): the cut at
`0x0DF85`–`0x0DF8C`, the store of the cut value into the filter
(`0x0DF91`) and into `CA90` (`0x0DFBE`), `CA9A` in its place at
`0x0DF9C`; **`0x186A6`–`0x186BD`: `CA90` × `CA8C`, shifted and
divided, into register `4E`; `0x2E1B2`, selector `0x05`, reads `4E`**
— 003.2 and 002.4. So 003's air is the load after the cap. The
project had the cap (`ecu/README.md`) and had not seen that 003.2
comes from behind it: `open.md` took 003's air for a measurement
beside the load, and the fit's step 4 would have taken capped
samples for the engine's air. Counts: 129 of 129 full-throttle
samples of `81` at the top code and 3 of 339 steady samples inside
the window — reproduced.

**The overlooked comparison — the larger part.** `19`, the log of
24/9 that `open.md` H23, `refuted.md` C38, `roi-plan.md` and
`test_altfactor.py` call the one log before the body, **is the
morning's drive on the old air mass meter**; the meter was changed
that afternoon (`idle-log.md`, 24/9), and it over-read (`refuted.md`
C2). I had read it as the new meter's. The log of 25/9
(`vcds-knock-020-026-003.csv`) is the new meter on the original
body: by a selection of my own (every sample at 1,800–4,500 rpm,
`A6` from 003's air over the model) **0.904 at 12–20° (59), 0.937 at
20–25° (36), 0.932 at 25–35° (17), 0.935 over 20–35° (53; quartiles
0.924–0.942), 0.989 at full throttle (11)**; the review's 0.935 /
0.938 and its 0.711 (3/10) and 0.617 (`81`) reproduced with the
tool's own steady rule. The step between 25/9 and 3/10 stands —
0.93–0.94 to 0.70–0.72 — on one thin log, with no load field and no
capture; the body is still only the reasoned cause.

**The other consumers**: `--xref D0D2 D0D3 D0D6` gives thirteen
readers outside the routine; the path `0x1669F` → `CFEC` (`0x16796`)
→ `CFDC` (`0x0E340`–`0x0E351`) → the injection time at `0x0E49D`
(`0404`, 002.3's field) is there as the review reads it. One thing
more: **`D0D2` is the maps' value before the factor**, so the
altitude factor never reached that path and a change of the cells
would — the fit is a change to a transient's fuel until the
conditions are read.

**Followed up 16/12 night** (the desk step; `plan.md` Part 2 at 27bb6c3, *The
throttle model's fit*, *Who else reads the model*; `ecu/README.md`,
*`D0D2`'s other readers*): the four readers left unread are read as
far as their use — two inputs of lookups in one module of conditions
and counters, a condition in the lambda controller's bank, a
steady-state gate — none adds to the injection time or the spark;
what the two modules are is not read. **The transient term is the
one path into the fuel, and the fit does change it**: computed from
the maps before and after and named in the image's prediction
(`plan.md` at 27bb6c3, *The transient fuel, before and after*). The fit itself
is one angle curve, five columns of both twins, with capped and
near-cap samples and logs without a load field out, and two whole
drives held out (`tools/altfactor.py --fit`).

**Applied**: `ecu/README.md` (003's air; the three bytes, their
readers, the path); `plan.md` Part 1, *At the desk* (the xref
widened; capped and near-cap samples and logs without a load field
out of the fit; whole drives held out), Part 2 (*What is fitted*:
0.96 named an assumed reference, the exclusions and their reasons,
the transient term, the limits corrected); `open.md` H23 (24/9 on
the old meter, 25/9's figures, "003's air is the load after the
cap"); `refuted.md` C38, `roi-plan.md`, `vcds.md`;
`test_altfactor.py`'s test renamed. **Not done here**: the fit
itself and the reading of the thirteen consumers — the desk step the
owner ordered, in its own session.

### A008.5 — Define the tolerance for `alt1` before reading it: **accepted**

**Checked**: `altfactor.read` takes the first of 014, 002 … 006 it
finds, so on a log of 014 006 003 it would pair 014.2 with 003 and
leave 006's own field; the groups are 0.30 s apart. On `loop1`
(`altfactor.py --direct`, written for this): **819 of 2,728 samples
outside ±0.02** (817 of the 2,723 that invert — the review's
counts), the median +0.004; **all 28 one-minute medians within
−0.010 to +0.011**. The misses are rounding: `A6` is a whole number
and one count of 28 is 3.6 % of the factor.

**Applied**, before `alt1` is read: `plan.md` Part 2 at 27bb6c3, *`alt1`*, the
rebuild's prediction now names its pairing (006.2 with the same
row's 006.3, 006.4 and 003), its scale (the median of every stable
minute, 20 or more steady samples off the top code, within 0.02),
what is only reported (single samples, coverage), and how a miss is
read — in moving minutes or single samples the pairing, in steady
minutes at one place of the map the reading of the code; the first
wording kept. `altfactor.py --direct` and five tests carry it.

**The reading** (16/12 evening, `82`; `evidence.md` H23, *`alt1` read*):
6,879 of the log's 6,960 rows off the top code, 5,549 steady; **100
stable minutes, their medians −0.019 to +0.020, none outside 0.02**;
2,790 single samples outside it, median +0.002 (reported, not
judged). The prediction as defined before the reading is met. Beside
it the plan's line on the pulls **missed**: every pull stood at the
top code with 006.4 at −21.9 to −27.3 %, where "under 99.5 % above
about −28 %" was written — the line had left out the intake air's
term (the product on the cap 0.716, the cap clearing at about 0.75,
`open.md` H23); the mark set against the reading of the code, a pull
on the cap with 006.4 above −20 %, was not met. *`alt1`*'s section
left `plan.md` with the step (the plan's rule); as it stood:
canfuel's [`4d79b31:docs/engine-health/plan.md`](https://github.com/PoJD/canfuel/blob/4d79b31/docs/engine-health/plan.md).

### A008, *Verified scope* — "half the samples cross 30": **accepted**

51 of `loop1`'s 2,723 samples lie above `A6` 30 and 494 at 30 or
above; `plan.md` said one cell alone would fade towards 35 "which
half the samples pass". Corrected where it stood; the two cells a
map stay, for `81`'s stop a count or two higher (*reasoned*). The
image's hash and the 61 cells were not touched.

## A009 — `alt1`, the throttle fit and the combined decision (review of 16/12/2026 at [`7d3fadd`](https://github.com/PoJD/canfuel/commit/7d3fadd))

Read at `main` [`0ce0105`](https://github.com/PoJD/canfuel/commit/0ce0105) during `alt3`, on the laptop, at the
maintainer's word; the image of both not written, `alt3`'s log not
opened. The findings were re-derived with the project's own tools and
scripts of my own; what was not run here is said in its entry.

### A009.1 — Define the limits, the coverage and the held-out sample: **accepted**

**Checked**: on the recipe's own curve `81` reads 19 cells by the
printed labels, three out (0.727 / 0.644 / 0.508 on 24 / 48 / 22
samples), and 15 with the limits put to the measured points first, all
0.977–1.051; `alt1` 16 and 16, all in, its one bin of the window on 19
samples — the review's figures. The rule as written did not say which.

**Applied**: `altfactor.py --check` reads each drive (a log's parts
together) against the recipe's frozen curve, fitting nothing, with the
limits on unrounded measured values before the cells, the rest printed
apart, the uncovered columns named, and one of three verdicts — fits,
does not fit, insufficient evidence; no pooling. `--fit --hold` lists
what it could not read, refuses a name no log has and sets its curve
against the recipe's. `plan.md` Part 1 *Before the write*, Part 2 *How
the check is read*. **Said plainly**: I had read `alt2` both ways
before choosing (10 and 11 cells, 0.96–1.03; the window 0.966 on 93);
the verdict is the same either way. `alt2` fits, 40° uncovered.

### A009.2 — Read 006.3 on its own, each section by its header: **accepted**

**Checked**: `alt1`'s 6,655 samples carried no term; `s18-home`'s
second header reorders 001 003 014 to 014 001 003. **Applied**: both
corrected in `altfactor.read`, steadiness no longer reaches across a
reconnect, both files are regression tests. The fit's input goes
103,016 → 103,726 and **the five whole counts come back unchanged**:
the recipe and its image stand.

### A009.3 — Separate the factor from its product with the intake term: **accepted**

**Checked** on 014 paired with 003 over `alt1`: against the product
0 of 100 stable minutes outside 0.02 (−0.0165 to +0.0162), against
006.4 alone **59 of 100** (−0.0574 to +0.0005); the stop's product
0.7045–0.7519 at one value of 006.4. My band of 0.08 and "under 0.85"
were put to the product and could have failed a factor that stood
still. **Applied**: the factor standing still is judged on 006.4 on
the morning's 014 006 003 drive, the night's trace shown and judging
nothing; if the morning repeats 033 the direct reading stays owed;
the pulls read one by one with 003's unpaired samples printed (`alt1`
54 of which 27, `81` 148 of which 19); `wot_b7+` needs 180.16.

### A009.4 — A map step is not the fuel delivered: **accepted**

**Checked** in the listing, `0x1669F`–`0x1679C`: the change is added to
the carried `CFD6` before the dead band, and `CFEC` is subtracted
after. **Applied**: "nearly fivefold" taken out of `plan.md` and kept
as what was first written; the tip-in's signs marked reasoned;
`ecu/README.md`'s "takes about as much off" corrected.

### A009.5 — 033 alone needs its own reading: **accepted**

**Checked**: `controller()` takes no sample without an engine speed.
**Applied**: `swingscan.py shape --standing` (the caller's word, checked
on the bus; a gap refused) and `--from` / `--to`, cut before the
detrending; `81`'s first 1,500 s read 1.17 % and 1,150 crossings with
it. The three minutes never enter the 25 minutes' figure.

### A009.6 — Like durations, and the estimate of fewer weak strokes: **accepted**

**Checked** (the review's script, which calls the project's
`cylscan` and `swingscan`, its selection read against ours): over the
first 25 minutes 2 −6.58 % on `81` and −10.79 % on `82`, 3 −5.76 and
+0.42; whole, −6.95 and −13.71. The scenario with both outer bands at
the middle's rate gives 508 of 521 weak strokes where ours, the low
band alone, gave 457. **Applied**: the equal length beside the whole
run, which stays the owner's rule; "a tenth at the most" withdrawn
as a ceiling; a guard that does not trigger named as no improvement.
138 is not touched.

### A009.7 — One place for the combined rules: **accepted**

**Checked**: the swing's item says `fuel134-adv8.bin` back for its own
miss, *One image or two* says its cells alone; both stand in
`plan.md`. **Applied**: *The order of the rules* at the head of *How
one image is read* — the overrides first (his word, 2 worse or P0302
before the cut, a diagnosis' fault), then each half on its gauge, then
insufficient evidence, which takes nothing back. No decision of the
owner's is changed. "The factor reaches the misfires" if the weak
strokes move is withdrawn: one image cannot show it.

### A009.8 — The shifted controls at a light pedal: **accepted**

**Checked**: `drivescan.py` binned a control by its own speed and load,
whatever its rise was doing. The review's script first reproduces our
selection pick by pick, then gives 20 controls in the band at ±5 s
where we had 28, 2 with 7 of them, and at ±2 s 4 of 29; cylinder 1
goes from 1 of 20 to 8 of 29. **Applied**: a control counts only where
its rise is in the same band; `open.md`'s light-pedal sentence is
provisional, 1's "chance 1 of 28" with it. The standing idle's rows
(34, 40, 28 on 3; 72 on 2) stand.

## A010 — `alt2` and `alt3` before the write (reviewed [`fd1f2579`](https://github.com/PoJD/canfuel/commit/fd1f2579); answered 17/12/2026)

Read after `85`'s reading was written (the review reached `main`
during that session). `A010.py` run read-only from the repository
root (`python3 -I`, no image; exit 0); each finding checked on the
fixtures and with the project's own tools besides. The image the
review looks ahead to was written before it arrived; nothing in it
changes how `85` was read, and one sentence of that reading was
corrected by it (A010.1).

### A010.1 — A high b7 reading can coincide with a capped pull: **accepted**

**Checked**: `tools/altfactor.py` on the two logs gives 12 and 16
paired full-throttle samples, 11 and 15 on the cap, 38 and 47 of
003's own, 26 and 31 unpaired — the review's figures; counted straight
off the CSVs, 014.2 reads 99.5 % in 68 and 59 of its samples at
2,500–5,300 rpm. The pull-by-pull table is the review's script's
(31 of 32 and 42 of 45 direct, eight of fourteen pulls with no paired
sample). **Applied**: H23 says both things of `alt2` and `alt3` — b7
high and the load field at its top code in every pull, the cap's
edge as on `alt1`; the new text on `85`'s pulls, which called those
two drives "the cap clear on the old model", is corrected in
`open.md` and `ecu/README.md`. On `85` the load field was read
directly as well as paired: six samples at 99.5 %, each the first
after the throttle reopened on an upshift. **Not done**: a table in
`altfactor.py` of each CAN pull with its b7 class, its paired and its
direct samples; until it exists the direct count is given beside the
paired one by hand and labelled.

### A010.2 — The 180.2 score is tied to the history through 82: **accepted**

**Checked**: the script calls `changecheck.needs` itself — 180.16
through `82`, 176.31 through `83`, 172.45 through `84`, against `81`'s
159.7. **Applied**: `plan.md` keeps 180.2 as the prediction's figure
with its cutoff and gives the other two; `85` read 192, over all of
them, and its 24 pulls' classes are all H, reported apart
(`wot_pulls`). No threshold changed.

### A010.3 — Separate the stops and the low-load intervals: **accepted**

**Checked**: rows 1,498–1,499 of `vcds-alt3-014-033-003.csv`: 2,360
rpm, 25.4 %, the counter 0 → 13, `aktivováno` on both — our sentence
that such rises came with recognition off on all three drives was
wrong. The script's split of `84`'s stops (34 rises in 560.4 s, one in
48.5 s) and its seven light-load rises on `82` reproduce. **Applied**:
S3 gives the two stops apart, corrects the sentence with the active
seconds of the band (88, 14 and 20 s), says rises are counted and not
the counter's sum, and reads no rate for cruising from the mixed
"off the standing idle" figure.

### A010.4 — What the opening idle can tell us without cylinder names: **accepted**

**Checked**: `swingscan.py shape --from 90 --to 600` gives 1.25 % as
published; the thirds and the whole-idle figure are the script's. The
local positions were never put into a cylinder's history here and
stay out. **Applied**: S1 keeps `84`'s swing as a description of one
warming idle with its bounds, apart from the 1,500 s comparison, and
no longer says it shows the spread the same with the adaptations
learnt or fresh; the line of `plan.md` that still read "if they
move, the factor reaches the misfires" is brought to A009.7's
wording. `85` was read that way: its weak strokes are given as
counts inside the spread between drives, put down to neither half.

### A010.5 — Snapshot and fault coverage: **accepted**

**Checked**: twelve fault files for the two drives in
`test/fixtures/vcds/` (six each), all clear; no 032 sample between
21:27 and 23:03. **Applied**: S1 says twelve saved reads, eight of
them around the snapshots; `lambda-adaptation.md` no longer dates the
cell's step from −4.7 to −7.0 inside `alt2`'s last minutes.

## A011 — Drive 85 and the next image (reviewed [`0c604e54`](https://github.com/PoJD/canfuel/commit/0c604e54); answered 17/12/2026 night, before the write)

Read before the image was written (*the owner*, 17/12 night: "the
flash is not done yet"). `A011.py` run read-only from the repository
root (`python3 -I`), once without an image and once with the
original (SHA-256 checked) and `--row`: exit 0 both times, the four
recipes' hashes as published, `differences []` for `85`'s row. Each
finding was then taken apart from the script: on the fixtures with
`cylscan.py`, `name202.py`, `altfactor.py` and `cutscan.py`, and in
the original image with `m96dis.py` and `m59img.py`. **All six
findings hold in what they measured; three small corrections to the
review are noted where they stand. The one thing declined is a
recommendation, and by the owner**: the spark's full-throttle corner
stays in the next image (A011.3).

### A011.1 — The 202 result never reaches the scoring code: **accepted**

**Checked**: `cylscan.idle_runs()` on `85` with the series ended at
3,870 s and the file name withheld names the warm stop by the
strongest slot — slot 2, margin 1.55 rpm, `named` — and reads its
first 25 minutes (2,051.163–3,551.163 s) **1 +1.68, 3 −10.81, 4
+8.17, 2 +0.97 %** where the cut's names give **+8.17, +0.97, +1.68,
−10.81**; with the whole capture and only the key withheld the same
slot comes from the minute windows. So the review's table is the
project's own tool's, and `name202.py` did set `run.slot2` on a
local object that nothing else saw. **Applied**:
- **The rule ends with `75`** (`cylscan.RULE_UNTIL`): a capture
  numbered above it is on an image that moves the fuel factor, and a
  run of it is named by a cut, by 202, or not at all — `named` is
  false, so the minutes, the weak strokes by cylinder, the shares,
  014 by cylinder and `changecheck.py`'s figures by name are left
  out, and the pairs' figures stay. Keyed on the number so that the
  next capture is covered without anybody registering it; a capture
  with no numbered name (a test's own data, or the review's
  regression with `file=None`) is still read by the rule — the
  registry cannot know it.
- **202's naming is bound to its run** (`cylscan.NAMED_202`,
  `name202.py --bind`): one stroke of the run and its cylinder, with
  the naming's r, the runner-up's and the log; `idle_runs()` names
  the run that holds that stroke, for its length, and no other. A
  cut's names win where both exist, and `test_name202.py` holds the
  two to each other on `85`.
- **The regression asked for**: `test_202_alone_reads_the_stop_as_the_cut_did`
  withholds `85`'s cut, finds the run unnamed, names it from the 202
  log through `confirm()` and `binding()`, registers it and reads the
  first 25 minutes to the review's first row at two decimals (CI's
  full-corpus run; passed here).
- **The veto by the old fuel pattern is removed** (`plan.md`, *202 in
  place of the cut*). In its place `name202.confirm()` asks three
  things that do not look at which cylinder is strong: the whole
  log's verdict; each half picking the same naming with its clock
  within 0.10 s (on `85` −0.46 at +3.25 s and −0.57 at +3.20 s — the
  halves abstain by the two limits, as the review says, and the
  check does not ask them to pass those); and the crank wheel's pair
  on the overrun before the stop (`pairscan.phase_signs`), which on
  `85` puts 1 and 4 where 202 puts them.
- **The same idle run**: Part 1 says the engine idles untouched from
  the stop's first minute to the end of 202's two.
- **Through the drive too**: `drivescan.py` keeps its own stroke
  count, so 202's registered stroke is found in it by its time and
  names its whole engine run there (`_name_by_202`), a cut winning
  where both exist. On `85`, the cut withheld, 202 alone names every
  one of 267,658 strokes as the cut does, and with neither nothing
  is named (`test_the_drive_takes_202s_names_too`). A drive with
  neither has no figure by cylinder off the idle, and no scatter
  either (`light_32`, `load_32`, `light_scatter`, `load_scatter`
  blank: `drivescan.py` reads the scatter over its named windows).
- **A VCDS log is set on the bus without names** after `75`
  (`weakcontext.Capture.align_runs`): the offset was trimmed on the
  named runs only, so a capture with nothing named would have lost
  003, 014's cover and the swing's spread with its names — the
  figures the rule for an unnamed stop still reads.
- **The stored tables brought to the rule** — rows `76`–`85` of
  `captures.csv` and `cylinders-share.csv` read again with the tools
  as they now stand (`85` with its `--until 5270`), both figures
  rendered again: `76`'s and `78`'s figures by name withdrawn (the
  rule's, where it does not hold); **`80`'s and `85`'s rows had
  pooled stops in other engine runs that the rule named a slot out**
  — `85`'s level of 2 −11.66 → −12.33 %, 1 +9.03 → +9.52, 3 less 2
  at a light throttle −3.19 → −7.81 %; `80`'s 2 −7.21 → −8.94 %, 3
  −6.53 → −7.05, the floor's level of 3 −3.92 → +1.43; `79` within
  0.1 point. The pairs' figures did not move on any. So the review's
  point held for the published history as well, not only for the
  next drive (`evidence.md`, *Naming the cylinder*).

**Superseded 18/12/2026** (*the owner*: the camshaft's mark the only
way to name): `RULE_UNTIL`, `NAMED_202`, `name202.py` and the cut as a
name are gone. Every run is named by `cylscan.mark()` — the slot whose
two frames after its change of speed come late is cylinder 4's —
which agrees with the cut on `85` (`test_cammark`,
`test_85_the_cut_of_four_is_four_by_the_mark`) and with every cut and
every 202 log of the corpus, and looks at no cylinder's strength: the
finding's point (no name from the expected pattern, none lost on the
way to the scoring code) holds, by another route. `drivescan.py` and
`weakcontext.py` follow it (`evidence.md`, *Naming the cylinder*;
`plan.md` Part 2, *The camshaft's mark names the cylinders*).

### A011.2 — The forecast uses the wrong part of the spark table: **accepted; the second map's weight measured**

**Checked**: the map's load axis is type 166, the address of `A6`.
`A6` at `85`'s full-throttle samples, two ways: from 003's air
(`altfactor.a6_of`) 140.3 / 136.9 / 131.9 / 121.1 at 4,500 / 5,000 /
5,500 / 6,000 rpm and over; from 014.2 × the cap's map at the
sample's speed and throttle × 0.984 × 0.98 (006.4 and the intake
term) 142.1 / 138.8 / 133.7 / 121.9. The plan's "120–128" was wrong
below 6,000 rpm. The new map less the old at each sample's speed and
`A6`: **+1.12 / +1.96 / +2.45 / +1.60°** (113, 133, 60 and 27 samples
— the review's +1.14 / +1.96 / +2.45 / +1.60 on 112, 134, 60, 28; the
band edges). **The second path, which the review left unmeasured**:
read in the code as the review has it (slot `0x0448` → `0x0B986`,
blended by `D08D`; `0x0454` → `0x0BB3E` on bit 1 of `FF`), and then
fitted — 003.4 = 0.75 × [(1 − w) × map + w × second map] + c over
every 003 sample at 80° or more from 3,000 rpm: **w −0.01, c −22.0°,
0.63° rms on `85`'s 362 samples**; w −0.08 and −0.04 on `alt2` and
`alt3`, +0.02 and −0.09 on 10/12's two logs. The pulls run on the
main map alone, so the forecast needs no weight. **Applied**: the
forecast is rewritten at the measured load with its spread, the
first one kept beside it; the reading is per sample against the map
less 22.0°, so a shortfall is the knock control's and not a wrong
column. **The cells are left as built** — the review's own request
not to raise them to fit the first forecast, and ours: half the step
is the cautious half on an image that also takes the factor off 1.
Moving the corner to the columns the pulls read is the second
step's question, or the owner's word before the write. *Not known*:
what drives `D08D` (written at `0x1971E` from `D08A` over `D08C`).

**Amended the same night, before the write — the review's last
sentence ("do not increase the cells to make the earlier prediction
come true") declined by the owner**: *"move the corner to the columns
130–150 before the write"*. **Done as he asked, by row** (`m59img.
WOT_STEPS`; `plan.md` at 27bb6c3, *The cells*): the rows at 4,600, 5,000 and
5,600 rpm carry their steps on the columns 120–150, where their
pulls stand (`A6` 138–143, 135–139, 127–135, the tenth to the
ninetieth of each band), and the rows at 6,200 and 6,520 rpm keep
110–140, where theirs do (117–125) — all five moved would have given
0.9° above 6,000 rpm. The cell at 4,600 rpm and load 150 is left:
it is what the pulls read at 4,000–4,500 rpm, S4's band. **Checked
on `85`'s samples as before**: the new map less the old **+2.25 /
+3.00 / +2.88 / +1.51°** at 4,500–5,000 / 5,000–5,500 / 5,500–6,000 /
above 6,000 rpm (ranges 0.71–2.85, 3.00, 1.77–3.00, 1.18–1.75), and
+0.25° at 4,000–4,500 (0–0.75; +0.13 as first built), nothing under
4,000. **Nineteen cells; the image is 218 cells, SHA-256
`e16cf98e…3d82`, and the fall-back `768c2be3…c1e7`** — the review's
published `f9f57f23…d5fc` and `feed2440…4f7b` are the first layout,
never written. The review's own `A011.py`, run unchanged and
read-only on the tree as it now stands, prints the two new hashes
and, by its own interpolation, **+2.25 / +3.00 / +2.88 / +1.51°**
over 112, 134, 60 and 28 samples. **Kept as a disagreement**: the review holds that
a forecast found wrong is revised, not rescued by a larger change;
*ours* was the same for the first step, on other grounds (half the
step as the cautious half); *the owner's* is that the corner was
always meant to give the capped days' spark back at the load the
pulls have, that it was laid on the wrong columns by our mistake,
and that the mistake is what gets corrected. The forecast, the 020
prediction and the cost are rewritten for it in `plan.md`; the rule
it is read by is unchanged.

### A011.3 — Separate the fuel mask from the spark decision: **the facts accepted; the recommendation declined by the owner**

**Checked**: `m59img.table` on the original and the two images — the
factor's last row, 4,000 rpm, is **132 131 131 131 131 131 132 132**
(not 132 across, a small correction to the review); the pulls stand
past its last row and column, where it is held at 132, so mask `06`
takes 132/128 from cylinder 1: **−3.03 % of its fuel at full load, if
the path runs there** (`0x1F08A`: bit 6 of `7B`, bit 2 of `88`;
unknown, as the review says). The plan's older "128–130" was read
short and is corrected. 033.2 at 0.865 V says rich, not how rich:
agreed. No 020 exists on the fitted model: agreed. The rule's mean
can hide one large retard: agreed — the history's own samples at
full load above 4,700 rpm hold 15.0 °CA on 2 (`54`) and 12.7 on 4
(`49`, `55`) on the factory map. **Applied**: `plan.md` at 27bb6c3, *Cylinder 1
at full load*; the rule says for all four, by pull and by band, the
share, the largest retard, the longest run and the pulls it shows
in, puts "no cylinder reaches 12 °CA" and "no cylinder but 4 reads
6 °CA or over twice" beside the mean, gives an excursion, a repeat
or a missing band precedence over a low mean, and says what follows
when 020 is not read (two drives unread and the corner comes out);
*Fuel and spark, decided apart* lays the two verdicts out as a table
so the fuel's fall-back no longer stands in for a decision on the
spark. The limits are the plan's own 12 and a decision of ours, not
the review's illustration.
**The recommendation — the fuel split and the gate first, the spark
later, on a like-for-like 020 — is declined by the owner** (17/12
night: "despite the auditor's recommendation I want to try the
full-throttle spark in this map too"). **Kept as a disagreement,
with both views**:
- *The review's*: one image, two changes that meet on cylinder 1 at
  full load; with no 020 before, a retard on 1 cannot be put to the
  spark or to its leaner mixture.
- *Ours*: that confound is real and is written into the plan — it is
  1's alone. Against waiting stand four things measured: the corner
  as built adds half of what was planned, 1.1–2.5° (A011.2), and
  below 6,000 rpm leaves the spark 1–3° **under** what the capped
  days ran for weeks (level with it above); those days ran it near λ 1, the fitted load runs rich; 1 ran
  without its factor on `76` and `78`, fourteen pulls, eight of them
  on the capped days' spark; and the knock control acts on each
  cylinder whether or not it is logged, with 020 logged on every
  drive of this image. A baseline on the same mask would cost the
  drive the owner has ruled out (17/12 evening).
- *What the decision costs*: if 1 retards, the cause stays open
  between the two until one of them is taken back. The rule takes
  the spark back first.
- **Amended the same night** (the corner moved onto the pulls'
  columns on the owner's word, A011.2): **the first of our four
  points no longer holds.** The image now gives the capped days'
  spark back to 5,500 rpm and 2° under it above — 2.25–3° where the
  first layout gave 1.1–2.5 — so it is no longer "under what the
  capped days ran" below 5,500 rpm, and the first step has no
  cautious half in it. The other three stand as measured. What is
  left is the review's point at full size: the spark that stood at
  the knock limit on 4 and 2 above 5,300 rpm, on a mixture nobody
  has read 020 on, in the image that takes 1's factor away. The
  owner decides with that written in `plan.md` (*The spark at the
  top*, "What that costs"); the rule's "back by half" is the first
  answer to anything 020 reads, and a pull is lifted at the first
  pinking heard.

### A011.4 — Full-load sample selection changes the verdict: **accepted**

**Checked**: on the fitted model 014.2 reads 79–84 % through a pull
(80.0 / 81.1 / 83.5 / 83.9 % by band), so S4's "014 at 80 % and over"
stands on the edge — the script's 99 of 290 dropped, 5 of 25 in 3rd.
The offsets: `cylscan.align` gives **143.40 s** for the first log's
014 and 143.39 for its 003, **1,825.13** for both of the second
part's; the fixture's note of 139.5 s was four seconds short and is
corrected (the tools never used it — they fit). `55`'s 42 of 82 and
25 of 61 are the script's own count off the CSV, read and not
recomputed here. The six top codes within 0.35 s of the throttle
reopening, four in 182 same-pull pairs: as `open.md` already says of
the six ("the gauge asked for none, so it is said as it reads"); the
literal zero was missed and that sentence stands. **Applied**: the
rule's samples are 020's own, set on the bus by each part's fitted
offset and kept by the bus' throttle and speed; unpaired samples
counted; three bands; the rows at 6,200 and 6,520 rpm read only by
samples above 6,000 rpm, and Part 1 carries two of the five pulls to
about 6,300 for them (the owner's to strike). The 006.4 endpoint and
the stability within a drive stay apart, as written under H23.
**Not done**: a tool that prints that table; the first reading will
be made by hand from `cutscan.read_vcds`, `cylscan.align` and
`drivescan.pulls`, and the tool written from it.

**After `gate`, 17/12/2026 night — for the next review** (no finding
of the audit's; said here because it touches A011.3 and A011.4's
rule): the first reading by that rule gave "back by half" (2 above
half of the samples above 6,000 rpm, 6.0 °CA twice). *The owner*
objected — nothing heard, the car pulled to the top, the retard up
there was always seen — and the rule's sample shares were
**withdrawn as a trigger**. Checked: the knock control read in the
original image (`ecu/README.md`, *Knock control*: one knock is one
step of 3.0 °CA from 5,000 rpm, given back 0.75 °CA about every two
seconds, so a share of samples counts each knock four to six times);
every 020 log since 21/10 counted by rises (`tools/knockscan.py`,
`tools/test_knockscan.py`; `open.md` S4, *By events*): from 5,900
rpm `gate` 4.8 rises a 10 s against 0–7.4 on the original map's
days, at 5,300–5,900 rpm 0.3 against 0–4.9. The tool is by 020's
own samples and 003's throttle, not yet set on the bus. **And a
reading that needs a second pair of eyes**: the code keeps the four
knock slots in firing order and blocks 020, 022, 023 and 026 show
them unre-ordered, so by the listing and the sensor table at
`0x6C02` fields 1 to 4 are cylinders 1, 3, 4, 2 — against VCDS's
label and every document here until now; put to the owner, not
settled, nothing renamed (`open.md` S4, *Which cylinder a field is*).
**The same night, the owner's aim** — this car on this petrol is the
yardstick, not the original map; no knock above 6,000 rpm at all;
and on reflection the engine does not sound quite healthy to him up
there: **`fuel34b-adv8-swing6-throttle-gate-wot2` is built**, the
rows at 6,200 and 6,520 rpm capped at 29.0° on load 110–140
(2.25–8.25° under the original), written after one more drive on
the image in the ECU; the rows to 5,600 rpm are read by rises a
10 s of steady full throttle over both drives, not by sample shares
(`plan.md` Part 2 at 27bb6c3, *The spark at the top*). The field order: an
unplugged injector cannot show it (026's levels are the same on a
shut throttle as under load, 25/9 and 9/10); one knock sensor's
plug off in neutral can — **not done, at his word**: which cylinder
knocks changes nothing on the map, and his aim is no knock anywhere
over the whole range. **Read by cell for that**
(`knockscan.py --cells`, `open.md` S4, *The whole map by cell*): a
rise is a knock only when the control was awake before it and the
next sample holds it — on `gate` 20 knocks in 110 min, all but one
at full throttle from 4,800 rpm; the row at 5,000 rpm now has a
rule of its own (`plan.md` Part 2). The off-full-throttle table
written earlier that night was wrong (the load field times a
constant is not `A6`; stored retards put back were counted as
knocks) and is replaced where it stood. **Then, the same night, at
his word**: the image is written before the drive home, not after —
**`fuel34b-adv8-swing6-throttle-gate-wot3`** (`69cc4028…8707`),
`wot2`'s cap and the row at 5,000 rpm two steps back, the rule
applied on `gate` alone (one drive at this spark; the six logs
before the fit read beside it the same night — the row knocked on
field 4 about once a 10 s of full throttle at the original's spark
too, so the two steps are not expected to silence it; `plan.md`
Part 2 at 27bb6c3, *`wot3`*, says what is given up and what is predicted); the fields are named
by the code from now on, the code trusted over VCDS's label, with
no check on the car; the sound above 6,000 rpm is part of S4 and
S8.

### A011.5 — Verify learned state before the scored stop: **accepted**

**Checked** in the original: `0x125CF` stores `FC` to `C012` and
`0x125D4` tests its bit 0; `0x2DE90` shows `C012` shifted left four
with `C013`'s low four — so the idle's band is **204.1's fifth digit
from the right**. In `vcds-image-home-014-203-204.csv`: `00000010`
at 400.4 s, `00000001` at 403.1, both coming and going, **`00010001`
first at 441.78 s**, `00110001` at 652.1; with the log set at 4,547.38
s (`cylscan.align`) the band stood from about 4,989 s. Our "first
bit at 01:29:03, about 5,013 s" took a low digit for the band.
**The counterexample**: `cylscan.misfires_014` at that offset gives
four rises; the first, at 988.41 s of the log (5,535.79 s), has
recognition on at both samples, 014.2 22.6 → 21.1 %, and the weakest
stroke of its interval at −10.25 rpm — over the −12 cut-off, and at
±0.1 s as well (the script). So one unmatched count is no evidence
against a gate: it happens on the old one. **Applied**: Part 1 logs
204 through the relearning and goes on to the pulls only with the
digit standing, the engine not switched off before the stop is over;
without it 014's rate and 014 by cylinder are left out. The gate's
"goes back" rule is by exposure — each stop's rises split by 014.2
into the band the new gate lets in and the band both count, with the
seconds of recognition and the rises no weak stroke matches — over
two drives. `ecu/README.md` and `vcds.md` name the digit. On the
review's last point: the next write comes straight after `85`'s
codes were cleared, so "does clearing forget the wheel" is not read
on this drive; 204 before the start is logged all the same and reads
`00000000` after a write either way.

### A011.6 — Freeze comparable windows and make the rules exhaustive: **accepted**

**Checked**: the first 25 minutes with `cylscan.deviation` and
`cylscan.weak` on the cut-named run: 1 +8.17, 3 +0.97, 4 +1.68, 2
−10.81 %; weak strokes 12, 75, 16 and 66 of 9,968, 9,968, 9,967 and
9,967 — **pair 1/4 1.40, pair 2/3 7.07, all 4.24 a thousand**, the
review's row. The other windows and `changecheck.needs`' five
boundaries are the script's calls into the project's functions,
read. `captures.csv`'s row for `85` does mix windows (2's level
pooled, the pairs before the cut) and stays as published.
**Applied** (`plan.md` at 27bb6c3, *`fuel34b`*, "How it is scored"): the window
fixed to the first 25 uninterrupted minutes on both drives, 202
apart; `85`'s matched figures written in; the level and the rate
said apart; `--expect` kept as a description with the reason it
cannot decide; "ends" defined as minutes 21–25; **against** made a
list that a later recovery does not undo, pair 1/4 at 6.0 or over
included; **stays**; and **undecided** for everything between and
for a stop without names. The first prediction is left as written
above it.


## A012 — Fuel balance, WOT4 and the first drive on `cyl2860` (reviewed [`9c0291c`](https://github.com/PoJD/aqyecu/commit/9c0291c); answered 20/12/2026)

Read with `A012-CAN.md`, `A012-replay.py`, `latest.md` and
`disagreements.md`. `A012-replay.py` run read-only from the repository
root (`python3 -I`), with the owner's original from the scratchpad
(SHA-256 checked) and on `85`–`97`: exit 0, the two images' hashes and
the idle bytes as published. Every figure below was then taken again
with the project's own tools — `cylscan.py --minutes`, `ecuframe.py`'s
frames, `changecheck.py check`, `cylfuel.py`'s fit and lookup,
`knockbus.py` / `ecuframe.py --knocks`, `m59img.py shaped` — at `main`
(`b42ad7d`, the review's revision plus its own commit). **All six
hold in what they measured.** One request is declined on a standing
rule (A012.1, the driver's rating), and the CAN design is built with
four deviations, each argued (A012.5) — one of them, writes on the car
at all, is the owner's to decide.

### A012.1 — Compare the same minutes and keep the counters separate: **accepted; "the driver's own rating" disputed**

**Checked**: `cylscan.py --minutes` on `97`, the stop from `run.T[1]`
= 1,535.9 s: 0–25 minutes **1 +2.55, 2 −2.78, 3 +0.67, 4 −0.43 %**,
weak strokes 33 / 15 / 54 / 32 (physical order); the whole 29.8
minutes 1 +3.0, 2 −3.7, 3 +0.8, 4 −0.1, weak 37 / 19 / 57 / 35 of
47,517 — the review's rows to the rounding. Cylinder 2 by window:
0–5 +1.0, 15–20 −3.94, 20–25 −5.36, 25–30 −8.54 (the review's last
five minutes, −8.42, overlap 20–25 by 15 s, as it says). `94`: 2 from
+2.84 (0–5) to −3.36 (15–20), 6.2 points — **the drift is older than
`cyl2860`**. The ECU's counters from 0x6B0's `misf1`–`misf4`, positive
steps by time: `97` 0–25 **0 / 5 / 9 / 6**, 0–20 0 / 3 / 9 / 6, the
whole stop 0 / 5 / 10 / 7; `94` 0–20 12 / 0 / 11 / 1 — 24 against 18,
as the review counts.
**Applied**: `plan.md` Part 2, *`calm1`*: the stop in fixed windows
0–5, 15–20, 20–25 and (if 30 unbroken) 25–30 beside 0–25, never the
last five minutes of a shorter stop in 25–30's place, no pause
stitched; the oil, 032 and its learnt state, the frame's catch and the
bus's states with it; weak strokes, the ECU's counts and a fault code
read side by side, never added. `evidence.md` S1, *`cyl2860` read*: the
fixed windows and `94`'s drift.
**Disputed — the driver's own rating**: the project's rule since
16/12 (`CLAUDE.md`, *The rules for its content*) is that the seat
enters a reading only when *the owner* says outright that he dislikes
it or that it got much worse, and is never asked for. Accessory
changes are on the bus (`canlog.py --states`) or are his to report as
before (the blower, the seat heater). The owner decides.

### A012.2 — The forecast and the published comparison start from different baselines: **accepted**

**Checked**: `changecheck.py check 97` alone selects `96`, which has no
warm stop, as the review says; `check 97 --before 86-88,91,94` gives the
before 1 −1.27, 2 +2.04, 3 −2.12, 4 +1.35 — the published shifts.
`cylfuel.py`'s fit on the 31 stops before `97` (`97`'s row withheld):
the six stops on `fuel34b`, weighed `min(minutes / 20, 1)`, 1 −1.13,
2 +1.10, 3 −2.19, 4 +2.22, the prediction +0.95 / −0.61 / −0.49 / +0.15
— so 2's move against the model's own base is **−4.79 for −1.71
predicted, 2.8 times**, and the −5.7 quoted was the other base's. The
`open.md` citation was wrong.
**Applied**: `evidence.md` *Where it stands* and S1 *`cyl2860` read*: the
command with its `--before`, and both bases stated apart, the moves on
each. `predictions.csv` gains **`base`** (the captures `before` was
taken from, those with a value) and **`window`** (how the figure is
taken: the warm stops' half-minute windows pooled for the levels, the
longest stop by the crank wheel for the pairs) — `changecheck.py
record()` writes both, `compare()` returns the base; `cyl2860`'s rows
recorded again with the same `--expect` and `--before` (their values
unchanged; the older rows' two columns blank, not reconstructed). The
12 % fewer weak strokes is a mean of fitted rates, said so where the
3.1 against 3.3 stands, and not scored as a number: **improvement
unconfirmed**, as the review keeps it.

### A012.3 — Preserve the telemetry version when a recording is renamed: **accepted**

**Checked**: the review's snippet on `94` and a copy under another name
(a symlink in the scratchpad): 0 against 4,133 non-blank 003.4 values
(median 12.0°), as published. `knockscan.read_capture`, `loadaxis` and
`weakcontext` took the same prefix; `altfactor.log_date` cut an ID to
two characters; `changecheck.measure`, `cammark` and `swellscan` named
a capture by its file name's head.
**Applied**: one resolver in `tools/ecuframe.py`, used by every reader:
**`capture_id()`** — by the file's bytes when they are a registered
fixture's (size and SHA-256 in `summary.json`), else the digits before
the first `_` (`100_…` is 100), else none; **`telemetry()`** — the
capture's own 0x6B2 (`…-tel5` on, its version nibble), else a
registered fixture by its bytes and the table of first captures
(`89` tel, `90` tel2, `92` tel3, `96` tel4), else the recorder's clock
line from 20/12/2026 (`…-tel4` from then on), else **unknown — 003.4
left out, one warning on stderr**; `spark_as_vcds()` on top of it.
After it the renamed `94` gives 0 non-blank 003.4 of 10,265 rows; the
real `90`, `94`, `96`, `97`, their renamed copies and a truncated
unregistered file resolve as they should. `test_ecuframe.py`
(`WhichImage`) holds a renamed `94` (tel3, no spark) and `96` (tel4),
a three-digit ID, an unknown file (no spark, one warning), the clock
line before and after 20/12 and a `…-tel5` capture's status;
`test_knockscan.py`'s capture test now says its image by the clock
line, and an unknown one by either name gives no spark. **The selection
of `…-tel5` is bound to the capture the same way**: `cylfuel.py stops`
takes the four bytes the capture's 0x6B2 carried before the start, and
refuses a `…-tel5` recipe without it, or 0x6B2 on another recipe.

### A012.4 — WOT4 has one measured improvement in fifth gear: **accepted**

**Checked**: `ecuframe.py --knocks` on `94`: five rises, two of them a
stored value put back, three knocks, all on cylinder 2; in 5th at
4,800–5,300 rpm 65.8 s and one knock. `97`: none, and **no second in
5th** at that row (2nd 5 s and 3rd 9 s only). `91`: 13 rises, one put
back, twelve knocks. The Poisson figure, exp(−1.975) × 2.975 ≈ 0.41,
reproduces; `open.md` S4 already said one drive of 66 s does not tell
0.15 from 0.3 (two times in five).
**Applied**: `open.md` S4 and `plan.md` Part 2, *020 with the pulls at
about 20 °C*: the bus's proxy (`85`–`88`, `knockbus.py`) is never pooled
with the frame's classified knocks; `97` added no exposure in 5th, so
`94`'s 0.15 stands alone. The hold on `wot4` was already the plan.

### A012.5 — What changed in the binary and what a CAN override must preserve: **accepted: the one-count fact corrected; the design built, four deviations argued**

**Checked**: both images rebuilt from the original with `m59img.py
shaped` — `fuel34b-…-tel4` `12c9196b…f1a5`, `cyl2860-…-tel4`
`8f975bc1…4f33`, verify OK; they differ in the mask (1 byte),
cylinder 1's map (47), the 206 bytes behind the balance block, the 27
of code and the balance block (137) — no spark cell. **The one count**:
`cylfuel.ecu_lookup` on `cyl2860`'s maps against the factory path (the
looked-up byte cut to even) at every input from 1,480 rpm (37 to 255
by 0 to 255, 56,064 pairs): cylinders 1 and 2 128 throughout,
cylinders 3 and 4 **one count apart at 8,832 pairs each — one higher at
13,980 of the 17,664 cylinder-pairs, one lower at 3,684** (130 → 131 at
5,000 rpm and `A6` 100). The project had said the rows above the idle
"stay what BASE feeds" and "nothing moves there": true cell for cell,
not between.
**Applied — the fact**: `ecu/README.md` *A factor for each cylinder*
(the recipe's paragraph and *Not checked*) and `open.md` S4.
**Applied — the design** (the owner, 20/12: "including preparing the
new flash"): **`cyl2860-adv8-swing6-throttle-gate-wot4-tel5`**, built
and checked at the desk, **not written** (`ecu/README.md`, *The idle's
four bytes chosen over CAN*; SHA-256 `31da0f44…ca3e`). What A012-CAN
asks, and how it stands:
- **The reference lookup** (§2) exactly: the byte to 1,000 rpm, the
  line to the unchanged row of 1,480 rpm in 256ths with the lookup's
  own arithmetic, the image's lookup from 1,480 rpm and for any state
  not valid. **Checked at all 65,536 inputs in ten states on the ECU's
  own lookup** against `ecu_lookup` on the maps with the two rows
  replaced — the review's oracle — and against `cyl2860-…-tel4` itself
  or with the four written into its rows: all held. Its figure at
  1,040 rpm and `A6` 30, 129 / 128 / 135 / 133, is the image's.
- **A separate volatile selection**, initialised from the image's own
  four at every reset, published and read as one state (object 13's
  data bytes: the status sent is what the factor reads), guarded by a
  sum; **the lock structural** — the code runs in the loop before the
  start alone, which only a reset returns to, so no request and no
  status after the crank turns, a stall included; RESTORE; the number
  accepted last again a no-op; a whole request refused on one byte out
  of range, never clamped; the clearing untouched, neither invoking the
  other, the pedal gesture the clearing's alone; status every 160 ms
  and at once after a request; the host (`tools/ecufuel.py`) says
  requested and confirmed apart, success only on the last two statuses
  alike carrying the four; the capture keeps 0x6B2 and the stop table
  takes its bytes, never the recipe's.
- **Deviation 1 — the identifiers**: the request on **0x6B8**, the
  clearing's own receiving object, told by its first byte (`F` / `C`),
  the status on **0x6B2** from object 13 — not a new receive object at
  0x6C0 and status at 0x6C8. The image sets up no object for 0x6B2 and
  no instruction names object 13 (checked against the original), and a
  second receiving object would need a second set-up and its own
  checks for nothing a byte cannot tell.
- **Deviation 2 — no session tag and no CRC-8**: the review says itself
  that neither authenticates; a frame's bits are CAN's CRC-15's, the
  state the engine reads is guarded by its sum, a retry by the number.
  The number wraps 255 → 1 rather than locking (255 requests in one
  window before the start is not a case).
- **Deviation 3 — a watchdog reset with the engine running**: *not
  known* whether the loop before the start then passes once with the
  crank turning; object 13 keeps its request or the image's own come
  back, both states the desk ran. The review's "write-locked until a
  verified new key cycle" is not built: no request can be taken with
  the crank turning in either case.
- **Deviation 4, disputed — writes on the car**: the review would keep
  writes to an isolated bench until an ECU-side authorisation and
  reviewed limits exist. Here the writer is the owner's own tool on
  his own car, under the rule `ecuclear.py --confirm` keeps (**on his
  word, each time**, the engine stopped; `CLAUDE.md`), the range is
  `cylfuel.py`'s own (124–140, what it allows without `--beyond`), and
  what a set does is `cylfuel.py predict`'s, read before it is sent;
  the bytes last one ignition. **Whether to write the image and
  whether to send a request is the owner's.**
- **Not checked at the desk** (said in the README): the processor (the
  desk is this project's reading of each opcode), the 82527's reading
  of an object's data while it sends, the time a pass takes.

### A012.6 — Diagnostic history and project split: **accepted; nothing to change**

**Checked**: `ecuframe.py --faults` on `92`–`97`: `92`'s injector-4
test from none to one record and then three; `93` P0300, P0304 and
P1240, then empty with the clearing count at 1; `94`–`97` empty
throughout. The project keeps the test's faults as the test's
(`evidence.md` *Where it stands*, `idle-log.md`), pools them with no
spontaneous fault, and keeps the adaptations and the fault memory
before and after every write in `plan.md`'s protocol; the charger's
damage and the USBtin's ground are `plan.md` Part 1 *Now* and Part 2
*The charger and the USBtin*, with the whole captures kept in the
release. Nothing to apply.


## A013 — What the `…-tel5` experiment can establish (reviewed [`6d239c5`](https://github.com/PoJD/aqyecu/commit/6d239c5); answered 20/12/2026)

Read with `A013-replay.py`, `latest.md` and `disagreements.md`.
`A013-replay.py` run read-only from the repository root (`python3 -I`,
the output to the scratchpad), first without `--images-only`: exit 0, every
figure as published — the three decoder cases, the sensitivity table
(z −1.18, +0.73, −1.11, +0.70, −0.21), +18.05 % and +11.41 %, C2
−3.64 % over 29.5 pooled minutes, the wheel's 3.256 / 3.456 with
`settled` False, the four windows of `97` and both crops of `97`
named with no pairs. Each was then taken again with the project's
own code at `main` (`1c28f6a`): `ecuframe.selection()` read line by
line, `changecheck.pair_part()` and `pairscan.rates()`, `cylscan`'s
`deviation()` / `weak()` on `97`'s stop by the new `--windows`, and the
historical spread from `cylinder-fuel.csv`. **All four hold.** Two are
bugs of the code before the evening it was written for (A013.1, A013.2),
fixed with their tests; A013.3 changes how the evening is read, not what
is done at the car; A013.4's tool gap is closed, and its hardware
questions stay what the README already says is not checked. **The images
checked again from the owner's original** (from his private artifact
into the scratchpad, SHA-256 `4b7b4682…ca8f` checked; *as first
written*: not re-run, the original not fetched): `A013-replay.py
--images-only --jobs 2` exit 0 — both hashes and maps match, 704 bytes
apart, 65,536 matching vectors in each of base, A and B; `m59img.py
shaped` gives `31da0f44…ca3e` (`…-tel5`) and `8f975bc1…4f33`
(`…-tel4`), the recorded hashes; `cylfuel.py code --image ORIGINAL
--recipe …-tel5 --against …-tel4` exit 0, all ten states at 65,536
inputs on the ECU's own lookup as the maps and as `…-tel4`.

### A013.1 — A late status can label the wrong run: **accepted**

**Checked**: `ecuframe.selection()` at `1c28f6a` took
`(before or seen)[-1]` — with no status before the first engine speed
it fell back on the last status anywhere — and `report_selection()`
printed `len(fuel_status())`, every status, as "before the start". The
replay's three cases give exactly the review's table; and
`cylfuel.measure()` put that one selection on every stop of the file.
**Applied**: `selection()` takes statuses **before the first start
alone** and says `settled` only with the start seen, two statuses or
more before it, the last two alike (`ecufuel.py`'s own test of
success), of 0x6B2's version and one start in the capture (`starts()`:
0x280 above nought after two seconds at nought or unheard — a stall
and a restart, a key cycle); otherwise `why` names what is missing and
`used` is None. `before` and `after` are counted apart; the report says
*NOT KNOWN for the run* with the reason and the four last seen.
`cylfuel.py stops` refuses an unsettled capture on a `select` recipe.
`test_ecuframe.py` (`WhichImage`): the review's three cases, the last
two unlike and two starts; `ecu/test_cylfuel.py`: the refusals. The ID
of a renamed capture was already its bytes' (`capture_id()`, A012.3).
`plan.md` Part 2, *How it is read*; `ecu/README.md`, *The idle's four
bytes chosen over CAN*.
**Amended on the owner's word, 21/12/2026** (`101`, set B, the engine
off at a petrol station and started again: "a valid run of B"): on
`...-tel6`, which says its four with the engine running too, a capture
of more than one start is settled when every status of it carries the
first start's selection -- a key cycle drops a SET and would show as
another source or other four -- and at least one status follows each
later start; a later start nobody heard keeps it NOT KNOWN with that
reason. `...-tel5`, silent once the crank turns, keeps the one-start
rule. `test_ecuframe.py`: two starts saved, a mute second start, a
TEMP that comes back as IMAGE.

### A013.2 — The planned pair scores disappear on a standalone stop: **accepted**

**Checked**: `pair_part()` reads `pairscan.rates(before_cut=True)`,
which needs a clean overrun before the stop, else an injector cut's
names — neither on a restart. The replay's crops of `97` (1 s and 5 s
into its stop) gave named runs and empty pairs. `cylscan.py --windows`
on `97` (new, below) gives the review's window table to the stroke:
0–5 10/9/19/10 of 2,008, pairs 4.98 and 6.97; 15–20 1.50 and 2.26;
20–25 3.01 and 2.76; 0–25 33/15/54/32 of 9,983, 3.26 and 3.46; 25–30
not held whole.
**Applied**: **`weak14n` and `weak23n`** — the pairs by the camshaft's
names, 1,000 × the pair's weak strokes over its own strokes on the
named warm windows (`swellscan.floors`, as `weak3`), in
`changecheck.py` beside the wheel's (`BY_NAME`, `NEVER_NEGATIVE`, its
`WINDOW`); `captures.csv` filled back for them, 62 captures from `19`
(the same reading `add` makes, capture by capture, each capture's
`--until` kept; checked against the stored `weak3`, `weak_others` and
`idle_min` of every one, all agreeing). Their own spread by
`changecheck.noise()`: **1/4 ±1.35, 2/3 ±3.05 a thousand**, a single
reference's threshold 3.8 and 8.6 (the 32 warm stops of
`cylinder-fuel.csv`, consecutive stops on one image, give ±1.09 and
±3.85: the same order). `97`: 3.06 and 3.18.
**`cylscan.py --windows`**: each warm named stop of five minutes and
more in 0–5, 15–20, 20–25, 25–30 and 0–25 (half-open, from `run.T[1]`),
each cylinder's level, weak strokes of strokes and both pairs; a window
not held whole is unavailable, never stood in for. `test_cylscan.py`
(`FixedWindows`). The `--expect` of sets A and B (`plan.md` Part 2,
*After a change*) read `weak14n` / `weak23n` in place of the wheel's;
*The same counts on every stop* says the rest.

### A013.3 — Compare the predicted effects with the actual decision rule: **accepted; the replicate the owner's**

**Checked**: the replay's table reproduces; it is `changecheck.py`'s
own `needs()`: twice the noise × √2 for one reference. The pairs by
name on the spread above: A's pair 1/4 +1.3 (1's fitted 4.3 → 6.9, 4
unchanged) against 3.8, z 0.68; 2/3 −0.4 and B's −0.7 against 8.6.
**Every fitted move is under its threshold**: "not shown" is the
expected verdict, as the plan already half said (two steps 3.5–4 points
against a stop's ±2.6–3.6) without setting it against the rule.
**Applied** (`plan.md` Part 2, *What one evening can show*): the
expected verdict stated and that "not shown" is no proof of no move;
the +18 % / +11 % named as the fit's mean rates; the model frozen
(`cylinder-fuel.csv` as it stands with `97`) and the base the drive's
own stop; each set as its move in 15–20 and 20–25 with its strokes,
0–5 descriptive, the pooled figure beside it, never mixed; 4 read as
the control only after 032, the lambda controller's mean and its learnt
state held from the frame; A's persistent sink of 2 read as the
review says, not as clearing the fuel.
**Open — the replicate**: B before A and one stop on unchanged bytes
after a stop would measure the order and the restart. That is a second
evening at the car, an experiment's change no review authorises: it is
`docs/proposals.md` C11, for the owner.

### A013.4 — Separate arithmetic, pre-start readback and hardware behaviour: **accepted**

**Checked**: `ecufuel.session()` at `1c28f6a` returned 0 on any
listen with 0x6B2 present and the engine still — whatever the four or
the active bit. The post-flash check of `6d239c5` was read by eye.
**Applied**: `ecufuel.py --expect own|set 1=V 3=V 4=V 2=V`, listening
alone: exit 1 unless the last two statuses are alike, their sum right,
active as said and carrying those four (`as_expected()`;
`test_ecufuel.py`). `plan.md` Part 1 step 2 runs it before and after
set A's trial, the three observations each a line of the commit and
none a reading of the drive. **Not changed**: the execution time, the
82527 under concurrent access, the start's transition and a watchdog
reset with the engine running stay *not checked at the desk*, as
`ecu/README.md` says; the confidence figures there are labelled the
desk's judgement. A012.5's deviation 4 (writes on the car, the owner's
decision) stands as it was answered; nothing here adds to it.


## A014 — What happens to cylinders 3, 4 and 2 at warm idle (reviewed [`1c28f6a`](https://github.com/PoJD/aqyecu/commit/1c28f6a); answered 20/12/2026)

Read with `A014-replay.py`, `latest.md` and `disagreements.md`.
`A014-replay.py` run read-only from the repository root (`python3 -I`,
the output to the scratchpad): exit 0; with `--lookup-only` and the
owner's original (from his private artifact into the scratchpad,
SHA-256 `4b7b4682…ca8f` checked, deleted after): exit 0, 962 of 962 and
5,678 of 65,536. Then each was taken again with the project's own code
at `282ed60`: `captures.csv`'s `deepest`; `cylscan.deviation()` /
`weak()` on half minutes and on ten-minute windows; the ECU's counts
from 0x6B0's `misf1`–`misf4`, step by step; 0x6B1's intake and 0x6B0's
`rear`; `cylfuel.py predict`; and the idle's lookup by `cylfuel`'s
`ecu_lookup` — the factory's mask and map, the byte made even, against
`cyl2860-…-tel4`'s maps with the two low rows at F's bytes (A012.5's
oracle for `…-tel5`). **All five hold in what they measured.** Four
are observations, written where they belong; the fifth proposes a
change to the experiment, which no review makes by itself: it is
`docs/proposals.md` C8, for the owner.

### A014.1 — The large recovery of 3 is absent even without a threshold: **accepted**

**Checked**: `captures.csv`'s deepest half minute of 3: `85` −3.03,
`86` −5.43, `88` −6.28, `91` −4.66, `94` −3.54, `97` −4.08 — the
review's minima where the windows are the same (`86`'s −5.43 is the
pooled table's, the review's −2.14 / −5.39 its two stops); `65`
−22.31, `66` −22.70; `swell_share` 0 on every capture since `76`. The
30–90 s rise search is the review's own; not re-run, its endpoints the
same windows.
**Applied**: `evidence.md` S1, *No swell of 3 since the fuel images*.

### A014.2 — 4 has a short, reversible deficit: **accepted**

**Checked**: `cylscan.deviation()` on the review's half minutes: `86`
first stop 1:30 −10.24 → 3:00 +1.29 %, `91` 2:30 −9.44 → 3:30 +4.99,
`94` 10:30 −3.98 → 11:30 +3.48 — the review's figures to the
hundredth; `86`'s second stop flat (+1.31, +1.03). The purge and the
202.4 figures are the review's, not re-derived; it claims no cause, and
neither does the project.
**Applied**: `open.md` S1 (the same paragraph); `plan.md` Part 2,
*What one evening can show*: 4 a control only with its own trace
beside it.

### A014.3 — 3's losses early, 2 shifting through the stop: **accepted**

**Checked** (`97`'s stop 1,535.9–3,321.2 s): by ten minutes 3 +0.01 /
+1.26 / +1.11 %, weak 30/4,002, 17/3,988, 10/3,889; 2 −0.43 / −3.84 /
−6.88; the ECU's counts 22 (0 / 5 / 10 / 7 on 1 / 2 / 3 / 4), on 3
8 / 1 / 1; **all 22 with a weak stroke of the same cylinder 120–320 ms
before, 0 at 320–520 ms**; `94` 23 of 26, 3's 10 of 11. Intake air
13.8 / 35.3 / 41.8 °C (`94` 12.8 / 34.9 / 38.8). The context table
around 3's weak strokes (lambda, `A6`, supply, air, spark) is the
review's, descriptive, not re-run.
**Applied**: `evidence.md` S1, *`cyl2860` read* (the intake, the windows,
the counts' alignment as a candidate, not a rule); `plan.md` Part 2:
the windows matched by the intake, `A6` and the rear probe's state,
none where they do not overlap; a flat 2 after a restart credits no set
by itself. **Taken further by the owner** (20/12/2026): before each
set's stop a calm drive on the set's bytes brings the intake back to
within 3 °C of the start of the stop before (`plan.md` Part 1, *Next*;
`minutetable.py --intake-goal`, the session saying when) — so the
windows overlap by design; `97`'s drive took it 42 → 10.5 °C in about
twelve minutes.

### A014.4 — S29 repeats on two longer stops: **accepted**

**Checked** (0x6B0's `rear`): first ≤ 0.45 V after the first minute
7:59 on `94`, 7:50 on `97`; sd 0.019 / 0.024 V in minutes 1–7, 0.252
/ 0.256 V in 15–20. The 0.52–0.56 s lag is the review's.
**Applied**: `open.md` S29, *From the frame*.

### A014.5 — F for a diagnostic comparison: **open — the owner's**

**Checked**: the idle's lookup with F against the factory image's, by
the project's `ecu_lookup`: **962 of 962** at speed input 0–25 and `A6`
0–36, **5,678 of 65,536** over the whole map, as the review says — at
the warm idle F is the factory's split, elsewhere not. `cylfuel.py
predict --idle 1=130 3=128 4=130 2=128`: 3 −1.9 → −10.1 %, its weak
strokes 3.5 → 13.4 a thousand, 1 +6.1, 2 +4.2, the four's +68 %, the
mean −2.3 %; B's 3 +1.3, 2.1 — the review's figures.
**Claude's view**: F asks a sharper question than B. B's two steps on
3 are, by A013.3, expected to read "not shown"; F's 8 points on 3 are
past any stop's spread, and it asks whether the swell itself answers
to the split on today's calibration — the S1 question the fuel images
left. Its cost is a deliberately rougher 25 minutes. It is a change to
the experiment and to what runs in the car: **`docs/proposals.md` C8,
the owner decides**; `plan.md` keeps A and B until he does. The
battery and separate drives: in C8 with it; the charger's check before
the drive is already `plan.md` Part 1.
**The owner's decision** (20/12, after this answer): **F after A, and
B kept, last** — not in B's place — over as many sessions as it takes,
each set with its whole 25-minute stop. Applied: `plan.md` Part 1
*Next* step 5, Part 2 *Set F — why* and *After a change* (`tel5-F`'s
`--expect`, the swell read apart), the order and the sessions in *What
one evening can show*; `evidence.md` *Where it stands*; C8 left
`proposals.md` for the plan.

## tel6 — the implementation brief *Saved cylinder factors and CylConfig* (based on [`017fb35`](https://github.com/PoJD/aqyecu/commit/017fb35); answered 20/12/2026, the ECU's part)

Read with `latest.md` and `disagreements.md`. The brief carries no
finding IDs and no script; its parts are answered here as `tel6.1` to
`tel6.10`, by its sections. **The owner's word** (20/12): *the ECU's
part now; the converter's `CylConfig` and the MFD row left for later* —
workstream 2 was begun the same night, on his word, and is built
(tel6.10). **The brief's own numbers re-derived** with
the project's code (`m59tel.cylconfig`, `crc8`, `status6`): the ten
mapping cases and their 0x607 words exactly as published; of the 17⁴ =
83,521 tuples of 124–140, 2,401 shown, all distinct, 81,120 unknown;
the six frames of §2.5 pass their CRC and none of their 384 single-bit
changes does; `123456789` gives `F4`. **What was built**: the recipe
`cyl2860-adv8-swing6-throttle-gate-wot4-tel6` (release 1), its image
from the owner's original in the scratchpad, SHA-256
`8a09da68be7e45e235c023d4c366e57f3a44a17b1b433fee9d343629a49ef0af`,
never committed; `ecu/README.md`, *The idle's four bytes saved*, holds
the design, the listing, the desk's checks and what is not known.
**Nothing of it has been on a bench or in the car.**
*Since* (20/12 evening and late night): release 1 was written to the
car and sent no status before the start; **release 2** of the same
recipe is the image now built (SHA-256
`bc6e786f5d9e75bbba36d2564566b33ec21dc22861e238fbe261bd5beb6209e2`) —
*Release 1 on the car, and release 2*, at the end of this review's
responses.

### tel6.1 — The display contract (§1): **accepted on the ECU's side; the converter's half built (tel6.10)**

`m59tel.cylconfig()` turns the status's four (firing order 1, 3, 4, 2)
into the number in physical order, None for any byte not 128, 130 …
140; `test_m59tel.py` holds the ten cases and the 2,401. `ecufuel.py`
prints the number beside the four by cylinder, and **will not send a
set the display cannot show without `--unshown`**; the ECU's own limits
are not changed for the display. The 0x607 word, its bias and the
TRI row are the converter's (tel6.10). *Since 22/12/2026
`m59tel.cylconfig()` is the number of the converter's 6.0, which is in
the car: each digit the cylinder's step from B, 5555 is B, none past four
steps (the owner's decision of 21/12, canfuel's `frames.md`); the test
holds canfuel's own table, sets read off the display on 22/12 and the
5,103 fours with a number.*

### tel6.2 — Preserve the fuel calculation (§2.1): **accepted**

The wrapper is `…-tel5`'s lookup, rewritten only for the format 6
status: the four while the source is TEMP or SAVED and the cylinder's
byte is 124–140, else the maps as they stand. **Checked**: `cylfuel.py
code --image ORIGINAL --recipe …-tel6 --against …-tel4`, exit 0 — fifteen
states at all 65,536 speed and load inputs on the ECU's own lookup by
the interpreter, against `cylfuel.ecu_lookup` and against `…-tel4`
itself or with the four written into its rows; among them **a format 5
status active under the format 6 wrapper reads the maps** (an old
layout never turns the new override on, and the new never reads the
old as its own) and **`cylfuel.py stops` / `check_select` refuse an
image whose wrapper is not its recipe's**. Built from the original;
`…-tel5` is not needed first. The lookup and the report read one
snapshot: object 13, written whole by one pass of the loop before the
start, the only place the wrapper reads. **Every byte a request
writes** was listed on the desk — the window, objects 9–13 and 15,
object 10's spare bytes, the latch: nothing of 032, the learnt air, the
crank wheel, the fault memory or the readiness. `CLRFAULT` clears as
before and leaves the selection. *Deviation*: the brief's lists of
"Base, A, F, B, an asymmetric vector" are covered by the image's own
four and one asymmetric set moved by +4/−4/+6/−6, the range's ends and
bytes just outside — the lookup is the same code for every value, and
`…-tel5`'s check ran base, A and B the same way (A013).

### tel6.3 — The selection's lifetime (§2.2): **accepted**

All six rows of the table run on the desk on the interpreter
(`checks_tel6`, 38 checks with the original): TEMP to the key and the
SAVED four back; a RESTORE while TEMP masks a SAVE; the image's own
four saved and told by its source; a retry with the processed number
re-answered unjudged; a rejected request leaving the four, the source
and the records. **Old clients cannot make a persistent change**: the
operations are `61`–`63` with a CRC (`…-tel5`'s `01`/`02` are refused
as unknown), and `…-tel5`'s `ecufuel.py` refuses a status of version
6; the new one sends a SAVE or a RESTORE only with `--persistent` as
well as `--confirm`, and a SET names what returns at the next key-on —
the SAVED four it heard, or "whatever is saved in the ECU (if
anything)" when TEMP already hid it. No automatic save, no write at a
key-off or a key-on: the records change only on a SAVE or RESTORE.

### tel6.4 — When a change is allowed (§2.2): **accepted, with three points the owner's**

What holds: requests are judged **only in the loop that runs from the
ECU's reset until the crank turns** (the running engine never judges;
a stall does not return the ECU to that loop — only a reset does), and
only while not locked — the crank turning (`8C` bit 3), **the mark**
(set at every running pass, cleared after 200 bursts, 2 s, of a still
crank), a window not ours at the boot, or **a reset the ECU logged
itself** (its watchdog's `25` in `C594`), which locks the whole boot.
The start wins: once the crank's bit is set a request is refused as
locked (desk), and a request is judged and committed within one call
of the loop, so the start cannot fall between the two (*reasoned* from
the loop's structure). Only fixed operations; no address or
length is ever taken from the bus.
**The owner's to decide**:
1. **The combined limit is the project's**: the four together 496–544
   (a mean of 124 to 136), beside 124–140 each — the brief asks for
   one and names none. All of the brief's sets lie within it (516–528);
   all four at 140 (7777) is refused.
2. **Independent authorisation is the owner's word at the car and
   `--confirm` (`--persistent`) — no gesture on the car itself.** The
   brief says a host confirmation, number or CRC alone cannot authorise
   a write; on the ECU's side there are the lock, the limits and the
   CRC, and nothing else a person does. A gesture the ECU reads itself
   (the pedal held to the floor through the request, say) was proposed
   as `docs/proposals.md` C13 — **declined by the owner** (20/12: not to
   be done); the authorisation stays as it is.
3. **A reset the ECU does not log**, with the engine still, unlocks
   after 2 s like a key-on: the ECU's code sees no key-off (*not found*),
   and none was found that it does not log. A write then still needs a
   request, which only `ecufuel.py --confirm` sends.
A lost CAN link re-runs the bus's set-up in the loop and loses a TEMP
(IMAGE or SAVED again, said by the status) — it never unlocks.

### tel6.5 — Storage (§2.3): **accepted; retention unproven until the car shows it**

**Retained RAM, as the brief's first choice.** Traced in the
original: the start-up at `0x0C204` keeps RAM when the markers `CCCC`
at `C000`, `C4FE`, `C8C2`, `C9D2` stand and the fault list is sane
(no checksum over the kept RAM enters that choice); otherwise
`0x0C273` runs the RAM test `0x0FC49`, which writes and reads back every
word of `C000`–`CA21` and leaves it nought — the battery off gives
IMAGE, as the brief accepts. **One more path zeroes it**, found in this
work: `0x2CFF5` (bank B; what asks for it is *not traced*) and the pass
at `0x2D6CA`, which calls `0x066E6` → `0x0C29A`, zeroing `C000`–`C595`
and `C59C`–`CA21`; **VCDS's 05 and the clearing over CAN do not**
(`ecu/README.md`, *How the fault memory is cleared*, corrected in the
same commit: it had put the two ranges on the RAM test). **The window
`C700`–`C77F`** lies in the kept RAM beside 032 (`C824`–`C82C`) and is
**named by no instruction of the original** — direct, long-indexed, as
an index's base or a 16-bit immediate, in every bank
(`m59tel.window_named`; the same sweep finds 883 references in
`C500`–`C5F2`). *Not excluded*: a pointer built at run time into it —
hence **anything foreign in the window gives FALLBACK, no write there,
every request refused**. Two records of ten bytes with a generation and
a CRC-8, a RESTORE a committed record of its own, the compatibility
bound to the maps and the wrapper's meaning and not to the release;
the commit writes the first byte last and reads back. **On the desk**:
124 cuts after every write of a SAVE and a RESTORE from five starting
windows, each next boot the state before or the state after; every one
of a record's 80 bits changed (FALLBACK, never the record, never IMAGE
by mistake); generations equal, 128 apart, across every wrap; another
calibration's record. **Not done**: retention across key cycles and
overnight, loss of supply, and a real reset on a bench — no bench here;
**the first key-on after the write must say IMAGE** (FALLBACK there
says something else uses the window), and **a SAVE is shown kept only by
a key-on with nothing sent**, overnight (`ecufuel.py --expect saved
…`). The 24C02 was not assessed: it is the second choice only if the
car shows the window is not kept.

### tel6.6 — The wire contract (§2.4): **accepted as specified**

0x6B2's eight bytes exactly as the brief's table; **the six frames of
§2.5 come byte for byte from the ECU's code on the interpreter**
(release `2A` in the desk's data). The request, which the brief left to
the project: `F`, the operation, the four in firing order (noughts for
RESTORE), its number 1–255, a CRC-8 over the seven; dropped unanswered
on a bad CRC, number 0, a frame arriving during the copy, or `b0`
neither `C` nor `F`; refused with its number on everything else that is
wrong. `ecu/tel_releases.json` maps release 1 to its recipe, the commit
it was built at and the image's SHA-256; `cylfuel.py recipe --save`
refuses a release outside 1–255 or one already used. *Since 20/12 late
night* the recipe builds **release 2**: the fixed image took a new ID,
as the brief asks of every released image, under the recipe's own name
(*the owner*: the name stays, the image is written over); release 1
stays in the manifest with its SHA-256 and `superseded_by: 2`, so a
status that says release 1 is still told from one that says 2. **One difference
in sequence, not content**: after a drive the next key-on reports
locked for its first 2 s (`66 … 00 F2`) and then `62 … 00 87` — the
mark's lock (tel6.4); the digits do not depend on the lock bit.

### tel6.7 — The status's timing (§2.4): **accepted; real gaps and the watchdog's margin the car's**

Before the start every 16th burst (160 ms) and at once after a request,
in a window of its own (10–20 counts of 256 µs after the send routine's
call, ahead of 0x6B0 and 0x6B1, so no three-frame burst); with the
engine running on burst 8 of 16 from the dispatcher's jump into bank 8,
between the pairs; the first status at the first burst after the boot's
evaluation. Object 13 is set up again if the running set-up clears it,
and never waited on. 0x6B0 and 0x6B1 are unchanged (the image's bytes
against `…-tel4`'s). **On the desk**: `F2`–`F7` and the stack as they
came through the running hook. **Not measured**: the gaps on the wire
and the watchdog's margin — a capture of the first drive shows the
gaps; the margin is inferred from the hook's few instructions on 15
bursts in 16.
**Wrong before the start in release 1, found on the car** (20/12
evening; *Release 1 on the car, and release 2*, below): the window was
there, the rule that sent once in it held for the first burst 0 only.
**Release 2's one departure from "no three-frame burst"**: a status due
on a burst whose window never came is asked for by that burst's chain,
right behind 0x6B0 and 0x6B1 — the other choice there is no status. By
the car's own 60 s the periodic status's burst has its window (the pair
went as the count turned in 341 passes of 341 on burst 0); burst 4 has
none (231 of 231), so a status bank 8 makes due for that burst — a
request's answer, the boot's, the lock's — goes behind the pair, three
frames together, and the USBtin with its two receive buffers may lose
it; the next periodic status, 160 ms on at most, carries the same
state. *Claude's view*: acceptable for a status that is repeated;
if the car shows the answers lost, bank 8's own statuses can be held
for a burst with a window — a change of a few bytes, not made unasked.

### tel6.8 — The host's behaviour (§2.4): **accepted**

`ecufuel.py` tells the format by the status and keeps `…-tel5`'s
behaviour; on format 6: listen, SET, SAVE, RESTORE, `--expect image |
fallback | temp C=V ×4 | saved C=V ×4`; **accepted only on two fresh
statuses alike after the request, its number, not refused, the source
the operation gives, the release heard before and the four sent** —
else refused, not taken in, no answer or unknown, never retried.
`ecuframe.py` reads both formats; with format 6 **a status after the
start is shown and logged, but the four a run used are still those of
two statuses alike before a witnessed start**, and a status after the
start with other four or another source unsettles the run (a reset
while running drops a SET). `cylfuel.py stops` refuses a capture whose
status is of another format than its recipe's. Tests:
`tools/test_ecufuel.py` (`Session6`, the brief's acceptance example
among them), `tools/test_ecuframe.py`, `ecu/test_cylfuel.py` (`ASave`),
`ecu/test_m59tel.py` (`Tel6`). The filter for a `-tel6` capture keeps
`|6B0|6B1|6B2` (`CLAUDE.md`).

### tel6.9 — The evidence asked for (§4): **accepted in what the desk can give; the rest named**

Done at the desk: the lookup (tel6.2), the state and the interruptions
(tel6.3, tel6.5), the final image's bytes against `…-tel4`'s (2,089
for release 1, **2,101 for release 2**,
each part accounted for in `ecu/README.md`) and against the original
(4,992 for release 1), `m59img.py verify` OK, the ECU suite and the tools' tests.
**Simulated** (the interpreter on the image's own code): everything
above. **Built**: the image, privately. **Bench-tested**: nothing.
**On the car**: nothing. What only the car or a bench can show:
retention over a key cycle and a night, the first key-on's IMAGE, the
real timing and the watchdog, a supply loss. *Claude's view*: the order
is the brief's — the first write's key-on, a SAVE, a night with nothing
sent, a TEMP, a key cycle, a RESTORE — each read with `ecufuel.py`
listening, and the rollback `cyl2860-…-tel4` (`8f975bc1…4f33`), the
image in the car, written as every image is.
**The owner's decision** (20/12 night, after this answer): **`…-tel6`
into the plan in `…-tel5`'s place** — the first key-on IMAGE and a SET
tried and forgotten before the drive, then A saved (its SAVED at the
first key-on after a night is the retention's proof), F a SET over the
saved A for its key cycle alone, B saved, a RESTORE once B's stop is
held whole: the brief's order inside the sets' own. Applied: `plan.md`
Part 1 *Next*, Part 2 *`…-tel6` — why*, *After a change* (`tel6`,
`tel6-A`, `tel6-F`, `tel6-B`); `evidence.md` *Where it stands*; the
proposal left `proposals.md` for the plan.

### tel6.10 — The converter and the MFD15 (§3): **accepted; built and on `main`, not flashed**

*The owner's* word, 20/12 night: the converter and the MFD now, on a
branch while `…-tel6` was not verified in the car, and on `main` the
same night. canfuel
[`a8803c8`](https://github.com/PoJD/canfuel/commit/a8803c8) and
[`456b0db`](https://github.com/PoJD/canfuel/commit/456b0db), mfd15
[`177b511`](https://github.com/PoJD/mfd15/commit/177b511); **the
converter's 5.0, cut the same night at his word (canfuel's `changelog.md`,
*Versions*), not flashed, the TRI not uploaded**.
By the brief's parts:

- **§3.1, the filter.** A ninth, RXF8: `can_set_filter()`'s case 8,
  `MSEL2`, `RXFBCON4` and `RXFCON1` beside the eight (DS39977C Registers
  27-45, 27-47, 27-50, cited in canfuel's `src/hal_can.c`). **Compiled
  for the part and against the test stub alone** — whether a status
  passes it is the car's to show.
- **§3.1, the receive boundary.** An extended frame, a remote frame and
  a length code above 8 are dropped in `hal_can_receive()` (Register
  27-19) — for every identifier, where the HAL clamped and passed
  before; the decoder takes a status of exactly eight bytes.
- **§3.1, validity.** Format 6, a release that is not 0, the CRC-8,
  each byte one of the seven, then the digits; two statuses that agree
  in format, source, release and the four (the lock and the request's
  outcome masked off), a conflict or an invalid one unknown at once, an
  age over 500 ms unknown — read on reception and again before 0x607
  leaves, on a 16-bit millisecond difference that the clock's wrap does
  not move. In RAM alone; nothing in the EEPROM, nothing behind JP1,
  nothing sent. *Measured* on the host (canfuel's
  `test/test_cylconfig.c`, 20 tests): the brief's six frames and ten
  words; all 83,521 tuples, 2,401 shown and 81,120 unknown; every flip
  of one and of two bits of a valid status unknown at once; the
  byte-wise CRC against a bit loop; `…-tel5`'s status never shown; and
  the scheduler driven as `main.c` drives it over `91_wot3tel2b` with
  statuses put in (`test/test_scheduler.c`), lost ones and gaps among
  them.
- **§3.2, 0x607.** b5–b6 the word one up, `00 00` unknown; b0–b4 and b7
  bit for bit as before (the knock frame's hash over the same capture
  with and without statuses); no slot added. The status costs 0.15 ms
  a reception; the widest ordinary pass 7.92 ms of its 8.0
  (`tools/cycles.py --check`).
- **§3.3, the row.** Sensor 32, *Uptime*'s place, the brief's row as
  written; `AQY_ORDER`, the validator and both repositories' tests of
  the layout. **The brief's page — page 8, tile 3, in *Air*'s place —
  declined by the owner** (20/12 night; it had been laid out as a file
  beside his pages): CylConfig is page 3's sixth tile, on the idle's
  page, in *CylWeak*'s place, in his pages for 5.0 (mfd15
  [`2d7f712`](https://github.com/PoJD/mfd15/commit/2d7f712)), neither
  Max nor Highlight on it; CylWeak keeps its row.
- **The disagreement's second half, *measure the PIC build size*:
  measured** (the first, the retained storage, is tel6.5's — evidence
  on the desk, proof on the car). XC8 v4.00 for the 18F25K80: 32,396
  bytes of 32,768
  before; 30,978 after `a8803c8` gave 1,418 back with no figure moved;
  **31,652 with CylConfig**, 674 bytes for it, 1,116 free.

**Not done, and said so**: *the host replay* (§3.1) — canfuel's
`replay.py` and its C twin carry no CylConfig; no fixture holds a
`…-tel6` status, so the two would only have agreed on "not known". The
first capture with 0x6B2 from the car is the place for it. *Not
checked*: anything on the part or the bench — the filter, the timing,
the label and the values 1111, 1254, 2154, 7777 and −1 on the display.
**And nothing can show yet**: the image written on 20/12 evening sent
no 0x6B2 before the start
([`7cfe82b`](https://github.com/PoJD/aqyecu/commit/7cfe82b)); with
none the row reads −1. Release 2 of the image, built the same night,
sends it every 160 ms at the desk — inside the reader's 500 ms — and
is not written yet (below).

### tel6 — Release 1 on the car, and release 2 (20/12/2026, evening and late night; tel6.6, tel6.7, tel6.9)

Not a finding of the auditor's: what the car showed of the brief's
implementation, written here so that the next review finds it.

**On the car** (the laptop's session, [`7cfe82b`](https://github.com/PoJD/aqyecu/commit/7cfe82b);
the 60 s kept whole in the release, `2026-12-20_usbcheck-gnd-tel6_unfiltered`):
release 1 written at 21:37, the checksum matched; with the ignition on
and the engine stopped, 0x6B0 and 0x6B1 as on `…-tel4` (5,260 and 4,104
frames) **and no 0x6B2**; `ecufuel.py --expect image`, listening, heard
none and sent nothing. The engine was not started. So of tel6.9's "what
only the car can show", the first item failed before any of the others
could be asked.

**The cause, re-derived at the desk** (the code at
[`bd204f0`](https://github.com/PoJD/aqyecu/blob/bd204f0/ecu/m59tel.py), `_late`): bank 5's
part kept the burst (0–15) of the status sent last in `E8AC` and sent
the periodic status only on burst 0 **and** on a burst other than the
one kept; after the first status on burst 0 the two were equal at every
burst 0. Two statuses within 160 ms of the key, then none until a
request — which the host does not send with no status on the bus. **Why
tel6.7's desk evidence passed it**: the model ran a burst's chain and
then the status's window with the pair already sent, an order the loop
does not have, and never a second burst 0. **Reproduced**: release 1's
image built again from the original (`8a09da68…ef0af`, the car's), on
the loop run turn by turn for 100 passes — two statuses with the wait
turning ahead of the pair, none without.

**Release 2** ([`ab55875`](https://github.com/PoJD/aqyecu/commit/ab55875);
`ecu/README.md`, *Release 1: two statuses after the
key*): one byte says a status is due — set by the chain behind burst
15's pair and by bank 8 — and a status due is sent once, in the window
or, where the burst has none, behind the pair (tel6.7, above). **124
bytes from release 1**: bank 5's part behind the clearing (116), patch
A's way out (1), the release's byte (1), the checksum's balance (6);
bank 8, the wrapper, the trampoline, the running engine's hook and the
fuel's maps byte for byte. The desk's loop now runs every turn of the
wait in time order (`Ecu6.cycle`), with and without the window, mixed,
100 passes each; 44 checks, 39 without the image; `m59img.py verify`
OK. **Not written; nothing of release 2 has been on a bench or in the
car**, and no status of this code has yet been seen on a bus.

**What the same 60 s gave** (page 0's time in the pass, 1,256 frames):
the pair goes as the count turns to 20 on bursts 0, 8 and 12 (341, 338,
346 of their frames) and late on burst 4 (231 of 231, 9.66–9.98 ms into
the pass) — the first measurement of the loop's timing on the car, and
the reason the periodic status stays on burst 0.

**Applied**: `ecu/m59tel.py`, `ecu/m59img.py`, `ecu/cyl_recipes.json`,
`ecu/tel_releases.json`, `ecu/test_tel_releases.py`, `ecu/README.md`;
`plan.md` Part 1 *Next* (the write of release 2, the listen begun
before the key), Part 2 *Release 2 — why*; `evidence.md` *Where it stands*;
`idle-log.md`, 20/12 night.

## A015 — What the front probe can tell us about C3 (reviewed [`0551190`](https://github.com/PoJD/aqyecu/commit/0551190); answered 21/12/2026)

Read with `A015-replay.py` and `latest.md`. `A015-replay.py --quick`
run read-only from the repository root (`python3 -I`, canfuel at
`3560d3b`): exit 0 at `0551190`'s code, every figure the review quotes
reproduced — the seven stops' net 2 less 3 (`99` +0.56, `100` −1.44,
`97`/`98` 1.67 apart), the gain 4.52 against 6.03 mV a step without F
and F projected through it −0.80, the two sets of steps with B's
contrasts, the bad CRC and the other release both left `settled`, and
the six-minute window written twice and then dropped. Then each again
with the project's own code: `probecyl.py --windows 5` on `100` and
`101` (19.6 mV at −94.7°, −4.1 · −1.4; 63.7 mV at −61.8°, −8.7 ·
−11.2 — the table's rows), `ecuframe.report_selection()` on `98`–`101`
(one settled run each, B SAVED on `101` with 124 statuses before the
start and 16,569 after, release 2 throughout — the review's 2,975 and
13,594 after the two starts sum to it), and the code at the lines the
review names, at `0551190` and at `main`. **All four hold**; the two on
the reading are wording, the two on the tools real faults, none of
which touched a published figure: no status of `98`–`101` has its CRC
wrong, and every stop in `probe-cylinders.csv` is longer than any
window used and has its bytes.

### A015.1 — A pair contrast cannot determine four individual offsets: **accepted**

The arithmetic is the review's and it is right: the probe's first
harmonic is two contrasts, and the mean of the four leaves one more
freedom — the two pairs' means against each other — which nothing
measures. "3 and 4 some 4 % rich of the four's mean, 1 and 2 as lean"
was the even split inside each pair, an assumption written as a
reading. **Applied**: `evidence.md` S1, *The mixture by cylinder, from the
front probe*, now reads the two contrasts alone and gives the split as
conditional, with the review's two sets of steps; *Where it stands*
says the 9 % and 7 % are inside each pair. Nothing else rested on the
split: the ranking reads 2 less 3 (H4) and 1 less 4 (H2), each a
contrast.

**21/12, later — the freedom looked for on the ring, and not found**
(`102`, `103` on 0x6B3, the front probe at every conversion;
`tools/probecyl.py`; `evidence.md` S1, *The probe at every conversion*):
pair against pair is the cycle's second harmonic, and at 15 samples a
cycle it reads to half a millivolt. **It is the first harmonic's
distortion, not the pairs' means**: 20 to 32 mV with the probe on
either side of its threshold, at twice the first's angle below it and
against it above — the probe's curve, bent the two ways — and 2.2 mV
left of the two over the whole swing (1.3 on `102`). A pair fed richer
would stand at one angle on both sides (`test_probecyl.py` holds the
two cases apart). So the finding stands as accepted, and for a reason
measured now: **the third contrast is still unknown**, and what would
read it is a set of bytes that moves pair against pair alone —
**taken into the plan by the owner the same day** (`plan.md` *Next*,
C14's evening: 132 / 134 / 138 / 124 on 1 / 3 / 4 / 2, the pairs 16
steps apart and both contrasts inside them B's).

### A015.2 — Separate the F observation from injector delivery: **accepted**

Three things, each checked: (1) `99`'s net 2 less 3 is +0.56, over the
"half a step" written — now "0.6 of a step (`99`)" in S1, *Where it
stands* and H4; (2) F's −1.44 lies inside the step and a half the
reading is good to, and `97` against `98` (the same bytes) stands 1.67
apart — so F says **not leaner**, not richer; written so, the
resolution given as a step and a half to two; (3) the probe reads the
mixture, not the fuel's quantity — fuel and air short together would
read the same. **Where I keep my view** (*reasoned*): (3) does not
reopen H4. H4 is the injector's drive at 3, a fuel short at the same
air — and that reads lean, which F does not show; a 3 short of fuel
*and* air alike is no injector's fault but an air-side one, read on
those hypotheses (H1, the valvetrain; H13, the deposits). H4 stays fifth (*agreed with the
owner*, 21/12), as the review keeps it. The gain without F (6.03) and
F projected through it (−0.80) agree in sign with the fit's −1.34, and
the review is right that the fed sets alone do not pin it: F is the
leverage. **Applied**: `evidence.md` S1, *Where it stands*, H4's 21/12
evidence and the ranking's H4 row; `docs/proposals.md` C14 names F
again on a stop of its own as a third road beside the two contrast
sets — a proposal, for the owner.

### A015.3 — A bad status can validate a restart: **accepted**

Reproduced at `0551190`: a SAVED B before the first start and one
status after the second with its CRC flipped gave `settled`, `used` B;
a whole status of release 3 the same. `selection()` compared the
version, the source and the four after the start, not the CRC nor the
release, and counted any status as the later start's evidence.
**Applied**: `tools/ecuframe.py` `selection()` leaves a format 6 status
whose CRC is not whole out of everything — it neither settles a run nor
bears out a later start — and counts it (`invalid`, said in
`report_selection()`'s line); a whole status after the start of another
release unsettles the run as another source or other four do (a
rewrite); no status whole at all says so. `tools/livepage.py` keeps the
last whole status for the four and counts the others, shown on the
page beside the release. Tests: `test_ecuframe.py` — the multi-start
positive kept, the CRC-wrong later status and the other release added,
two CRC-wrong statuses before the start; `test_livepage.py`, new — a
CRC-wrong status never shown as the four. The review's replay now gives
both cases unsettled. `98`–`101` read as before. `ecu/README.md` *The
idle's four bytes saved* and `plan.md` Part 2 say it.

### A015.4 — Windowed output can duplicate or remove calibration data: **accepted**

Reproduced: a five-minute stop in six-minute windows gave a piece
equal to the stop, marked `whole` by its span, written twice; and a
rewrite with the bytes unknown dropped the capture's rows and wrote
none; a negative window ran the loop backwards. **Applied**:
`tools/probecyl.py` `stop_rows()` marks the stop's own row alone
`whole` and makes no piece that spans the whole stop, and refuses a
window that is not a positive, finite length (`--windows` likewise);
`write_table()` writes only complete records — a whole stop with no
bytes, or one stop twice, raises and writes nothing, so a capture's
rows are never dropped for none. Tests in `test_probecyl.py` on a
temporary table: the review's synthetic stop in six- and two-minute
windows, the four bad lengths, the two refusals. The published table
is unchanged.

### The table, the starts and B (the review's opening)

Agreed as observations: the four stops' figures are the project's, and
B's mean balance with 2 less 3 moving +2.1 to −7.7 points through the
stop is S1's *2's fall through a stop*. Nothing here claims B improves
on the base: B was kept on the owner's word at the car (`idle-log.md`,
21/12), not on a reading. **Since the review**: the display's first two
drives on B (21/12, 04:11 and 09:33, the converter's 5.0) show
CylConfig 1164 — the ECU's B, as the statuses — DrvHealth 54 on both,
the ECU's misfires 2.5 and 2.3 a minute, the roughest cylinder 1
(`display.csv`; `open.md`, the converter's drives).

## A016 — Hold release 4 before the first write (reviewed [`83730ea`](https://github.com/PoJD/aqyecu/commit/83730ea), build [`b0616ac`](https://github.com/PoJD/aqyecu/commit/b0616ac); answered 21/12/2026 night)

Read with `A016-replay.py`, `latest.md` and `disagreements.md`. **The
no-go was right, and release 4 is withdrawn**: never written, kept in
`ecu/tel_releases.json` as superseded. **Release 5 is built in its
place** — the same recipe name, SHA-256
`5c9daf899f32fd1c5fb161e092f9d3d41d407c51440b0bdd4a3341ca902d268c`,
from the owner's original at the desk, `m59img.py verify` OK — **not
written, and not to be until the auditor has seen it** (the review's
own condition: the replacement under a new release identity).

**What was run before anything was changed** (the owner's original in
the scratchpad, SHA-256 `4b7b4682…ca8f`; canfuel not needed):
- `python3 -I -B docs/audit/engine-health/A016-replay.py ORIG` at the
  reviewed tree: exit 0, every line the review quotes — releases 3 and
  4 by their digests, the sixteen `LD`/`ST` at `E8F7`/`F9`/`FB`/`FD`,
  the strict model stopping at the 33rd eligible evaluation, bit 3 of
  cylinder 3's byte turned before evaluation 288 kept over a restart as
  IMAGE (128, 131, 133, 128) with a whole CRC, the masked identifier
  bits never settling, the frame of seven bytes taken. (At this commit
  the script stops at its own pin, "wrong image": the recipe now builds
  release 5. That is its design, not a failure.)
- **The project's own interpreter made strict** (`m96asm.Cpu`, a word
  read or written at an odd address counted, then refused) under every
  desk check of every image: `…-tel` to `…-tel7`, 175 checks, **no
  word at an odd address**; `…-tel8` release 4, **43,448**, every one
  at `E8F7`, `E8F9`, `E8FB` or `E8FD`. So the fault was release 4's
  alone and nothing in the car has it.
- **The factory's own code** read for the same (every `LD`, `ST` and
  word arithmetic on a named address in the original image): 2,633
  instructions, **none at an odd address**. Whatever this processor
  does with one, the factory never asks it to; the manuals' rule
  (the review's two links) was not needed to accept the finding, and
  the exact silicon stays unidentified here as there.
- The review's reading of the code, at `83730ea` and at `main`: the
  step's two limits and the record's wider check as it describes them
  (`build_trim`, `slot`), the running receiver without the length, the
  SET outside the learning's gates.

### A016.1 — 16 unaligned word accesses: **accepted**

**Applied.** The trim's four sums are words at `C770`–`C776`, even
addresses in the kept window (`m59tel.WORK`), with the count, the
batch seen last and the settling behind them (`C778`–`C77A`); the
request's copy at `E8F7` is a request's alone again. **`m96asm.Asm`
refuses a word operand at an odd address** (`ld_mem`, `st_mem`,
`ld_idx`: release 4's source no longer assembles) **and `Cpu` stops at
one reached** (`OddWord`) — in every check of every image, not only
this one. `m59tel.odd_words()` reads the built code back: of the 67
word instructions of ours that name an address, none names an odd one
(`checks_tel8`; `test_m59tel.py`, `Tel8.test_no_word_at_an_odd_address`,
`test_a_word_at_an_odd_address_is_refused`). The four cases the review
asks for are a check of their own: the window's first evaluation alone
in the sums (255, 1, 128, 129), the carry into the high byte (510),
255 evaluations, and at 256 the highest sum a word is asked to hold,
65,280, beside 256 — compared as they stand, the step the right way
with the highest sum in the first place and in the last.

**Where the cells went, and why not bytes in place** (the review
offered both): byte transfers at `E8F7` would have kept the sums in a
receive object's data, shared with the request's copy — which is what
made a request end a window. Kept RAM the boot already owns is plainer.
Its price: the boot's test of a foreign window leaves those eleven
bytes out (every other byte of the 128 is held to nought as before),
and a pass broken off anywhere in them is one more case — cut at every
write, 66 cuts, each next boot the four before the step or after
(`checks_tel8`).

### A016.2 — an invalid live status can become a valid retained correction: **accepted**

Reproduced on release 4 as written above, and its cause is the
review's: the step trusted the status it read. **Applied**, each point
of the acceptance:
- **The live status is verified before it is used or resealed**
  (`sound`): its CRC held to its seven bytes before a step, before the
  lock bit is written (before the start and at the first pass), before
  a request's verdict goes in.
- **All four held, at the candidate and at the boot** (`near`,
  `m59tel.trim_near`): each byte 124–140, each within 4 steps of the
  image's own, the four together the image's four together — the two
  cylinders a step does not touch as well. A record of the ECU's own
  four that fails it is FALLBACK at the boot.
- **The manual SAVE contract is kept apart** (`check`): 124–140, the
  four together 496–544; the same bytes that fail as the ECU's own
  stand as a SAVE's.
- **On an invalid state**: the last good record is not touched, the
  trim is off for the key cycle, and the fault is exposed — the status
  goes out FALLBACK, locked, with the image's four, the release, the
  number 0 and a whole CRC; the wrapper reads the maps. The next start
  reads the record again.
- **Each live bit** (`checks_tel8`): each of the status's 64 bits
  changed just before the evaluation that ends a window with a step
  due — no step and no record in any, the next boot the four learnt
  before. For 58 the status is FALLBACK in that pass; for 6 bits of
  the flags the trim does not run at all (not a status it runs on) and
  the next send makes it FALLBACK.
- **A refresh cannot bless a damaged payload**: no path seals without
  `sound` first (the lock before the start, a request judged or
  refused, the lock at the first pass — a check each).

The review's scenario on release 5, the built image: no fault, 288
evaluations → (128, 139, 133, 128), kept over a restart; bit 3 of
cylinder 3's byte turned before evaluation 288, 287 or 100 → FALLBACK
(128, 138, 134, 128), whole, and the restart IMAGE with B; 1,200 rpm
→ 139, 140 and no further.

**Beyond the acceptance, mine** (*reasoned*): the status is checked
**at every send with the engine running** too (one pass in 16, every
160 ms), so a changed byte does not feed the engine until the next
window's end — or for the rest of a drive, the trim not running. It
costs 250 instructions in that pass (*What a pass costs*: 0.26 ms for
some 0.06 every 160 ms, at every engine speed). If that pass is found
too long on the car it is the one part that can go without reopening
the finding.

### A016.3 — object 15's arbitration bytes: **accepted**

Not settled here what the 82527 does with the extended-identifier bits
of an object that is never valid — the review's model (the bits masked
before each pass: the settling never ends) is a possibility, and no
read-back on the target exists. **So they are not used**: the batch seen last and the
settling are `C779` and `C77A`, the count `C778` (it was object 10's
spare byte, `E8AC`). `E8F2`, which every image since release 1 keeps
in object 15, is as it was — the review sets it apart, and the car has
run on it. **Its last sentence is taken into the plan**: a status that
stays on B says the image boots, not that the trim runs — **the first
capture is read for a step seen**, and a stop held under TEMP proves
nothing of the trim (`plan.md` Part 1 *Next*, Part 2; `ecu/README.md`,
*Reading its captures*).

### A016.4 — request validation, and the planned test: **accepted**

- **The length.** Reproduced: a frame of seven bytes with a right
  eighth left in the object was taken. **Applied in both modes**: a
  request is taken only when the object's configuration byte says
  eight received bytes (`E8C6` high nibble 8), before the start
  (`request`) and running (`t_listen`); the freshness and CRC checks
  are as they were. `Ecu6` now models the received length; checks for
  both modes, with the eighth byte right in the object and not.
  **Not changed**: the clearing's own frame (`CLRFAULT`, bank 5) has
  no such test — bank 5 is release 3's byte for byte, and its eight
  bytes are all compared; a seven-byte frame could borrow a final `T`
  only from a clearing before it. `docs/proposals.md` C21.
- **A running SET's gates.** The review asked whether standstill and
  the idle should be required. **Built so, and it is the owner's to
  overturn** (*reasoned*): a SET with the engine running is taken only
  with the car standing and the engine at the trim's speed at most
  (the same two bytes of data), else refused with its number. The four
  act only at the idle's rows; every use it was built for is a standing
  one; and a frame nobody meant is refused through most of a drive. It
  does not wait for the lambda loop, the band or the coolant.
- **The release.** `tools/ecufuel.py --release N`: with it nothing is
  sent to an image of another release (NOT SENT), and `--expect` holds
  the release as it holds the source and the four. `plan.md`'s steps
  carry `--release 5`.
- **What the planned test can show**: agreed — a first stop under TEMP
  exercises the interface and not the sums. The evening's order is
  unchanged (the stop held on B first, then the stop with the trim
  running), and it is the second that is read for a step.

### What stays open — the review's list, and it stands

Nothing here has run on the processor. **Not measured**: the
instruction timing (the table's states are an estimate; a step's pass
is now 2,107 to 3,293 instructions, some 1.7 to 2.6 ms, and
`bursttime.py --steps` reads it off the first capture), the stack's
headroom under the interrupts (the deepest with the engine running: 20
bytes in a step, 14 on a status's burst; `…-tel7`, in the car, 2),
brown-out, a read-back of the written image, and the engine's answer
to a step. **For the next review**: the code is `ecu/m59tel.py`
(`build_sel` and `build_trim` inside `tel8()`, `trim_near`,
`evaluate6`, `checks_tel8`), `ecu/m96asm.py`; the image is the
recipe's at the commit `tel_releases.json` names for release 5.

**On a rollback** (the review's note, taken into `plan.md` Part 2):
release 3 written again starts on its own image's four, (130, 136,
134, 128), not on B — the write empties the kept RAM, and B was saved
there by a request. 0x6B2 is read before B is assumed.

## A017 — Release 5 and loss of live status (reviewed [`534be3d`](https://github.com/PoJD/aqyecu/commit/534be3d), build [`6dbb6c9`](https://github.com/PoJD/aqyecu/commit/6dbb6c9); answered 21/12/2026 late night)

Read with `A017-replay.py` and `latest.md`. **The hold was right, and
release 5 is withdrawn**: never written, kept in `ecu/tel_releases.json`
as superseded. **Release 6 is built in its place** — the same recipe
name, SHA-256
`5a8fdb09de692d6ccf32e1e256406f857f5af3a4b7ab4b8f9cb8f047fb7830f8`,
from the owner's original at the desk, `m59img.py verify` OK — **not
written, and not to be until the auditor has seen it**.

**What was run before anything was changed**:
`python3 -I -B docs/audit/engine-health/A017-replay.py ORIG` at the
reviewed tree (exit 0: release 5 by its digest, A016's scenarios
passing, the four rows of the review's table, the two silent streams
read as settled, the three probe rows on one label). At this commit it
stops at its own pin, the recipe building release 6 now.

### A017.1 — failed CAN recovery leaves invalid data in use: **accepted**

**Reproduced with the project's own tools**, wider than the review's
one bit: on the built release 5, `55` in control 0 of objects 9 to 15
(the original's `0x163D4`, read again here: it writes that byte alone
and leaves the data) and **each of the status's 64 bits**, from the
ECU's own four, a TEMP and a SAVED, 64 passes each, the four fed by
`cylfuel.run_site` on the image's own lookup at 800 rpm:

| from | no 0x6B2 again | fed by a changed four | made FALLBACK |
|---|---|---|---|
| the ECU's own (128, 138, 134, 128) | 64 of 64 | 14 | 0 |
| TEMP (130, 136, 132, 130) | 64 of 64 | 32 | 0 |
| SAVED, the same four | 64 of 64 | 32 | 0 |

The cause is the review's: `run` left an object whose status was not
whole alone, past every later check, and the wrapper asks neither the
object's validity nor the CRC. A016.2's answer here had said the
status was held to its CRC "at every send"; an object that is never
sent was outside it, and the desk check of that branch held the
silence to be right without asking what the engine was fed.

**Applied** (`ecu/m59tel.py`, `build_sel`'s `run`; `sound` and its
second way in, `fault`): the object is taken back in the pass that
finds it cleared, **whatever its data** — as it stood when the status
is whole, else FALLBACK, locked, the image's four, whole. Against the
acceptance:
- **the image's maps at once**: from the first pass of `run` after the
  loss. *Reasoned, and said plainly*: a lookup between the controller's
  set-up and that pass, some 10 ms, can still read the changed byte. A
  test of the object in the wrapper would not close it — the same byte
  changed in a valid object stands to the next send, 160 ms, as before
  — and would cost every lookup of every cylinder.
- **a locked FALLBACK rebuilt and reported**: on the status's next
  burst.
- **the last good record kept, no learning for the run**: the kept
  window byte for byte as it was, the trim off, the next boot the four
  kept before.
- **each damaged bit with the object lost, after a learned step too,
  against the lookup and the later status**: on the built release 6,
  64 of 64 from each of the ECU's own four, the four after a learned
  step, a TEMP and a SAVED, 1,024 passes each: the maps' four fed,
  FALLBACK whole, 64 sends, the next boot right.
- **a whole status recovers as before**: the same status and the same
  four, from all three sources.

The review's table on release 6: 64 sends in every row, cylinder 3 fed
138 in every row, the next boot 138, 138, 138 and 139; A016's scenarios
pass as on release 5. Standing checks: `checks_tel8` (192 cases, the
ECU's own in the pass that ends a window with a step due),
`test_cylfuel.py`
`test_an_object_lost_with_a_changed_status_feeds_by_the_maps` — **bank
8's recovery and bank 7's lookup in one test**, which is what was
missing. 82 desk checks with the original, all passing.

**Release 3, in the car, has the same branch** (mine, not in the
review): on its built image the same two faults leave 0x6B2 silent in
64 of 64, and under TEMP or SAVED a changed four is fed in 24 of the 64
— **B is SAVED in it now**. On its own source the wrapper reads the
maps. It takes a bus-off and a changed bit in the controller's RAM in
one key cycle, is bounded by 124–140 a byte at the idle's rows, and
ends with the key; nothing on `98`–`103` shows either. No write is
proposed for it: release 6 is the next image.

### A017.2 — missing status can look settled: **accepted**

Reproduced: five minutes of the engine running with no 0x6B2 after the
start, or with two just after it, read as settled on B, one span from
second 1 to 300; the live page showed the four with no age.

**The real gaps** between whole statuses, the engine running, `98`–`103`
(75,703 intervals): the longest 0.80 s on `99`–`101`, 0.64 s on `102` and
`103` (the review's 641/640 ms), **and one of 1.92 s on `98`**, release
2, with 0x280, 0x6B0 and 0x6B1 heard all through it — its cause *not
known*. Key cycles' gaps (41.7 s on `101`, 8.0 s on `102`) are the engine
stopped.

**Applied** (`tools/ecuframe.py`: `status_loss`, `selection`,
`held_spans`, `four_through`, the report; `tools/livepage.py`): more than
**5 s** of the engine running with no whole status is LOST, named apart
from FALLBACK and from a wrong CRC, the run not settled and the stretch
in no span; a trimming image needs a status from the running engine; a
key cycle's gap is counted apart; the live page shows the age and marks
the loss. 5 s is 2.6 times the longest gap seen and a fifth of the
trim's shortest window: a baseline on six captures, not a validated
timeout. **Wider than asked, mine**: a loss unsettles releases 2 and 3
too, whose silence is what A017.1's path looks like from outside. The
readings of `98`–`103` are as before, one line of report more. The page
itself was not looked at in a browser. Tests: `TheStatusHeard`,
`TheFour`.

### A017.3 — a changing stop can receive a single calibration label: **accepted**

Reproduced on a stop of my own making (ten minutes, two rows of five in
the factor's table, 138 then 139 on cylinder 3): the whole and both
pieces on 138, and `--write` put the stop into the table as one row on
138. The cause: `table_bytes` took the row that began nearest the
stop's start, once a stop. **No figure of today is touched**: each of
the 27 captures in `cylinder-fuel.csv` (37 rows) stands on one four, and
the eight rows of `probe-cylinders.csv` are the fuel table's four over
their whole length. The 0x6B2 way did not have the fault — it gives a
capture's four only where none changed.

**Applied** (`tools/probecyl.py`, `fuel_spans`, `held_bytes`,
`stop_rows`, `write_table`): a stop and each piece of it take the four
that hold **from its first second to its last**; one with more than one
set in it, or with its bytes known for part of it alone, is read by the
probe alone, with the reason said, and is no row of the table, so
`--fit` never takes it. The review's case now reads 138, 139 and none
for the whole. **Beyond the acceptance, mine**: a stop the table has no
row for no longer borrows the nearest stop's bytes; and the pieces of a
mixed stop are printed, not written — the table stays one row a stop.
`probecyl.py --windows 5`, with `--cold` and without, on the 14 captures
with 0x6B0 (`90`–`103`) and `--fit`: the same to the byte as before.
Nine tests more in `test_probecyl.py`.

### Found on the way — eleven tests that never ran

`ecu/test_cylfuel.py` had two classes named `ATrim`; the second hid the
first, so since `b0616ac` the `…-tel8` image's own tests there — the ones
the response to A016 rested on beside the desk checks — **were never
run**, and "all passing" did not cover them. Renamed and run: every
failure was the tests' own (a fixture's lines out of order, recipes
made twice, one message expected of another refusal), none the image's
or the tools'. All pass now, A017.1's among them.

## A018 — Release 6 before the first write (reviewed [`b94f470`](https://github.com/PoJD/aqyecu/commit/b94f470); answered 22/12/2026)

**Accepted; no finding to dispute.** Its conditional GO was the ground
of the write the same night, which came before this answer.

**Checked here**: the image built again from the owner's original —
`5a8fdb09…30f8`, the review's digest; its replay (`python3 -B`, from the
root) ran to the end with every assertion held, the 256 combined faults
among them.

**Its conditions, against the evening** (`104`–`114`; the laptop's
session commit `20ea56a`): the digest compared before the write; the
adaptations and the faults read before it (032 −4.69 / +4.69, none); the
status listened to first — IMAGE, release 6, 128 / 138 / 134 / 128 — and
again at the idle; **none of its stop conditions met**: no FALLBACK, no
invalid or missing status, no abnormal running.
**It gave no clearance for road or load testing, and the car was driven
that evening** — nineteen full-throttle pulls on `107` and `109` — **on
the owner's decision, which is his; that is recorded, not argued.**
Nothing in the logs speaks against it: the fault page empty, the lamp
only at the bulb checks, the pulls' knock as on release 3 or better.

**Its remaining limits, what the logs add**: the pass's time — the
burst's period at the idle as on release 3 (10.63 ms for 10.59), and no
longer round the trim's steps; CAN on the car — the status heard
throughout, its longest gaps with the engine running 0.96 s (`107`), 1.27 (`108`), 1.28
(`111`) and 0.63 (`114`), none near the 5 s that count as a loss; 0.96 s
once before a start (`104`); 2.36 s over the seam in `114`, where the
stream itself broke off for 2.29 (*this said 0.63 s, `114`, for the whole
evening: the audit's R6 R01.1, S03.1*) —, every request answered.
**Still open, as it says**: an in-range byte changed is read until the
next check; the interrupt's stack; a loss of power in a step; the
recovery itself, which no fault on the car has called on.

## A019 — Continue F15 with independent prediction checks (reviewed [`034422d`](https://github.com/PoJD/aqyecu/commit/034422d); answered 27/12/2026)

**All three accepted.** The review asks nothing of the car and grants
nothing for it; everything below is at the desk, on recordings already
made. Its words for the models, in this project's: *persistence* is
"nothing changes"; the *physical model* is step 4's written law with the
twin's own burn, nothing learnt; the *hybrid* is the same law with the
burn learnt; the *recurrent model* is step 3's cell.

**Its script** (`python3 -I docs/audit/engine-health/A019-replay.py`,
from the root, read-only), on the files as reviewed: 15 listed training
IDs, four disjoint test IDs, 34,813 / 9,001 / 321 rows (78.88 / 20.39 /
0.73 %), 4.12 against 2.3 %, 13 / 13 / 16 of 17 — as it says. It reads
stored scores, so **the scores were made again from the captures with
the project's own tools**, the nineteen tables built anew: `python
lab/airnet.py score` and `fit --starts 6` (the stored table to the
digit, 2.2 to 2.6 % over six starts, and the new fit's weights the kept
ones byte for byte), `python lab/engine.py score` (231 runs; the lively
passes after five seconds 11.0 % for the cell, 15.8 for a line, 27.6 for
"nothing changes"; the calm idle 0.8 against 0.9), `python lab/crank.py
score`'s table through `python lab/held.py speed --developed`, `python
lab/burn.py score` (+0.35 / +0.25 / +0.26, better on 13, 13 and 16 of
17), `python tools/abtest.py` on `142` through `python lab/held.py
order` (+0.08 %, its interval ± 0.13). Every figure the review quotes
stands. **From this commit its first line reads 11, not 15**:
`lab/air-net.json`'s `learnt_from` now names the captures that gave a
row (A019.1).

**"Record the next experiment in the project plan … before inspecting
new outcomes"**: done, in `lab/README.md`, *Held to captures they never
saw — the rules, written first*, and at the head of `lab/held.py` — the
baselines, the exclusions and the rule for each of the three, **in the
commit before the one that reads the score**. Not in `plan.md`: that is
the car's, bare instructions in its first part, and this asks nothing of
the car; `docs/proposals.md`, F15, points at it. **What is new to score
already exists**: `136`–`138` and `140`–`142` were recorded after the
weights of steps 2 to 4 were committed (25/12 at 19:56 and 21:29, 26/12
at 00:10; the captures reached the repository 26/12 at 00:18 and 23:09),
and `140`–`142` after step 5's (26/12, 01:44). The weights are frozen by
the SHA-256 of what each model runs on (`held.FROZEN`; `test_held.py`
holds the kept files to it, and `held.py` scores nothing on any other).

### A019.1 — Keep the small airflow network and make its test population explicit: **accepted**

*The finding*: 2.30 against 4.12 % on 44,135 rows of which the idle is
78.88 % and open 0.73 %; the map has two inputs and the network three,
so the comparison does not isolate the architecture; the report names
eleven captures learnt from and the saved list fifteen; which
contributed after balancing is unverified.

**Checked, and right on each count.**

- **Eleven and fifteen** (`python lab/airnet.py rows`): `airnet.learn()`
  wrote the candidates — every capture of the releases with the frames
  less the test's — and on four of them, `117`, `118`, `131` and `133`,
  the engine never ran: not one steady row. The README's eleven are who
  gave any; the file's fifteen were who could have. **Both were true and
  the file was the misleading one.** And the eleven are far from alike:
  of the 9,990 rows after balancing `120` gives 4,134, `126` and `127`
  ten and six (a standing idle fills its one cell of 150 and no more),
  and the 507 open rows are four captures' — 250 of them `128`'s.
- **The third input** (`python lab/airnet.py fit`; a new rival,
  `MapIntake`: the map's cells and one slope of the logarithm by the
  intake air, fitted with them — the ECU's own shape, a map and a
  correction): on the same 44,135 rows the map goes from 4.1 to
  **2.7 %**, at the idle from 3.9 to **2.5 %** where the network has 2.3
  and no model of these inputs goes under 2.1. **At the idle what the
  network had over the map was the intake air, not its shape** — the
  finding, shown. The shape is worth something at part throttle (2.0
  for 4.8 %) and in the tail (the 90th percentile over all rows 5.1 for
  7.3 %) — **against cells, and no further: *The score on the new
  captures*, below, takes this back.** The quadratic and the line had all three inputs from the
  first, which the review does not say; they are far behind for another
  reason.
- **The rare regimes** (`python lab/airnet.py held`: the median and the
  90th percentile by capture, by the plate, inside and outside what the
  rows learnt from span, every capture one voice, a cell under 100 rows
  shown and without a voice): the idle 2.1 for the map-with-intake's 2.3
  (the lower on four of four), part throttle 2.2 for 4.8 (three of
  three), and **open is one capture's word** — 256 of the 321 rows are
  `129`'s, no other capture has a hundred, so "2.5 % open" is `129`'s
  pulls and nothing more. Outside the intake air the rows span (over
  42 °C: 13,911 of `135`'s rows) the network's idle is 2.4 % for 1.6
  inside.
- **A larger network** (six starts each, every capture one voice): the
  41 weights 2.16 to 2.49 %, the mean 2.30; 3-16-16-1, 353 weights, 2.20
  to 3.12, the mean 2.47. The README's "two layers of sixteen 2.2 %" was
  one start. **The small one stays**, by the rule the review gives.

**Applied**: `lab/airnet.py` — `candidates()`, `counts()` and `rows`
(each capture's rows, steady rows, every tenth, after balancing, by the
plate), `MapIntake`, `held()` and `held` (by capture, region and
support, the 90th percentile, the voices, the starts); `lab/air-net.json`
written again with `learnt_from` the eleven, `no_rows` the four, every
capture's counts and the new rival's score, **its weights unchanged**;
`lab/test_airnet.py`; `lab/README.md`, *Step 2* — the table's new row,
the sentence that set 2.3 % against "the ECU's own way, a map" cut to
what stands. For the new captures, rules A1 and A2 of `lab/held.py`.

### A019.2 — Use the hybrid simulator where memory improves a free run: **accepted**

*The finding*: 231 runs on four captures; the lively passes after five
seconds 11.0 % for the recurrent model, 15.8 for a line, 27.6 for
persistence, the calm idle 0.8 for persistence against 0.9; runs within
one drive share conditions; recorded commands and road speed can convey
the controller's responses, which would differ under another policy.

**Checked.** The figures are `engine.py score`'s, made again. The two
cautions are right, and the first is worse than the review could see
from the stored score:

- **Capture by capture the lively figure falls apart** (`python
  lab/held.py speed --developed`, step 4's passes): of the lively passes
  after five seconds 1,955 are `134`'s and 489 `132`'s, the other two
  captures have none. **On `134` the cell is 5.8 % off where "nothing
  changes" has 35.3; on `132` it is 23.2 % off where "nothing changes"
  has 14.7.** The pooled median is `134`'s. Between one and five seconds
  the cell does have the lower median on all three captures that hold
  such passes.
- **Added here: the four are no blind test.** They were held out of
  every teaching, and every choice of steps 2 to 4 was made in view of
  their score — the compressor's flag left out, the teaching run free,
  the bound on the burn's work, the clutch's passes, the load found in
  the first second, the two ways of the burn chosen on `134`'s five
  touches (the README said so of the last alone). `lab/README.md` now
  calls them what the models were developed on.
- **A replay is not a closed loop**: this is the project's own finding
  of 25/12 — step 3's cell asked for an earlier spark that nothing
  answers has the speed *fall*, the ECU's stabiliser read backwards —
  and why step 4 exists. It was said of the models and not of the score;
  `held.py` and the README now say of every figure that it is a replay,
  and that what another program would get is `desk.py`'s question.

**Applied** — the deliverable as asked, in `lab/held.py speed`:
persistence, a line, the cell, the physics and the hybrid **on the very
same passes**; the miss 0–1, 1–5 and 5–30 s after the speed was last
given **and at 1, 5 and 30 s** (within a tenth; over all captures only —
a capture has some twenty such passes a run); the median and the 90th
percentile; **by capture**, every capture one voice; the passes
**forced** (the road's or the clutch's), **free and scored**, **free and
lost by the adapter** (fed a filled row, never scored) counted for each
capture; the compressor's passes apart. `engine.missed()` gives the
passes `engine.judge()` counted, so both read one arithmetic. **The rule
before a model is said to gain** (S1): the lower median on two thirds of
the captures with 300 scored passes of a cell, three at least, and a
90th percentile over all of them no more than a tenth over the other's;
else nothing is shown, either way. **The touches** (S2): the hybrid's
3.2 % on `134` was chosen on those five; `140` has the stand of *After
every write*, which no model saw.

### A019.3 — Validate the probe separately from combustion scatter: **accepted**

*The finding*: gains on 13, 13 and 16 of 17 captures, small and
conditional on levels fitted within the evaluated stop; a trim's step
follows rough running, so before-and-after can be regression to the
mean; the scores establish no causal fuel effect; on `142` the
controller moved +0.08 ± 0.13 % against the desk's +0.42 and the
crossings' +0.07 — the probe's model could explain the gap by itself,
and one stop neither validates nor rejects the burn's network.

**Checked, and agreed throughout.**

- **The levels** are the scored capture's own — every five minutes of a
  stop and every cylinder, and a block's rate drawn towards its
  capture's. The README said "on that capture's own levels" and not what
  follows from it; it does now: **the network foretells no level of a
  stop it has not seen.**
- **The trim's steps**: the README had it ("neither is an experiment",
  the network levelled over five minutes sees 0 ± 2 %). Of what the
  network is asked, the controller's swing and the ECU's own orders are
  experiments by construction; the likelihood's gain by itself is not a
  cause, and the text says so now.
- **`142`, link by link** (`python lab/held.py order`; B less A over 32
  pairs of blocks, standard errors — two of them are the ± 0.13 the
  review quotes): the controller's mean **+0.08 ± 0.06 %**; the
  crossings' +0.07 is 0.1 errors off, the desk's +0.42 is 5.6 and the
  twin's +0.53 is 7.3. **The probe's model is rejected, and that link
  alone is told apart.** For that shift the network has the weak strokes
  −2.0 % and no network 0; read: +39 ± 20 % (falls over 8 rpm) — both
  two errors off on the same side, not told apart. The steps' scatter
  +1.1 ± 1.6 % (−0.1 and 0), `IdleHealth` +1.1 ± 4.2, the ECU's misfires
  −54 ± 33, the slow swing +2.8 ± 4.8: none told apart. One stop reads
  the weak strokes to ± 20 %: two errors of the network's 2 % are four
  hundred such stops.

**Applied**: `lab/held.py order` (each link with its error, its rivals
and whether they are told apart — two rivals more than two errors from
each other, one inside two errors of what was read and the other not);
`lab/held.py burn` for the stops the kept network never saw, `140` to
`142`: against **no condition known** (the hybrid with its learnt part
off, a gain of nought by construction) and against **a line in the
controller alone** (three numbers, fitted to the seventeen captures the
network learnt from: the spread −0.020, the weak strokes −0.345 and the
falls −0.240 of the logarithm a per cent), by capture, the seventeen
networks taught without one capture as the doubt; rules B1 (over nought
on two of the three and over all) and B2 (over the line the same way:
worth its 107 weights or not). `lab/README.md`, *Step 5*: the table of
the links, the search's first column to be read at the crossings' shift,
a seventh of the twin's; `evidence.md`, *The probe's threshold tried*.

### The score on the new captures

**Read 27/12/2026, after the rules**: they reached `main` as
[`ecc1819`](https://github.com/PoJD/aqyecu/commit/ecc1819), `python
lab/held.py all --write` was run after it (with the tables of `117` to
`142` in `LAB_TABLES`), and a second run gave every figure again.
`lab/held.json` keeps them; `lab/test_held.py` holds the file to the
frozen weights, to the captures named and to the rules on its own
figures. 108,234 steady rows of the air; 517 free runs, 1.02 million
scored passes; five touches; 130,004 half turns.

| rule | verdict | the figures |
|---|---|---|
| A1, the air against a map with the intake air | **stands** at the idle, at part throttle and over all; open: two captures with a voice, too few | every capture one voice: the idle 2.3 for 4.0 % (6 of 6), part throttle 2.0 for 5.3 (3 of 3), open 3.2 for 4.2 (2 of 2), all 2.2 for 4.1 (6 of 6); every row together 2.0 · 5.4 for 3.5 · 8.6 |
| A2, 41 weights or 353 | **the 41 stay** | six starts: 2.15 to 3.01 %, the mean 2.42; the 353: 2.28 to 4.64, the mean 2.96 |
| S1, a calm idle | **nobody gains on "nothing changes"**; the cell and the law both lose to it in all three bands | 5–30 s: nothing changes 0.8 %, the law 2.5, the cell 3.2, a line 9.1 |
| S1, lively, the first five seconds (three captures with a voice) | the cell **gains** on "nothing changes" and on a line; the hybrid **gains** on the physics and on "nothing changes" (in the first second on the count alone: the means are a draw) and **loses** to the cell; the physics **loses** to "nothing changes" in the first second | 0–1 s: 5.1, the cell 2.9, the hybrid 5.3, the physics 11.9; 1–5 s: 29.0, 6.4, 11.4, 12.0 |
| S1, lively, 5–30 s | **too few captures**: `140` alone has 300 scored passes of it | on `140`: nothing changes 27.5, the cell 22.5, the physics 15.1, the hybrid 7.0 |
| S2, the standing touches | **holds**, five touches on `140` | the peak missed by 2.9 % (hybrid), 3.6 (physics), 32.2 (the cell) |
| B1, the burn's network on stops it never saw | the spread **does not hold**; the weak strokes and the falls **hold by their sign alone** | over all: −0.09 ± 0.29, +0.01 ± 0.03, +0.01 ± 0.02 thousandths of a nat a half turn (the left-out captures: +0.35, +0.25, +0.26) |
| B2, worth its 107 weights | **no, for none of the three** | the line of three numbers: +0.12, +0.06, +0.03 |

**What did not come out as this response had it, and is corrected.**

- **A019.1, "the shape is worth something at part throttle"**: it was
  the cells' steps. *Read after the score, no part of A1, and so no
  verdict*: A1's rival answers one value over a whole cell, and the ECU
  reads a map between its breakpoints. Read that way, with the same one
  slope by the intake air (`airnet.MapLines`; 150 points a row reaches
  and a slope, fitted by least squares; `python lab/airnet.py held 136
  137 138 140 141 142 --lines`), the map misses by 2.4 % for the
  network's 2.2 — the idle 2.5 for 2.3 (the network the lower on 4 of
  6), part throttle 1.8 for 2.0 (0 of 3), open 3.4 for 3.2 (2 of 2) —
  and on the four developed on by 2.0 for 2.2 (the network the lower on
  one). One fit, its tie between neighbouring points tried at no other
  value. **The review's doubt of "better than a map" stands**: the
  network is as good as a map of the same inputs read the ECU's way,
  with 41 numbers for 151, and `lab/README.md`, *Step 2*, says that now.
  On `141` and `142`, wholly outside the intake air learnt from (51 to
  66 °C), the network held at its 42 °C has 1.6 and 3.7 %, the map read
  between points 2.3 and 2.7; its slope, −0.32 % of the air a °C, is the
  gas law's.
- **A019.2, the cell at a calm idle**: 0.6 to 2.0 % off five to thirty
  seconds on in four captures, **6.2 % on `141` and 8.3 on `142`**
  (release 13's hot stops: every calm pass over the 42 °C of intake air
  the cell was shown, the plate at 2.6 to 3.0° for 2.2, the supply at
  12.9 V for 13.2), where "nothing changes" has 0.8 and the written law
  2.5 and 3.1. `137`, as hot for most of its stop, has a third of it:
  which of the three it is was not looked for. The review's caution —
  recorded commands convey the controller's response — in its plainest
  form: the learnt regulator does not carry to an idle its captures did
  not hold.
- **A019.2, the lively passes after five seconds**: step 3's 11.0 % is
  not shown. 3,354 of the 3,575 such passes are `140`'s, where the cell
  is 22.5 % off and the hybrid 7.0; on `136`'s 139 and `137`'s 82 it is
  the other way about.
- **A019.2, the touches**: the hybrid's peak holds on touches it was
  not chosen on (2.9 %; 3.2 on `134`'s), and it is back under 1,000 rpm
  a quarter of a second off the car's. It falls to 614 to 750 rpm after,
  where the car held 789 to 820 — as on `134`, and for the reason the
  review gives: on a recording nobody opens the plate for the model's
  own fall. **The closed loop — `desk.py touch IMAGE 140`, an image's own
  program on the same five touches — was not run**: it wants the owner's
  image and side file, and is the next check of the kind the review asks
  for.
- **A019.3, the burn's network**: the review's "small and conditional"
  was generous. By capture, the network ± its doubt and the line: the
  spread −0.19 ± 0.22 · +0.02, +0.02 ± 0.37 · +0.14, −0.09 ± 0.33 · +0.21;
  the weak strokes −0.13 ± 0.03 · −0.02, +0.06 ± 0.05 · +0.07, +0.13 ±
  0.05 · +0.12; the falls +0.04 ± 0.02 · +0.04, +0.00 ± 0.04 · +0.02,
  +0.00 ± 0.02 · +0.03. **B1 asked for a sign and should have asked for
  the doubt**: +0.01 ± 0.03 "holds" and is no finding. What carried to an
  image with another idle are the line's slopes, fitted to `120`–`138` —
  a per cent richer inside a stop, 29 % fewer weak strokes, 21 % fewer
  falls, the spread 2 % narrower. `lab/README.md`, *Step 5*,
  has "Small, and real" beside this now, and `calm.py`'s rows that lean
  on the network are to be read with nought and the line beside them; no
  setting is to be chosen on them.

**The next round** is written in `lab/README.md`, *The next round,
written before any capture after `142` is read*: the models as frozen —
one taught again is scored on captures after its own weights and on none
of these six —; every capture after `142` with the engine running, none
left out for its score; **A1′** against the map read between its points;
**B1′** over its own doubt; **S3**, the cell's calm idle within twice
"nothing changes" where its passes are inside what it was shown; S1, S2
and B2 as they are. And before a larger network of the engine is taught,
what it has to beat on these passes: the cell in the first five seconds,
the hybrid at a touch's peak, the law at a calm idle.

**Found on the way, and not this review's**: `lab/strokes.py` kept the
idle's setting under a mask of six bits, and release 13's seventh — the
probe's threshold as a setting — was dropped from the half turns' table,
so that `142`'s second setting, 117 (`rich550`), read there as 53, which
on release 12 is the curves halved. No score above reads it
(the burn's network is asked the last tooth and the injection's end,
bits 0 to 1 and 3 to 5; `142`'s order is read by `abtest.py` from the
frames). Put right in the commit after this one.

## R6 — Release 6 and C14's evening (the audit's `work/`, [`FINAL.md`](../audit/engine-health/work/FINAL.md), 40 findings; reviewed at `012cae4`, answered 27/12/2026)

**All forty accepted** — thirty-eight as they stand, X04.4 in part (half of
it was already so on `main`, and one half is disputed), X01.2 as a limit
to state and not to mend. The auditor calls it a draft and gives it no
number of the A series; its findings are cited here as `R6 E02.1`. It
grants nothing for the car, and nothing in the ECU or in the converter is
changed by it: **two findings ask for that, and they are proposals (C62,
E13), the owner's word.**

**How it was checked.** Its scripts, read-only, on its own snapshots
(aqyecu `012cae4`, canfuel `1fb8c8f`, mfd15 `60c6274`): every one ran and
gave the figures the review quotes (`E01.py` on release 6's own source,
`X01.py` on canfuel at the converter's 6.0 and at `1fb8c8f`). Then each
finding against the code at `main` and the project's own tools, the
converter's at 9.1, the version in the car. **Written on release 6, the
findings on the tools were true today**: the same tools read releases 7
to 13.

### The tools

- **R6 D01.1 — accepted.** `framecheck.py` turned the adapter's clock at
  60,000 ms, `canlog.py` at the measured 60,001; `livepage.py` too, which
  the review did not see. Both take `canlog.TIMESTAMP_WRAP_MS`. Worth 1 ms
  a minute; no verdict changes.
- **R6 D02.1 — accepted.** `high_s` counted the seconds over 4,000 rpm "in
  the 15 minutes before the stop" from the file's own first line: a stop
  that opens its file has none of the 15 behind it, and nought there is *not
  known*. A figure beside it, **`high_look`**, the minutes of the 15 the
  capture holds, printed by `changecheck.py` and **filled back for every
  capture in `captures.csv`**: 32 of the 96 captures with a warm stop have
  less than 15, twenty-four of them with a nought that is not known.
  `high_s` is a floor where it is short of 15. No reading of a change rests
  on `high_s` (it is a circumstance, never flagged).
- **R6 D02.2 — accepted.** `aftercapture.py` called a capture with no
  overrun cut "MISSING" from a table that holds the cuts alone; it says
  "none" now, from the capture's own facts.
- **R6 E03.1 — accepted.** The live page's window took cylinders 4 and 2
  (a page behind 1 and 3) on the wrong side of both its ends. The
  evaluation is now in the window or out of it **with all four**, said by
  its first frame, and its last closes the window (the next evaluation
  where that was lost). The review's own case, 288 evaluations, gives
  1163/4096 as the ECU's code does (it gave 1387). **The newer frame,
  0x6B5, had the same fault after a pause**, which the review did not see:
  one rule reads both now.
- **R6 E03.2 — accepted.** A key-off (the bus still for a second) begins
  the window with nothing carried over; a pause of the trim's conditions
  keeps the sum, as in the ECU. An order of two settings begins it anew as
  well, as the ECU does, and so does a loss of 0x6B2: a step would not
  have been seen.
- **R6 R02.1 — accepted**, the finding that mattered most here. The page
  took the lambda controller's word for a closed loop; the word stands
  there with the loop open too. It goes by the ECU's own bit now (0x6B4's,
  or 030.1's byte on 0x6B1), and what is not heard is "not heard".
  **Checked on `108`** (the page's own state run over it): learning from
  11.7 s and not from 6.3, and **the first window ends on the very
  evaluation, the 256th, at which 0x6B2 shows the first step (54.55 s)** —
  it ended six seconds early before. The counting's gap at 502 to 507 s
  holds it as it should.
- **R6 X04.1 — accepted.** What keeps the trim from learning is said by
  the server in one place, by the same rule the window is summed by: the
  status lost, the engine stopped, driving, over 1,200 rpm, band 1, the
  misfires not counted, the loop open, a condition not heard, an order,
  settling — each word in both languages, held by a test.
- **R6 X04.2 — accepted.** A cell not heard for five seconds leaves the
  page; every minute's window ends at the page's now; the roughness is
  sampled only as it comes; the misfires and knocks a minute are blank,
  not nought, where their counters are not heard; the bus silent is said
  in the page's head.
- **R6 X04.3 — accepted.** A line no frame can be made of is passed over
  and counted; anything else that breaks the reader off is said over the
  whole page and on the console.
- **R6 X04.4 — accepted in part.** The damaged prefix: `has_frame()` wants
  a whole line. **The exit code: already so in one half** — a tool that
  breaks off is named at the end and `aftercapture.py` ends in 1 since
  24/12. **Disputed in the other**: a tool that ends in 1 because its
  reading says no (`ecuframe.py --vcds` with a field that disagrees) has
  done its work, and its verdict is in the report; counted with the broken
  ones it would hide them. The report is read, not its exit code.
- **R6 X05.1 — accepted.** `ecufuel.py` read "not taken in" before it
  looked at the status that said so. Now: the format, the CRC, the
  release, two alike — then what it says; else "unknown". A status of
  another format no longer breaks the report off. `ecutune.py` and
  `ecutry.py`, written later, already asked in that order.
- **R6 X05.2 — accepted.** `ecuclear.py` listens on, to half a minute,
  for a record the page counts and has not shown, names it, **and does not
  send the clearing with one unread** unless told so (`--unread`); 032 and
  the readiness are "not heard" where they were not.
- **R6 X03.1 — accepted.** −100.78, the display's "not known" at two
  decimals, is left out as −100.8 is. No row of `display.csv` holds one.
- **R6 E08.1 — accepted.** `probecyl.py` also asks 0x6B2 itself: other
  four anywhere in a stretch, six seconds of them too, and it has no bytes
  and no row of the table. **Every row of `probe-cylinders.csv` holds**
  (0 statuses with other four in each of the fifteen).
- **R6 E09.1 — accepted.** `flash_m59.py`: "succeeded" beside "cancelled"
  is no verdict — exit 4, the ECU to be read or written again, nothing
  assumed.
- **R6 E09.2 — accepted.** `writewatch.py` on ecuflash's own log ends ten
  seconds after its last line and says that the file holds no verdict; its
  help says which file is to be watched.
- **R6 E07.1 — accepted.** `sparkmap.py`'s full-throttle line is the main
  map and the curve on engine speed at **every** speed; it said that only
  under 5,000 rpm the intake air's map was missing from it. The
  steps since were weighed by `sparkmap.py best` and by the frame's own
  spark, both with the intake air's map in.
- **R6 E02.2 — accepted.** `cylfuel.py trim` is an estimate in fractions
  the ECU does not keep; the docstring says how far the two can part.
- **R6 S02.1 — accepted**, as the review has it: put right on `main` since
  `b94f470`. All thirteen entries checked now, each commit's recipes at
  that release, and a test holds it wherever the clone has the history.

### The ECU

- **R6 E02.1 — accepted; nothing built.** A bit turned in the trim's sums
  gives a step nobody asked for, the status whole: 20 of 64 at the desk.
  It is a fault of a memory that has shown none; what it can do is one or
  two steps inside the reach, taken back by the next windows. **C62**, for
  an image made for something else — **release 14** (27/12; under A022.6).
- **R6 E06.1 — accepted.** "The four's sum never moves" is so of the four
  idle bytes. Between the maps' cells each cylinder is read and floored by
  itself, and the sum fed stands from three counts under to one over, of
  some 528: 0.6 % at most. Said so in `ecu/README.md` and `cylfuel.py`.
  Nothing read on the car changes: the warm stops stand at the idle's own
  cells.

### The converter

- **R6 X01.1, X02.1 — accepted; nothing changed.** Read in 9.1: the age of
  0x6B2 is looked at once a second, before 0x607, so Learn can stand on a
  status up to 0.9 s old and the gesture's condition on one up to 1.5 s.
  **The one call moved**, no byte more, in the converter's 10.0 (`plan.md`). The
  ECU judges every request by itself, whatever the converter believed.
- **R6 X01.2 — accepted as a limit**: a page of the ECU's lost alone would
  be shown as it last was. An age for each page costs memory the converter
  has not; none was seen lost alone.

### C14's evening and the readings

- **R6 S03.1, R01.1 — accepted.** The response to A018 gave `114`'s
  longest gap of 0x6B2, 0.63 s, for the evening's. By capture, the engine
  running: `107` 0.96 s, `108` 1.27, `111` 1.28, `114` 0.63; before a
  start 0.96 (`104`); 2.36 over the seam in `114`. None is a loss by the
  rule (five seconds of running). Corrected where it stood.
- **R6 C01.1 — accepted.** The plan asked for two matching statuses before
  each stop's start; `110`–`114` are captures joined with the engine
  running and had none. The rule that lets them in was made after the
  evening. Said in `evidence.md` S1, *What the audit narrowed in it*.
- **R6 C01.2, C02.1, C03.1, V03.1 — accepted**, in the same place: the two
  B's 9 °C of intake air apart with no degree in common; cylinder 1 on
  `110` up or down by which B it is set against; the first B 1.67 steps
  off its mean over ten minutes for 1.5; the axes 72, 66 or 61° apart.
  **What stands**: each contrast answers its own bytes, and the axes are
  no quarter of a cycle apart, against either B.
- **R6 C03.2 — accepted.** "Every cylinder's weak strokes answer its own
  fuel" said too much: whole sets were compared, not one byte moved alone.
  It is an association, the same way on all four, the cause *reasoned*.
- **R6 I01.1 — accepted; the text had it**: `108`'s level roughness with
  3's weak strokes at 4.2 for 1.6 and its byte at the reach for 15½
  minutes is what the reading of that stop says. The settings since are
  judged on the steps, the falls and `IdleHealth`, not on the roughness
  the trim levels (`tools/abtest.py`).
- **R6 R03.1 — accepted.** B on `101`, `103` and `107` matches in age and
  within 5 °C of intake air, not within 3; and inside `101` alone 2 less 3
  moves by 9.75 points of work with the stop's age. No effect of a release
  is read from them.
- **R6 E07.2 — accepted.** No knock in 18 s from 30 °C of intake air is
  under the 40 s a row is judged by, and leaves up to 1.66 a 10 s for his
  0.3. *Where it stands* and S4 say so.
- **R6 D03.1 — accepted; nothing to change.** 014.3's weighted count drops
  two of 3's rises on `113` at its resets; the cylinders' cells are what
  every tool attributes by since `90`.
- **R6 D01.2, D02.3, P01.1, C01.3 — accepted, for the record**: counters
  that skip in less time than the frames would take (nine pairs; the
  adapter's batches); 15 to 45 ms of a stop before its first status; the
  end of `114`, 632 to 707 s, on the image's own four after the RESTORE,
  which `cylfuel.py stops` already leaves out; and the session's commit
  naming F's bytes in the wrong order — they are 130 / 128 / 130 / 128 in
  the firing order, as every status of `113` says.

---

## A020 — What changed from release 6 to release 13 (the audit's [`A020-R13.md`](../audit/engine-health/A020-R13.md) and `r13/`, six findings, K01.1 to K04.1; reviewed at `17795e0`, canfuel `96ba594`; answered 27/12/2026)

**All six accepted** — two of them (K03.1, K04.1) as what the text already
said, with the pull's count added; one (K03.2) a figure of this side's
that two scratch scripts had given two ways, now a tool's. The review
grants nothing for the car and asks nothing of it, and **nothing in the
ECU or in the converter is changed by it**. It is the first review of the
images written while the auditor was away (releases 7 to 13, 22/12 to
26/12).

**How it was checked.** Its four scripts, read-only (`python3 -I -B`, the
paths given, the output to the scratchpad; SciPy for K02 there too), on
the tree as reviewed — `main` differs from `17795e0` in the audit's own
files and one line of `CLAUDE.md` — and canfuel at `96ba594`, its `main`:
**every one ran and gave the figures the review quotes** (K01: the seven
links, 392 / 444 / 1,045 legal fours, 18,816 / 37,296 / 125,400 decisions,
798 numbers and 19 at most; K02: the five orders to the digit; K03: the
table by row and intake air; K04: the pulls, the orders by which block
came first, 42 fours and 40 numbers). Then each finding from this side:
the project's own tools where they read the thing (`ecuframe.py --knocks`
on `136` and `140`, `abtest.py`'s pairs, `closedflag.py`'s rows,
`m59tel.cylconfig` and `Trim8`), and arithmetic of this side's own on
top, not the audit's.

**What the review says beside its findings, and what this side has for
it.**
- *"The review did not independently verify preregistration
  timestamps."* The repository does: release 12's predictions for the
  order of `135` (the steps 10 to 14 % smaller) are in `plan.md` at
  [`860eeb9`](https://github.com/PoJD/aqyecu/commit/860eeb9), 25/12 01:43
  UTC, and `133`–`135` reached it at
  [`c28ec5a`](https://github.com/PoJD/aqyecu/commit/c28ec5a), 03:43 UTC;
  release 13's eight "=" for the drive, "under 3 %" for the injection's
  end and "0.07 to 0.5 %" for the probe's threshold at
  [`99cb02f`](https://github.com/PoJD/aqyecu/commit/99cb02f) and
  [`36cd00f`](https://github.com/PoJD/aqyecu/commit/36cd00f), 26/12 09:05
  and 11:33 UTC, and `139`–`142` at
  [`3db2030`](https://github.com/PoJD/aqyecu/commit/3db2030), 22:09 UTC.
  A commit's time is its author's clock, which is all a repository has.
- *All eight predictions for `140` allowed "unchanged", and the grade's
  31.4 → 22.7 scores z −0.67.* So it is, and the reading says so: "none
  moved past what one drive shows", "what it may not be read as: the
  image shown calmer than release 12" (`evidence.md` S1, *Release 13's stop*).
  **And the next drive bears the caution out** (*the owner*, 27/12, the
  MFD in: the idle of about 21 not seen again — DrvHealth 35 over 19
  minutes of warm idle, the trim begun from the image's own four after
  the converter's gestures; `open.md` S1, the same place).
- *The line through release 12's five stops has three coefficients: two
  degrees of freedom are left.* Accepted; "each stop within 0.6 of it"
  is the fit's own residual and no test of the line, and the ± on
  release 13's distances from it are its windows' scatter, not the
  line's. Said in `evidence.md` S1, *What made release 13's stops calmer*.
  The section already ends in "none shown" for each of its four
  candidates.
- *A release label alone cannot verify installed bytes; release 13 had
  three builds under one number.* So it is: the number on 0x6B2 is the
  recipe's, by the rule that it goes up only when the last one is in the
  car. What ties the car to the bytes is the write: `flash_m59.py`
  writes only an image whose SHA-256 has the gate's verdict, and the
  session's commit names it (`19f75bf9…3ce9`, 26/12 20:35, `3db2030`).
- *The four's sum of 528 and the bytes' bounds "do not establish equal
  delivered fuel"; a partial window can survive a loop interruption.*
  Both so. Nothing here takes the bytes for the fuel delivered: level by
  the crank is not level by the probe (`evidence.md` S1, *Release 13's stop*,
  *The mixture inside the pairs*). The trim's sums are in the kept RAM
  and outlive a stop by design, without a check of their own — R6 E02.1's
  ground, C62 then and release 14's check since (under A022.6).
- *`135`: the predicted fewer misses lack support.* As the reading has
  it (`evidence.md` S3, *The roughness under the last tooth's law*): the
  desk had said fewer and the car counted no fewer; the counts are no
  yardstick across the law.
- *`142`: +0.075 points, under the two models' +0.42 and +0.53.* As the
  reading has it since A019.3 (`evidence.md` S1, *The probe's threshold
  tried*, "link by link").

### A020 K01.1 — The display's number can stand for up to 19 fours: **accepted**

*The finding*: with release 13's reach of six and the converter's 9.1 (a
1 or a 9 for four steps and more), the 1,045 fours the trim may stand on
have 798 numbers, up to 19 fours to one.

*Checked*: counted anew with this side's own encoding, held to
`m59tel.cylconfig` on every four — **1,045 fours, 798 numbers; 648 fours
have a number of their own, 397 share one** (88 numbers stand for two
fours, 59 for three, one for six, and 9911 and 9119 for nineteen each).
**Which share**: every four with two and more bytes past four steps (247)
and 150 that read like one of them. **By the number**: one with a single
digit at 1 or 9, or none, names its four — the other three are exact and
the kept sum gives the fourth, the rule canfuel's `frames.md` has ("the
digits' sum does"); of the 270 numbers with two and more such digits 150
stand for several, the digits adding to 20 all the same, which
`frames.md`'s own example shows (9515 is +4 −4, +5 −5 and +6 −6). **On `140`** (0x6B2, 17,899 statuses):
42 fours, 40 numbers — 129 / 125 / 136 / 138 and 129 / 127 / 136 / 136
both 6149, 130 / 125 / 136 / 137 and 130 / 126 / 136 / 136 both 7149; a
quarter of the statuses stood on a four whose number another legal four
shares, and half on a four with a byte past four steps. `141` and `142`:
six and two fours, each its own number. **Nobody saw those digits**: a
capture has the MFD out, and the converter was 9.0 that evening.

*Where it stands in the readings*: nothing read of release 13's trim
came from the display — every four, every "at its reach" and every "no
byte at its reach for ten minutes" in `open.md` is 0x6B2's, off the
captures. The first number photographed on 9.1 is the night's of 27/12,
**8158**: one digit at 1, and so the one four 131 / 125 / 137 / 135 —
cylinder 2 at its reach.

*Applied*: **`m59tel.display_fours(number, own, reach)`** gives every
four of the trim's a number can stand for, and its words say when a
number names its four and when it does not; `ecu/test_m59tel.py` holds
the counts above. A display's row in `display.csv` names the four only
where that list has one entry (27/12's does). canfuel's `frames.md` is
not changed from here: its example is right and its sentence one clause
too wide; for the next commit there.

### A020 K01.2 — The replay in fractions can miss a step of release 13's rule: **accepted**

*The finding*: R6 E02.2 holds for the rule of 64 evaluations and half a
unit too — 64 evaluations of 125, −2, 100, 100 (256ths of a unit) stand
127/256 apart for `cylfuel.trim_step` and 2,048 counts apart for the ECU,
which steps.

*Checked*: its case run on `m59tel.Trim8` and `cylfuel.trim_step` — as it
says. **How often on the car**, which the review leaves unknown: every
evaluation of `136`, `137` and `140` to `142` with all four cylinders
heard, in windows of 64 (2,100 of them; not the ECU's own windows, whose
beginnings a capture does not carry), the gap by `trim_count` with the
targets' 1,229 against the gap in fractions: **79 windows within a
sixty-fourth of a unit of one of the three thresholds, 2 decided
otherwise — one in a thousand.**

*Applied*: `cylfuel.trim_replay`'s words name the floor of both rules,
the review's case and that count. What `open.md` says the trim did on
releases 11 to 13 is 0x6B2's steps, not the replay's; the replay is used
to ask what another centre or rule would have done, and a step in a
thousand is under what it is trusted to.

### A020 K02.1 — "No difference" on `141` is near its margin, and is a hot stop's: **accepted**

*The finding*: `141`'s 90 % interval of the steps, [−4.40, +3.26] %,
becomes [−5.14, +4.00] with neighbouring pairs put in twos and [−3.67,
+2.53] in fours; all 32 pairs ran over 45 °C of intake air; five pairs
under 30 °C exist, all `138`'s. Neither an unconditional null nor the
first stop's gain follows.

*Checked* (`abtest.py`'s pairs, this side's arithmetic): the intervals
as it has them. **Are the pairs of an order dependent?** The differences
of neighbouring pairs go together by +0.07 on `141` (shuffled: p 0.70),
+0.12, −0.08 and +0.04 on `137`, `138` and `142`, and −0.36 on `135` (p
0.04, the other way: neighbours part); the five's mean −0.04. **No
dependence that would widen the error** — on `135` it is narrower in
twos. What the twos show on `141` is a verdict near its margin: the tool
says "no difference" at 4.40 for a limit of 5, and with its pairs put in
twos *at random* the interval passes 5 in 16 % of 4,000 tries. On `142`
(3.76) in none.

*Where the text stood*: the cool air was already kept open — *What made
release 13's stops calmer* ("hardly ever under 30 °C"), the order in the
plan (`plan.md`, *Then — the earlier injection tried in cool air*), C60's
warning — **but two sentences said more than that**: *Where it stands*
had "nothing gained, nothing lost, cold or hot", and *The injection's
end closed* "hot and cold both now", where "cold" was one cold start
that counted no misfire, not an order.

*Applied*: both sentences say hot air now, and the section says for what
it is closed — a heat-soaked stop — with the cool air open until the
plan's order.
**`abtest.py`'s verdict names the intake air it was read in** ("NO
DIFFERENCE … within 5 %, at an intake air of 48 to 63 °C"), its words
say what the pairs' independence rests on and how near `141` stands
(`tools/test_abtest.py`). `docs/proposals.md` C60 and the entry under
*Declined, settled or tried* the same.

### A020 K03.1 — Release 13's step back has no cold second, and the row above it is over the limit in cold air: **accepted; the text had it**

*The finding*: on `140` no full throttle at 4,800–5,300 rpm in air under
12 °C; at 5,300–5,900 rpm 2 knocks in 26.4 s there, 0.76 a 10 s for the
owner's 0.3.

*Checked*: `ecuframe.py --knocks` on both captures — `136` 174.5 s and 17
knocks under 12 °C at 4,800–5,900 rpm, `140` 26.4 s and 2, the rows as
the review's table; its Poisson intervals by hand (2 in 26.4 s: 0.09 to
2.74 a 10 s; the two drives' 8 in 81.7 s: 0.42 to 1.93).

*Where the text stood*: `open.md` S4 (closed the same day at the owner's
word and moved whole to `refuted.md` D21), *Release 13's drive*, has the table
with "**0 s**" under 12 °C, "the step back is in force and not judged",
and the row at 5,600 rpm as C59. *Applied*: the interval beside the
rate — **on `140` alone the cold seconds can say neither "over his
limit" nor "under it"**; it is the two drives together that stand over
it. **What the owner has decided since** (27/12, a night's pulls on the
display, cylinder 3 once in each long one after the first two): the
knock as it is is acceptable to him and is watched; no step back is
planned (`refuted.md` D21; C59 closed in `docs/proposals.md`). That is his
word on the car, not a reading the review asked for.

### A020 K03.2 — Cylinder 4's baseline at a light load reads 15 and 16: **accepted**

*The finding*: `open.md` gave `136`'s counts on 4 at a steady light load
as 15 in one place and 16 in 469 s in another.

*Checked*: both were scratch scripts' and neither is kept. Rebuilt from
the words of the selection — a steady open pedal, `A6` 22–48, 1,800 rpm
and over, the car moving — with the one thing they do not say, how long
the closed throttle's flag has to have been clear: **at one second, `136`
gives 16 counts on 4 in 469 s and `140` 1 in 239 s, the later reading's
figures to the second**; at two seconds 15 in 445 s, at 0.6 s 17 in 484,
at 0.4 s 18 in 495. No bound of the load's band changes the count. So
**the 16 stands, by the wait of one second that can be run again**; that the
15 came of a longer wait is a plausible reconstruction and no more — two
seconds give the figure, and the script that gave it is gone (A021.4; this
said "was the other script's longer wait" until then).

*Applied*: **the selection is `closedflag.py`'s now** (`steady()`:
`STEADY_S`, `LIGHT_LOAD`, `LIGHT_RPM`; a line of every report, and under
`--flips` every count with its engine speed, load and the seconds the
flag had been clear — the event list the review asks to be kept), so
`aftercapture.py` prints it for every drive. `tools/test_closedflag.py`
holds `136`'s 16 in 469 s. **The pooled figures are read again by it**
and replace the old ones in S4 (`refuted.md` D21): before the four steps went
(`97`–`120`, twelve drives) 5 counts on 4 in 1,282 s, 0.23 a minute;
with them gone (`128`–`137`, seven drives) 24 in 898 s, 1.6 a minute, 16
of them `136`'s; on release 13 (`140`) 1 in 239 s. The text had 5 in 838
s on six drives and 22 in 836 s on five: the same picture, drives and
seconds that cannot be named again.

*What stays as the review has it*: the roughness did not follow (1.00
for 1.02 where 0.8 to 0.9 was predicted), and four minutes with one
count say little; `open.md` says both.

### A020 K04.1 — Both of release 13's cold knocks at the top are one pull's: **accepted**

*The finding*: the 26.4 s and the two rises of `140` at 5,300–5,900 rpm
under 12 °C are one continuous pull; `136`'s six there are two pulls' of
four (0, 0, 2, 4).

*Checked*: `ecuframe.py --knocks`' own list — `140`: cylinder 3 at
1,625.9 s and 2 at 1,627.8 s, 73.4 and 75.2 s into the same pull in 5th,
5,818 and 5,862 rpm, 10 °C; `136`: 2,200.0 and 2,208.1 s in one pull,
3,921.2 to 3,948.7 s (four) in another. As it says. Its matched cells
(0.23 s against 0.04 s in common) are too little to read, as it also
says.

*Applied*: S4 (`refuted.md` D21), *Release 13's drive*, says that the cold seconds
at 5,300–5,900 rpm are one pull's last 26 s with two knocks 1.9 s apart,
and `136`'s six two pulls'; *Where it stands* and C59's entry the same.
A rate from one pull is that pull's.

### What stays open — the review's list, and it stands

No cold second of the row at 5,000 rpm on its step back; no second pull
in cold air at 5,300–5,900 rpm on release 13 on a capture; what made
`140`'s stop calm (the earlier injection in cool air is the one
candidate an order can isolate, and it is in the plan; the loop's jump
and the quicker trim have no setting to switch); cylinder 4's roughness
at a light load, which two steps of fuel did not move. **"Score fresh
independent stops against fixed predictions before combining them with
this evening"**: the plan's order has its prediction written (one chance
in three that it is the injection; `plan.md`, *The earlier injection in
cool air*), and `lab/held.py` refuses a model's score on captures older
than its weights (A019). **"Preserve individual event lists, raw factors
and pull boundaries"**: the fixtures keep 0x6B2's four at every status;
`ecuframe.py --knocks` prints each knock with its second, cylinder, engine
speed, load, gear, seconds into the pull and intake air; `closedflag.py
--flips` now prints each count at a light load the same way (K03.2).

**The first drive since** (27/12, the MFD in, no capture, the owner's):
DrvHealth 35 where `140` reads 29 by the same rule, Knocks 4 over an hour
of long pulls, and his word that the knock as it is is acceptable and
watched — `evidence.md` S1, *Release 13's stop*, `refuted.md` D21, *The night's pulls on the
display*. A display's drive, so no evidence of the kind this review asks
for; it is named here because it is the first thing after the evening
the review warns against reading alone, and it did not repeat it.

## A021 — A020's follow-up, the cool-air decisions, CylConfig and `open.md`

Review of 27/12/2026 at [`ddcf122`](https://github.com/PoJD/aqyecu/commit/ddcf1220a0cc88d545e60f9aabd3a2078ffe7d78),
its replay run from the repository's root (`python3 -I`): every figure it prints is the
review's. Four findings.

### A021.1 — The cool-air rule sends one result down two branches, and asks for no number of pairs: **accepted**

*The finding*: A 37 and B 31 under 30 °C fit both "the earlier injection" and "the
evening"; a handful of pairs could fit either; the tool's last line pools every
temperature even with `--intake`.

*Checked*. **The overlap is there as it says**: the third branch left out the "no
difference" its own prediction has. **The scatter it assumes, 7 points a pair, is the
car's**: 6.9 on `141`, 6.0 on `138`, 4.9, 5.1 and 3.2 on `135`, `142` and `137`; so its
half-widths — ± 8.7, 6.5 and 4.2 for five, seven and thirteen pairs — stand. **The
pooled line hides a cool gain**: on pairs made with six points of it in the first
twelve and none after, the last line says "no difference" (`test_abtest.py` keeps the
case).

*What the review does not have*: **how many cool pairs a stop gives.** Part 2 said ten
cool minutes from 15 °C, and Part 1 let the order begin at anything under 25 °C. On the
car: from 24 °C (`135`, `138`) the intake air is at 30 °C after three and a half
minutes, **five pairs each**; from 12–14 °C, behind a drive (`136`, `140`), after ten
to twelve. So an order begun at 20 to 25 °C cannot answer, whatever it reads. Ten pairs
want about 16 °C.

*Applied*: **`abtest.py --intake` gives each band a verdict of its own**
(`band_judged()`), one of five and never two — not enough (under ten pairs, or the 95 %
interval wider than ± 5 points of `IdleHealth`), B or A calmer (the interval clear of
nought; whether by five points is said apart), alike (the 90 % interval inside ± 5),
open. The last line stays the whole order's and is headed so. **`plan.md`'s rule is
written anew on it**, before any capture of the order: 37 and 31 with thirteen pairs is
"B calmer", with seven "not enough"; "alike" names neither the jump nor the trim nor an
evening, since one stop cannot; two stops at most, and what the second look costs (one
time in twelve fooled for one in twenty). The predictions stay as they were written.

*The owner's, and changed by him the same day*: **the 25 °C in Part 1's step is 16 °C.**
It is the experiment's condition and not its reading, so it was asked and not taken: the
order is begun at 16 °C or under, or not that day.

### A021.2 — `display_exact` answers one question and is named for another: **accepted**

*The finding*: whether each byte is within its digit is not whether the number names
the four; of release 13's 1,045 fours 52 pass and share their number, 256 fail and have
one of their own; the ambiguous numbers' digits add to 19, 20 or 21, not 20 alone.

*Checked*: counted anew by `test_m59tel.py` — 392 / 256 / 52 / 345, and 150 ambiguous
numbers, 51 / 52 / 47 by their sums; 9515 three fours, one of them unclipped; 1918 two;
8158 one, clipped. As it says.

*Applied*: **two functions for two questions**: `display_unclipped(four)`, of the
bytes, the old test under a name that is true; `display_four(number, own, reach)`, the
one four of the trim's a number names, or None. Its words say that it holds for the
trim's own four alone — a SAVE or a SET keeps no sum. `ecufuel.py`, the one caller,
asks the first and was right to: it sends a SAVE or a SET. The digits' sum is put right
in `display_fours`' words and in `ecu/README.md`. 8158, 9515 and 1918 are in the tests.
The reading of 27/12's photograph stands. canfuel's `frames.md` says since its
`bc510a3` that a number with a 1 and a 9 in it names no four; its "the sum is 20 all
the same" is of its own example and holds.

### A021.3 — `open.md` kept as the current summary, its history apart: **accepted**

*The finding*: a decision of the maintainer's, by the review's own record of it —
the essentials alone in `open.md`, the history in a linked document of its own.

*Checked*. **The file had outgrown its purpose**: 6,967 lines, of which *Where it
stands* alone told every image since the autumn, and more than one ranking stood in it
(H4 "fifth" in its own entry, fourth in the list). Nothing in the repository but the
review holds his words, so the split is done in the form that can be undone: moved, not
condensed.

*Applied*: **`open.md` is written anew, under 500 lines** — the image in the ECU, the
idle, the seven symptoms, one ranking, one table of what explains what, and for each
live hypothesis what speaks for it, against it and what would tell, each linked to its
evidence. *When S3 closes*, *Routine* and *Kept for later* stayed in it as they were.
**`evidence.md` is the rest, word for word**, under the same numbers and headings, with
a link back from each to today's line; two parts of it are named as history, the state
drive by drive and how the ranking came about.

*Held to the review's own conditions*:
- **the seven symptoms** S1, S2, S3, S14, S17, S22, S28 and **the order** H13, H1, H0,
  H4, H7, H2, H18 stand in `open.md`; no rank was changed by the split;
- **the moved text against the source**: every line of the old file at
  [`079ae5c`](https://github.com/PoJD/aqyecu/blob/079ae5c/docs/engine-health/open.md) is
  in one of the two but its opening, its headings' new names, and three lines that said
  "below" of a place now in the other file;
- **the incoming links**: the references that name a heading now in `evidence.md` say
  so — some 280, in the documents and the tools' own words —, links to a commit are left,
  and every link between the two files opens a heading that is there. **An entry of the
  diary or of `refuted.md` that says only "`open.md` S1" is left as written**; the head
  of each says where that is now;
- **H20 and H23** carry C44 and C46 in the plan and the proposals where they are still
  named; H4's fifth place stands in `evidence.md` as history, today's fourth in
  `open.md`.

`CLAUDE.md` holds the two apart from here on: a new reading goes into `evidence.md`,
and the line of `open.md` it changes is rewritten, not added to.

### A021.4 — A count reproduced is not the reason of the old one: **accepted**

*The finding*: that two seconds' wait gives the old 15 does not show the old script
waited two seconds. So it is: that script is gone, and other changes could give 15 as
well. *Applied*: the K03.2 response, above, calls it a plausible reconstruction; the
one-second selection stays the baseline, `closedflag.py`'s. The count stands.

## A022 — Release 13's idle diagnosis and the trim's boundaries

Review of 27/12/2026 at [`f5da190c`](https://github.com/PoJD/aqyecu/commit/f5da190c100edb504c47fb341ddd7391e20c8655).
Its replay run three ways from the repository's root (`python3 -I`, canfuel at
`bc510a3`): bare, `--logs`, and `--original` on the owner's image in the session's
scratchpad (R11 to R13 built in memory, their SHA-256 the register's). **Every check
passes and every figure it prints is the review's.** Each finding was then gone
through with the project's own tools and in the code; where that gave more than the
review has, it says so. Six findings. **Nothing in the ECU, the converter or the car
is changed by any of them**, and the review asks for none.

**One thing in the review is out of date since**: its *Comfort interventions* have the
order "starting with intake below 25 °C". The owner made that 16 °C the same day
(`plan.md` Part 1; the A021.1 response).

### A022.1 — Which seconds ran with the fan on changes the estimate: **accepted**

*The finding*: `abtest.fan()` finds the radiator fan by the supply's fall,
`loadstep.py` by several signals; on `142` (`rich550`) `IdleHealth`, B less A, is
+0.25 ± 1.85 by the first and −1.31 ± 1.39 by the second, "alike" by both; `141` and
`138` hardly move. It asks that the analysis keep its rule, say where the two
disagree, by band, and name the pairs that are cut short or lie across a band.

*Checked*. **The figures are the tools' own**: `abtest.py`, now holding both rules
itself, prints +0.2 ± 1.9 and −1.3 ± 1.4 on `142`, −0.1 ± 2.5 and +0.1 ± 1.9 on `141`,
and on `138` −3.1 ± 8.4 / −3.7 ± 2.8 / −1.3 ± 4.2 by band for −3.1 ± 9.0 / −3.7 ± 3.0 /
−1.0 ± 3.9. `loadstep.py` on `140`–`142`: 45 cycles, the scatter × 0.857 ± 0.008,
`IdleHealth` 23.6 → 15.4, the control 1.008 — the review's table, and what
`evidence.md` S1, *The electrical load*, had of release 13 already.

*What the review does not have*: **why they part, and that it is the supply's rule
that is short.** Cycle by cycle (a scratch script on `loadstep.fan_cycles()` and
`abtest.fan()`): of the 17 cycles in `142`'s order the supply's rule has no second of
8, of `141`'s 12 none of 6; on `138` it has every one of 18. The supply falls 2 to 3
units (0.07 V each) with the fan on `138` and 0.6 to 1.9 on `141` and `142`, against
that rule's threshold of 1.3 — the same thing *The electrical load* counts by the
supply's own level: at 12.9 V, hot, the fan takes 0.07 V for the 0.14 it takes at
13.2 V and over. Every cycle the second rule adds is one the coolant bears out. **And
since an idle with the fan on is the calmer one, the cycles missed make the pairs
noisier**: the same 32 pairs know the difference to ± 1.4 for ± 1.9, ± 1.9 for ± 2.5.
So this is more than a sensitivity: on release 13's heat-soaked stops one of the two
rules is the better instrument. The review's caution stands all the same — the second
rule looks at the speed's dip, which an order is there to measure, and neither is a
switch on the fan.

*Applied*: **`abtest.py` reads on the supply's rule as before, and sets the second
beside it** — the seconds each finds and both, the spans only one has, and
`IdleHealth` and the steps made again with nothing changed but the fan's spans, for
the whole order and under `--intake` for each band with the verdict it would have;
where that verdict is another, a line says so. `--pairs` lists every span with the
rule that found it. **A pair with one of its two blocks beyond a band's edge is
counted** in the band's line (one of `138`'s five under 30 °C). The cut-short pairs:
A022.2. **`plan.md`'s rule is not touched**, nor the two stops; it says now what the
tool prints beside the answer and that a verdict the second rule does not share is
said with it. **Which rule the cool-air order is read on is put to the owner**
(`docs/proposals.md`, F19): before that order is run is the one moment it can be
chosen without looking at a sign, and at `141`'s scatter ten cool pairs reach ± 4.9
points by the supply's rule, the rule's own limit being ± 5, and ± 3.8 by the second.
**Decided and done 28/12/2026** (*the owner*): the cool-air order, `145`, was read on
the supply's rule as written, the two rules alike there; **from then on the figures
and the verdict are made on `loadstep.py`'s rule, the supply's printed beside and
deciding nothing** (`abtest.FAN_RULE`; `tools/test_abtest.py`, `TheFansTwoRules`). Read
on all six orders with that change, `loadstep.py`'s rule misses 7 of the fan's 18 runs
on `137`; a second either rule finds is as exact as the better one on each — **and is
the rule in force since later the same day** (*the owner*; was `docs/proposals.md`
F24): the six orders' verdicts are the same by it, and no further order was run between.

*The tensioner's film* (the review's note): each switching is said aloud from now on
(`plan.md`, Part 1 and Part 2), a mark that is not the engine's own answer. "Look for
the off-load baseline as well as a smaller contrast" is `loadstep.py`'s rule since
A8 (a cure is the ratio at 1 **and** the scatter with the fan off down to what it
was with it on). The alternator's regulator "at the end of its range" was tried as a
reading on 145 runs and dropped (*The electrical load*): the fan takes its sixth at
12.9 V as at 13.6 V.

### A022.2 — The first block, and what is kept: **accepted**

*The finding*: of the order's first block, 23.04 s, the captures hold 0.72, 13.32 and
13.68 s (`138`, `141`, `142`), and five of those are left out; `ecutry.py --expect`
exits 0 for the image's own setting whether nothing is kept or a copy of it is.

*Checked*. **The exit code**: `session()` compared the setting in force and whether an
order runs, and printed what is kept on the line above — so the plan's step, read by a
person, held both, and a script would not have. **What is kept was already never said
unheard**: `ecutune.state()` takes only the readings behind the first page 2
(`busframes.trials(heard=True)`, since 26/12), and without two alike the tool says NOT
AS EXPECTED. **The first block**: 1.1, 14.0 and 14.0 s by the tool's count, to the
second block's first page; `138` lost its first pair by it, `141` and `142` read all
32, their first block on nine seconds of strokes for eighteen.

*Applied*: **`ecutry.py --expect S --kept none`** (or `--kept S2`) exits 1 unless
nothing (or S2) is kept, and without `--kept` says on its line when a copy is kept;
the plan's step uses it. The tests: equal and kept, equal and not, another image's
release, an order running, a page 2 not yet heard. **`abtest.py` says of each order**
how much of the first block the capture has, how many of its pairs were read and
which were not. That the four are the trim's own and the image's is `ecufuel.py`'s
line in the same step, as before.

*Not taken*: **one program holding the port through the request.** The request's own
listening is kept (`ecutry.py --out`), some eight seconds of the block, of which the
five left out of every block leave three: joining the two files would add three
seconds to one pair. A recorder that sends is canfuel's tool given a new duty, for
those nine seconds; the plan's step says instead that the capture starts the moment
the request is accepted, which is what `138` lacked (22 s lost for 9).

### A022.3 — The live page shows the reach and not the limits: **accepted**

*The finding*: the page coloured a byte by its steps from the image's own against the
reach; the trim also ends at 124 and 140, so release 13's cylinder 3 (137) has three
steps up and cylinder 1 (128) four down; a step whose giver or taker is at a limit is
not made, and the page's arrow showed it as coming.

*Checked* against `m59tel.trim_near` and `trim_steps`: the limits are 124–134 /
125–137 / 131–140 / 126–138, as the table has them; the rule moves the roughest and
the smoothest or nothing, so 8158 (131 / 125 / 137 / 135) with 1 to gain from 2
stands. **On the car**: cylinder 3 stood on 140 through the whole of `142`'s order and
on 139 through `141`'s — blue, three steps from its own, on the page as it was.

*Applied*: the server gives each byte's two ends, the steps free either way and the
limit that holds the window's step (`trim_room`, `trim_held`); the page hatches the
track beyond a limit, colours a byte amber with no step left one way and says which,
strikes the arrow out with the cylinder and the limit that hold it, and puts a
question mark to an arrow made on a window with an evaluation not heard or a gap
within its rounding of the dead band. A status lost holds nothing. Tested: 1 at 124,
3 at 140, 8158 with its giver blocked, a step between another two that can be made,
no step due, the status lost. Under an order the page says the trim waits and begins
its window anew, as before. **C60** said that a centre of 139 for cylinder 3 leaves
one step, and what has to be looked at first. **In release 14** (*the owner*, 27/12:
the centre moved at once): 129 / 127 / 138 / 130, where the four rested on `141` and
`142` with every byte one step lower — cylinder 3 two steps from 140, the range's end
unmoved (`plan.md`, *Release 14*, 1). Built and through the gate; not written.

### A022.4 — A half-made window outlives a change of the setting: **accepted, for a next image**

*The finding*: STAND, RESTORE and the start of an order leave the trim's window as it
is; with the window at 63 of 64 the step is made on the pass that takes the request.

*Checked*. **In the code**: `m59try.py`'s `asked` (STAND, RESTORE) and `begin` (an
order's start) write neither `T_N` nor `T_SETTLE`; the pass of an order already
running zeroes both. **On the image**: the replay's sweeps on release 13 built from
the owner's original — 63 of 63 fillings outlive each request, the one at 63 steps on
the same pass, and a window at 63 still closes after 100 evaluations not summed and 32
of settling. Its replay of `140`'s last stand, 152 of 152 decisions by the published
rule, was run too and is as it says.

*What it means on the car*: one step of one pair, once. At an order's start the trim
then waits, so the step stands to the order's end — on both settings alike, which
bends no comparison; `141` and `142` show one four from their first status to their
last. **For the order in the plan**: the four may stand a step from where the stop
began; `ecufuel.py`'s line before and 0x6B2 in the capture say which they were.

*Applied*: `docs/proposals.md`, **C63** — the window emptied and the settling begun
again where a request really changes the setting, the four kept; with the desk's test
over all 64 fillings. **No image is built for it**, and none is due: release 13 is in
the car, and the next number waits for a reason of its own. **Built into release 14
the same day** (*the owner*: the open proposals read one by one, an image ordered): a
STAND, a RESTORE, an order's start, each of its passes and its end empty the window and
begin the settling anew, the four kept; a request refused or one that changes nothing
leaves the trim alone. Run at the desk over all 64 fillings (`m59try._order_checks`).

### A022.5 — The ECU stores a fault's conditions outside the fault page: **accepted, and read further**

*The finding*: beside the list of records the original keeps ten slots of 16 bytes at
`C046`–`C0E5`, written by `0x03137` / `0x031B2` for entries with bit 1 of `775B[]`;
whether anything reads them, what replaces a full table and what a key cycle keeps is
open; the documentation should hold storage, filing and retrieval apart.

*Checked*: the writer and the sixteen bytes in the disassembly, as it has them.
**Then what it left open, in the original image** (`m96dis.py`; read, not run):
- **who reads it**: the generic OBD reader's **mode 02** (bank 5, `0x14ED6`; its PIDs
  at `0x0EFC`) — frame 0, slot 0, once the fault is confirmed: the P-code, the fuel
  system's state, load, coolant, both trims, engine speed, road speed. Each byte of a
  slot is the cell mode 01 reads for the same PID. VCDS's reading does not touch the
  table, which is what the owner saw on 3/11;
- **which faults**: 53 of the 109 entries, every misfire code and P0171 among them;
  with the table full only the misfires', which alone carry bit 0, write over another's;
- **what a key cycle keeps**: slot 0's fifteen bytes are in the EEPROM's blocks C to E
  (`C3E8`–`C417` of its copy in RAM) with the confirmed faults, and are put back at a
  start with the list empty;
- slots 1 to 9 nothing in the image reads.

*Applied*: `ecu/README.md`, **The conditions at a fault** — the storage, the filing
and the retrieval as three points, and what was not followed (the EEPROM's write
itself; nothing run). **"No freeze frame on this ECU"** is put right where it stood:
`vcds.md`, `evidence.md` (S19's entry, and the line that said mode 02's support was
not known), `open.md`'s routine, two places of `refuted.md` — VCDS shows none; the ECU
keeps one. `docs/proposals.md`, **C64**: a generic reader's mode 02 at the next stored
code, or slot 0 on a page in a next image, each with the desk's run of a whole filing
first, as the review asks. **The fault page's own
report** (`ecuframe.py --faults`) left a part of a record it had not caught twice out
of the line without a word; it says "not heard" of it now, apart from "not filed
again". **From release 14 the fault page sends every slot the table holds** (*the
owner*, 27/12: looked for in the ECU and put into a frame at once; C64's second way,
all ten slots and not slot 0 alone): behind the last record, four frames a slot
(`ecu/frames.md`, page 6), read by `ecuframe.py --faults`. At the desk the ECU's own
program filed its faults and the slots came over the bus byte for byte, as the review
asked before anything is relied on; on the car none has been filed, and the plan
unplugs an injector for one at the first idle after the write (`plan.md`, *Next*, 6).

### A022.6 — One bit of a half-made sum gives a valid status: **accepted; C62 as it was**

*The finding*: on release 13, a bit of the trim's sums turned before the 64th
evaluation moved the four in 22 of 64 cases at the desk (six by one step, two by two,
fourteen by three), every status after it whole; by the rule alone 22, 21 and 19 of
64 on three inputs.

*Checked*: the replay's counts, on the owner's original. *Applied*: **C62** holds the
figures in the place of "has not been made on release 13", the cost corrected to
three steps at the worst, and the review's shape of a fix (the count checked with the
sums, the window thrown away, the four kept, the event counted). **The decision is
C62's as before, and the review's own**: with an image made for something else.
**That image is release 14** (27/12): the nine bytes held at every evaluation to a
check made at the one before, in a byte that outlives no key; a window that does not
fit thrown whole, the four as they were, and counted on the fault page. At the desk
each of the 72 bits of the sums and the count and the 8 of the check turned in turn
after 63 evaluations: none steps, each is counted once (`m59tel.checks_tel8`); release
13 on the same run moved the four at 22 of 64.

### The eleven work items and the diagnostic proposals

Ranks 1, 2, 5, 7 and 10 are the six findings. The others:
- **3, the tensioner's film against independent marks**: the switchings said aloud
  (above). Current and the fan's own switch are not on this car's bus, and the film is
  the phone alone by the owner's word.
- **4 and 11, event windows, audio, a drive's summary**: every capture is the whole
  bus already, so a window round an event is a reading (`weakcontext.py`,
  `dipcontext.py`, `ecuframe.py --knocks`), and the display's page 7 is the drive's
  summary by the owner's own design (canfuel's). What would make it every drive is the
  logger, `docs/proposals.md` D2, where it stands — **or, for the conditions at each
  counted misfire and not the strokes before it, the ECU itself** (C65, "not yet" by the owner 27/12: on a captured drive it gives nothing a capture has not; added the same
  day at the owner's question, who asked where the saving at a misfire had gone: this
  answer had the recorder outside the ECU alone). **Sound beside the bus** was done once by
  hand, a phone at the tailpipe through a capture (12/11, `50`: every weak stroke a
  louder pulse, `evidence.md` S2); a recorder of sound that stays in the car is not
  taken up, he has not asked for one.
- **6, what the ECU decided, on the bus**: the trim's decisions are rebuilt from the
  frames it sends — the review's own replay has 152 of 152 on `140` — and the page now
  says what holds a step. **The spark's limits at the idle, counted: C66, not taken into release 14 by the owner (27/12; `docs/proposals.md`, *Declined, settled or tried*)** (*corrected
  the same day at the owner's question*: this said "would cost code in banks that are
  full (bank 8) or have seven bytes (bank 7) and time in a pass at 10.48 of 10.64 ms.
  Not proposed." — a reason that does not hold. Two banks are full and the flash is
  not: bank 9 has 9,005 bytes behind release 13's code and banks 12 to 15 are erased
  whole; the kept RAM has 57 of its 128 bytes free, the bus 6.1 of its 8 %. The one
  budget near its limit is the main loop's time above some 4,500 rpm, and what runs at
  the idle alone, or at an event alone, takes next to none of it; `ecu/README.md`,
  *What an image costs*).
- **8, the correction as a trend**: **F20**, new; **done 28/12/2026** — `tools/trimtrend.py`,
  a row a captured drive in `trim-trend.csv` and the figure `trim-trend.svg`, apart by image
  and by the idle's setting (`evidence.md` S1, *The trim's four from drive to drive*).
- **9, comfort**: (1) is the plan as it stands, at 16 °C. (2) a correction at a load's
  onset: the load calms this idle, it does not upset it (× 0.857), and the ECU has no
  signal ahead of the fan. (3) the jump against the trim's speed from one state is a
  question for `idletwin.py ask --swing`, with what its score says of the twin; not
  asked here, since no image is planned. (4) is this project's own list of what was
  tried or settled (`refuted.md` D9, C39).
- **The predictor** (history 4 to 32, 1.5 to 2 % of the error): as it says, no gain
  for a controller; `lab/held.py` found the same of the burn's network (A019.3).

## A023 — Release 14 before the first write

The review of 27/12/2026 (`docs/audit/engine-health/A023-R14.md`), on `23529c1`. Its
replay run read-only on this tree without the original: every line as it says. Releases
13 and 14 built from the owner's original: both SHA-256 as it has them. **Its "hold"
stood when the maintainer asked whether a new image was needed; he had one built the
same evening.** (The first build's one write had stopped at 20 % that evening, by the
cable as it seems and not by the image.)

### A023.1 — The first look says GO to a state no write leaves: **accepted**

*Checked*: `own_state()` took SAVED for IMAGE and printed the four without holding them;
the replay's five captures as it says. *Applied*: before the start every status must say
IMAGE and carry the recipe's four to the byte — **the tool's own rule and no option**, so
that nobody can leave it out; `--idle`, and `--later` for a key after the first idle,
take what the trim may stand on (`m59tel.trim_near`), IMAGE alone. *Held to the car*:
the first keys after the writes of releases 10 to 13 (`117`, `118`, `131`, `133`, `139`)
are GO under it, and the idles of `119` and `140`.

### A023.2 — A freeze frame put together from two: **accepted**

*Checked*: both cases by the replay — the slot that outlives an emptied memory in
`ecuframe.py`, P0304 at P1240's 998 rpm on the live page. *Applied*: one reader,
`ecuframe.Freeze`, for both tools: a slot is its sixteen bytes in their order, whole,
twice running the same; an emptied page, a chunk that is not what the slot held, another
count of slots or records, a silence of 3 s and a clock running back drop it at once.
The tests feed another frame page by page into the first one's place: at each of the
sixteen pages what is read is the first, nothing, or the second.

### A023.3 — The flag's step beyond the stated range: **accepted, and it is more than reckoned**

*Checked*: the five points of its table by `sparkmap.closed_step` — all as it has them;
"within 2.5°" was read to 4,000 rpm and said of every speed. *Added here*: the
intake-air map is summed with the pedal held alone (`0x20F45` jumps past `0x21030`), so
in air over 10 °C the held side is later still. On the whole ECU at the desk, a load of
30, the released spark against the held at 4,600 rpm: 6.0° earlier in air of 20 °C (0
on release 13), 8.35° at 60 °C (0.7° later on 13), and its "+9° relative to R13" on the
released side is so, read. The combined corner no check of the gate had stood on.

*Weighed*: no danger to the engine, and seldom met — over seven drives eight turns with
the spark on both sides at 4,000 rpm and over and `A6` 24 to 44, none over 4,451 rpm.
Its counts on `140` are reproduced: 158 turns at 1,800–4,000 rpm and `A6` 26–40, none
over 4°; at 22–25 seven of eight over, 11.25° in the middle. *Applied*: **the image
built anew, at the owner's word**: the raise runs out between 3,000 and 4,000 rpm and
the released pedal's last row is release 13's. Read on the same bench: −0.7° at 4,600
rpm and 20 °C, −3.1° at 60 °C (3° of it C47's). `plan.md`'s prediction is given by its
range of speed, load and air, `A6` 22 to 25 and the speeds over 4,000 read apart. **Not
taken up**: a check of the gate for the flag's two sides over 4,000 rpm, as a standing
one — it was run by hand for this image, by a scratch script; a gate made harder is a
new format for every image, and is better made between images than on the evening of one.

### A023.4 — A record without a slot hides the count: **accepted for the readers**

*Checked*: `m59tel.fault_page9` has the count on the empty page and in a slot's last
frame, nowhere else; `frames.md` said otherwise and is put right. *Applied*: unheard,
empty, none, pending and read are five states of `Freeze`; `firstlook.py` and
`ecuframe.py --faults` say that the count was not on the bus; the plan's freeze frame is
waited for by rounds of the page and not by ten seconds, the connector never left off
longer for it. *The frame*: as it is — the count is there before any fault and after
every clearing, which is when it is read. A byte for it in this state is for an image
that changes the page for another reason.

### A023.5 — Six windows lost uncounted: **accepted**

*Checked*: by the code — the zero branch comes before the check — and by the desk's own
run, which stood on 63 evaluations, where no single bit makes nought. *Applied*: the
count is described as mismatches found, and the six cases stand beside the 63/64 run:
the four as they were, a new window begun, the count as it was.

## A024 — Release 14's rebuild after A023 (the audit's [`A024-R14.md`](../audit/engine-health/A024-R14.md), one finding; reviewed at `92d3e6f`; answered 27/12/2026)

### A024.1 — A new code can briefly inherit the previous entry on the live tile: **accepted**

*Checked*: by `livepage.py`'s own `_faults()` — the code is taken at a record's part 0,
the entry that names its freeze frame at part 2 — and by a test fed part by part.
*Applied*: a code that changes at a record's index drops the entry at once, the freeze
frame awaited until part 2; and the other way about, which the finding does not name: an
entry that changes with part 0 missed drops the record until its code is read. The tile
is held after every part, none lost and each of the three lost in turn
(`test_a_new_code_never_stands_with_the_old_ones_frame`). *Beside it*, met the same
evening on release 14's first capture: a slot is dropped by a silence of the ECU's
frames, no longer of the fault page alone, which the adapter missed for 16.6 s on end
with the engine stopped.

## A025 — The live page after A024 (the audit's [`A025-R14.md`](../audit/engine-health/A025-R14.md), two findings; reviewed at `f6a53a7`; answered 27/12/2026)

Both are the laptop page's; nothing of the ECU, its image or a reading is touched. The
replay ran as written and gave its figures; after the fix its two last assertions, which
hold the old behaviour, fail, and the 128 loss masks of A024's case pass.

### A025.1 — A code whose entry was never heard can take the next record's conditions: **accepted**

*Checked*: the replay's three lost pages give P1240 with P0304's 840 rpm. A024.1's rule
compared an entry with the one before it and had nothing to compare where none was heard.
*Applied*: an entry is joined to the code heard in the same pass (`PAIR_S`, 1.5 s: the
two are 0.72 s apart, the next pass's entry 3.2 s), and to no other. With the code's page
missed, an entry that differs from the known one drops the record, as before, and one
where none was known waits for the next pass. The line stays, its conditions awaited.
Held after every page, with the recovery
(`test_an_entry_is_joined_only_to_the_code_of_its_own_pass`). How often this ECU would
make it happen is not known; no such replacement is on a capture.

### A025.2 — The 30 s of grace covers a running engine too: **accepted**

*Checked*: at 2,300 rpm the setting and the steps stood as current to 29.5 s without a
page. The half minute was measured with the engine stopped, where the adapter misses the
same pages, and was wrong to hold at every speed. *Applied*: `TUNE_RUN_S`, 5 s, with the
engine running, counted from its start at the earliest, the half minute kept for the
stopped one; the page says how old the record is beside "not read"
(`test_with_the_engine_running_what_is_unread_is_lost_in_seconds`: a loss while running,
across a stop and after a start). The steps stay on the page as the last known, under
that line.

## A026 — The live page after A025 (the audit's [`A026-R14.md`](../audit/engine-health/A026-R14.md), one finding; reviewed at `f3bc697`; answered 27/12/2026)

The laptop page's again; nothing of the ECU, its image or a reading is touched. The
replay ran as written and gave its table; after the fix its retests of A025 and its
strict limits pass, and it stops at the restart's first assertion, which holds the old
behaviour (6.12 s, the engine stopped: both still lost).

### A026.1 — A stop or a start brings back what had run out: **accepted**

*Checked*: `_unread` took its limit from the engine's state at each call, so a record
six seconds unread at 2,300 rpm read as current the moment the engine stopped (the half
minute), and one 31.6 s unread read as current again for five seconds from the start
(the running limit is counted from the start) — the replay's table, to the row.
A025.2's allowance at the start was meant for what was heard with the engine stopped
and still within its half minute, not for what had already gone. *Applied*: at every
start and stop of the engine, and at the bus's silence, what the tuning's record and the
idle's setting had run out by under the limit that held until then is kept as lost
(`_settle`, `ran_out`, by the time it was last heard), before the other limit takes
over — at the turn itself, so whether the page was asked just before does not matter;
only that record's own next reading, at another time, takes it out: a whole tuning pair
for the one, page 9 for the other, half a pair for neither. The start's allowance stands
for what had not run out
(`test_what_ran_out_stays_lost_over_a_stop_and_a_start`). How often the car would show
it is not known: it wants pages 7 to 9 missed for seconds with the engine running, which
no capture holds.

## A027 — Release 16 before the write (the audit's [`A027-R16.md`](../audit/engine-health/A027-R16.md), six findings; reviewed at `b568dcb`, canfuel `498b784`; answered 28/12/2026)

Its replay run read-only on the reviewed tree with the owner's original: every line as
the review says — releases 15 and 16 built to its two SHA-256, 3,013 bytes between them,
19 cells of the main spark map one count up, and each of its six cases. **All six are
accepted, and the reviewed build, `75a8b327…7d2c`, is not to be written**: release 16 was
not in the car, so it is built anew under its number (`ecu/changelog.md`), SHA-256
`133934aa83c4f9aba529064257309a22c955e20a3e0ae9a473f8a713377e4428`, and its "hold" is
answered by that build's own gate, format 12. Release 15 stays the image in the ECU and
every line at the car `--release 15`. The converter stays 9.1, as the review finds too.
On the changed tree the replay's own functions give, part by part, the other answer
(the four bytes `00000000` on the tripping pass; the synthetic hundred not passed;
cylinder 4 "not enough yet" with nothing heard of it; no cylinder's step asked for under
a fallen guard; one line on keeping) and its script stops at its first assertion, which
holds the reviewed bytes' SHA-256.

### A027.1 — A cylinder's step earlier stands for the pass that finds the guard fallen: **accepted, and the image built anew**

*Checked*: read in the code at `b568dcb` — bank 9's `cyl` wrote the four bytes
`D3CD`–`D3D0` from the cells and the record's flag **as the pass found it**, and only
behind it `step` read the four retards and set the flag; the bytes were put right a
pass later. The replay's sixteen of sixteen reproduced. **And on the whole board, which
the review could not run**: the reviewed build under a check written for it
(`preflash.guarded`, below) — a retard at 6 °CA from before the load, a cylinder's cell
two steps earlier — writes the step once in every such run **and the ignition's own
read of the byte (`0x0F0DB`) takes it in one of the first four**: a coil can fire on
it, once, some 10 ms. The knock control's own retard stands over it throughout.
*Applied* (`ecu/m59tune.py`, `emit_cyl`, `step`; version 6 of `ecu/tel9_code.json` kept
anew, 8,690 bytes for 8,615): the routine reads the record's flag **and the four
retards once, before it writes anything**; with the guard fallen or any retard at the
guard's 6 °CA a step earlier is written as nought and a step later whole, and it tells
`step` whether a step earlier was wanted — its own or the common one last given — so
that the guard is sealed in the same pass (`CYL_FALLS`) and not for a later step alone.
`m59tune.cyl_step`'s `fell` is that reading. *Held to*: the desk's own check, 32 cases
— each cylinder's cell, each retard's slot, with and without a common step: no earlier
byte on the pass that finds the guard fallen nor on the next, the later step whole —;
**the gate's new check, on the whole board at the car's pace**: each cylinder's cell
two steps earlier and another's two later at 4,600 rpm and full throttle, the retard at
6 °CA from before the load and rising under the step, each at three moments of the
pass, every write to the four bytes and every read of them by the ignition counted,
the passes with a burst of frames and those without in every run — **the rebuilt image
passes it** (24 runs, 2,404 reads by the ignition: no step earlier written nor read
with the retard from before the load; none written again from the first pass on and
none read more than 12 ms behind a rising retard; the guard fallen in the record, the
later step whole and read) **and the reviewed build fails it**. The image's own checks,
the budget and the whole gate were run on the rebuilt image: **62 of 62, format 12** —
the cylinders' coils 1.5° off for two steps as before, a pass of 10.75 ms at 5,250 rpm
and 11.91 at 6,150 (the original's 10.16 and 11.23; with the four cells at nought the
routine is not called, and the figures are the first build's), our code 3.0 % of the
processor at the idle and 2.5 % at 6,150 rpm, the frames 6.1 % of the bus, two bytes
left in bank 8. The first build's verdict is taken out of `ecu/preflash.json`.
**Found beside it, and not mended**: the common step (`full`, `part`) has the same
order in every `-tel9` image since release 10 — the spark's hook adds it and `step`
reads the retards behind it; at the desk one computation of the spark with the step,
then none. Bank 8 has two bytes left. **The maintainer, asked the same evening: not
into release 16; with the next image, once the spark is found on this one**
(`plan.md`, *The next image*).

### A027.2 — The upshift's verdict could pass a load held for good: **accepted**

*Checked*: the hundred synthetic moments passed, as reviewed — the verdict named the
moments on the model's load by their end load against the batch's highest, so a batch
all alike named none, and `stuck` and the duration were asked of those alone. **The
real runs, moment by moment, both images and both factors** (`m59shift.py --each`, 100
moments each): the guard's bit (`D0CC` bit 1) held at the lift's end at 2 and 2
moments of release 15 (0.22 and 0.38 s; 0.34 and 0.38 s) and at 2 and 3 of release 16
(0.13 and 0.40 s; 0.13, 0.40 and 0.49 s) — **the same moments the load had named, on
all four**; none stuck; the guard held 1.42 s at the most behind the 0.9 s window, back
by 2.32 s; every other moment ends at a load of 148, the model's 122 (reset) and 132
(learnt). So the stored counts were right and the verdict could not have known.
*Applied* (`ecu/m59shift.py`: `kept_model()`, `low_end()`; `ecu/preflash.py`,
`upshift()`, **format 12**): the moments are named by the guard's own bit at the end of
the window; `stuck` is asked of every moment and the duration of every one that held
it; a moment with the guard clear has to end on a load of 130 or more by itself, not
against the batch; the load against the batch's highest stays as a diagnostic of its
own, and fails where the guard is clear and the load low. The synthetic hundred fails
("for good"), and a batch held for good on one moment with the rest clear fails too
(`test_preflash.py`, `test_m59shift.py`). **Both images run anew on it**, the whole
gate: release 16 as rebuilt at 2 of a hundred moments with the factor reset and 3
learnt, as above, back by 2.32 s, the clear moments all at 148; **release 15, the way
back, 62 of 62 on format 12 the same evening**: 2 and 2 of the hundred (0.22 and
0.38 s; 0.34 and 0.38 s), back by 2.31 s, the clear moments at 148.

### A027.3 — A cylinder not heard counted as a cylinder without a knock: **accepted**

*Checked*: `tools/tunestep.py` pooled the four cylinders' sample times and credited
each with every second any one was heard in; the review's capture — nothing of
cylinder 4 for 45 s — gave cylinder 4 44 s clean and GO ON. No capture on file has it
(0x6B5 carries the four together), a damaged or filtered one could. *Applied*:
`fresh()` — a second of a pull counts only where **each of the four** was heard within
`HEARD_S`, for the cylinders' search (`cyl_of`) and the common one (`pulls_of`) alike;
the review's capture now reads NOT ENOUGH YET, 40 s more
(`test_one_cylinder_not_heard_is_nothing_known_of_the_four`).

### A027.4 — Two last lines that could disagree, and a step asked for under a fallen guard: **accepted**

*Checked*: both reproduced on the tool's own fixtures — with the guard fallen and the
four cells at nought `judge_cyls` still said GO ON for cylinder 4 (the ECU would take
the request and write nought: nothing reaches the coil, the advice was wrong all the
same); and the report ended in two lines, the cylinders' "do not keep" beside the
common spark's "may be kept", of which a KEEP — the whole record — could follow
either. *Applied*: under a fallen guard every cylinder's line is STOP and no cell is
named; **one last line for the whole record** (`keep()`): never with the guard fallen,
not while a cylinder's search is unfinished or its step unread, and only then what the
common spark's seconds say (`test_a_fallen_guard_asks_for_no_cylinder_s_step`,
`test_one_line_on_keeping_for_the_whole_record`). The tool sends nothing, as before.

### A027.5 — The replay's clock 20 ms early on `146`: **accepted; the clock moves no count, and the measure behind "carried" is the controller's own seconds now**

*Checked*: the arithmetic is the review's — the desk's seconds were laid on the
recording's by the first frame caught in the stretch, which on `146` at 2,755 s is
20 ms behind the second asked for. *Applied*: `m59replay.replay()` lays them by the
stretch's own start (`start`;
`test_the_stretch_s_start_is_the_recording_s_own_second`). **The forty moments run
again**: every time 0.02 s later and, on release 15, no count changed — carried into
the pull at 4 of 40 as it was counted then, the controller at −5 % and under behind
the plate for up to 0.70 s at 11. **Release 16: at −5 % and under for 0.04 s at the
most** (was 0.02), at 7 of 40. **One count did change, and it was the measure's
fault**: "carried" was a loop called closed 0.3 s and more behind the plate with the
controller at −10 % or under *at any moment of it*, and one moment of release 16's
has its loop called closed for 0.32 s (0.30 before the correction) with the controller
at −15.7 % as the plate opens and at nought 0.04 s later — the hold at work, and
nothing carried. So the measure is **the controller's own seconds at −10 % and
under**, in `m59replay.py` (`CARRY_S`, `CARRY_PCT`; the old count printed beside it)
and in `tools/tipinscan.py`'s LEAN (`low_for()`), which would otherwise have told him
of a lean reopening on release 16's drives for the same reason. On the car the two
are the same on the drives on file: the five LEAN reopenings (`130`, `134`, `140`,
`146` twice) are the same five by either. **The four images run again on the
corrected clock and measure** (`ecu/README.md`, *The ECU at the desk driven by a
recording*, the table): carried at 6 of 40 on the original (0.79 s at the most), 6 on
release 9 (0.68 s), **3 on release 15** (0.53 s; 4 by the loop's name — one of its
moments has the controller that low for under 0.3 s of a loop closed longer) and **0
on release 16** (0.04 s). Release 15's "4" is "3" wherever it stood as today's figure
(`open.md`, `evidence.md` S32, `plan.md`, the changelog). The gate's "within 7.5 ms of
the flag" is its own check on its own clock, as the review says.

### A027.6 — `knockbus.py --gears` did not say that a cylinder's own spark stood: **accepted**

*Checked*: the branch returned before the warning; with a cylinder's step off nought
b1 carries the step and the rule reads it as a retard — a knock that was none.
*Applied*: the cylinders' steps are read and said before either report
(`test_the_gears_say_so_first_too`); on such a capture the knock is
`ecuframe.py --knocks`'s, the ECU's own four retards, as the tool's line says.
`aftercapture.py` runs both.

## A028 — Release 17 (the audit's [`A028-R17.md`](../audit/engine-health/A028-R17.md), four findings; reviewed at `ec23e3c`; answered 29/12/2026)

**The review reached the tree after the write**: release 17 went into the ECU on
29/12/2026, 02:12–02:29, and the review was committed at 02:54. Its "hold" could not
be kept, and by the project's own rule an image that has been in the car is not built
anew — **what it finds is release 18's to mend, and that image is the owner's to
order** (ordered the same night: *The follow-up*, below). Its replay run read-only on the reviewed tree
with the owner's original, on the public model as it asks: every line as the review
says — the two SHA-256, 1,679 bytes, the 19 cells, the 480 threshold cases, the nine
passes with and without the pulse, the coil 2.202° apart. **And each of the first
three run again with the owner's side file, which the review could not**: all four
findings are accepted. **Nothing in them is a reason to take the image out of the car
in this reading** — two sparks of a cylinder at most, at a load just under full, with
the knock control on every one of them; the owner decides. The way to have none of
the first two without a write is one request, `ecutune.py --load 0 --confirm --release
17` (the maps without the cylinders' four), on his word; not of the third (*The
follow-up*, below).

### A028.1 — The ignition reads a step earlier under the load's foot: **accepted**

*Checked*: by design the four bytes are written in one pass of four (`CYL_EVERY`), so
a byte is up to three passes old when the ignition reads it; what was not said, nor
held by any check, is what that does when the load leaves the cells' reach. On the
whole board with the side file (a scratch script on the gate's own engine,
`preflash.on_maps(own=True)`, the stop at `CYL_READ`): full throttle, then the load
let fall at eight moments of a pass 1.5 ms apart, every read of a slot's byte by the
ignition counted with the load it was made at. **At 4,600 rpm, to a load of 17: up to
three reads of a step earlier with A6 under 110, the last 32 ms behind the first read
under 110; to a load of 60, three reads over 26 ms. At 5,600 rpm two reads over
11 ms, or one.** Three reads are cylinders 1 and 4 between them: **two sparks of
cylinder 1 at 2.25° earlier and one or two of cylinder 4 at 1.5° earlier than the
image's maps say at that load**, once after each fall from full load; the review's
paired coil event (2.20°) is one of them. The main spark map is itself four steps earlier at a
load of 105 than at 140 at 4,600 rpm, and eight at 5,000, so the stale step stands on a
spark it was never tried on. The knock control reads every one of those sparks, and a
retard at 6 °CA still takes the bytes out in its own pass (the review's 480 cases;
the gate's `guarded`). The rise is the same lag the harmless way: the step comes up
to three passes late.
*Applied now*: `ecu/README.md`, *Release 17*, says the lag and its measure, and the
changelog's section; no code — the image is in the car. *For release 18*
(then `docs/proposals.md`'s C76): the bytes put to nought in the pass that finds the demand
gone, and a check of the gate on both edges of both fades at every moment of the
four passes, which is what the review asks for.

### A028.2 — A retard at the guard in those passes clears the bytes and does not seal the guard: **accepted**

*Checked*: read in the code at `ec23e3c` and at `main` (`ecu/m59tune.py`, `emit_cyl`,
`y_guard` and `y_judge`): the verdict reads whether a step earlier *is wanted now* —
bit 1 of F7, from the new demand — and the common step last given; under the cells'
reach nothing is wanted, so a retard at 6 °CA found there writes four noughts
(`y_out`) and leaves the guard standing, though the bytes it cleared still held a
step earlier. The replay's nine passes reproduce it: `fd01fe02` for two passes at a
load of 105, the pulse, noughts, `FELL` false, and the step back at the next whole
refresh at 140. The guard's contract (`ecu/README.md`, *Its guards*) is "once a
cylinder's knock retard reaches 6 °CA while spark is being added": in those passes it
was being added. The window is A028.1's, three passes after a fall, and the retard
has to cross 6 °CA inside it; where it crosses at full load the guard falls as it
should (the gate, 24 runs).
*Applied now*: the same two documents. *For release 18* (C76): the verdict taken on
the bytes as the pass found them as well — a step earlier still standing in any of
the four counts as one wanted —, and the gate's check with the pulse in each of the
stale passes; the case with no step earlier standing or wanted stays as it is.

### A028.3 — A retard held at the guard takes a pass over the gate's limit: **accepted**

*Checked* with the side file, the gate's own ramp (`preflash.in_time`) and the same
with one cylinder's retard held from before the settling (a scratch script; the
review's `period()` is the same thing on the public model):

| a pass, ms | original | release 16 | release 17 | the limit |
|---|---|---|---|---|
| 6,150 rpm, no retard | 11.23 | 11.91 (+0.68) | 12.01 (+0.78) | +0.80 |
| 6,150 rpm, a retard at 6 °CA | 11.20 | 11.89 (+0.69) | **12.20 (+1.00)** | +0.80 |
| 6,150 rpm, a retard at 15 °CA | 11.19 | 11.85 (+0.66) | **12.11 (+0.92)** | +0.80 |
| 5,250 rpm, no retard | 10.16 | 10.75 (+0.59) | 10.79 (+0.63) | +0.80 |
| 5,250 rpm, a retard at 6 °CA | 10.14 | 10.73 (+0.59) | **10.98 (+0.84)** | +0.80 |
| 5,250 rpm, a retard at 15 °CA | 10.16 | 10.71 (+0.56) | 10.94 (+0.79) | +0.80 |

The review's figure stands, and is larger on the private configuration (+1.00 for its
+0.94). The cause is as it reads it: `step` calls bank 9 in every pass that reads a
retard at the guard, **the guard fallen or not** — with it fallen the bytes are
nought and stay so, and the call does nothing but cost. Release 16, with its cells at
nought, is not touched. What the car has already carried: release 16 with the found
four kept ran its passes at 12.28 ms at 5,200 to 7,000 rpm through `154`
(`bursttime.py`), longer than any figure here.
The gate's ceiling is the project's own margin, and the gate did not hold this state
to it.
*Applied now*: the documents; **the gate is not changed in this commit** — a check
release 17 fails would only refuse an image that is already in the car, and the ways
back would each want their half hour again; it comes with the image it is to pass
(C76: no call at once after the guard has fallen, nor where no step earlier stands in
the bytes; the pass's time held with a retard at the guard, sustained and as a pulse,
on every slot).

### A028.4 — "Every moved cell stood on" said more than the gate found: **accepted**

*Checked*: the stored verdict's own words for the four parts of the main spark map —
11 of 12, 10 of 11, 10 of 16, 6 of 7: **37 of 46 stood on, nine "as near as the ECU
goes"**, each with the cell's share in what the maps gave. Of release 17's 19 new
cells four are among the nine, the whole column at a load of 180: shares 0.00 at
3,600 rpm, 0.05 at 3,800, 0.40 at 4,000 and 0.30 at 5,000 — the ECU's load does not
go there at the desk's full throttle. The other five are older cells (4,600 rpm at
180; 6,520 rpm at 110 to 140). The changelog's line was wrong, and so was the same
line of release 16's section (34 of 41 by its stored verdict).
*Applied*: both sections of `ecu/changelog.md` give the count and name the cells
read only beside; the bytes of every moved cell are held by the gate's first check,
the image against its recipe, as before. A share of 0.00 is no reading of that cell,
as the review says: 3,600 rpm at 180 is held by its byte alone.

### The follow-up (the audit's [`A028-response.md`](../audit/engine-health/A028-response.md) and [`A028-sets.py`](../audit/engine-health/A028-sets.py); answered 29/12/2026, with release 18)

**Accepted as it stands, its three open findings mended in release 18** (built, not
written: `plan.md`, *Release 18*; `ecu/README.md`, *Release 18*). Its comparison run
read-only on the tree it was made on: every figure as printed there — +0.638 and +0.629
ms with no retard, **+0.874 and +0.858 with 6 °CA held**, the four bytes at the end the
same.

**Both sets on the private configuration, as it asks** (the gate's own ramp and engine
with the owner's side file; a pass, ms over the original's own at the same speed and
retard):

| | release 17, set 1 | release 17, set 0 | release 18, set 1 | release 18, set 0 |
|---|---|---|---|---|
| 6,150 rpm, no retard | 0.779 | 0.792 | 0.759 | 0.716 |
| 6,150 rpm, 6 °CA held | **1.000** | **0.953** | 0.761 | 0.745 |
| 6,150 rpm, 15 °CA held | **0.922** | **0.965** | 0.789 | 0.702 |
| 5,250 rpm, no retard | 0.633 | 0.768 | 0.685 | 0.667 |
| 5,250 rpm, 6 °CA held | **0.838** | **0.865** | 0.656 | 0.695 |
| 5,250 rpm, 15 °CA held | 0.786 | **0.859** | 0.618 | 0.658 |

**Its point holds: set 0 is no way out of the overrun**, and the first answer above,
which offered `--load 0` as the way "to have none of it", was wrong in that part — it
takes the four steps away, and with them A028.1 and A028.2, not A028.3.

- **A028.1, the operand at ignition across the four phases, the interval before the
  next pass among them**: the gate's new check (`preflash.fallen`) reads every byte the
  ignition takes behind a fall of the load, sixteen moments through four passes and
  more, five loads, two speeds, each held to the ECU's load at that very read. Release
  17: 47 and 63 reads in 80 falls each more than a pass behind. Release 18: none.
  **The interval is not nothing, and is said**: a spark between the ECU's new load and
  our code of the same pass reads the byte of the pass before — 32 and 46 reads in the
  80 falls, 6.5 and 10.8 ms behind at the most, one or two of them under a load of 110.
  Closing that wants the spark's own hook to clear the bytes, and bank 8 has 9 bytes
  left; it is one spark on the way, the knock control reading it, and is left.
- **A028.2, the pulse at each phase and with no advance** (`preflash.pulsed`): a retard
  at 6 °CA for 40 ms, each slot, twelve moments from 8 ms before the fall to 40 behind
  it. Where a step earlier stood as it rose (42 of 48) the guard falls and is sealed;
  where none stood it stands; with the tuning at nought nothing but noughts is written
  and nothing falls. Release 17 fails it.
- **A028.3** (`preflash.in_time_held`): the table above is what the gate now asks, both
  sets, 6 and 15 °CA, both speeds.
- **A threshold already there as advance first becomes eligible**: the gate had this
  since its format 12 (`preflash.guarded`, "the retard there before the load": the four
  bytes nought before it, the plate opened at three moments, each cylinder — not one
  step earlier written, not one read, the guard fallen), and release 18 is held to it as
  release 16 and 17 were. The path is not shortened by the mend: with no step standing
  the routine is called in its pass of four, and it reads the four retards before it
  writes a byte.
- **What a project's threshold does not say**, as it closes: agreed — 0.8 ms is a
  margin of the gate's own, and no reset or lost frame has been traced to a long pass.

## A029 — Release 18 after the write (the audit's [`A029-R18.md`](../audit/engine-health/A029-R18.md), six findings; reviewed at `154af1e`; answered 29/12/2026)

All five of its scripts run read-only from the repository's root, `A029-drives.py` with `--history`, `A029-replay.py`
with `--timing`: every figure as the review prints it. **All six accepted.** None asks for an image or a request over CAN,
and none is made; *the owner's* decision of 29/12 (release 18 watched as flashed) stands, with what
A029.2 says of it written beside.

### A029.1 — D21 took degrees for steps: **accepted**

The error is mine and was in the answer given to *the owner* the same morning. `lab/pulls.py` keeps `own1` to `own4` in
crank degrees; the scratch script behind *Why 1 and 4 took more* printed them rounded, as if they were steps, so
+2.25 stood as +2 and +3.00 as +3. Read again from the captures with the degrees divided by 0.75: the three knocks of `154` and
the three of cylinder 4 on `151` are at **+4**, cylinder 1 at +2 and +3 on `150` to `153` 0 in 125.5 s and at +1 and +2 on
`156` to `160` 7 in 304.5 s — the review's figures, by my own grouping. "One time in fifty" falls with it, and so does "it began before
release 17's write": what is left is +4 clean on `153` and not on `154`, on one release and few seconds. **Not touched by it**: the
table by cylinder in the same section, which asks only whether a step stood, the fit there (its script divided by 0.75), and
the fits' z, which no factor on a column moves.
*Applied*: that bullet of D21 written anew with every step by capture; *the owner* told.

### A029.2 — The display's days assume an exposure nobody sees: **accepted**

The step goes by the engine speed and `A6` together, not by the pedal (the two bounds first given here, 3,400 rpm and `A6` 120, were
wrong as bounds of either alone: A030.1)
(`m59tune.cyl_step` on the image's set). "Works at full load alone, so a drive without full throttle runs none of it" was
wrong as written. Weighed over 15 drives as release 18's four would stand: 0 to 5 s a drive under the pull's floor on most,
14 s on `159`, 21 on `161`, 29 on `136`, 96 on `160`; the knocks there as the review has them. And the first 90 s of the night of 28–29/12
had no step earlier on 1 or 4 — so "the first pulls are cleaner" is of the maps before, and what it says of the new spark is open.
*Applied*: the plan's step 1 asks for a word on the revs and the pedal, not on full throttle alone; Part 2 says what the count can and cannot
say and names the one thing that would settle it, an ordinary drive captured, *the owner's* to want; D21 and `open.md` the same.

### A029.3 — A step earlier outlives a fall of the engine speed: **accepted; no image for it**

Reproduced as printed (18.3 ms between the two reads, 0.683° at the coil), and swept on the owner's desk with the side file: at each speed
where a step of the set ends under full load, one count down, and three down with the load a twentieth less, six moments of the pass. **One step at the
most, one or two reads, 24.6 ms at the most behind the first read that found the lower speed** (the clock: A030.2); five counts down at 4,000 and 3,700 rpm give none. The mend of
A028.1 was for a load that falls from full to nothing in a pass; an engine in gear does not change its speed so, and one step of 0.75° at
3,300 rpm is under where anything on file knocks.
*Applied*: `../proposals.md` C79, the bound written down and a check for the next image's gate; `ecu/README.md`, *Release 18*.

### A029.4 — Learn says learnt while the regulator still works: **accepted**

E14's own condition, met on the first drive: on `159` the regulator stood at −0.64 g/s in the first judged second and was borne out at
721.6 s, the digit at 2 throughout. `idleair.py` now takes the word a write of *this* image leaves (`m59img.own_air()`, by 0x6B2's
release) for not learnt until the regulator has stood ten seconds in the band, on that very word too; `158` reads not learnt to its end, `159`
learnt from 721.6 s, `155` to `157` as before. Tests: the four captures' cases, a word standing on `7800`
in the band, moved before it was borne out, the A/C on between, release 17 on the same word, the page of 400 ms.
*Applied* in the tool, the live page and their tests. **The converter's Learn still says 2** there: that part goes into
its 10.0 (`plan.md`, *The converter's 10.0*).

### A029.5 — Two limits, one of them missed: **accepted**

−2,755 counts is inside −1.6 to −1.0 g/s and 707 from `7800`, over the 512 foretold beside it. The limit of a step is an idle's, and the
drive had three. *Applied*: `plan.md`, *Release 18*, *Read*, and `evidence.md`: that part missed.

### A029.6 — One right record hides 54 wrong ones: **accepted**

Reproduced (54 of release 17's set, then one of 18's: GO). `firstlook.py` now holds every whole record of the stretch to the image's own and
says how many were not and between which seconds; the last one torn is NO GO as before, an earlier one is said. New test with the first, the
middle, the last and all but the last of another set. `155` and `158` GO on both halves.

### What the review says beside its findings

- **Five of release 17's 68 checks did not run on it**, the image being older than what they ask. Agreed: `preflash.py --verdict` names each
  such check now, for every image.
- **The held pass on unequal waits**: reproduced, 50 runs, 0.753 ms the most, none over 0.800. Weighed on equal waits from the gate's
  format 15 (29/12/2026; `../../ecu/README.md`, *The gate before a write*), on every cylinder's slot at 6,150 rpm.

## A030 — The A029 response read again (the audit's [`A030-R18.md`](../audit/engine-health/A030-R18.md), five findings; reviewed at `4d2d606`; answered 29/12/2026)

Its four scripts run read-only on the reviewed tree, `A030-speed.py` with the owner's original on the public desk: every figure as
printed. **All five accepted.** No image, no request over CAN; *the owner's* decision stands. `A030-replay.py` and `A030-idle.py` hold the
readers to what they did before this answer and fail on the mended ones, as A029's two do.

### A030.1 — No line of speed or load alone bounds the step: **accepted**

`m59tune.cyl_step` on release 18's four gives the table as the review has it, and at 3,400 rpm with `A6` 120 nothing: I had put the two ends of a
curve together as a corner. Weighed on `156` to `161` (`lab/pulls.py`'s rows): of 785 s with a step standing on cylinder 1 (792 on any: A031.2) 7.5 s lie under
3,400 rpm and 3 s under `A6` 120, without a knock — little, and still not nothing, and the plan used the corner to rule a drive out.
*Applied*: the table in D21; the plan asks for a word on 3,300 rpm under load at any pedal, says that word picks a drive and rules nothing out, and that
the time at the step without a capture is not known.

### A030.2 — Which clock the 25 ms are on: **accepted**

Mine started at the first ignition read that found the lower speed, at six moments of the pass: 24.6 ms. The review's by the same clock is
24.1 over sixteen (24.7, first given here for it, starts at the spark's hook as well: A031.3), and 26.1 from the first sight of `A4`. They agree; neither bounds anything. *Applied*: C79 and the
README say the clock, the moments and that it is what was found.

### A030.3 — One right status hides 136 of another release: **accepted**

Reproduced. `firstlook.py` holds the release in every whole 0x6B2 of the stretch, and says how many named another and when the first did. Tests: all but the
last, the last alone, one in the middle, all, none. `155` and `158` GO on both halves as before.

### A030.4 — A silence counted as evidence: **accepted**

Reproduced: two pages ten seconds apart confirmed the word. Behind more than 4 s without a page (ten of them at 400 ms) both of the rule's runs,
the ten seconds in the band and the minute under it, begin anew. On `92` to `161` there are 23 such silences in 278,000 pages at a standing idle, in 9 of 70
captures; one verdict moves, `148` learnt at 37.4 s for 30.6; `159` stays at 721.6 s. The converter counts pages it receives and not
seconds, so a hole there only lengthens its wait.

### A030.5 — Two checks not run and not named: **accepted**

Reproduced on releases 14 and 15. The words are now one list, and a test reads every early return of `preflash.py` against it, so a new one cannot
be left out; releases 14, 15, 16, 17 and 18 name 5 / 5 / 0 / 5 / 0. **A field of its own in the verdict since
format 15** (`run`, the same day; `nothing_for`), and the list of words is gone: a test reads that every early return gives it.

## A031 — The A030 response read again (the audit's [`A031-R18.md`](../audit/engine-health/A031-R18.md), three findings, all P3; reviewed at `15d6377`; answered 29/12/2026)

Its exposure, idle and speed scripts run read-only at `8da9964`, the last with the owner's original on the public desk: every figure as printed. **All three
accepted.** No image, no request over CAN.

### A031.1 — A touch of the pedal between two pages was not seen: **accepted**

Reproduced (705.65 s for 721.65 with one page gone). The idle now ends at the very frame that says so — the pedal over its rest, the car moving, the engine
stopped —, the verdict kept. **It was not only a lost page's**: on the 70 captures as recorded two verdicts move,
both on images whose page came every 360 ms or slower through the adapter's losses: `134` learnt at 1,500.7 s for 1,435.6, `144` at 780.9 for 763.6; `159` stays at 721.6.
Tests: a touch, a roll and a stop, each with no page lost, a short hole and a long one.

### A031.2 — Whose exposure the 785 s are: **accepted**

They are cylinder 1's (784.5); on any cylinder 792, the difference on `160`, where 1 stood at +1 and began later than 4. *Applied*: D21 names
both and gives the bands of the 792.

### A031.3 — Two clocks under one name: **accepted**

24.7 ms starts at the spark's hook or the ignition's read, whichever comes first; mine at the ignition's read alone, for which the public sweep gives
24.1 beside my 24.6. *Applied*: C79 says the three.

## A032 — The A031 response read again (the audit's [`A032-R18.md`](../audit/engine-health/A032-R18.md), two findings, both P3; reviewed at `f9c3575`; answered 29/12/2026)

Its idle, census, A/C and probe scripts run read-only at `1d2b48d`: every figure as printed. **Both accepted**; it closes A031's three. No image, no request over CAN.

### A032.1 — As many samples are not the same answer: **accepted**

Read again with `probecyl.py --windows 5`: 2 less 3 on `138` goes −9.8, −9.2, −11.1, −12.6, −13.5 through the stop's first 25 minutes (its last five −11.1: A033.1), 1 less 4 on `144` −12.0, −11.1, −8.6, −6.2,
−8.7, more than either's error of a window. My "says what the long one did" was wrong; what moves it — the trim's steps, the exhaust cooling, the oil — is not told apart.
*Applied*: F2 keeps the samples' count and says the same minutes on the same bytes; the short stops of 17 and 18 say what they are; the losses are sparse, not
none; `156` at the pairs' −6.5 (−6.4 was the ring's).

### A032.2 — The A/C on 0x6B1's page 1 with page 2 lost: **accepted**

Reproduced (30.02 s for 54.82). The idle in hand now ends at page 1 itself, the verdict kept. Images before release 10 alone: 0x6B6 has the bit and the
words on one page. Its script asserts the reader as it was and fails from here on, as A031's idle script did.

## A033 — The A032 response read again (the audit's [`A033-R18.md`](../audit/engine-health/A033-R18.md), one finding, P3; reviewed at `2dfad2a`; answered 29/12/2026)

Its two scripts run read-only at `60630f1`: every figure as printed. It closes A032's two. No image, no request over CAN.

### A033.1 — −13.5 is minutes 20–25 of `138`, not its last five: **accepted**

The stop runs 27.5 minutes and `--windows 5` prints no piece under half a window, so its last line ends at 25; the last five minutes read −11.1. *Applied*: F2 quotes
the audit's own better pair, −9.8 in minutes 0–5 and −12.6 in 15–20, both on 131 / 126 / 140 / 131. That a reading moves through a stop stands.

## A034 — R18 beyond idle (the audit's [`A034-R18.md`](../audit/engine-health/A034-R18.md), three findings, and its [studies](../audit/engine-health/A034-studies.md); reviewed at `6e66961`; answered 30/12/2026)

Its replay and desk scripts run read-only at `272f122` (`A034-replay.py --live`, `A034-desk.py ORIGINAL --maps-only`): every figure as printed.
**All three accepted.** The studies are no findings: what *the owner* took of them is in `lab/README.md` (*A relative compression on the overrun*,
*Every capture's own frames*) and `docs/proposals.md`. Release 19 is built on A034.3's subject, not written.

### A034.1 — The live page calls every rise of a retard a knock: **accepted**

`livepage.State` over `162` and `164` whole counts 0 / 2 / 6 / 0 and 0 / 9 / 1 / 0; `ecuframe.py --knocks` on the same captures 0 / 1 / 6 / 0 with one
value put back and 0 / 5 / 1 / 0 with four — cylinder 2's four on `164` are the 1.5° at 653.3, 705.5, 858.3 and 859.8 s, at part throttle. *Applied*: both
captions say rises; the drive's line and the tuning's now tell the rises apart by `ecuframe.knocks()`'s own rule a frame at a time
(`livepage.Knocks`: knocks, put back, pending for the rule's second, unjudged where no load was heard), the raw counts kept as they were for every
reader (`knocks_min`, `knocks_drive`) and the new ones beside them (`knock_kinds`, `knocks_new_min`). On `162` and `164` whole the live reading
gives the offline one to the count. Tests: a step that stands, one given back, the load coming over the gate, a size that is no step, two steps over
lost frames, a step on a held retard, a capture ending inside the second, no load heard, nothing counted twice. *Not done*: the trace of the ECU's
own decisions, which is an image's (`docs/proposals.md` C83).

### A034.2 — What the fuel counter can establish: **accepted**

The listing as the review reads it: `0404` into `CE26` at `0x0E851`–`0x0E868`, drained into `CE28` at `0x1941C`–`0x19483`, sent at `0x15BC7`; `048A` at
`0x02CFB` in the injector's interrupt alone. Run again on the project's emulator **with the owner's side file**, which the review's public run lacked:
the original and release 18 at a standing 800 rpm, the four factors held at 128, at 132 and at 129 / 131 / 132 / 132 — the pulses' sum 282,850 / 291,654 /
289,434 (release 18: 282,857 / 291,651 / 289,431), **the counter's rise 795 in all six**, twenty injections on every cylinder in every run (the
review's missing cylinder 4 command is the public desk's, not the code's); the load at 34: 322,264 and 921. *Applied*: `ecu/README.md`, *What 0x480's
counter counts* — the common command, the electrical pulse, the fuel delivered, kept apart; `evidence.md`'s line on the command; canfuel's
`fuel-check.md` says the same of the pump's difference. No figure of consumption is changed: the scale fitted to the pump holds whatever the counter
leaves out, and no second correction is put on it.

### A034.3 — A fold wants a comparison between the map's cells: **accepted**

Reproduced with the project's own lookup (`m59tune.fold_between()`): release 18 with the kept correction against the folded map — 256 of 256 cells
the same; at 3,000 to 6,200 rpm by 40 and loads of 110 to 150, 198 a step later, 2,883 the same, 240 a step earlier, none by two. *Applied*: the
function and its tests (nought at the cells, a step either way between them and never two, no correction no difference); release 19's notes give the
table, where the steps earlier lie (37 at 5,000 to 5,400 rpm) and the exposure the review counted on `162` and `164`. **The fold stays, at *the
owner's* word** (30/12/2026), with the residual written down beside it and a prediction for the pulls behind the write (`plan.md`, *Release 19*); the
set that would have carried the common rows to the step was the other way. The gate ran with `--changes maps` against release 18.
*Not done*: release 18 with the kept record run beside release 19 at the desk's coils between the cells — the comparison is the lookup's
arithmetic, which the gate's own reading of the maps rests on too; the drive behind the write is what reads it on the car.

## A035 — release 19, the third build (the audit's [`A035-R19.md`](../audit/engine-health/A035-R19.md), its [readers](../audit/engine-health/A035-readers.md) and its [follow-up](../audit/engine-health/A035-followup.md); reviewed at `4e25de9` and `654517c`; answered 30/12/2026)

Its scripts run read-only at `654517c`, `A035-limit.py` and `A035-reentry.py` at `4f9088b`: every figure as printed, on the public model.
Then `A035-counts.py`, `A035-image.py` and `A035-limit.py` with the owner's side file in force.
**All eleven accepted; the build `5588b504…a582` is held and is no image any more.** The digest in its place, never written either:
`7396aec8c4ac9746b6887a511041fb5e298db0e9f843e34c4ccac6bbf7ef5987`, 10,620 bytes from the original, through the gate at its format 18, 75 of 75.
Release 18 stays the image in the ECU and was run at format 18 again.

### A035.1 — Equal knock decisions, different retard: **accepted; explained, the image unchanged for it**

On the owner's desk, the third build: at 0 and 120 ms the four retards alike at all 498 ignitions and every spark matched (12 and 51 knocks);
**at 480 ms they part from ignition 199 on**, the decisions alike at all 1,161. So the difference is not the public model's alone, and where it
shows moves with the moment. **The first divergent state is the limit**, as the follow-up found: `D2B7` and `D2B8`, the four retards' mean and
eight steps, made by the original's own routine at `0x118E0`–`0x119B4` in the program's background, at 0.2 to 1.2 s from one to the next — written
at 2.666, 3.891 and 4.579 s in one run and at 3.796, 4.650 and 5.853 s in the other. A burst of knock that straddles a
write is clipped at eight steps in the one and goes to sixteen in the other. *Why the writes move*: the
background gets what the passes leave of the processor, and at full throttle over 5,000 rpm that is next to nothing; an instruction more in an
interrupt moves its round. **No instruction of ours writes the
limit, the step or a retard**, and on the new build, a few instructions elsewhere, the retards are alike at all three moments. Not accepted as a fault of the image, then, and nothing in it is changed for it. *What was wrong is the gate's
check*, which asked for retards the program does not promise and passed by the moment it was begun at. *Applied*, format 18: the level raised at
0, 0.12 and 0.48 s; the decision alike at every ignition to the run's end; the four retards of the next ignition alike wherever the four and every
state the limiting reads (`D2B2`, `D2B7`, `D2B8`, `D2BD`, `D2AE` and three flags) stood alike before it; the sparks both ways, up to where the
retards part, two lone late sparks of up to 1.6° a run let by where the same cylinder's next is in its place again. **Those are the original's
own**: of some 9,150 sparks at full throttle ten over 1° off in the original (to 1.30°) and ten on this build (to 1.21°); the farthest met in the
check, 1.44° or 48 µs, for which the build was refused at a first limit of 1.2°, had not one byte of ours run in the 0.3 ms about it.
*The two dwell patterns of the coil comparison* were run on the owner's desk on the new build (`A035-image.py --coils`, with
`--short`; a copy with the new digest, its check of the format 17 record left out): held 2.5 s, release 19 against release 18 with the kept record
stands within 0.05° at the six points with no residual, 0.63 to 0.77° earlier at 5,280 rpm and 0.74 to 0.87° later at 5,320 — his figures and the
grid's. Held 600 ms, 5,000 rpm at a load of 129 is 1.20 to 1.33° earlier, 4,600 at 147 0.32 to 0.39° earlier and 4,320 at 151 0.49 to 0.63° later,
all three gone with the longer stand: the slower loops' terms on their way, at other sizes and in one place the other way than on the public model.

### A035.2 — A repeated cut can reuse a partial segment: **accepted, and the image built anew**

Reproduced on the compiled routine: 256 passes away give the wait at 30 and +276 µs a segment at 19,365 µs, and 225 passes, the follow-up's, a
whole wait and the same +276. *Applied*: every pass that takes no stamps drops the partial — the cut not standing, the wait, the engine out of the
speeds, the pointer at the mark —, and with the cut away the cylinders' part of bank 9 (one pass in four, the bus alive or not) begins the wait
anew. The totals are kept. The first mend hung the second half on the filling of a page, and the auditor's replay, which fills none, still failed 6 of
144: a silent bus would have left it so. On this build `A035-reentry.py --require-fixed` gives **0 of 144** (18 on the third). *The gate*: the cut
again on the whole ECU, and the routine by itself 384 times — 30, 225, 255, 256, 257, 481, 512 and 768 passes, three rings, the cut away or the
engine out of the speeds, at eight places of a segment: 78 wrong on the third build, none on this one.

### A035.3 — Page 11 divides by a longer interval: **accepted**

Both streams as he has them. *Applied*: a cylinder's exposure is the judged ignitions between its own first and last page; the rate is printed
where all four have a stretch, else which came once or never. Tests: the four and the eight pages, the counters' wrap.

### A035.4 — A null cannot exclude a sealing loss: **accepted**

His four rows and the lab's own table say it. *Applied*: NO DIFFERENCE RESOLVED, with the size five errors would have shown and the speeds read
at; a positive names the two as unlike and says it does not say of what; `plan.md` no longer sends a null to the mixture and the burn, and asks a
second drive and a gauge or a leak-down test before a "3 less than 2" is called a seal.

### A035.5 — Every selector, and a retained camshaft reading: **accepted**

`firstlook.py` gave GO on a page 11 with one slot: it now wants all four slots and both pairs twice each, and gives NO GO on the counterexample.
The camshaft's place is printed for the engine turning and stopped apart, with the note that a repeating place may be a silent sensor.
Noughts on page 12 are said to be what the page sent; that `D600` takes a write is the first overrun's to show.

### A035.6 — The reader's gaps, wraps and thirds: **accepted**

*Applied*: a step between two pages is dropped where a pair's count could have turned (over 63, or more than the time at the highest speed heard
allows), and the dropped are counted aloud; the sign has to be kept strictly in each third, in both directions alike, here and in `lab/compress.py`.

### A035.7 — One set of margins per digest: **accepted**

The prose mixed three builds; it is written from this digest's record alone. **The spread**: the same point of one image begun at six moments of
the ECU's 10 ms reads up to 0.08 ms either side of its mean, 0.05 on the original — so a margin of 0.01 ms said nothing, either way. *Applied*, format
18: at full throttle and with a retard held each image is run at four moments and the means are compared, the spread kept in the record; **the limit
is not moved**. It was made after a refusal, which is said in `ecu/README.md`: the first mend above stood 0.04 ms over at one point in one run. On this
digest the nearest point is 5,250 rpm, full throttle, a retard held at 15.00 deg on cylinder 3, its own tuning: 10.86 ms of 10.92; the widest spread of one
point's runs 0.15 ms. Bank 9's code covers 644 bytes more than version 8's, for the 331 that was printed.

### A035.8 — A late decision delays the minute's expiry: **accepted**

*Applied*: the minute's queue is kept in the order the retards rose and expires by that time. Test: his C2 and C3.

### A035.9 — What the road filters can tell: **accepted**

His 0.5 s at +4 % follows from the gear's own bounds (4.5 %). *Applied*: every second at full throttle with the engine 4.5 to 15 % over a gear's
speed is counted before the selection and printed under the table — **0.8 s of 9,848 in 157 captures**, the shifts' own among them — and "no slip" is
said of the seconds a gear was read in. For the images: the seconds by gear stand beside every comparison, and two images with no gear in
common are not compared. *Not done*: the support by engine speed inside the band, which the one curve for all rows carries.

### A035.10 — Running before the capture left out of the cold: **accepted**

*Applied*: summed over every second the engine ran with the oil heard. The table read again: **7.9 h for 7.7, and 12.6 min under load as before**.
Test: ten minutes already running at 3,200 rpm and 30 °C.

### A035.11 — A shift across a gap, and the summary from the fit: **accepted**

*Applied*: a shift with more than 0.12 s between two frames about it is not graded, and the miss is read only off a sample before the lock;
his two masked cases come out ungraded, and the 57 shifts of `159` and `164` as they were. `dyno.py shift` says its last line shift by shift
from the band; on the captures it still says the lower gear pulls harder to 5,800 rpm.

## A036 — release 20, after its write (the audit's [`A036-R20.md`](../audit/engine-health/A036-R20.md): the [belt](../audit/engine-health/A036-belt.md), the [knocks' loudness](../audit/engine-health/A036-knock.md), the [two images on one drive](../audit/engine-health/A036-beside.md); reviewed at `850f945`; answered 31/12/2026)

Its three scripts run read-only at `173500f`: every figure as printed. Nothing in it asks for a new image, and none was
built; the image in the ECU is release 20 as written.

### A036.1 — A normal edge can accompany a fault record: **accepted**

Read in the code (`m59try.py`'s `belt`): a record stands until a look *that is judged* finds the edge home, page 11 is
the last edge's place without a time. So "P0016 beside 105 is the program's fault" does not follow. *Applied*: the code's words
say what the ECU saw, and the belt as the first thing to look at; `plan.md` reads record, its times, the edges of that
minute and whether the engine was at a judged speed apart, and says which picture would point at the program; Part 1's
step — engine off, the belt looked at — stands whatever the edge reads.

### A036.2 — The filing check misses the transmitted record: **accepted, and a wrong sentence found by it**

The entries' pointers, off the original and the image alike: `0x54` (P0321) keeps the supply and the coolant, `0x56`
(ours) **the engine speed and the load**. "The two cells it keeps as P0321's" was wrong; what it does keep serves better.
Class and lamp are P0321's as written. The reader names the cells by the entry, so it never told it wrong.
*Applied*: the check reads the bus. With the edge out, home again, and after the ignition off and on with the memory kept from
either, page 6's three parts are put together and held to our code, the side, present or sporadic, filed once, the engine speed
and load of the filing, and to the sixteen bytes in the memory; page 11 of the same second beside them — his seeded
picture, a sporadic P0016 beside 105 degCA, is one of the four, made by the ECU itself this time. Format 20.
**Release 20 is through the whole gate at format 20, 77 of 77** (31/12/2026, 4,331 s; the verdict of the very image written to the car, SHA-256
`816bfd38…`, in `ecu/preflash.json`): the record was read off the bus sixteen times, for both sides at the idle and at 2,600 rpm, present and
healed, before and after the ignition off and on with the RAM kept, each whole within 1.0 s, and the four readings of each alike.

**Round 1** ([`A036-R1-edge.md`](../audit/engine-health/A036-R1-edge.md)), **accepted**, all four of his ways past the check now tests:
the time the fault has been present is held to the memory *as the part was sent*, the count of the records in every header to the
records there, page 11 has to be of the parts' own round of pages, and one record's four readings have to be alike in who filed it, of which
kind, how often, with what cells and when. "Byte for byte" is withdrawn: bytes 3, 5 and 6 of a record never travel. Of his 120 single
bits none passes now.

*On the ECU itself* the stricter reading failed first, at 2,600 rpm with the edge home again: the page said eight records, the memory seven. The
check was wrong: a fault of the desk's own throttle body, which does not move (its entry `27`), is filed and taken back within one pass, and the memory was looked at ten
times a second; one before ours taken out moves ours too. It is looked at pass by pass now and the record followed; both are tests of their own (round 2's
A036.2.1), made with the memory and the frames as they came there.

### A036.3 — The tolerance depends on direction: **accepted**

His table is the window's arithmetic, and a count of 25 takes either side. Written so; the tooth is said to be general
knowledge. The window stays: a tooth is out from either place, and nothing the car has shown moves it 9°.

### A036.4 — Capture counts and the startup lamp: **accepted**

Counted again: 9,474 of 10,127 frames at 105 degCA from 500 to 6,000 rpm on `165` and `166`, 93.6 %; the 98 % had no selection
that gives it. On `167` the lamp is lit from the first 520 rpm for 2.4 s, the ECU's own test of it. Both corrected.

### A036.5 — A missing record can shift later rise times: **accepted**

Both of his streams as he has them. *Applied*: a knock lies in the stretch between the last page without it and the first page
whose count has it, and only a rise of its cylinder in that stretch, with the retard's own 40 ms about it, can be its. A rise is
given a knock only where every way of pairing them, in order, gives it the same; otherwise the knock has no time of its own, and the stretch is
printed. The count's advance, the records that came and those that never did are said, and a silence of the page over
which the count moved. The pairing was held to every possible one on 6,000 small random cases: none differs. **On `167`
all 39 records come, 13 with a time known for their own; the tool had given 19.** Two whole turns of the count, or a restart the count hides, it cannot tell, as he says.

**Round 1** ([`A036-R1-rise.md`](../audit/engine-health/A036-R1-rise.md)), **accepted**: a knock decided before the first page, or in a
silence, stands as one that may own a rise up to 0.1 s behind it, as many as there are such rises, and only what every number of them
gives alike is said; his two boundary cases give nobody the rise, and with the count at nought at the start there is no such knock. The same count with other
knocks under its numbers, or a count gone back, is a silence. Held to every possible pairing on 4,000 small random cases: none differs. `167`
stays at 13 of 39, `168` at its one.

*Round 2* has this as wording alone. It is not: `c7d4782` changes `heard_knocks()`, with his two boundary cases, the rise at 0.9 s that stays known, the
count at nought and both silences as `test_a_knock_not_known_of_competes_for_a_rise_behind_the_first_page`, and every possible pairing on 500 random captures of the page is now a test too
(`test_what_is_said_is_what_every_pairing_says`; it fails with the knocks before the first page taken out).

**Resumed at `33211fbe`** ([`A036-timing-check.md`](../audit/engine-health/A036-timing-check.md)), **accepted**: his replay run, both cases as he has them.
*Applied*, and a step further than asked: every record heard is kept with its number and compared, not the last page's alone; **a silence with the same count on both sides is bridged
only by a record known before it that comes again behind it the same in every byte**. Others under a known number put the new beginning in the silences since
it was last shown that nothing bridges; and where no number comes twice, nothing says it is the same count, so it is a silence too. His case gives 31 to 34, two lost between 0 and 0.52 s, the
silence 1.04 to 63.44 s, and nobody the levels behind it; his replay exits 0. Test: `test_a_silence_is_bridged_by_a_record_alone`, with a record contradicted a page late and two
silences of which one is bridged. `167` stays at 13 of 39, `168` at its one. What is left: a new beginning whose records are the old ones to the byte.

**A036.5a, round 4** ([`A036-timing-check.md`](../audit/engine-health/A036-timing-check.md)), **accepted**: his replay run, and it failed as he has it — 250, six
decisions, 0, and the silence behind it was passed over, because a count of nought was read as an empty one. *Applied* (`_begun_anew`): nought is empty only
while the count has not moved since its beginning and no record has been shown. Test, `test_a_count_turned_over_to_nought_is_a_count`: his case begun at each of the
256 counts, and at nought both turned over and at the start; an empty nought through a minute of silence is still none, and a record that comes behind it is.
On the reader before this it fails at 250. `A036-timing-check.py` ends with exit 0; `167`'s reading is the same to the byte.

**A036.5b, round 5** ([`A036-timing-sweep.py`](../audit/engine-health/A036-timing-sweep.py)), **accepted**: reproduced; mine, with the change above — the step back from 40 to 0 was counted as the new
beginning's own, so its empty nought was taken for a live one, a silence reported in it and a good rise withheld. *Applied*: a beginning starts empty unless its first page has a count or a record. The test
above holds it from each count 1 to 127 through two silences, and that a count which goes on from there has its silences again. Both of his replays end with exit 0; `167` is the same to the byte.

### A036.6 — Mixed groups mislabel a rise as a page time: **accepted, and the prose with it**

*Applied*: a run with a knock not known for its own is printed by its stretch, with how many rises lie in it and how many knocks are
known. **"In consecutive cycles" is withdrawn**: the retard is read every 40 ms, a cycle is some 50, and the four of `166` at 2,651 s
are 4 to 6 cycles for three steps, so not one a cycle; the others are one to three apart. What the argument rests on is kept: the level
within a fifth while the spark went 9° later, now on the four of 3,364.9 s alone, each with a rise of its own. That it is a sound, and the
exhaust's, stays *reasoned* wherever it is said. Cylinder 3's bursts are 8 and 14 within 1.2 s each, by the count.

**Round 1**, **accepted**: C87, `open.md` and S17 say *most likely* a sound, *reasoned*; the cycles between decisions are said to be an estimate
from the retard and the engine speed; the two bursts at the top are 1.25 s.

*Round 2*: nothing more is claimed than that the level stays while the spark goes later; what makes the noise no recording here can say, and the
documents say so. No evidence is to come for it until the exhaust's resonance is put right (`../proposals.md` C87).

**Resumed at `33211fbe`**, **accepted**: S17 in `open.md` no longer says "false knocks" nor "from cycle to cycle"; the argument stands on 31 / 32 / 31 / 34 alone, its four decisions each with a rise
of their own, wherever it is made (`open.md`, S17, D21 and its link in S5, the plan, C87, `ecu/README.md`), the cycles an estimate; of 33 / 32 / 33 it is said that no rise is known for its own. Resonance stays *reasoned*.

### A036.7 — Drive seeds do not vary burn scatter: **accepted; the scatter left out, on purpose**

Reproduced on the class itself: quiet, 0 of 100; let go, every one. The sentence was wrong: a draw is another start — the
meter's noise at the idle the drive begins from —, and from there the slow loops, the controller and the crank stand a little
elsewhere. *Applied*: said so; the burns with a scatter counted in every run; a rule B0, that the yardstick exists — the older
image's two runs have to differ in nine pieces of ten. *Not done*: the scatter switched on. The two images are to meet the same burns, and
no scatter fitted to a warm idle is worth much at 5,000 rpm; what a burn's own scatter would do is said to be not asked.

**Round 1**: agreed, B0 says that the runs differ and no more; written so.

### A036.8 — B3 switches from matched bins to a pooled mean on repeat: **accepted**

His +3° in both bins passed as nought: reproduced, now a test. *Applied*: `again` makes B3's own figure of each draw — the same
engine speeds, what was foretold left out, unrounded —, of every piece the band comes from for the three, the two images of a draw
against each other. Three answers: it stands, level, not told; **only level passes**, for the very band that was named; too few draws or burns
are not told. By this the kept answer for the second third fell: "it did not stand" was not "level".
*Running as this is written*, by the rule committed before it (`851e773`): the third of `166` no run had touched, then both others anew; the answer goes here.

**Round 4, the first of the three**: the third no run had touched (`1/3+2`, 47 pieces): **PASSED, B0 to B6**, his recount of it agreed with. Release 19's two runs differ in 47 pieces of 47, no
burn had a scatter; 144 bands, none named; cylinder 3's −1.32° for the −1.5° foretold, 279 burns in common. *And, not named, said here because all four are alike*: standing, at 400 to 800 rpm, the
new image's spark lies 1.5 to 1.9° earlier on each of the four, some two of its own errors. The two other thirds are being run by the same rule; **until they are told the release's summary
claims this third alone** (`../../lab/README.md`, `../../ecu/changelog.md`): the table of the first two is said to be the older rule's, whose second third stands in the ledger as NOT PASSED.

**The second of the three**, `1/3+1` by the present rule (47 pieces): **NOT PASSED, on B3 alone** — cylinder 2, driveline open at 2,400 to 2,800 rpm, −3.13°, 67 burns in common; the other three
cylinders lie the same way there, −1.3 to −2.6°. B0 (47 of 47), B1, B2, B4 to B6 hold; cylinder 3 −1.26° for −1.5°, 610 burns in common. The band is being asked again by its own weights on sixteen draws,
and `1/3` is being run. **Round 5, accepted**: the heading in `lab/README.md` no longer says that nothing moved but cylinder 3's spark, and the changelog leaves that band of cylinder 2's out as not settled.

**The third of the three**, `1/3` by the present rule (47 pieces): **PASSED, B0 to B6** — release 19's two runs differ in 47 of 47, no burn had a scatter, 148 bands and none named, cylinder 3 −1.33° for
−1.5° on 404 burns in common. So all three thirds now stand by the present rule: two passed, `1/3+1` did not. The band it fell on, cylinder 2 with the driveline open at 2,400 to 2,800 rpm, reads +0.47° here (its error 0.57°, 147 burns) and −0.96° (0.43°, 111 burns) in
`1/3+2`, against −3.13° (0.73°, 67 burns) where it was named.
The spark standing at 400 to 800 rpm, 1.5 to 1.9° earlier on all four in `1/3+2`, does not come back in either other third: −0.24 to 0.00° in `1/3`, −0.22 to −0.06° in `1/3+1`. **Round 6, accepted**: the table in `lab/README.md` is now the present rule's,
a column a third, with the burns in common; what the older rule said of two of them stands below it as history, its verdicts withdrawn; the changelog says two passed and one did not, and that the drive as a
whole is not said to have passed. *Still running*: the sixteen draws of that band by its own weights, four at a time and each four kept, the answer read at sixteen alone.

**Round 7, accepted, all three of the wordings** (his `A036-first-third.py` run, exit 0; A036.7 closed by him). A rule that holds is not a difference that is nought: the changelog now has the load, the controller
and the spark within the rule of release 19's and not the same, with the standing idle's 1.5 to 1.9° of `1/3+2` named beside the band; `lab/README.md` says that B3's one band is the only rule that fell, what the other three
cylinders do in it, and that standing idle. W2, the drive's own rule beside the car, was said of the whole and is not so: read out of the ledger it holds for neither image in `1/3` (4.228, 4.217) and `1/3+1` (4.154, 4.160), and
for both in `1/3+2`; it is now told by third and apart from B0 to B6, and corrected in release 19's paragraph of the changelog too. "On other burns" is "on another start"; 141 pieces, not the whole capture.

**Round 8, accepted**: the three small ones too — `again`'s eight draws by default in the README's list, "from another start" in `tell`'s docstring, "within `drive.py`'s rules" in release 19's paragraph. 

**The sixteen draws, the last of A036.8**: `again` on `1/3+1`'s band by its own weights (14, 15, 14, 13, 11 on 2,400 to 2,720 rpm), 15 pieces, 60 to 72 burns in common a draw and every engine speed in all sixteen:
**−0.46 ± 0.21°, NOT TOLD** (his `A036-named-repeat.py --expect-draws 16`: −0.4597, 0.2120, the same answer; on the way it read −0.30, −0.54 and −0.50° at four, eight and twelve, none of them an answer). Two errors either side it reaches
from 0.04 to 0.88°: under the rule's 0.4° at one end, over it at the other. So `1/3+1` stays NOT PASSED, and with it the drive as a whole. *Said of it, and no more*: the −3.13° it was named by does not come back; a few tenths of
a degree in the moment of a shift, no torque on the wheels, are not ruled out. *Not done*: more draws until it passes — the number was fixed before the first of them. Release 20 moves nothing of cylinder 2's; that is no evidence here, only
why nothing is asked of the car for it. The desk's shift is also where the learnt engine is furthest from the car's (4 to 7° of spark, `drive.py`), and its knock sensors are fed one quiet level, so no knock is in it. `../../lab/README.md`, `../../ecu/changelog.md`.
**Round 10 (on `0190edc`): A036 closed by the auditor**, every ID; the comparison itself not passed, as written here. Its one precision accepted: level is *at or under* 0.4° (`lab/README.md`).

#### A036.8a — Removing the third run changes the weights (round 1, [`A036-R1-pairs.md`](../audit/engine-health/A036-R1-pairs.md)): **accepted**

Reproduced on his own traces, +2° named and 0° on the repeat. *Applied*: a named band keeps what each engine speed weighed, and the repeat is
that same contrast: each speed's mean difference over the draws that have it, by the named weights, its error by each draw left out in turn; a speed
in fewer than eight draws leaves it untold, one the band was not named by weighs nothing. His case is a test and stands at +2.0. A record without the
weights is refused as the older ones are. The comparison running as this is written is told by this rule: what its runs gave is kept, only the telling is new.

#### A036.8b, A036.8c — Two saved records the new rule tripped over (round 1, [`A036-R1-records.md`](../audit/engine-health/A036-R1-records.md)): **accepted**

Both as he has them, his replay run. *Applied*: a record whose bands were named by the older rule is refused before anything is run, with
what to do (`run` it anew, then `again`); an answer without a figure is shown as that, with its draws and burns in common. Tests: from
the draws through the file to `show`, at nine and ten burns, and the older shape refused. The older rule's answer is shown as such.

#### A036.8b.1, A036.8c.1 — The replay `A036-R1-records.py` expects the old failures (round 2): **accepted as a fact; the change is the auditor's**

It does stop at the refusal it was written before. The file stands in `docs/audit/`, which is the auditor's alone and never edited from here. The
two new behaviours are held on this side by `lab/test_beside.py`: `test_a_band_named_by_the_older_rule_is_refused` and `test_an_answer_without_a_figure_is_shown`.

### A036.9 — One shared candidate burn can satisfy B6: **accepted**

Both of his cases reproduced, now tests. *Applied*: each 80 rpm is weighed by the fewest burns any of the three runs has there, and fifty in
common are wanted, for B3 and B6; each run's burns before the matching and speed by speed are kept for every band.
That the labels are the desk's 10 ms rows and not what the program decided by is said in the rule; not changed.

## A037 — release 21, before its write (the audit's [`A037-R21.md`](../audit/engine-health/A037-R21.md): the [knock](../audit/engine-health/A037-knock.md), the [pace](../audit/engine-health/A037-pace.md), the [tools and the gate](../audit/engine-health/A037-release.md); reviewed at `d569179`; answered 1/1/2027)

Its three scripts run read-only at `d569179` in a tree of its own: exit 0, every counterexample as he has it. **The image was built anew on A037.1a**, under the same
number, for it had been in no car, and with a fault of ours found beside the audit (*Not in the review*, below): SHA-256 `44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0` for
`811ec009…d6a6`, through the whole gate again, 83 of 83 (80 of 80 before round 1's checks).

### A037.1a — The full-throttle exception, and the shared retard table: **accepted; the exception mended in the image, the shared row kept on the owner's word**

**The flag.** Right, and against what the owner had asked for (not at full throttle). The full-load flag waits up to ten seconds of a floored pedal under 4,200 rpm
in a start's first hundred seconds, and the notes said so beside "full throttle is as it was". *Applied*: the hook asks the plate itself, `B9` under 120
counts (52°; the car's sounds stood at 34 to 112, the flag's curve is 149 to 161), in place of `88` bit 0 (`m59try.HUM_PLATE`, `hum_limit`; code 11 frozen anew). At
the desk, `A4`, plate and flag kept with each row (`preflash.json`, `evidence`): **full throttle just started, the flag down in every decision, every level of cylinder 2's within the quarter is
decided, at 2,500 and at 3,030 rpm**, as with the start behind it; at half throttle none.

**The table.** Right too: two bytes of a row for all four cylinders, no pedal in it. That is kept as it is: the owner was told in so many words that the 6° hold for
every cylinder and at full throttle, and took it (1/1/2027). What he had asked to leave alone at full throttle is the threshold. What speaks for it: `120`–`168` have no knock of 1, 3 or 4 at 2,000
to 3,000 rpm; the table's column for two and more knocking together is the factory's. What speaks against: a real knock of one cylinder there, at full throttle, gets 6° and no more. The
documents said it of cylinder 2's rows alone and now say it of any cylinder at any pedal. **Paired**, one cylinder alone over its limit at full throttle, 1 / 2 / 3 / 4 in turn, held at the most:

| at full throttle | release 20 | release 21 |
|---|---|---|
| 2,200 rpm | 11.25 / 11.25 / 11.25 / 11.25° | 5.25 / 5.25 / 5.25 / 5.25° |
| 2,700 rpm | 13.5 / 13.5 / 13.5 / 13.5° | 5.25 / 5.25 / 5.25 / 5.25° |
| 3,030 rpm | 13.5 / 13.5 / 13.5 / 13.5° | 13.5 / 13.5 / 13.5 / 13.5° |

The same to the step just behind a start and with a hundred seconds and more behind it (`CD56` held at 1,100), the other three at nought at every decision (`room`, a pair of images run side by side).

**3,000 rpm**: `A4` = 75 (3,000 to 3,039 rpm) is in the quarter and has the table's own row at 3,000, the factory's 14; the 6 ends under it, for the lower row holds between two. Not changed: at
part throttle a level there wants the quarter as at 2,500, and one that passes it gets the factory's room.

*Agreed besides*: a quiet counter does not tell a resonance from a knock. The plan says what it costs if it is one, and nothing in it reads the silence as a proof.

### A037.1b — The two checks pass without the coverage they state: **accepted**

Both of his made-up controls pass the old checks. *Applied* (`preflash.py`): every decision is caught where it is made, at the hook and behind it, with the slot, the level, both limits, `A4`, the plate, the flag and the four retards
(`sounded()`); `room` sounds each of the four strokes in turn and wants exactly one slot for each, all four in the end, its retard at the
image's byte and the other three at nought at every decision; `hum` judges each slot for itself and wants three levels within the quarter, and some under and over, of each in every row — cylinder 2's silence counts only with those three heard. The counts
are kept in the verdict. His two controls are tests (`test_a_check_of_the_knock_wants_every_slot`). Whether the first run had been short: of the four, no — but at 2,500 rpm the first of the new runs had only two levels within the quarter in one slot, so the sound
is led up and down for 6.5 s, not 4.

### A037.1c — The release notes: **accepted**

A level over the outright limit (`D296`) counts as ever, and the notes say so now. The decision's block is 175 bytes in the image as built anew, 124 in code 10: 51 longer; the 45 was wrong.

### A037.2a — Which releases decide: **accepted**

*Applied*: `liftscan.py` prints the plan's own releases first — 3rd and 4th, 2,000 to 2,800 rpm, a light pedal, held 1.5 s and more —, with their number a gear at each pace, and says that the pace is judged
on them; every release at a light pedal stays in a line of its own, "for the record". `plan.md` Part 2 says the same. His control is a test: ×0.95 on the judged line whatever 5th does.

### A037.2b — A road speed and a brake that were not heard: **accepted**

*Applied*: a release is read only where 0x1A0 came without a gap over 0.12 s from before it to 1.5 s and the speed's own lag behind it, and out to the edges of that; else it is left out. His masked stretch leaves the release out (a test).
On the 53 captures `116`–`168` the releases compared are the same ones after it: 71 / 32 / 66 at a light pedal in 3rd / 4th / 5th, 95 ± 4 / 91 ± 6 / 90 ± 3 rpm, 146 into the clutch, 689 upshifts.

### A037.2c — A stale pace, and the steps 3 to 7: **accepted**

*Applied*: a pace stands at a moment only where the whole record before it and the whole one behind it say the same step, each within four seconds (they come twice a second); a gap, a change between the two or a step over 2 is "not known" and in no comparison. The same
for the upshifts.

### A037.2d — The report can abort: **accepted**

*Applied*: no deceleration, no half of it; a gear whose kick is nought or has no scatter on both sides is left out of the ratio, and the line says what is wanted. Tests for both.

### A037.3a — "pace" on release 20: **accepted**

Reproduced: exit 0 on release 20 with cylinder 1's fuel a step up. *Applied*: an expected cell whose name is not the heard release's own is NOT AS EXPECTED, by name; one that is the same in both goes on without `--release`. Every line of the
plan carries `--release 21` as it is.

### A037.3b — An answer of another release: **accepted**

*Applied*: `verdict()` wants the release that was asked; another one is "odd", read the capture.

### A037.3c — The live page across two images: **accepted**

*Applied*: a whole 0x6B2 that names another release drops the tuning's record, its first half and page 9's own four; the page shows what the new image says, once it has. Until page 9 comes, the four of that release's recipe. A test turns 21 into 20.

### A037.3d — The ignition's read, by slot: **accepted**

*Applied*, before the gate was run again: `read_as()` wants every slot read, and each its own byte and no other (`preflash.py`, `top`); his [2, 0, 0, 0] for [0, 2, 0, 0] and a slot not read are tests. On the image all 16 points
hold by it.

### Not in the review — the fuel's cut at the pace of 2 came later than was said (found here while answering A037.2)

The cut's count runs from the load's fall to 22 (release 9), and the load falls with the air the dashpot lets go. The gate's `dashpot` let the load fall at once with the pedal, so its 1.57 s was no figure
of the car's: on 97 recorded releases the load is at 22 only 0.4 s behind the pedal, the pace of 2 makes that some 0.8, and with the factory's wait the cut came to 1.98 s in 3rd at the median, over the owner's
2 s in 12 of 91. *Applied*: the wait in 2nd, 3rd and 4th is 5th's 0.8 s (`m59img.cut_wait_cells`), six bytes; the gate's load goes with the dashpot's cell (`LET_GO`), in four gears, and refuses the build before at 2.13 s; the
latest now 1.73. At the pace of 0 the cut is 0.2 to 0.4 s sooner than release 20's in those gears: the owner is told. `ecu/README.md`, *The dashpot's pace over CAN*.

### A037, round 1 (the audit's [`r21/round-1.md`](../audit/engine-health/r21/round-1.md), on `2b594a8`; answered 1/1/2027)

His four scripts run in a tree of its own at that commit: exit 0, each observation as he has it. He closed .2b, .2d and .3a to .3c. The image is not touched by any of what follows.

- **A037.1a, the paired conditions: accepted.** `room` now runs the image **and the one before it**, each at both ages of the start, each cylinder in turn, at each of its four engine speeds (`preflash.py`, `alone`, `AGES`), and the
  verdict keeps by cylinder the most it was held back, the knocks decided, `A4`, the plate and the flag at those decisions.
- **A037.1b, one decision a stroke, and who the right responder is: accepted.** Both of his mappings passed, right. *Applied*: **the original says which slot a stroke is** — its own program, run first under the same sound, holds exactly one back for
  each stroke, and the four are a permutation or the check stops; the image has to answer on that slot and no other, with eight knocks and more in the second and a half. His swapped and his single decision are tests, seven knocks too.
- **A037.1c, the registry's words: accepted**, the outright level's exception put in (`ecu/tel_releases.json`).
- **A037.2a, one gear alone: accepted.** Both are wanted: three releases in 3rd and three in 4th at each pace, else "not enough yet" (`ratio(…, PLAN_GEARS)`); the plan says the same. His 2 / 3 against 3 / 3 is a test.
- **A037.2c, a stretch of damaged records bridged: meant, and now said.** The ECU takes a step only with the car standing, so none comes and goes in a drive between two whole records that say the same; on `168`, release 20, the
  whole ones were up to 5.2 s apart. The bound is four seconds a side, tested on both sides of it, his case (3.72 and 3.56 s) inside; what it means stands at `FRESH_S`.
- **A037.3d, the gate's own record**: the verdict now stored, 83 of 83 on `44c4f586…` with release 20 (`816bfd38…`) before it, has `top` with every slot's own read, and the held-back check's evidence.
- **A037.3e, the build's commit: accepted**, a slip of mine: the entry kept the first build's. `236b0bcb…` has the recipe and the frozen code that make `44c4f586…`.
- **The fuel's cut** (his `fuel.py`): accepted, both remarks. The plan sets the three paces against each other on this image and never against release 20's drives, the wait being another at 0 too; the releases are asked for at two seconds and a little over; and
  `liftscan.py` says beside the median the latest cut and how many were let go under 2.2 s without one, which say nothing. The desk's times for the rebuilt image are in the verdict's words (`the dashpot's pace at a release`).

### A037, round 2 (the audit's [`r21/round-2.md`](../audit/engine-health/r21/round-2.md), on `49efcd2`; answered 1/1/2027)

Everything but one is closed by him; his `pace2.py` reproduced, exit 0. Neither the image nor the gate is touched.

- **A037.2e, a bound that hung on where in the capture a release lay: accepted.** 8.03 less 6.53 is 1.4999999999999991 s in floats, so the same 1.5 s on the pedal counted at 5 s and not at 6.53 s. *Applied*: every span the reader holds to a
  bound goes through `liftscan.span()`, to the millisecond the capture's clock has — his three (the plan's 1.5 s, the cut's 2.2 s, the records' 4 s a side) and the reader's others with them (the pedal open before, the frames' gaps, the
  window's two ends). *Tested* at seven origins, both sides of each bound, a record at 4.001 s on either side refused, and 1,499 / 1,500 / 1,501 and 2,199 / 2,200 / 2,201 ms at every seventh millisecond from 1 to 9 s; the test fails on the code before.
  His script with the wanted answers in its table passes whole. `164`, `167` and `168` read word for word as before.

**Round 3 (on `fd49f8f`): A037 closed by the auditor**, every ID ([`r21/round-3.md`](../audit/engine-health/r21/round-3.md)); no approval of a write, as he says himself: that is the owner's.
