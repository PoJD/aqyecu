"""A036.5. Run from aqyecu with python3 -IB. Synthetic page 13 only."""
import sys

sys.path[:0] = ["tools", "ecu"]
import busframes
import ecuframe
import m59bus


def page(index, last, base=30):
    """Count 6, display records last-1 and last. The first page is empty."""
    def record(number):
        if number <= 0:
            return [0, 0, 0]
        slot = (number - 1) % 4
        return [4 * number + slot, base + number, 25]

    raw = bytes([0xD3 + 4 * (index % 4), *record(last - 1), *record(last), 6 if last else 0])
    count, row, _, fields = busframes.fields_of(m59bus.REST, raw)
    return ecuframe.Row(round(index * .52, 2), count, row, fields)


def check(name, pages, times=(.08, .09, .10, .11, .16, .17)):
    rises = [(t, c, 3.0, "knock") for t, c in zip(times, (1, 3, 4, 2, 1, 3))]
    records, lost, gaps = ecuframe.heard_knocks(pages, rises)
    print(name, [(r.loud, r.rise) for r in records], "lost", lost, "gaps", gaps)
    return records, lost, gaps


if __name__ == "__main__":
    start = [page(0, 0), page(1, 2), page(2, 4)]
    records, lost, gaps = check("continuous", start + [page(3, 6)])
    assert [r.loud for r in records] == list(range(31, 37)) and not lost and not gaps
    _, lost, gaps = check("adjacent conflict", start[:2] + [page(121, 2, 40)])
    assert gaps == [(.52, 62.92)]
    # A fresh queue shows 1/2 again, following the old 3/4 across a gap.
    again = [page(122, 2, 40), page(123, 4, 40), page(124, 6, 40)]
    failures = []
    for label, times in (("original", (.08, .09, .10, .11, .16, .17)),
                         ("40 ms", (.04, .08, .12, .16, .20, .24))):
        records, lost, gaps = check("nonadjacent conflict " + label, start + again, times)
        if ((1.04, 63.44) not in gaps or lost != [(0., .52)] * 2
                or any(r.loud >= 41 and (r.until <= .52 or r.rise in times) for r in records)):
            failures.append(label)
    if failures:
        raise SystemExit("A036.5 open: conflicting histories crossed the gap (" +
                         ", ".join(failures) + ")")

    # Counter 250 -> 0 (modulo 256). The last two records at counter zero
    # appear for the first time after a 62.4 s gap, with no common record.
    wrapped = []
    for t, payload in ((0., "d3e64619eb4719fa"),
                       (.52, "d7ec1f19f1201900"),
                       (1.04, "dbf62119fb221900"),
                       (63.44, "dbfc2d19012e1900")):
        count, row, _, fields = busframes.fields_of(m59bus.REST, bytes.fromhex(payload))
        wrapped.append(ecuframe.Row(t, count, row, fields))
    times = (.12, .16, .20, .24, .28, .32)
    records, lost, gaps = check("wrapped zero", wrapped, times)
    assert (1.04, 63.44) in gaps and lost == [(0., .52)] * 2, "A036.5a: a wrapped zero hid the gap"
    assert not any(r.loud in (45, 46) and r.rise in times for r in records)
