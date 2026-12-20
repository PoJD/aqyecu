# AQY tel6 · Saved cylinder factors and CylConfig

Implementation brief for Claude · 20 December 2026 · VW New Beetle AQY · Bosch Motronic M5.9.2 · 06A 906 018 EJ · SW 1037352075

**Owner's use case.** Select four low-speed fuel factors once, turn the key off, and run the same selection over several days with the laptop disconnected. The ECU must work with the converter and MFD disconnected. On reconnect, the display should show the selection actually in use. A change of factors must leave the ECU's learned values intact.

## Deliver two working outputs

1. **ECU firmware.** Build and verify the proposed `cyl2860-adv8-swing6-throttle-gate-wot4-tel6` image and its matching host tools. Keep the existing temporary selection, add explicit save and restore, and report the active selection and a distinct firmware version directly from the ECU. Deliver the private flash image, reproducible recipe, verification results and rollback reference.
2. **Converter sensor.** Build the PIC firmware and matching MFD15 configuration for one numerical sensor named **`CylConfig`**. The converter reads one ECU status identifier and assembles one four-digit number. Its existing dashboard frame has room for that number. Expose the firmware version to the logger without displaying it. No extra MFD channel, page or command is needed for it.

This is an implementation task. Proceed with both workstreams, tests and build artifacts. Building the files is separate from programming hardware, sending commands to a car or changing its display. Follow the owner's existing authorization rules for those operations. Keep original and generated ECU binaries out of Git. Report in Czech and write project files in English.

### Acceptance example

Start on the image's factors **130 / 128 / 136 / 134**. The display reads **2154**. Save A once. The display reads **1254**. Switch off overnight. On the next start the ECU reports **SAVED**, the same four raw values and **1254**, without any sender. Try F temporarily and see **2112**. The next normal key cycle brings back **1254**. Explicitly restore the image and see **2154** on this and subsequent starts. The firmware version stays the same throughout.

The examples specify software behavior. They make no claim about the suitability of a particular fuel split for driving.

## 1 · Shared display contract

**Digit order is always physical C1, C2, C3, C4 from left to right.** The ECU status preserves firing order C1, C3, C4, C2 for compatibility with the existing lookup. Convert once at the decoding boundary. Label the order of every vector in tests and logs.

| Factor byte, decimal | 128 | 130 | 132 | 134 | 136 | 138 | 140 |
|---|---|---|---|---|---|---|---|
| Display digit | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

- For each byte `v`, require `128 <= v <= 140` and an even value before subtracting. Then `d = 1 + ((v - 128) >> 1)`.
- Form the decimal integer `1000*d1 + 100*d2 + 10*d3 + d4`. Its range is 1111 to 7777 with digits 1 through 7 only. The first digit is always visible on a numeric display. All 2,401 representable tuples have distinct codes.
- This is a label for the selected low rows. Never derive it from instantaneous multiplier outputs, where a disabled lookup can show neutral factors. Never use the label as a calibration command or a substitute for raw evidence.
- An odd factor or any factor outside this table makes the **whole display value unknown**. Keep the exact four bytes in the ECU report and host log. Warn the operator before confirming an unrepresentable selection. Do not round, clamp or silently change ECU calibration limits to fit the display. The current tel5 individual range of 124–140 includes values outside this table. It is not a validated driving envelope.

| Case | Physical C1 C2 C3 C4 | ECU b2…b5 in firing order | CylConfig | 0x607 b5 b6, hex |
|---|---|---|---:|---|
| Image / Base | 130 128 136 134 | 130 136 134 128 | 2154 | 08 6B |
| A | 128 130 136 134 | 128 136 134 130 | 1254 | 04 E7 |
| F, idle comparison | 130 128 128 130 | 130 128 130 128 | 2112 | 08 41 |
| B | 128 128 138 134 | 128 138 134 128 | 1164 | 04 8D |
| Order test | 128 130 132 134 | 128 132 134 130 | 1234 | 04 D3 |
| Owner's earlier 0120 example | 128 130 132 128 | 128 132 128 130 | 1231 | 04 D0 |
| Word carry test | 128 136 132 136 | 128 132 136 136 | 1535 | 06 00 |
| All neutral | 128 128 128 128 | 128 128 128 128 | 1111 | 04 58 |
| Upper encoding boundary | 140 140 140 140 | 140 140 140 140 | 7777 | 1E 62 |
| Unrepresentable | 129 128 132 134 | 129 132 134 128 | −1 | 00 00 |

