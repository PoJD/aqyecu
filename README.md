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

The converter firmware that shows consumption, torque and the idle figures on
the dashboard display is the sibling repository
[canfuel](https://github.com/PoJD/canfuel), which this repository was split
out of on 17/12/2026; paths such as `docs/firmware/…` and `src/…` mentioned
here are canfuel's.

Licensed under the Apache License 2.0 (`LICENSE`).
