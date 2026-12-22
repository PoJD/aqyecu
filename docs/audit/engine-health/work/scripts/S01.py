"""Replay the static scope ledger from the pinned aqyecu root, offline."""
import json
import subprocess
from collections import Counter
from pathlib import Path

# Interval digits, path, task IDs or reason. Each interval excludes its base.
LEDGER = """\
123 CLAUDE.md exclude: contributor guidance
1 docs/audit/engine-health/A013-replay.py S03
1 docs/audit/engine-health/A013-response.md S03
1 docs/audit/engine-health/A014-replay.py S03
1 docs/audit/engine-health/A014-swell.md S03
1 docs/audit/engine-health/A015-probe.md S03
1 docs/audit/engine-health/A015-replay.py S03
2 docs/audit/engine-health/A016-replay.py S03
2 docs/audit/engine-health/A016-tel8.md S03
2 docs/audit/engine-health/A017-replay.py S03
2 docs/audit/engine-health/A017-tel8.md S03
2 docs/audit/engine-health/A018-replay.py S03
2 docs/audit/engine-health/A018-tel8.md S03
1 docs/audit/engine-health/AQY-tel6-CylConfig.md S03
12 docs/audit/engine-health/README.md S03
12 docs/audit/engine-health/disagreements.md S03
12 docs/audit/engine-health/latest.md S03
123 docs/engine-health/audit-responses.md S03
123 docs/engine-health/captures.csv D02 R03
123 docs/engine-health/captures.svg exclude: rendered chart, review source data
123 docs/engine-health/cylinder-fuel.csv C02 E06
123 docs/engine-health/cylinders-share.csv D03 C03
123 docs/engine-health/cylinders-share.svg exclude: rendered chart, review source data
23 docs/engine-health/display.csv C03 X03
123 docs/engine-health/idle-log.md C01 C03
123 docs/engine-health/lambda-adaptation.md I01 E06
123 docs/engine-health/open.md I01 C03 E07
123 docs/engine-health/plan.md C01 R02
123 docs/engine-health/predictions.csv C01
123 docs/engine-health/probe-cylinders.csv E08
12 docs/engine-health/vcds.md D03
123 docs/engine-health/vehicle-history.md S02 R01 X02
1 docs/media/livepage-at-the-car.png exclude: illustrative screenshots only
1 docs/media/livepage-cylinder3-setF.png exclude: illustrative screenshots only
1 docs/media/livepage-new-layout-setB.png exclude: illustrative screenshots only
123 docs/proposals.md I01 S03
123 ecu/README.md S02 E01 E06 E07
12 ecu/cyl_recipes.json E01 E06
123 ecu/cylfuel.py E01 E06
1 ecu/flash_m59.py E09
12 ecu/m59img.py E01
123 ecu/m59tel.py E01 E02 E03 E04 E05 E08 D01
12 ecu/m96asm.py E01 E02
2 ecu/spark_recipes.json E01 E07
2 ecu/sparkmap.py E01 E07
123 ecu/tel_releases.json S02
123 ecu/test_cylfuel.py E01 E06
12 ecu/test_m59img.py E01
123 ecu/test_m59tel.py E01 E02 E03 E04 E05 E08 D01
2 ecu/test_sparkmap.py E01 E07
12 ecu/test_tel_releases.py S02
1 ecu/test_writewatch.py E09
1 ecu/writewatch.py E09
1 test/fixtures/100_cyl2860tel6f_z1.txt R03
1 test/fixtures/101_cyl2860tel6b_z1.txt R03
2 test/fixtures/102_cyl2860tel7a_z1.txt R03
2 test/fixtures/103_cyl2860tel7b_z1.txt R03
3 test/fixtures/104_tel8r6start_z1.txt D01 D02 R01 R03
3 test/fixtures/105_tel8r6idle_z1.txt D01 D02 R01 R03
3 test/fixtures/106_tel8r6restart_z1.txt D01 D02 R01 R03
3 test/fixtures/107_tel8r6heldB_z1.txt D01 D02 R02 R03
3 test/fixtures/108_tel8r6trim_z1.txt D01 D02 R02 R03
3 test/fixtures/109_tel8r6c14b1_z1.txt P01 D01 D02 D03 C01 C02 C03
3 test/fixtures/110_tel8r6c14s2_z1.txt P01 D01 D02 D03 C01 C02 C03
3 test/fixtures/111_tel8r6c14s3_z1.txt P01 D01 D02 D03 C01 C02 C03
3 test/fixtures/112_tel8r6c14s4_z1.txt P01 D01 D02 D03 C01 C02 C03
3 test/fixtures/113_tel8r6c14F_z1.txt P01 D01 D02 D03 C01 C02 C03
3 test/fixtures/114_tel8r6c14b6_z1.txt P01 D01 D02 D03 C01 C02 C03 X02
1 test/fixtures/98_cyl2860tel6_z1.txt R03
1 test/fixtures/99_cyl2860tel6a_z1.txt R03
123 test/fixtures/README.md D02 X04
123 test/fixtures/summary.json D02 X04
12 tools/aftercapture.py X04
12 tools/altfactor.py E06
2 tools/bursttime.py D01 E05
1 tools/cammark.py D03 C02
12 tools/changecheck.py R03 X04
13 tools/cylscan.py D03 C02
12 tools/ecuclear.py X05
123 tools/ecuframe.py D01
123 tools/ecufuel.py X05
12 tools/framecheck.py D01
12 tools/knockscan.py E07
123 tools/livepage.html X04
123 tools/livepage.py X04
12 tools/loadaxis.py E06
12 tools/minutetable.py X04
2 tools/misfthreshold.py D03
123 tools/probecyl.py E08
1 tools/swellscan.py C03 S03
2 tools/swingscan.py E06
2 tools/test_aftercapture.py X04
2 tools/test_bursttime.py D01 E05
123 tools/test_canlog.py D01
1 tools/test_changecheck.py R03 X04
123 tools/test_coastscan.py X04
13 tools/test_cylscan.py D03 C02
123 tools/test_ecuframe.py D01
123 tools/test_ecufuel.py X05
12 tools/test_framecheck.py D01
1 tools/test_knockscan.py E07
23 tools/test_livepage.py X04
1 tools/test_minutetable.py X04
2 tools/test_misfthreshold.py D03
123 tools/test_probecyl.py E08
2 tools/test_weakcontext.py D03
12 tools/weakcontext.py D03
"""