The last column encodes the integer plus one as a single big-endian word. The boundary cases are offline test inputs. F reproduces a particular idle split only. It does not restore the factory engine calibration.

## 2 · ECU firmware and tools

### 2.1 Preserve the fuel calculation

Use the implemented tel5 lookup as the reference. The installed reference at the reviewed revision is tel4. Confirm the current state before building. Keep both old recipes and historical decoders reproducible. Build tel6 directly from the verified original. Installing tel5 first is unnecessary.

- Only the two flat rows at 800 and 1,000 rpm change, across all eight load columns for each cylinder. Preserve the original enable path, neutral result, arithmetic and interpolation up to the unchanged 1,480 rpm row. This affects low-speed driving as well as standing idle.
- All higher rows, ignition including WOT4, lambda control, load and throttle gates, protection functions and diagnostics stay as in the reference. Reject incompatible map shapes at build time.
- Keep a coherent working copy of the active tuple. Load it before first use. The lookup and reporter must use the same validated snapshot. Keep storage operations out of the running lookup. Audit tel5's object 13, its initialization and the wrapper's exact version, flag and checksum comparisons. A new status layout must never silently turn off the override.
- Selection operations must leave 032, learned idle air, crank-wheel learning, DTC memory and readiness alone. A full initial flash may reset learning. Record that separately. Keep the existing diagnostic clear independent, including its original effects on adaptations and its pedal gesture.

### 2.2 Selection lifetime

| Action | Active now | At the next verified normal key-on |
|---|---|---|
| No valid saved entry on a clean installation | IMAGE | IMAGE |
| SET(X) | TEMP X | Previously saved selection, otherwise IMAGE |
| SAVE(X) after verified commit | SAVED X | SAVED X |
| RESTORE after verified deletion | IMAGE | IMAGE |
| Rejected request | Previous active tuple unchanged | Previous committed state unchanged |
| Invalid or incompatible retained record at boot | FALLBACK, using the image's four values | Never revive the invalid record |

Use explicit **SAVE(X)** with all four values. When TEMP masks a saved choice, the host must explain that the saved choice will return after key-off if one exists. No implicit promotion of a previous SET, automatic saving on switch-off or automatic writes on every key cycle. An idempotent retry must have the same outcome. RESTORE explicitly clears any retained override even when TEMP currently masks one. Warn that RESTORE now changes future starts. Keep old clients from performing a persistent action accidentally. Distinguish a saved tuple equal to the image by its source even though the number is identical.

**When a change is allowed.** Use the existing restricted pre-start path. Require a verified new key cycle, stationary engine before the first start request, independent authorization for calibration writes and validated individual and combined limits. The start transition wins a race. Lock through cranking, running, a stall and restart. A watchdog, ambiguous reset, lost CAN link or zero rpm alone must never re-enable writes. Demonstrate that no partial state can enter the lookup. Never accept arbitrary address/length operations. A host confirmation, sequence number or CRC alone cannot authorize an ECU write. Keep unverified write paths isolated to bench builds.

### 2.3 Find storage before selecting an address

**First choice is retained ECU memory, often called keep-alive memory (KAM).** Normal key-off retention for days satisfies the owner. After battery removal or loss of integrity, returning to the image is acceptable and must be visible. The exact physical backing and free space remain unproven.

1. Trace the original startup validity checks and initialization around ROM offsets `0x0C204` and `0x0C273`. The current analysis describes markers at data addresses `C000`, `C4FE`, `C8C2` and `C9D2`. Cross-check with the owner's binary. Treat these, the diagnostic list, learned values and checksum fields as occupied. Absence of a direct reference or a gap in a clear loop is insufficient evidence.
2. Document which bytes survive normal key-off, how they are validated, and every direct, indexed, aliased or bulk access to a candidate across initialization, running, shutdown, diagnostics and reset. Verify retention across real key cycles and an overnight interval on a bench. Test loss of supply separately. Existing captures 94 and 95 illustrate retained learning but do not establish an unused address.
3. Reserve space for the raw four bytes, format and calibration compatibility, commit state and integrity check. Bind compatibility to the intended base calibration and lookup semantics. Keep it independent of the displayed version. Prefer two independently verifiable records with a generation and a committed restore marker if space allows. Otherwise prove equivalent interruption behavior. A committed restore must survive an interrupted later save without resurrecting an older tuple.
4. Publish one complete version only after validation and readback. Test interruption at every write boundary, including the final marker, lost acknowledgment, generation rollover and corrupt copies. On uncertain state use the image and report fallback. On a running reset, verify recovery against the actual reset path and keep writes locked. Demonstrate that no mid-run selection change can occur in normal operation.
5. If KAM cannot be shown safe, assess a separate data EEPROM as a second choice. A 24C02 is a candidate for this ECU revision. Verify the actual device, ownership, factory access routines, integrity coverage, write completion and power-loss behavior first. Preserve all factory data, including identity and immobilizer data. Never assume a blank-looking region is free. Do not rewrite program flash for individual selections.

