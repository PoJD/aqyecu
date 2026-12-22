"""Offline sensitivity of a constant low-side wait in the published toy model.

Run from the manifest's aqyecu root. No image, capture or hardware is used.
The comparison repeats the change on *every* accepted low crossing. It
does not simulate a roughness trigger, exhaust chemistry or vehicle response.
"""
from hashlib import sha256
from pathlib import Path
import runpy


def main():
    source = Path("ecu/lambdasim.py")
    expected = "a04af278f943855bc673f88f744cdc4c826636cea7f63b316b3ab5e09de72188"
    if sha256(source.read_bytes()).hexdigest() != expected:
        raise SystemExit("Expected the manifest revision of ecu/lambdasim.py")
    simulate = runpy.run_path(str(source))["run"]
    print("delay_ticks wait_ticks mean_command_pct period_ticks")
    for delay in (44, 55, 64):
        for wait in (-9, -8):
            mean, period = simulate(wait, ramp=6, jump=20, delay=delay,
                                    mask=53, updates=400000)
            print(f"{delay} {-wait} {mean:.5f} {period:.2f}")


if __name__ == "__main__":
    main()
