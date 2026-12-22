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
- [R01.1](../results/R01.json) · medium · The reported absence of missing status is supported only under a bounded in-file loss definition.