If neither location is proven safe, finish the simulator, reporting path, converter and tests. Identify the missing evidence and label the image's capabilities accurately. Do not silently substitute automatic replay from the PIC or call a temporary-only image persistent.

### 2.4 One status identifier from ECU to converter

**Proposed tel6 wire contract.** Reuse standard 11-bit `0x6B2`, data frames only, DLC 8. Keep the ECU's existing command path separate. No second status ID for firmware. Byte indexes start at zero. Version this change explicitly because the tel5 decoder uses different flags, request numbers and checksum coverage.

| Byte | Meaning in tel6 |
|---|---|
| 0 | High nibble 6 for the telemetry format. Bits 1…0 encode IMAGE 0, TEMP 1, SAVED 2, FALLBACK 3. Bit 2 marks the selection locked. Bit 3 marks the last processed request rejected. |
| 1 | ECU firmware release ID, 1…255. Reserve 0. Assign a unique ID per released image and map it to recipe, commit and complete image SHA-256 in a release manifest. Never silently wrap. |
| 2…5 | Current selected factor bytes in order **C1 C3 C4 C2**. IMAGE and FALLBACK both report the actual image tuple. |
| 6 | Number of the last processed request, accepted or rejected. Zero before any request this boot. Together with bit 3 this is the outcome of that request. |
| 7 | CRC-8/SMBUS over bytes 0…6, polynomial 0x07, initial value 0, no reflection, final XOR 0. Check value for ASCII `123456789` is `F4`. |

**Firmware, format and factors are separate.** A new saved tuple never increments the firmware release ID. A new firmware release can retain telemetry format 6. Log both fields, the raw factors, their source and the lock. A rejected request leaves the previous selection in force. The display continues to represent that selection. Never infer a successful SAVE from the four digits alone.

**Timing.** Emit the first status as soon as the boot selection has been validated. Target one every 160 ms before and after start, plus a prompt pre-start update on a processed request. Locking stops command processing and leaves read-only reporting alive. This makes a late-starting PIC or a reconnecting logger work. Schedule the new report separately from the 0x6B0 and 0x6B1 pair to avoid a three-frame burst. Respect controller ownership, skip busy opportunities, never wait on TX and verify actual gaps, stack, timing and watchdog margin. Keep 0x6B0 and 0x6B1 content and page cadence unchanged.

**Host behavior.** Update `ecu/m59tel.py`, `ecu/m59img.py`, `ecu/cylfuel.py`, `tools/ecufuel.py`, `tools/ecuframe.py`, their tests and capture filters. Dispatch on the format before validating a status. Preserve tel4 and tel5 replay. Provide listen, SET, SAVE, RESTORE and a read-only expectation check by named cylinder and source. An unattended invocation only listens.

- Give persistent operations distinct, version-checked semantics. Document the request format and rejection rules alongside the implementation. Preserve the existing diagnostic command unchanged. Reject malformed, unauthorized, stale or mismatched transactions. Validate the entire tuple and the applicable calibration policy before commit.
- Match a fresh request number, success flag, source, release and exact raw tuple in two fresh agreeing responses after the request. Report uncertain results as unknown. Do not retry automatically. An acknowledgment verifies the reported outcome. Only a new key cycle with no sender verifies retention.
- Update the old inference that receiving 0x6B2 means the engine has never started. A live, locked report permits display and logging only. For experiment attribution keep the established evidence rule of a witnessed start with two matching pre-start reports. Use locked reports for consistency checks. A late-only capture cannot retroactively prove the starting configuration. Split or flag resets, multiple starts and conflicting evidence.

