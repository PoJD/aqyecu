"""Crosswalk S01 ownership to recorded work. Labels are manual, not file-name hits."""
import ast
import json
import sys
from collections import Counter
from pathlib import Path

# Only the strongest documented contact per path. An owner is an assignment.
# A reference can be a result or its associated script. No suite-wide inference.
groups = {
    "docs/audit/engine-health": {"history:S03": "*"},
    "docs": {"open": "proposals.md"},
    "docs/engine-health": {
        "table:D02,R03": "captures.csv",
        "table:C02,C03,E08": "cylinder-fuel.csv",
        "open": "cylinders-share.csv",
        "table:X03,C03": "display.csv",
        "table:C01,C03": "idle-log.md",
        "source:I01,E06": "lambda-adaptation.md",
        "source:I01,C03,E07": "open.md",
        "source:C01,R02": "plan.md",
        "table:C01": "predictions.csv",
        "table:E08": "probe-cylinders.csv",
        "source:D03": "vcds.md",
        "source:S02,R01,X02": "vehicle-history.md",
        "history:S03": "audit-responses.md",
    },
    "ecu": {
        "source:S02,E06": "README.md",
        "model:E01,E06": "cyl_recipes.json cylfuel.py",
        "source:E09": "flash_m59.py writewatch.py test_writewatch.py",
        "model:E01": "m59img.py m96asm.py",
        "model:E01,E02,E03,E04,E05,E08": "m59tel.py",
        "model:E01,E07": "spark_recipes.json sparkmap.py",
        "source:S02": "tel_releases.json test_tel_releases.py",
        "open": "test_cylfuel.py test_m59img.py test_sparkmap.py",
        "selected:E04,E05": "test_m59tel.py",
    },
    "test/fixtures": {
        "source:D02": "README.md",
        "table:D02,X04": "summary.json",
    },
    "tools": {
        "source:X04": "aftercapture.py test_aftercapture.py test_livepage.py livepage.html",
        "source:D02": "test_canlog.py",
        "limited:D02": "changecheck.py test_coastscan.py",
        "limited:D02,R03": "swellscan.py",
        "model:C02,C03,D03": "cylscan.py",
        "source:X05": "ecuclear.py ecufuel.py test_ecufuel.py",
        "model:D01": "ecuframe.py framecheck.py",
        "source:E07": "knockscan.py",
        "model:X04,E03": "livepage.py",
        "model:E08": "probecyl.py",
        "open": """altfactor.py bursttime.py cammark.py loadaxis.py minutetable.py
                   misfthreshold.py swingscan.py weakcontext.py test_bursttime.py
                   test_changecheck.py test_cylscan.py test_ecuframe.py
                   test_framecheck.py test_knockscan.py test_minutetable.py
                   test_misfthreshold.py test_probecyl.py test_weakcontext.py""",
    },
}


def main(work):
    tree = ast.parse((work / "scripts/S01.py").read_text(encoding="utf-8"))
    ledger, = [ast.literal_eval(node.value) for node in tree.body
               if isinstance(node, ast.Assign) and node.targets[0].id == "LEDGER"]
    rows = {}
    owners = Counter()
    labels = Counter()
    refs = set()
    for line in ledger.splitlines():
        _, path, who = line.split(" ", 2)
        directory, _, name = path.rpartition("/")
        if who.startswith("exclude:"):
            tag = "excluded"
        else:
            owners.update(who.split())
            if directory == "test/fixtures" and name.endswith(".txt"):
                number = int(name.split("_")[0])
                assert 98 <= number <= 114
                tag = "capture:R03" if number < 104 else "capture:D01,D02,V01"
            else:
                tag, = [key for key, names in groups[directory].items()
                        if names == "*" or name in names.split()]
        category, _, evidence = tag.partition(":")
        if evidence:
            refs.update(evidence.split(","))
        labels[category] += 1
        assert path not in rows
        rows[path] = (who, tag)
    for task in refs | set(owners):
        doc = json.loads((work / "results" / (task + ".json")).read_text(encoding="utf-8"))
        assert doc["task"] == task and doc["state"] == "done"
    for path, (who, tag) in rows.items():
        print(path, who, tag, sep=" | ")
    print("paths", len(rows), "assignments", owners.total(), "owners", len(owners))
    print(dict(sorted(labels.items())))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
