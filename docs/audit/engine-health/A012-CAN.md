# A012 · Four fuel factors before the first crank

**Design for review · 20 December 2026 · AQY, 06A 906 018 EJ, 1037352075.** The current `cyl2860-adv8-swing6-throttle-gate-wot4-tel4` image cannot accept these settings. The proposed feature needs one firmware change. There is no ECU patch or sender in this review.

The owner wants to change four numbers without another flash and see exactly what the ECU will use before starting. The WOT spark maps remain flash-only. All wire values, logs and UI labels below use cylinder **1, 2, 3, 4**, in that order.

## 1. User-visible behavior

1. With ignition on, before any crank, the ECU periodically reports the **selected idle calibration**. On a fresh boot it reads **130 / 128 / 136 / 134**, sourced from the image. No command is needed to read it.
2. With local calibration access enabled, the operator can send all four bytes together in one request. The ECU checks the entire request, then publishes the selected tuple from its active storage. The host shows requested and confirmed values separately. It declares success only after matching readback.
3. At the first start request or evidence of rotation, the ECU locks the selection. It uses that selection for the rest of the ignition cycle. A stall, restart or return to idle cannot unlock it. A return to the stopped loop after a stall must not restart periodic status or accept another write.
4. A genuine new key cycle or ECU reset returns to the image values. No EEPROM or flash write. The tool never automatically reapplies a previous trial. A reset invalidates that trial for analysis.
5. The existing diagnostic clear works independently. Neither operation invokes the other. The pedal gesture stays dedicated to the diagnostic clear. A clear can reset adaptations, so a recorded clear splits the experiment.

**Displayed quantity.** These are the four low-row factors. The instantaneous multipliers can be 128 with the engine stopped or the factory enable condition false. A pre-start read of the four output cells would therefore report the wrong thing.

## 2. Scope in the image

