"""Reproduce the two sets of five-minute probe estimates at 2dfad2a."""
from pathlib import Path
import runpy
import sys

sys.dont_write_bytecode = True
previous = runpy.run_path(str(Path(__file__).with_name("A032-probe.py")))
pc = previous["pc"]


def measure(number, component, expected):
    path, = Path("test/fixtures").glob(f"{number}_*_z1.txt")
    (run,), _, samples, _, _ = previous["read"](path)
    phase, a, b = pc.Phase(run), run.T[1], run.T[-1]

    def value(start, stop):
        z, se, pairs = pc.ripple(phase, samples, start, stop)
        result = getattr(pc.contrasts(z), component)
        print(f"{number} {(start-a)/60:.3f} to {(stop-a)/60:.3f} min,"
              f" {pairs} pairs, {result:.4f} steps, nominal SE {se/abs(pc.GAIN):.4f}")
        return result

    # As in probecyl.stop_rows, omit the final piece if under half a window.
    times = []
    t = a
    while t + 150 <= b:
        times.append((t, min(t + 300, b)))
        t += 300
    bins = [value(start, end) for start, end in times]
    assert [round(x, 1) for x in bins] == expected
    trailing = value(b - 300, b)
    tail = value(times[-1][1], b)
    if number == 138:
        coverage = [pc.table_bytes(number, start, end) for start, end in times]
        print("Fuel table in firing order", coverage)
        assert coverage[:4] == [((131, 140, 131, 126), None)] * 4
        assert coverage[4][0] is None and coverage[4][1]
        assert round(trailing, 1) == -11.1 and round(tail, 1) == -8.8


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    measure(138, "imag", [-9.8, -9.2, -11.1, -12.6, -13.5])
    measure(144, "real", [-12.0, -11.1, -8.6, -6.2, -8.7])
