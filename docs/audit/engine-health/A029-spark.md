# A029 · Cylinder spark at the speed fade

29 December 2026 · [Reviewed revision](https://github.com/PoJD/aqyecu/tree/154af1ea1afac1afacced6f8b34a7c7a5686eecc) · [Read-only replay](A029-spark.py)

## P2 · A one-count speed decrease can leave one step of advance for several passes

R18 fixes the large load drop in the A028 routine example. A smaller effect remains on the other axis. The [instantaneous correction](../../../ecu/m59tune.py#L317-L335) uses both speed and load. The [immediate refresh](../../../ecu/m59tune.py#L623-L644) checks for falling load through `LIVE`, a withheld common step or a threshold input. At steady load a change of speed alone can wait for the next scheduled pass. [Format 14](../../../ecu/preflash.py#L3153) tests load drops at fixed speeds of 4,600 and 5,600 rpm, both above the speed fade.

In the public whole-board simulation R18 started on its own set 1. The input load stayed at `full(3280)`, the plate open. Only the simulated crank changed from `centred(3280)` to `centred(3240)`. The ECU's speed byte A4 moved from 82 to 81. A6, the pass counter and retard inputs were left to the simulation. The table shows consecutive bank 3 reads after the input change. Signs follow the ECU's stored term, where −1 advances nominal spark by 0.75°.

| Time (ms) | A4 | A6 | Slot | Tick mod 4 | Term read | Model at A6 + 4 |
|---:|---:|---:|---:|---:|---:|---:|
| 11.675 | 82 | 136 | 0 | 0 | −1 | −1 |
| 21.048 | 82 | 136 | 1 | 1 | 0 | 0 |
| 30.284 | 81 | 136 | 2 | 2 | −1 | 0 |
| 39.481 | 81 | 136 | 3 | 3 | +1 | 0 |
| 48.558 | 81 | 136 | 0 | 0 | −1 | 0 |

The two excess advances span **18.275 ms**, even allowing the [gate's four counts of load slack](../../../ecu/preflash.py#L2078-L2081). That exceeds the 12 ms comparison used for falling load. The speed transition is outside that test's scope, so this is compatible with a passing R18 gate.

At the last read the replay saved the machine before the add, ran it, then restored it and cleared only that one sign-extended operand. Successive simulated coil release angles follow.

| Run | First | Second | Third | Fourth |
|---|---:|---:|---:|---:|
| R18 | 244.5102° | 423.0857° | 603.7490° | 63.7221° |
| Operand cleared | 244.4906° | 423.7686° | 603.7759° | 63.7661° |

The second release moved **0.683° later**. No reset occurred. This experiment isolates an effect on a simulated spark. It supplies no estimate of occurrence on the road and no causal link to the knock counts in captures 158–161.

**Follow-up.** Repeat on the owner's desk at adjacent speed counts throughout 3,000–4,000 rpm and all pass phases, including combined speed and load changes. Set an explicit magnitude and duration allowance for the speed fade. If the one-pass bound is intended for both axes, include speed in the refresh decision and remeasure pass time.

## Controls on the reconstructed R18

- The source image and reconstructed R18 matched their expected SHA-256 digests. The replay uses the actual R18 bytes with the routine interpreter and the public board emulator.
- At A4 = 125, a drop from A6 = 140 to 105 cleared the four bytes on the first intervening pass. A threshold pulse coincident with the drop latched the guard with a valid record in all 16 combinations of source and phase. Returning to high load retained only the later terms. A pulse after removal left the guard standing and the default terms returned on schedule.
- After a latch, accepted LOAD 0, LOAD 1 and KEEP requests at simulated idle preserved it. The next boot retained set 1 and cleared the latch. All 20 tests in `test_m59tune.py` passed.

Run at the reviewed revision with the replay copied in. The private original remains local. The public model ran without a desk side file. No vehicle or ECU was accessed.

```sh
python3 -I docs/audit/engine-health/A029-spark.py /private/path/to/original.bin
python3 -B -m unittest discover -s ecu -p 'test_m59tune.py'
```