| Item | Contract |
|---|---|
| Baseline | [aqyecu 9c0291c](https://github.com/PoJD/aqyecu/tree/9c0291c72e6c0582963569c6e8b80cdaefce192d), [canfuel f520c7d](https://github.com/PoJD/canfuel/tree/f520c7daf37495544081db158c31b5ce4691d23a) |
| Row definition | `ecu/cylfuel.py`, `IDLE_ROWS` and `compose`. Replace all eight load columns of the 800 and 1,000 rpm rows for each cylinder. The 1,480 rpm row and every row above it stay as in the flashed image. |
| Encoding | Unsigned byte in units of 1/128. One count is 0.78125 percentage points of the nominal factor. Neither the byte nor a normalized share measures that cylinder's lambda. |
| Order | The engine stores 1, 3, 4, 2. Convert once at the boundary. For external `[a,b,c,d]` write internal `[a,c,d,b]`. Read internal `[i,j,k,l]` back as `[i,l,j,k]`. |
| State | A separate volatile selection, initialized from the current image. `m59img.CYL_FUEL_CELLS` is rewritten on each lookup. It cannot hold the selection. |
| Compatibility | At build time require the expected axes and both low rows flat and identical for each cylinder. A later nonflat image must disable this feature or define a new format. |

**Scope decision for the owner.** Matching the existing recipe changes the low rows at *every load*, with interpolation above 1,000 rpm. It includes low-speed driving whenever the original enable condition holds. A modification gated by standing idle alone would produce a different calibration. No new throttle, speed or lambda threshold is implied.

### Exact reference for the lookup

Preserve the original enable path, including its neutral output and all register, stack and timing contracts. In the enabled path let `x` be the ECU speed byte in 40 rpm units and `y` the actual load byte A6. For each cylinder let `b` be its selected low-row byte.

- For `x <= 25` return `b`.
- For `26 <= x <= 36` interpolate the unchanged 1,480 rpm row at `y` in 1/256 units, including endpoint clamping and truncation toward the left cell. Call that intermediate result `u`. Compute `v = 256*b`, `q = abs(u-v)*(x-25) // 12`. Return `(v+q)//256` when `u >= v`, otherwise `(v-q)//256`. Use sufficiently wide intermediate arithmetic.
- For `x >= 37` use the current image's ordinary lookup unchanged. Take the unmodified path for an absent or invalid override.

The simplest acceptance oracle is a copy of the four maps with only their first two rows replaced. Compare against `cylfuel.at` for every input pair. Do not round the 1,480 rpm row to a byte before blending. Do not add a delta after a rounded lookup. The baseline at 1,040 rpm and A6 = 30 is **129 / 128 / 135 / 133** in physical order.

The attached replay checks the formula against materialized maps for the current tuple and one asymmetric test permutation, across all 65,536 inputs and all four cylinders. **524,288 scalar equalities**. This proves the host formula for those tuples. It leaves target assembly, timing, RAM and access control unverified.

## 3. Proposed transport for an isolated bench

Use two distinct standard 11-bit identifiers, DLC 8, data frames only. **0x6C0 request and 0x6C8 status are provisional**. They preserve the project's low-three-bits-zero convention for new objects. Check the original object table, masks, support for an additional RX and TX object, the converter and an unfiltered trace before assigning either ID. The retained fixtures are filtered and cannot establish availability. There is no requirement that a clear frame precede a write.

| Byte | Request | Status |
|---|---|---|
| 0 | High nibble 1 for version 1. Low nibble 1 selects four values, 2 restores the image. | High nibble 1. Low bits are flags, bit 0 override active, bit 1 writable, bit 2 locked, bit 3 last request rejected. |
| 1 | Copy the current session tag from status. | ECU session tag, stable in this pre-start window. |
| 2–5 | C1, C2, C3, C4. RESTORE requires all four zero. | Selected C1, C2, C3, C4 read from the active source, even on rejection. |
| 6 | Next sequence, 1 through 255. No wrap within the session. | Last accepted sequence, starting at zero. |
| 7 | CRC-8 over bytes 0–6. | Same calculation over status bytes 0–6. |

CRC-8/SMBUS here uses polynomial `0x07`, initial value 0, no reflection, final XOR 0. The ASCII check string `123456789` gives `0xF4`. The tag and sequence aid correlation. Neither they nor the CRC authenticate a sender.

**Write access.** Default to read-only. Report the active flag only for an accepted SET, even if the selected numbers happen to match the defaults. Writable and locked are mutually exclusive. Both are zero when awaiting the local enable. For development, permit writes only on an isolated bench with a local, independently controlled enable. A tester checkbox or ordinary CAN message cannot establish this condition. A vehicle build needs a proven ECU-side authorization mechanism and appropriate transport security, plus reviewed per-cylinder and combined limits. Until then keep the write function disabled on the vehicle. This design assigns no safe tuning range. Validate the session source against stale frames across boots, including tag repetition. The 8-bit tag alone cannot prevent replay.

## 4. Transaction rules

**Startup.** Invalidate all staging data and any previous selection before the first use. Reload defaults from the four maps, initialize the lock and session state once per proven new ignition cycle, and drain pending frames. A watchdog or ambiguous reset restores image values and stays write-locked until a verified new key cycle. Loss of the local enable before start discards a pending trial and closes the window. Loss during running never causes an abrupt factor change.

**Receive.** Process a bounded amount of work after servicing existing diagnostics in the pre-start path. Reject a wrong ID, IDE, RTR, DLC, version, operation, CRC, session, sequence or torn controller read. Ignore unrelated traffic. Require positive proof of the pre-start state and the local enable. Validate every value against a reviewed build policy, including maximum individual displacement, spread and sum. Reject the entire request on failure. Never clamp a byte or change previously accepted values on rejection.

**Commit.** Stage privately. Recheck ignition, start request, rotation, local enable and authorization immediately before publishing. The start transition wins any race. Publish a complete tuple and its metadata through a single atomic selector or an equivalently verified critical section. Both the reader and status encoder must latch one version. A start sees the last completed tuple or the image. No hybrid is valid. Invalid stored data falls back to the image, clears the active flag and latches the rejected and locked flags. No new diagnostic code is created. Never use address/length writes or add a general RAM interface.

**Retries.** Use the last accepted sequence plus one. An identical retransmission of the last accepted request is a no-op with the same positive readback while writable. Reuse of that number for a different request fails. An invalid command consumes no sequence. When 255 is reached, close writes until a fresh session and report locked while still pre-start. RESTORE selects the image without clearing diagnostic memory or reverting the sequence. A valid operation clears the rejection flag. A clear and a selection pending together give priority to the clear, discard the uncommitted selection and require a new explicit request after the diagnostic action.

**Status.** Target one snapshot every 250 ms before cranking and one promptly after an accepted request or a rejection of a recognized command. Coalesce bursts. If TX is busy, skip that slot and retry at the next opportunity. Preserve the cadence and page progression of 0x6B0 and 0x6B1. No blocking waits. On the host, require two fresh matching statuses, with correct session, accepted sequence, flags and tuple. After 1 s without confirmation show **unknown**, retain the last known timestamp and do not auto-transmit. No fresh pre-start status means the drive has no verified trial assignment. Stop sending status by the start transition and invalidate the live display, keeping the recorded confirmation in the session log.

## 5. Implementation split and open measurements

- **aqyecu** owns the lookup, enable checks, persistence rules, status, host decoder and test oracle. See [cylfuel](https://github.com/PoJD/aqyecu/blob/9c0291c72e6c0582963569c6e8b80cdaefce192d/ecu/cylfuel.py#L142-L165) and [the pre-start receiver](https://github.com/PoJD/aqyecu/blob/9c0291c72e6c0582963569c6e8b80cdaefce192d/ecu/m59tel.py#L535-L573). The current receiver ends by returning to the idle loop. Chain through a common exit for all outcomes, including the no-clear case. Never condition calibration on clearing the fault memory. Keep the 0x6B8 receiver and exact clear command unchanged.
- **Memory and timing.** The current image leaves only 344 trailing erased bytes in bank 5 and 200 in bank 6. This is no proof of available executable space. Audit bank reachability, RAM initialization, aliases, interrupts and CAN object lifetimes. Account for existing telemetry scratch bytes, worst-case cycle count, stack high-water mark, watchdog and checksum. Confirm on a bench that a stall cannot reopen writes. No RAM address, object number or code placement has been approved.
- **canfuel** keeps its existing 4.0 behavior. The [pedal clear](https://github.com/PoJD/canfuel/blob/f520c7daf37495544081db158c31b5ce4691d23a/src/main.c#L323-L338) substitutes for one 0x60B slot. It must never initiate calibration. For the first trial a logger can display status. An MFD extension can be read-only and separate.
- **Recording.** Keep status in the capture filter and the allowed-ID tests. Record requests independently on the host if the adapter lacks TX echo. Keep the image SHA, telemetry version, capture ID, session and accepted sequence, selected tuple, source, confirmation time and reset/clear events with the capture. Store 032 before and after and count only learned, monitored intervals. Update the stop table and prediction tool to resolve the actual tuple for that session. A drive with missing or inconsistent metadata must not silently inherit its recipe's defaults.

## 6. Acceptance before any deployment

| Test on a simulator, then a bench | Required result |
|---|---|
| Boot, no sender, normal start, hot restart | Report the image. All lookup outputs match today. No change to ignition, fault diagnostics or timing outside the documented budget. |
| Four distinct markers, one at a time and together | Physical order agrees in status, lookup and log. Check every load and both ends of each axis, especially x = 25, 26, 36, 37. |
| Invalid length/type, checksum, stale session, unauthorized request, duplicate, altered duplicate, queue overrun | No partial commit. A malformed request cannot trigger a diagnostic clear. |
| Start injected before, during and immediately after publish | Atomic selection. Continuous lock while running, during a stall and on a restart. No stale buffered command accepted later. |
| Key cycle, brownout, watchdog, CAN reset and interrupted TX | Known defaults or locked fallback as specified. Restarting CAN alone never enables writes. No unconfirmed success. |
| Diagnostic clear alone, simultaneous clear, pedal gesture, SET and RESTORE alone | Existing clear count and fault memory change only on a real clear. A calibration action does not reset 032 or readiness. |
| Maximum traffic and slow host | No watchdog reset, missed engine deadline, busy loop or unacceptable telemetry loss. Check every modified and neighboring code path in the final linked image. |

**Release order.** First validate the host reference, then an image on an isolated bench with status only, then gated writes and reset races. The reviewed image in the car has none of this new functionality. The long-term image can still be generated from the confirmed tuple once the choice is stable.

**Background.** [ASAM's introduction to calibration memory](https://www.asam.net/standards/detail/mcd-1-xcp/wiki/) explains the general distinction between a working calibration and a stored image. This proposal is a private limited protocol. [NHTSA, Cybersecurity Best Practices, 2022](https://www.nhtsa.gov/sites/nhtsa.gov/files/2022-09/cybersecurity-best-practices-safety-modern-vehicles-2022-tag.pdf) covers access to diagnostic and reprogramming functions.
