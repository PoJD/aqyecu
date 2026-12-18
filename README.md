# aqyecu

One car's engine and its ECU: a VW New Beetle with the 2.0 AQY (85 kW) and a
Bosch Motronic M5.9.2.

- `docs/engine-health/` — the idle investigation: symptoms, hypotheses,
  the plan, the diary, the service book, the VCDS blocks used.
- `ecu/` — tools that read, change and flash the ECU's image. No image is
  ever committed.
- `tools/` — recording a drive (CAN bus, VCDS) and reading it.
- `test/fixtures/` — the recordings.
- `docs/audit/` — an independent auditor's reviews of the investigation.
- `docs/proposals.md` — what could be done next, in one list: on the car,
  in the ECU, in the tools, in the converter and on its board.

The converter firmware that shows consumption, torque and the idle figures on
the dashboard display is the sibling repository
[canfuel](https://github.com/PoJD/canfuel), which this repository was split
out of on 17/12/2026. The tools the two share (the capture parser, the idle
grade, the recorder …) live only there: clone it beside this one
(`../canfuel`), as `tools/sibling.py` expects.

Licensed under the Apache License 2.0 (`LICENSE`).
