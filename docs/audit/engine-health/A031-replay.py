"""Offline cross-checks for the readers at 15d6377. Run with python3 -I from root."""
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
prior = runpy.run_path(str(Path(__file__).with_name("A030-replay.py")))
tf, sample = prior["tf"], prior["sample"]
counts, releases = prior["previous"]["counts"], prior["releases"]


def synthetic():
    good, other = sample(18), sample(17)
    last = max(i for i, (x, y) in enumerate(zip(good, other)) if x != y)
    code, report, wrong = tf.look(other[:last] + good[last:], release=18)
    assert code == 1 and wrong == [["the", "tuning"]] and "54 of 55" in report
    statuses = [(i, s) for i, s in enumerate(tf.capture(release=17)) if s.startswith("t6B2")]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "sample_z1.txt"
        for changes, n in (([], 0), (statuses[:-1], 136), (statuses[-1:], 1),
                           (statuses[70:71], 1), (statuses, 137)):
            lines = good.copy()
            for i, line in changes:
                assert lines[i].startswith("t6B2")
                lines[i] = line
            path.write_text("\n".join(lines) + "\n", encoding="ascii")
            seen = releases(path)
            groups, total = counts(path, 18)
            assert seen[17] == n and seen[18] == 137 - n and total == groups[18] == 55
            code, report, wrong = tf.look(lines, release=18)
            print("synthetic", seen, report.splitlines()[-1])
            assert code == int(n > 0) and wrong == ([["0x6B2", "release"]] if n else [])
            if 0 < n < 137:
                assert f"{n} of 137 statuses of another, the first 17 at" in report


def command(*args):
    return subprocess.run([sys.executable, "-B", *args], capture_output=True, text=True)


def actual():
    for capture, release, expected in ((155, 17, (280, 336)), (158, 18, (384, 109))):
        path, = Path("test/fixtures").glob(f"{capture}_*_z1.txt")
        for idle in (False, True):
            seen = releases(path, idle)
            groups, total = counts(path, release, idle)
            result = command("tools/firstlook.py", str(path), "--release", str(release),
                             *(["--idle"] if idle else []))
            print(capture, "idle" if idle else "key", seen, groups, result.stdout.splitlines()[-1])
            assert result.returncode == 0 and seen == {release: expected[idle]}
            assert groups[release] == total


def verdicts():
    early = {"a KEEP cut off", "the tuning at the outputs", "each cylinder's own spark at the coils",
             "each cylinder's own spark and the guard", "the lambda controller at full load"}
    r17 = {"each cylinder's own spark behind a fall of the load, 4,600 rpm",
           "each cylinder's own spark behind a fall of the load, 5,600 rpm",
           "each cylinder's own spark, a retard about the fall",
           "a pass in time at 5,250 rpm, a retard held", "a pass in time at 6,150 rpm, a retard held"}
    registry = json.loads(Path("ecu/tel_releases.json").read_text())
    prefix = "not run on this image: "
    for n, expected in enumerate((early, early, set(), r17, set()), 14):
        result = command("ecu/preflash.py", "--verdict", registry[str(n)]["sha256"])
        names = [s[len(prefix):].split(" -- ", 1)[0] for s in result.stdout.splitlines()
                 if s.startswith(prefix)]
        print(n, len(names), result.stdout.splitlines()[-1])
        assert len(names) == len(expected) and set(names) == expected
        assert result.returncode == int(n < 17)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    verdicts()
    synthetic()
    actual()