### 2.5 Read-only test frames

Synthetic release `0x2A` is for testing only. Each row gives the entire eight-byte status in hexadecimal. The final column is the PIC's expected output after qualification.

| Situation | 0x6B2 data | CylConfig |
|---|---|---:|
| Boot on image | `60 2A 82 88 86 80 00 D0` | 2154 |
| SAVE A accepted, request 9 | `62 2A 80 88 86 82 09 B8` | 1254 |
| A locked after start | `66 2A 80 88 86 82 09 CD` | 1254 |
| Next boot, no sender | `62 2A 80 88 86 82 00 87` | 1254 |
| PIC reboots while A is active | `66 2A 80 88 86 82 00 F2` | 1254 |
| TEMP F accepted, request 10 | `61 2A 82 80 82 80 0A 22` | 2112 |

## 3 · Converter and MFD15

### 3.1 Receive and assemble

- In `canfuel`, add 0x6B2 to the strict hardware filters, the pure C decoder and the host replay. At the reviewed revision the filter table has eight entries, `can_set_filter()` implements indexes 0…7 only and the second enable register is zero. Adding an ID to the array alone will fail. Verify filter 8's mask, FIFO routing, enable and register definitions against Microchip DS39977C and the actual XC8 device pack. Extend HAL stubs and tests. Preserve the eight existing filters.
- Check IDE, RTR and the original DLC at the receive boundary. The current HAL clamps a DLC above eight to eight. Avoid passing malformed frames as valid status. Validate format, nonzero release, CRC and representability before computing digits. The firmware byte is a separate field and never part of the number.
- On boot or loss of validity start unknown. Require two fresh agreeing reports of the same format, release, source and raw tuple before publishing. Ignore changes of the lock and request outcome for digit comparison. Invalidate a conflicting tuple immediately. A malformed status, unsupported format, converter reset, bus loss or age over 500 ms invalidates the reading. After a gap, require two fresh reports even if the old number matches. Measure age with wrap-safe arithmetic on reception and at transmission. A later locked pair alone is sufficient for display.
- Keep this state in volatile converter memory. No override in PIC EEPROM, automatic CAN replay, computation from defaults, dependency on JP1 or command triggered by this sensor. Keep the trip ring and pedal clear unchanged. A tel4 ECU or an unsupported tel5 report gives unknown on this sensor only.

### 3.2 Use the existing dashboard frame

**Reuse 0x607 bytes 5 and 6.** They currently carry zeros and the frame already runs once per second in slot 22. Preserve b0…b4 and b7 exactly, including their original flags and layout. Document the compatible use of the reserved word. Do not add a transmit slot or change the meaning of the knock flags.

| Output | Encoding |
|---|---|
| Valid | `BE16(CylConfig + 1)` at b5…b6 |
| Unknown | `00 00` so the sensor reads −1 |
| MFD definition | `0607`, format 0, start 5, length 2, unsigned, shift 0, mask 0000, decimals 0, multiplier 1, offset −1 |

In `src/txframes.c`, `txframes_knock()` currently increments seven **individual** bytes via `wire_bias(out, 7u)`. Bias only the first five as before, then emit the new word with the single word-level bias. Reuse the big-endian word helper. Keep freshness independent of knock sampling. Populate the value at the slow transmit slot because the fast gather clears the outgoing structure. If a valid sample expires while the PIC still transmits, the next 0x607 must carry zero in that word. Test separately what the display does if the PIC itself stops transmitting.

### 3.3 One MFD row

The 63 usable rows are occupied. **Proposed replacement is sensor 32, Uptime**, currently JP1-only and absent from the eight saved pages. Keep the diagnostic field on 0x603 available for captures with JP1 fitted. Check the latest page configuration first. Replace in place and preserve the other 62 rows, the internal sensors, ratios and page indices. If this slot is now used, provide the alternative as a separate proposed TRI until the owner selects a slot.

Keep the existing header in `mfd15/tri/S-AQY.TRI` and use this candidate row.

```text
0000;0607;0;5;2;1;0;0000;0;CylConfig;1.00000000;-1.00000000;0;0.00000000;0.00000000;0.00000000;1.00000000;0;-2.00;7778.00;255;0.00;0;0;0;0;
```