def git(*args):
    return subprocess.check_output(["git", *args]).decode().splitlines()


def check(manifest, tasks):
    anchors = manifest["anchors"]
    bounds = [anchors[k] for k in ("A012", "A015", "A018")]
    bounds.append(manifest["repositories"]["aqyecu"])
    if git("rev-parse", "HEAD") != bounds[-1:]:
        raise ValueError("use the pinned aqyecu checkout")
    expected = {}
    counts = Counter()
    for line in LEDGER.splitlines():
        digits, path, owner = line.split(" ", 2)
        if path in expected or not (owner.startswith("exclude: ") or
                                    set(owner.split()) <= tasks):
            raise ValueError(line)
        expected[path] = digits
        counts["excluded" if owner.startswith("exclude: ") else "assigned"] += 1
    for i, (base, head) in enumerate(zip(bounds, bounds[1:]), 1):
        if git("merge-base", base, head) != [base]:
            raise ValueError("non-ancestral boundary")
        commits = git("rev-list", base + ".." + head)
        net = set(git("diff", "--no-renames", "--name-only", base, head))
        touched = set()
        for sha in commits:
            touched.update(git("diff", "--no-renames", "--name-only", sha + "^1", sha))
        wanted = {p for p, digits in expected.items() if str(i) in digits}
        if net != wanted or touched != wanted:
            raise ValueError((i, sorted(net ^ wanted), sorted(touched ^ wanted)))
        print(i, "commits", len(commits), "net", len(net), "touched", len(touched))
    print("unique", len(expected), "assigned", counts["assigned"], "excluded", counts["excluded"])


if __name__ == "__main__":
    work = Path(__file__).resolve().parents[1]
    check(json.loads((work / "MANIFEST.json").read_text(encoding="utf-8")),
          {row["id"] for row in json.loads(
              (work / "tasks/queue.json").read_text(encoding="utf-8"))})
