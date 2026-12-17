"""The tools this repository shares with the converter firmware, from its checkout.

`canlog.py` (the capture parser), `idledips.py` (the oracle of the firmware's
idle frames and the idle grade everything here is quoted on), `replay.py` and
`torquesim.py` (the firmware's reference decoder), `usbtin_capture.py` (the
recorder), `coastscan.py`, `fixturesummary.py` and `fixturecache.py` exist
once, in `github.com/PoJD/canfuel`, `tools/` (*the maintainer*, 17/12/2026:
shared tools live only there). This repository reads them from a checkout of
canfuel **beside its own** -- `../canfuel` from the repository root -- or from
the directory the environment variable `CANFUEL` names.

Each shared tool has a file of its own name here, two lines long, that calls
`become()`: the module then *is* canfuel's, compiled from canfuel's source
under this repository's name for it. So `import canlog`, `python
tools/canlog.py --states FILE` and a worker process that imports the module
again all behave as they did before the split, and no tool here has to know
where the source came from.

One thing is changed after the source has run: a module's `FIXTURES` (and
`fixturesummary`'s `SUMMARY`) point at **this** repository's `test/fixtures`,
because the corpus is here and canfuel keeps only the small frozen set its own
tests need.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIXTURES = os.path.normcase(os.path.join(ROOT, "test", "fixtures"))


def canfuel_tools() -> str:
    """canfuel's `tools/`, or exit saying where it was looked for."""
    root = os.environ.get("CANFUEL") or os.path.join(os.path.dirname(ROOT), "canfuel")
    tools = os.path.join(os.path.abspath(root), "tools")
    if not os.path.isfile(os.path.join(tools, "canlog.py")):
        sys.exit(
            f"sibling.py: no checkout of github.com/PoJD/canfuel at {os.path.abspath(root)}\n"
            "  clone it beside this repository (git clone https://github.com/PoJD/canfuel)\n"
            "  or set CANFUEL to where it is; then `git pull` it -- CLAUDE.md, *The sibling checkout*.")
    return tools


def become(namespace: dict) -> None:
    """Run canfuel's module of the caller's file name in the caller's namespace.

    Run as a command, the source is first run under its module name, so that
    its own `if __name__ == "__main__"` does not fire before `FIXTURES` has
    been pointed here; then its `main()` is called, which is all that guard
    does in every shared tool (canfuel's CLAUDE.md, *What aqyecu takes from
    here*, keeps it so). The module is also registered under its own name,
    so that a function handed to a worker process is found again there.
    """
    name = os.path.basename(namespace["__file__"])
    module = os.path.splitext(name)[0]
    path = os.path.join(canfuel_tools(), name)
    with open(path, encoding="utf-8") as fh:
        code = compile(fh.read(), path, "exec", dont_inherit=True)
    as_command = namespace["__name__"] == "__main__"
    if as_command:
        namespace["__name__"] = module
        sys.modules[module] = sys.modules["__main__"]
    namespace["__file__"] = path
    exec(code, namespace)
    if "FIXTURES" in namespace:
        namespace["FIXTURES"] = FIXTURES
        if "SUMMARY" in namespace:
            namespace["SUMMARY"] = os.path.join(FIXTURES, "summary.json")
    if as_command:
        sys.exit(namespace["main"]())