Update `AQY_ORDER`, validation and cross-repository tests, the sensor list and frame documentation. Keep the page’s Max indicator and the row’s Pop and Blink flags off. Leave the owner's current pages intact. Provide a ready-to-select optional page layout for the experiment using page 8 tile 3 in place of Air, which is also on page 6. No firmware tile. Bench-check the full label and 1111, 1254, 2154, 7777 and −1 on a six-tile page. Distinguish a validated file from a verified physical display.

## 4 · Verification and delivery

Start from current main in each checkout. Reconcile newer changes against these inspected revisions before applying the proposed interfaces.

| Checkout | Reviewed starting point | First checks |
|---|---|---|
| [aqyecu](https://github.com/PoJD/aqyecu/tree/017fb3508cde171440c47bf26dbe9fce8fddf90c) | `017fb35` | [Retained memory](https://github.com/PoJD/aqyecu/blob/017fb3508cde171440c47bf26dbe9fce8fddf90c/ecu/README.md#L3076-L3081), [tel5](https://github.com/PoJD/aqyecu/blob/017fb3508cde171440c47bf26dbe9fce8fddf90c/ecu/README.md#L3436-L3497), A012–A014 and the responses. Bank 5 had 27 erased tail bytes and bank 7 had 287. Recheck actual space, reachability and all checksum regions. |
| [canfuel](https://github.com/PoJD/canfuel/tree/f520c7daf37495544081db158c31b5ce4691d23a) | `f520c7d` | [Frame allocation](https://github.com/PoJD/canfuel/blob/f520c7daf37495544081db158c31b5ce4691d23a/docs/firmware/frames.md#L414-L425), [PIC build size](https://github.com/PoJD/canfuel/blob/f520c7daf37495544081db158c31b5ce4691d23a/README.md#L82-L96). Only 372 program bytes remained. Make a real XC8 size build early. |
| [mfd15](https://github.com/PoJD/mfd15/tree/55d36372c231c4d57484f0c6fc356aedeb54b30c) | `55d3637` | [Rows](https://github.com/PoJD/mfd15/blob/55d36372c231c4d57484f0c6fc356aedeb54b30c/tri/S-AQY.TRI) and [pages](https://github.com/PoJD/mfd15/blob/55d36372c231c4d57484f0c6fc356aedeb54b30c/tri/pages.json). Preserve the current file as the rollback reference. |

### Checks already performed on this specification

An independent offline calculation verified the ten mapping examples and all 83,521 input combinations. The six status examples pass CRC validation and all 384 single-bit changes to them fail it. A scratch copy of the proposed TRI passed the project validator after updating the expected name at sensor 32 in memory. Those checks cover the proposed data formats only. Repeat them against the resulting binaries and the actual display.

### Required evidence

- **Lookup.** Compare all 65,536 speed/load inputs per condition against the same maps materialized offline. Cover Base, A, F, B, an asymmetric vector, disabled paths, both sources, restore and fallback. Test command/start races, shutdown and reset paths. Verify the final linked image and the exact binary differences.
- **State and retention.** Demonstrate the opening scenario, including a TEMP above a saved choice, saving the image tuple itself, interrupted SAVE and RESTORE, error and duplicate handling, stale commands, battery loss and an incompatible image. Check that the selected bytes, lookup and reports agree. Compare learned cells before and after each stationary operation.
- **End to end.** Drive synthetic ECU status through the actual receive, decoder, freshness, scheduler, serializer and TRI arithmetic. Check all 17⁴ combinations from 124 to 140. Exactly 2,401 are displayable and 81,120 give unknown. Exercise single-cylinder changes and a low-byte carry. Test CRC failure, short, remote and extended frames, timeout, counter wrap, rapid key cycles, PIC restart while running and legacy captures. Verify no regressions in the other six bytes of 0x607.
- **Build.** Run each repository's documented test gates. Include host replay, target build, memory summary, timing, FIFO pressure, HAL checks, unchanged trip persistence and TRI validation. Retain all existing sensors and functions except the proposed row substitution. Report any space shortfall with measured costs before trading away functionality.

Return a short Czech handoff with the two outputs, paths and hashes, matching host tools and configuration, supported firmware IDs, evidence for the chosen storage, completed tests, remaining bench checks and a rollback plan. Separate what was simulated, built, bench-tested and demonstrated on the car. A successful host simulation alone cannot establish retention or real-time behavior.
