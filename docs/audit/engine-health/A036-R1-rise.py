"""A036.5–6, round 1. Run from aqyecu with python3 -IB and public 167/168.
Assertions check the controls. The edge cases print observations for comparison.
"""
import io
from pathlib import Path
import sys

sys.path[:0] = ["tools", "ecu"]
import busframes
import canlog
import ecuframe as ef
import m59bus as bus


def page(i, n, level=30):
    def item(j):
        return [4 * j, level + j, 25] if j > 0 else [0] * 3

    counter = 3 + 4 * (i % 4)
    raw = bytes([0xD0 | counter, *item(n - 1), *item(n), n])
    count, row, _, fields = busframes.fields_of(bus.REST, raw)
    return ef.Row(i * .52, count, row, fields)


def check(name, pages, *times):
    found = [(t, 1, 3., "knock") for t in times]
    records, lost, silent = ef.heard_knocks(pages, found)
    pairs = [(r.loud, r.rise) for r in records]
    print(name, pairs, "missing", lost, "silences", silent)
    return pairs, len(lost)


def synthetic():
    rows = [page(i, n) for i, n in enumerate((0, 1, 1, 3, 4, 4))]
    times = (.25, 1.2, 1.4, 1.8)
    pairs = list(zip(range(31, 35), times))
    assert check("intact", rows, *times) == (pairs, 0)
    assert check("late", rows[1:], *times) == (pairs[1:], 0)
    assert check("drop", rows[:3] + rows[4:], *times) == ([(31, .25), (33, None), (34, None)], 1)

    # The first decision may account for the only sampled rise.
    pages = [page(i, i) for i in range(3)]
    out = io.StringIO()
    ef.report_loudness(pages, [(.25, 1, 3., "knock")], out)
    assert "0.0-1.0 s" in out.getvalue() and "1 of 2 with one known" in out.getvalue()
    print("mixed", out.getvalue().splitlines()[-1].strip())
    assert check("both decisions", pages, .53) == ([(31, None), (32, None)], 0)
    check("first page omitted", pages[1:], .53)
    check("after gap", [pages[0], page(6, 1), page(7, 2)], 3.13)

    # Same counter and record numbers after a long gap, different values.
    pages = [page(0, 0), page(1, 2), page(121, 2, 40)]
    print("on wire", [(p.t, bus.heard(p.fields)) for p in pages])
    check("equal count", pages)


def road(num):
    path, = Path("test/fixtures").glob(f"{num}_*_z1.txt")
    with path.open(encoding="utf-8") as stream:
        first = next(canlog.iter_frames(stream))
        keep = (line for line in stream if line.startswith(("t6B5", "t6B680", "t6B68D")))
        frames = [first, *canlog.iter_frames(keep)]
    clock = canlog.unwrap_timestamps([f.ts_ms for f in frames])
    stamped = [canlog.Frame(t, f.can_id, f.data) for t, f in zip(clock, frames)]
    rows, _, second = ef.read_both(path, stamped)
    pages = [r for r in second if "heard_n" in r.fields]
    counts = [p.fields["heard_n"] for p in pages]
    delta = sum((b - a) % 256 for a, b in zip(counts, counts[1:]))
    found = ef.knocks(rows)
    records, lost, silent = ef.heard_knocks(pages, found)
    summary = (len(pages), counts[0], counts[-1], delta, len(records),
               sum(r.rise is not None for r in records))
    print(num, "pages, start, end, delta, recovered, associated", summary)
    assert not lost and not silent
    if num == 168:
        assert summary == (2540, 39, 40, 1, 1, 1)
        assert records[0].rise == 745.648
        return
    assert summary == (9744, 0, 39, 39, 39, 13)
    out = io.StringIO()
    ef.report_loudness(pages, found, out)
    for start, end in [(0, 8), (8, 22), (26, 29), (29, 33)]:
        run = records[start:end]
        a, b = run[0].since, run[-1].until
        print("decisions", start + 1, end, a, b, "span", round(b - a, 3),
              "associations", [k.rise for k in run if k.rise is not None])
        if start == 29:
            assert [r.loud for r in run] == [31, 32, 31, 34]
            assert [r.rise for r in run] == [3364.872, 3364.913, 3364.953, 3365.033]
            continue
        line, = [s for s in out.getvalue().splitlines() if f"{a:.1f}-{b:.1f} s" in s]
        assert "2 rises" in line and f"0 of {end - start} with one known" in line
        print(f"{a:.1f}-{b:.1f} s", line.rsplit("(", 1)[-1].rstrip(")"))
    print("C2 rises", [f for f in found if 3305.618 < f[0] <= 3306.137 and f[1] == 2])


if __name__ == "__main__":
    synthetic()
    for capture in (167, 168):
        road(capture)
