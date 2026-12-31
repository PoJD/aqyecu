#!/usr/bin/env python3
"""A036. Offline C88 checks. From the project root, with the usual canfuel sibling:
python3 -IB docs/audit/engine-health/A036-knock.py [ORIGINAL] [--road]
Known reader problems are printed as observations. Assertions check invariants.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.path[:0] = [str(Path(p).resolve()) for p in ("ecu", "tools")]
import m59bus as b
import m59img
import m59tel as t
import m59try as y
import m59tune
import m96cpu
import m96dis
import busframes
import canlog
import ecuframe as ef
import livepage


def rebuilt(path):
    if path is None:
        return {}
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError("unexpected source image")
    releases = json.loads(Path("ecu/tel_releases.json").read_text(encoding="utf-8"))
    images = {}
    for number in (19, 20):
        entry = releases[str(number)]
        img = bytes(m59img.shaped(raw, entry["recipe"])[0])
        assert hashlib.sha256(img).hexdigest() == entry["sha256"]
        images[number] = img
        print("Verified", number, entry["sha256"])
    # First pre-start rotation under the same desk inputs. The tuning
    # record is deliberately protected with a release-specific CRC.
    rotations = []
    with t.tel9(), t.target():
        for number, img in images.items():
            ecu, frames, pages = t.Ecu6(img), [], {}
            for i in range(1, 56):
                ecu.burst()
                if i < 51:
                    frames.extend(b._bytes(ecu, cid) for cid in (b.FAST, b.CYL))
                if i % 2:
                    raw = b._bytes(ecu, b.REST)
                    page = raw[0] >> 4
                    assert page == (0 if i % 4 == 1 else (i//4) % b.last_page(number) + 1)
                    pages[page] = raw[1:]
                    if i < 51:
                        frames.append(raw[:-1] if page == 8 else raw)
            assert m59tune.read(pages[7]+pages[8], number)["whole"]
            rotations.append(frames)
    assert rotations[0] == rotations[1]
    print("Pre-start frames agree through burst 50 except the verified tuning CRC")
    return images


def block(start, code, images):
    if images:
        assert images[20][start:start + len(code)] == code
    cpu = m96cpu.Cpu(m96cpu.Flat(code, at=m96dis.logical(start)))
    cpu.reset()
    cpu.ww(m96cpu.SP, 0xD400)
    return cpu


def produce(images):
    """Run isolated ECU instructions, including both paths of a positive decision."""
    k = block(y.KNOCK, y.build_knock()[1], images)
    p = block(y.ORDER, y.build_order()[1], images)
    lo, hi = t.HEARD_N, t.TE_CELLS[1]
    d = t.OBJ6 + 7

    def send():
        p.m[lo:hi] = k.m[lo:hi]
        p.m[b.TURN], p.m[0xF7] = 13, y.PAGE_CALL
        p.push(0x2080)
        p.pc = m96dis.logical(y.ORDER)
        p.run(stop=(0x2080,), limit=100)
        assert p.sp == 0xD400
        k.m[t.HEARD_SHOWN] = p.m[t.HEARD_SHOWN]
        return bytes([0xD3]) + bytes(p.m[d+1:d+8])

    n = shown = 0
    history = []
    raws = [send()]
    assert raws[0][1:] == bytes(7)
    for count in [1, 0, 2, 16, *([0]*8), 17, *([0]*8)] + [2]*133:
        for i in range(count + 1):
            slot = n % 4
            score = 30 + n % 11
            limit = score + (1 if n % 3 else -1)
            raw = 180 if score <= limit else 179
            if i == count:  # no decision
                limit, raw = score, 179
            m = k.m
            m[0xE0:0xE2] = bytes([slot*2, 0])
            m[0xF5], m[0xF1], m[0xFA], m[0xFC], m[0xD296] = score, limit, raw, slot, 179
            k.pc = m96dis.logical(y.KNOCK)
            k.run(stop=(m96dis.logical(y.KNOCK_BACK),), limit=60)
            assert k.sp == 0xD400 and k.rw(0xE0) == 2*slot
            assert (m[0xF5], m[0xF1]) == (score, limit)
            if i < count:
                assert (m[0xFC], m[0xFA]) == (slot | 128, score)
                n += 1
                history.append((n % 256, (1, 3, 4, 2)[slot], score, limit))
            else:
                assert (m[0xFC], m[0xFA]) == (slot, raw)
            assert m[lo] == n % 256
        shown = min(max(shown, n-16) + 2, n)
        frame = send()
        assert frame[7] == n % 256 and m[t.HEARD_SHOWN] == shown % 256
        assert b.heard(b.decode(b.REST, frame)) == history[max(0, shown-2):shown]
        raws.append(frame)
    rows = [row(i*.52, f) for i, f in enumerate(raws)]
    got = ef.loudness(rows)
    assert [r[2:] for r in got] == [e[1:] for i, e in enumerate(history) if i != 19]
    print("Producer and reader:", n, "decisions,", len(got), "unique readings, one expected overwrite")
    return raws


def row(at, raw):
    counter, page, one, two = busframes.fields_of(b.REST, raw)
    assert page == busframes.PAGE + 13 and not one
    return ef.Row(at, counter, page, two)


def readers(raws):
    assert [b.page_ms(i) for i in (18, 19, 20)] == [400, 480, 520]
    assert ef.loudness([ef.Row(0, 0, 12, {})]) is None
    # At count 1, ages 16 and 15 across rollover. Only the latter is valid.
    fields = b.decode(b.REST, bytes([0xD3, 49*4, 33, 30, 50*4, 33, 30, 1]))
    assert b.heard(fields) == [(242, 1, 33, 30)]
    state = livepage.State()
    for i, raw in enumerate(raws):
        state._frame9(b.REST, raw, i*.52)
    assert state.f1["heard_n"] == raws[-1][-1] and not any(state.knock_total.values())
    state.f1.age(i*.52 + livepage.FIELD_S + .01)
    assert "heard_n" not in state.f1
    print("Legacy page periods, live cache and expiry OK")
    # Four decisions on cylinder 1 with a missing middle page. The unchanged
    # count at 1.04 s excludes the old rise, even without the missing page.
    def page(i, n):
        def event(j):
            return [4*j, 30+j, 25] if j > 0 else [0]*3
        return row(i*.52, bytes([0xD3 + 4*(i % 4), *event(n-1), *event(n), n]))

    rows = [page(i, n) for i, n in enumerate((0, 1, 1, 3, 4, 4))]
    found = [(at, 1, 3., "knock") for at in (.25, 1.2, 1.4, 1.8)]
    assert [r[0] for r in ef.loudness(rows, found)] == [r[0] for r in found]
    for label, subset in (("Late start", rows[1:]), ("Dropped page", rows[:3] + rows[4:])):
        result = ef.loudness(subset, found)
        print(label, "level, reported time, true rise:", [(v, at, found[v-31][0]) for at, _, _, v, _ in result])
        ef.report_loudness(subset, found)


def road(num):
    """Retain only pages needed by knocks() and loudness(), unwrapping the adapter clock."""
    paths = list(Path("test/fixtures").glob(f"{num}_*_z1.txt"))
    if len(paths) != 1:
        raise SystemExit(f"expected one _z1 fixture for {num}, found {len(paths)}")
    path = paths[0]
    with path.open(encoding="utf-8", errors="replace") as stream:
        first = next(canlog.iter_frames(stream))
        lines = (line for line in stream if line.startswith(("t6B5", "t6B680", "t6B68B", "t6B68D")))
        kept = [first, *canlog.iter_frames(lines)]
    stamped = (canlog.Frame(at, f.can_id, f.data) for at, f in
               zip(canlog.unwrap_timestamps([f.ts_ms for f in kept]), kept))
    rows, _, second = ef.read_both(path, list(stamped))
    live = livepage.Knocks()
    for r in rows:
        if "load" in r.fields:
            live.load(r.t, r.fields["load"])
        elif r.page == busframes.CYL:
            c = 1 + (r.counter & 3)
            live.retard(c, r.t, r.fields[f"retard{c}"])
    print(num, "live classifier after settlement", live.counts(rows[-1].t + 2))
    found = ef.knocks(rows)
    pages = [r for r in second if "heard_n" in r.fields]
    got = ef.loudness(second, found)
    print(num, "page 13 frames", len(pages), "rise classification", Counter(x[3] for x in found))
    print("Page 11 decisions by cylinder:", [sum(v[:2]) for _, v in sorted(ef.own_counts(second)["cylinders"].items())])
    if num < 167:
        assert got is None
        return
    counts = [p.fields["heard_n"] for p in pages]
    delta = sum((y-x) % 256 for x, y in zip(counts, counts[1:]))
    print("Count start/end, delta, decoded, matched, by cylinder:", counts[0], counts[-1], delta,
          len(got), sum(r[1] for r in got), Counter(r[2] for r in got))
    changes = [(q.t, p.t, (y-x) % 256) for q, p, x, y in zip(pages, pages[1:], counts, counts[1:]) if x != y]
    print("Count increases (previous page, current page, increase):", changes)
    for x in found:
        if x[3] == "knock" and not any(k[1] and (k[0], k[2]) == x[:2] for k in got):
            print("Unmatched rise, nearby page times and counts:", x,
                  [(p.t, n) for p, n in zip(pages, counts) if abs(p.t-x[0]) < 1.1])
    print("Time, is rise, cylinder, level:", [k[:4] for k in got])
    ef.report_loudness(second, found)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", nargs="?", type=Path)
    parser.add_argument("--road", action="store_true", help="read captures 165 through 168")
    args = parser.parse_args()
    readers(produce(rebuilt(args.original)))
    if args.road:
        for number in range(165, 169):
            road(number)
