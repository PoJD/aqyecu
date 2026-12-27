# Working findings

Provisional IDs only. An empty register does not establish safety.

- [P01.1](../results/P01.json) · info · Capture 114 contains a second status window after the return to B.
- [I01.1](../results/I01.json) · medium · Equalizing mean ECU roughness can redistribute weak strokes without improving independent idle measures.
- [S02.1](../results/S02.json) · low · The registry bundled with the R6 build still points to a revision without R6. The published registry fixes the pointer.
- [S03.1](../results/S03.json) · medium · The reported 0.63 s status gap fits recording 114's running metric but understates the evening maximum.
- [D01.1](../results/D01.json) · low · framecheck elapsed time falls behind the Z1 decoder by 1 ms per wrap.
- [D01.2](../results/D01.json) · info · Some counter skips imply more nominal burst periods than the recorded interval supports.
- [D02.1](../results/D02.json) · medium · Seven of eight registered stops have incomplete 15-minute high-rpm histories.
- [D02.2](../results/D02.json) · low · The registration check would flag nine correctly omitted zero-cut entries as missing.
- [D02.3](../results/D02.json) · info · The first warm bin can precede the first observed trim status.
- [D03.1](../results/D03.json) · medium · Positive weighted 014.3 steps undercount observed C3 increments in 113 if substituted for the cylinder cells.
- [C01.1](../results/C01.json) · medium · Five of six stop labels rely on a post-capture eligibility change.
- [C01.2](../results/C01.json) · medium · The return to B does not reproduce the first B thermal and adaptation history.
- [C01.3](../results/C01.json) · low · The session commit transposes the last two F entries relative to status.
- [C02.1](../results/C02.json) · medium · For 110 C1, both the work and weak-rate differences reverse sign with the B reference.
- [C03.1](../results/C03.json) · medium · First B exceeds the ten-minute stability limit under C01's reconstructed page 2 check.
- [C03.2](../results/C03.json) · medium · C14's 014 concentrations support a set association but do not isolate an own-byte effect.
- [R01.1](../results/R01.json) · medium · The reported absence of missing status is supported only under a bounded in-file loss definition.
- [R02.1](../results/R02.json) · medium · The live page counts an initial open-loop interval toward trim progress in 108.
- [R03.1](../results/R03.json) · medium · The apparent fixed-B comparison across three releases depends on thermal tolerance and stop age.
- [E02.1](../results/E02.json) · medium · A single working-sum error can produce a retained step with a valid status and legal factors.
- [E02.2](../results/E02.json) · low · A floating replay can both add and miss a step near the firmware dead band.
- [E03.1](../results/E03.json) · medium · Fresh paired pages can assign cylinders 4 and 2 to the wrong side of both window boundaries.
- [E03.2](../results/E03.json) · low · An unchanged four can leave a previous session's partial progress in the live estimator.
- [E06.1](../results/E06.json) · medium · A constant learned sum does not establish unchanged fuel at the lambda loop as implied by cylfuel.py:828–836.
- [E07.1](../results/E07.json) · medium · The full-throttle line's label implies the air omission applies only below 5000 rpm. It omits air everywhere.
- [E07.2](../results/E07.json) · medium · The hot-air observation does not establish the knock-rate target across loads or sustained heat.
- [E08.1](../results/E08.json) · medium · A short change of factors can pass the whole-stop calibration check.
- [E09.1](../results/E09.json) · medium · Conflicting cancellation and success text can yield success.
- [E09.2](../results/E09.json) · low · The internal tool log alone may leave the watcher waiting after completion.
- [X01.1](../results/X01.json) · medium · Learn can still indicate trim after the 500 ms status limit.
- [X01.2](../results/X01.json) · medium · The converter can reissue cached air, fault and probe values without fresh source pages.
- [X02.1](../results/X02.json) · medium · The gesture gate can use expired status and lacks independent engine and brake freshness checks.
- [X03.1](../results/X03.json) · low · Two-decimal unknown adaptations can survive manual logger entry.
- [X05.1](../results/X05.json) · medium · An invalid or stale reply can produce a definite negative verdict or interrupt reporting.
- [X05.2](../results/X05.json) · medium · An agreed fault count does not establish a complete record of the evidence subject to loss.
