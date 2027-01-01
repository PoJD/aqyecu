"""Public A037.2 replay for 2b594a8f. From the repository root, with sibling canfuel."""
import io
import json
import runpy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

old = runpy.run_path("docs/audit/engine-health/A037-pace.py")
ls = old["ls"]


def report(rows):
    out = io.StringIO()
    ls.report(rows, [], out)
    return out.getvalue()


def cohort():
    # Keep the original synthetic drive and supply the second, now required, record.
    release = ls.releases
    rows = []

    def paired(data, loss, pace):
        result = release(data, loss, pace=pace + [(2.3, pace[0][1])])
        rows.extend(result)
        return result

    with patch.object(ls, "releases", paired):
        old["cohort"]()
    planned = ls.planned(rows)
    assert len(planned) == 60 and len(ls.light(rows)) == 66
    lines = report(rows).splitlines()
    assert "15 / 15 at 1, 15 / 15 at 0" in lines[-2] and "x 0.95" in lines[-2]
    assert "x 0.64" in lines[-1]
    row = planned[0]
    for rpm, hold, ok in [(2000, 1.5, True), (2800, 1.5, True), (1999, 2, False),
                          (2801, 2, False), (2200, 1.49, False)]:
        assert bool(ls.planned([dict(row, rpm=rpm, held=hold)])) == ok
    sparse = [dict(row, gear=g, pace=p, kick=k + i) for p in (0, 1)
              for g, k in [(3, 100 + 50*p), (4, 100 - 25*p)] for i in (-1, 0, 1)]
    for sample in (sparse[:-6] + sparse[-5:], sparse):
        print("A037.2a", report(sample).splitlines()[-2])


def scan(seq):
    # Only the upshift event time is injected. Real decoding and scan attribution.
    frames = sorted(seq, key=lambda x: x.ts_ms)
    with patch.object(ls.canlog, "parse_file", return_value=frames), patch.object(ls, "over", return_value=[(5., 100.)]):
        return ls.scan("synthetic")


def coverage():
    frames, status, tune = old["frames"], old["status"], old["tune"]
    (control,), _ = scan(frames())
    assert control["brake"] and control["kind"] is None
    assert not scan(frames(True))[0]
    drive = list(frames(brake=False))
    assert len(ls.planned(scan(drive)[0])) == 1
    for omit in (lambda t: True, lambda t: t < 4150, lambda t: t > 6480):
        assert not scan(f for f in drive if f.can_id != 0x1A0 or not omit(f.ts_ms))[0]
    print("A037.2b brake, masked interval and missing coverage at both ends OK")

    def labels(pages, rel=21):
        (r,), ((step, _),) = scan([status(rel), *pages, *drive])
        assert r["pace"] == step
        return step

    for rel in (20, 21):
        for s in range(8):
            assert labels(tune(4360, s, rel) + tune(5400, s, rel), rel) == (s if rel == 21 and s <= 2 else None)
    bad = [f for k in range(1, 10) for f in tune(200 + 520*k, 2, bad=True)]
    for s in (1, 2):
        assert labels(tune(200, 1) + bad + tune(5400, s)) is None
    assert labels(tune(4360, 1) + tune(5400, 2)) is None
    bad = [f for k in range(1, 14) for f in tune(1240 + 520*k, 2, bad=True)]
    print("A037.2c matching endpoints 1.28/8.56 s, 13 invalid between, labels at 5 s",
          labels(tune(1240, 1) + bad + tune(8520, 1)))


def flat():
    r, = ls.releases(*old["test"].drive())
    assert ls.half([r]*10)[0] is None
    assert ls.ratio([r]*3, [r]*3) is None
    text = report([dict(r, pace=p) for p in (0, 1) for _ in range(10)])
    assert "not enough yet" in text and "0 / 10 at 1, 0 / 10 at 0" in text
    print("A037.2d constant speed and constant kick report survives")


def timing():
    import preflash as gate
    from m59img import RECIPES

    rel = json.loads(Path("ecu/tel_releases.json").read_text())["21"]
    wait = {a: pair for a, pair in RECIPES[rel["recipe"]]["cells"].items() if 0xADF4 <= a < 0xADF4 + 30}
    assert wait == {0xADF4 + 5*g + c: (n, 40) for g, n in [(2, 60), (3, 60), (4, 50)] for c in (3, 4)}
    assert gate.LET_GO == (11, 37) and gate.CUT_BY == 2.0
    assert len(gate.PACE_RUNS) == 13 and sum(rpm >= 1900 for rpm, _, _ in gate.PACE_RUNS) == 11
    # Mutate just a synthetic cut timestamp. No original, image or engine is run.
    def fake(img, rpm, pace, seconds=2.3, gear=4):
        speed = round(rpm / 40)
        share = gate.y.pace_share(pace, speed)
        cells = [30000]
        for _ in range(10):
            cells.append(cells[-1] - ((cells[-1] - 128) * share >> 8))
        return cells, late if (rpm, pace, gear) == (2050, 2, 3) else 1.5, SimpleNamespace(m={0xA4: speed}, resets=[])

    with patch.object(gate, "paced", return_value=True), patch.object(gate, "own_cells", return_value={}), \
            patch.object(gate, "let_go", fake):
        for late in [1.73, 2.0, 2.001, 2.13, None]:
            ok, msg, _ = gate.dashpot(SimpleNamespace(img=None, orig=None), None, None)
            assert ok == (late is not None and late <= 2.0), msg
            if not ok:
                assert "fuel's cut" in msg
    print("Six warm waits verified. Synthetic gate boundary OK. R21 SHA present in saved gate:",
          rel["sha256"] in json.loads(Path("ecu/preflash.json").read_text()))


if __name__ == "__main__":
    cohort()
    coverage()
    flat()
    timing()
    old["hook"]()
    old["fixture"]()
