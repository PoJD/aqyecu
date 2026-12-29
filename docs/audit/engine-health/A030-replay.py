"""Offline cross-checks for 4d2d606f. Run python3 -I from the repository root."""
from collections import Counter
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
previous = runpy.run_path(str(Path(__file__).with_name("A029-firstlook.py")))
tf, sample = previous["tf"], previous["sample"]
f = tf.firstlook


def releases(path, idle=False):
    frames = f.canlog.parse_file(str(path))
    start, end = f.stretch(frames, idle)
    rows = [s for t, s in f.ecuframe.fuel_status(str(path), frames) if start <= t < end]
    assert rows and all(s["whole"] for s in rows)
    return Counter(s["release"] for s in rows)


def first_key():
    good, other = sample(18), sample(17)
    last = max(i for i, (x, y) in enumerate(zip(good, other)) if x != y)
    mixed = other[:last] + good[last:]
    code, report, wrong = tf.look(mixed, release=18)
    assert code == 1 and wrong == [["the", "tuning"]] and "54 of 55" in report
    print("A029.6", report.splitlines()[-1])
    # Vary just the status stream. The two releases share the trim bytes.
    statuses = [(i, s) for i, s in enumerate(tf.capture(release=17)) if s.startswith("t6B2")]
    assert f.m59img.own_idle(17) == f.m59img.own_idle(18)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "sample_z1.txt"
        for num, result in ((0, 0), (len(statuses) - 1, 0), (len(statuses), 1)):
            lines = good.copy()
            for i, line in statuses[:num]:
                assert lines[i].startswith("t6B2")
                lines[i] = line
            path.write_text("\n".join(lines) + "\n", encoding="ascii")
            counts = releases(path)
            groups, n = previous["counts"](path, 18)
            assert n == groups[18] == 55
            code, report, wrong = tf.look(lines, release=18)
            print("synthetic", counts, report.splitlines()[-1])
            assert code == result
            if num == len(statuses) - 1:
                assert counts == {17: 136, 18: 1}
    for capture, release in ((155, 17), (158, 18)):
        path, = Path("test/fixtures").glob(f"{capture}_*_z1.txt")
        for idle in (False, True):
            seen = releases(path, idle)
            groups, n = previous["counts"](path, release, idle)
            print(capture, "idle" if idle else "key", seen, "tuning", groups)
            assert set(seen) == {release} and groups[release] == n


def verdicts():
    registry = json.loads(Path("ecu/tel_releases.json").read_text())
    gate = json.loads(Path("ecu/preflash.json").read_text())
    for n in range(14, 19):
        digest = registry[str(n)]["sha256"]
        result = subprocess.run([sys.executable, "-B", "ecu/preflash.py", "--verdict", digest],
                                text=True, capture_output=True)
        flagged = [line for line in result.stdout.splitlines() if line.startswith("not run on this image:")]
        assert len(flagged) == {14: 3, 15: 3, 16: 0, 17: 5, 18: 0}[n]
        assert result.returncode == int(n < 17)
        print(n, len(flagged), "flagged", result.stdout.splitlines()[-1])
        if n in (14, 15):
            missed = [c["check"] for c in gate[digest]["checks"]
                      if c["words"].startswith(("nothing of the kind", "the image leaves the controller"))]
            assert set(missed) == {"a KEEP cut off", "the lambda controller at full load"}
            assert all(name not in line for name in missed for line in flagged)
            print("Additional skipped rows", missed)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    verdicts()
    first_key()
