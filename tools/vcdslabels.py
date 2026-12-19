#!/usr/bin/env python3
"""VCDS's label for this ECU, when the reader has a copy -- never the
repository's.

The label file (06A-906-018-AQY.LBL) is Ross-Tech's and is not kept here
(`CLAUDE.md`; `docs/engine-health/vcds.md` is the project's own summary
of the blocks it uses). A tool that names a field of a measuring block
shows the label's own words and its specification beside its own when a
copy is at hand, **and works the same without one**.

Where a copy is looked for, the first there is:

    the tool's --labels FILE
    the environment's VCDS_LABELS
    a VCDS install on this machine   (`INSTALLS`: Labels/06A-906-018-AQY.LBL)

The file is Ross-Tech's own text, or a page that holds it inside a
`<pre>` -- the owner's private artifact *VCDS label 06A-906-018-AQY* as
it is served: a cloud session saves it into its scratchpad and points
VCDS_LABELS there. **Never copy either into the repository.**

**Where the label and the ECU's code disagree, the code is trusted**
(the owner, 17/12/2026): the two retards of 022 and of 023 are the knock
control's slots 0 and 1, 2 and 3 -- cylinders 1 and 3, 4 and 2, not 1
and 2, 3 and 4 as the label has them (`ecu/README.md`, *Knock control*).
`disagrees()` finds a label that names another cylinder than the tool
does; the tool keeps its own name and says so.

The label holds the measuring blocks and the coding only: **a fault
code's text is VCDS's own, not the label's** (`ecuframe.py --faults`
takes it from the fault readings saved in `test/fixtures/vcds`).

    python tools/vcdslabels.py [--labels FILE]            # the copy found, its groups
    python tools/vcdslabels.py [--labels FILE] --group 003
"""
import argparse
import collections
import html
import os
import re
import sys

#: The environment's variable that names a copy.
ENV = "VCDS_LABELS"
#: The label VCDS loads for this ECU.
NAME = "06A-906-018-AQY"
#: Where a VCDS install keeps its labels: Ross-Tech's default, and the
#: laptop's (`vcds_log.py`, `VCDS_DIR`).
INSTALLS = (r"C:\Ross-Tech\VCDS", r"C:\Auto-diagnostika")

#: A field of a measuring block: its name (the label's two name parts)
#: and the rest of its line (a specification, a range, a remark).
Label = collections.namedtuple("Label", "name note")

_CELL = re.compile(r"^(\d{1,3}),([0-4]),(.*)$")
_CODING = re.compile(r"^C\d+,")
_PRE = re.compile(r"<pre[^>]*>(.*?)</pre>", re.S | re.I)
_SPEC = re.compile(r"(?:Specifikace|Specification|Spezifikation|Sollwert)\s*:\s*([^|]*)",
                   re.I)
_CYLINDER = re.compile(r"(?:v[aá]lec|valce|cylinder|zylinder)\s*(\d)", re.I)


def text_of(data):
    """The label's text from a file's bytes: Ross-Tech's own (UTF-8, or
    Windows-1250 as VCDS writes a Czech one), or the `<pre>` of a page
    that holds it."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1250", "replace")
    m = _PRE.search(text)
    return html.unescape(m.group(1)) if m else text


def parse(text):
    """{(group "003", field 0 to 4): Label} -- field 0 is the group's own
    title. `GGG,F,name,name,the rest`; a `;` line is a comment, a `Cn,`
    line the coding's, and a line that is none of them continues the
    field above it (the artifact's page wraps a long one)."""
    out = {}
    last = None
    for line in text.splitlines():
        s = line.strip()
        m = _CELL.match(s)
        if m:
            parts = [p.strip() for p in m.group(3).split(",")]
            last = (m.group(1).zfill(3), int(m.group(2)))
            out[last] = Label(" ".join(p for p in parts[:2] if p),
                              ", ".join(p for p in parts[2:] if p))
        elif not s or s.startswith(";") or _CODING.match(s):
            last = None
        elif last is not None:
            name, note = out[last]
            out[last] = Label(name, f"{note} {s}") if note else Label(f"{name} {s}", "")
    return out


def find(path=None, environ=None):
    """The copy to read, or None: `path` as given (a file that is not
    there is the caller's error), else the environment's, else an
    install's -- each of those only when the file exists."""
    if path:
        return path
    environ = os.environ if environ is None else environ
    candidates = [environ.get(ENV)] + [
        os.path.join(d, "Labels", NAME + ext)
        for d in INSTALLS for ext in (".LBL", ".lbl")]
    return next((p for p in candidates if p and os.path.isfile(p)), None)


def load(path=None, environ=None):
    """(the labels, the file they are from) -- ({}, None) with no copy."""
    where = find(path, environ)
    if where is None:
        return {}, None
    with open(where, "rb") as f:
        return parse(text_of(f.read())), where


def specification(label):
    """The label's specification ("740...820 ot/min"), or ""."""
    m = _SPEC.search(label.note)
    return m.group(1).strip() if m else ""


def words(label):
    """A label in a line: its name, then its specification or, without
    one, the rest of its line."""
    rest = specification(label) or label.note
    return f"{label.name}; {rest}" if rest else label.name


def cylinder(text):
    """The one cylinder a text names, or None (none, or more than one)."""
    found = set(_CYLINDER.findall(text))
    return int(found.pop()) if len(found) == 1 else None


def disagrees(label, by_code):
    """The cylinder the label names where it is another than `by_code`,
    the ECU's code's (None: the tool names none); else None."""
    named = cylinder(label.name)
    return named if by_code is not None and named not in (None, by_code) else None


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The reader's own copy of VCDS's label for this ECU "
                    "(never the repository's): where it was found and what "
                    "it holds.")
    ap.add_argument("--labels", metavar="FILE",
                    help=f"the copy to read; else ${ENV}, else a VCDS "
                         "install on this machine")
    ap.add_argument("--group", metavar="GGG", help="this group's fields")
    a = ap.parse_args(argv)
    labels, where = load(a.labels)
    if where is None:
        print(f"no copy of the label: give --labels FILE or set {ENV} "
              "(the tools work without one)")
        return 1
    groups = sorted({g for g, _ in labels})
    print(f"{where}: {len(labels)} lines of {len(groups)} groups")
    if a.group:
        group = a.group.zfill(3)
        for (g, f), label in sorted(labels.items()):
            if g == group:
                print(f"  {g}.{f}  {words(label)}")
    else:
        print("  " + " ".join(groups))
    return 0


if __name__ == "__main__":
    sys.exit(main())
