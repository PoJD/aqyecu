"""Offline R18 first-key cross-check at 154af1ea. Run with python3 -I from root."""
import collections
from pathlib import Path
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("tools").resolve()))
import test_firstlook as tf

f = tf.firstlook


def sample(release):
    # The release and reset word always say R18. Only the default tuning varies.
    own = dict(zip(("own1", "own3", "own4", "own2"), f.m59img.own_idle(18)))
    values = {**own, "scan": (tf.m59tel.SCAN_TABLE[0] + 12) & 255,
              "trial_now": f.m59img.own_setting(18), "idle_learnt": 0x7800}
    number, cells = f.m59img.own_tune(release)
    return tf.capture(cells=values, release=18, tune=list(cells), base=number)


def counts(path, release, idle=False):
    frames = f.canlog.parse_file(str(path))
    start, end = f.stretch(frames, idle)
    second = f.ecuframe.read_both(str(path), frames)[2]
    records = [r for t, r in f.busframes.tuning_records(second, release) if start <= t < end]
    assert records and all(r["whole"] and r["kind"] == "DEFAULT" and r["set"] == 1
                           and not r["fell"] and not r["refused"] for r in records)
    groups = collections.Counter(tuple(r["cells"]) for r in records)
    return {i: groups[tuple(f.m59img.own_tune(i)[1])] for i in [17, 18]}, len(records)


def main():
    before, correct = sample(17), sample(18)
    diff = [i for i, (x, y) in enumerate(zip(before, correct)) if x != y]
    # The differing cell and record checksum are on the same page.
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "sample_z1.txt"
        for k, expected in [(0, 0), (diff[-1], 0), (len(before), 1)]:
            lines = before[:k] + correct[k:]
            path.write_text("\n".join(lines) + "\n", encoding="ascii")
            groups, n = counts(path, 18)
            code, report, _ = tf.look(lines, release=18)
            print("synthetic", groups, "of", n, report.splitlines()[-1])
            assert code == expected and sum(groups.values()) == n
            if k == diff[-1]:
                assert groups[17] == n - 1 and groups[18] == 1
    for capture, release in [(155, 17), (158, 18)]:
        path, = Path("test/fixtures").glob(f"{capture}_*_z1.txt")
        for idle in (False, True):
            groups, n = counts(path, release, idle)
            print(capture, "idle" if idle else "key", groups, "of", n)
            assert groups[release] == n


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    main()
