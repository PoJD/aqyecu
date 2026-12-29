#!/usr/bin/env python3
"""What an image costs the ECU: the README's table, from the gate's verdicts.

Not the canfuel firmware: this is for the car's own engine ECU (*the owner*,
26/12/2026: a summary every release has to change -- the program memory beside
the original's and what is left, the RAM, the processor and the bus -- as
canfuel keeps its own). The gate weighs every image at the desk beside the
original and stores the figures with its verdict (`preflash.py`, `summary()`:
the `budget` of `preflash.json`); this puts the newest releases' into the
repository's README, between its two marks:

    python3 ecu/budgets.py            # the table
    python3 ecu/budgets.py --write    # into ../README.md
    python3 ecu/budgets.py --check    # exit 1 unless it stands there

`test_budgets.py` holds the README to it, so CI is red until a new release's
figures stand there: no image, no emulation, the two JSON files alone.
Standard library only.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
README = os.path.join(HERE, "..", "README.md")
RELEASES = os.path.join(HERE, "tel_releases.json")
VERDICTS = os.path.join(HERE, "preflash.json")
BEGIN, END = "<!-- budgets:begin -->", "<!-- budgets:end -->"
SHOWN = 3                           # releases beside the original, the newest last
#: the car's other units on the same bus, % of its bits: the ten identifiers
#: that are not this ECU's in `134`'s unfiltered capture (25/12/2026), each at
#: its median period -- 524 frames a second -- every bit on the wire counted
OTHERS = 12.2


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def budgets(releases=None, verdicts=None):
    """[(a release's number, its verdict's budget, the number of checks)]
    of every release whose verdict has one, the oldest first."""
    releases = load(RELEASES) if releases is None else releases
    verdicts = load(VERDICTS) if verdicts is None else verdicts
    out = []
    for n in sorted(releases, key=int):
        v = verdicts.get(releases[n]["sha256"])
        if v and v.get("passed") and v.get("budget"):
            out.append((int(n), v["budget"], len(v["checks"])))
    return out


def missing(releases=None, verdicts=None):
    """The newest release, where it has no budget: the README cannot be
    current then."""
    releases = load(RELEASES) if releases is None else releases
    newest = max(releases, key=int)
    return None if int(newest) in [n for n, _, _ in budgets(releases, verdicts)] else int(newest)


def n(x):
    return f"{x:,}"


def tight(left):
    """The two banks with the least room under their bounds."""
    two = sorted(left.items(), key=lambda kv: (kv[1], int(kv[0])))[:2]
    return ", ".join(f"{n(v)} in bank {k}" for k, v in two) or "—"


HELD = "a retard held"              # in the words of a pass the gate weighs with one


def nearest(passes):
    """Of the passes over 10 ms, the one nearest the longest it may be."""
    return min(passes, key=lambda x: (round(x["may"] - x["now"], 2), x["rpm"]), default=None)


def at(passes, point):
    """A release's pass at `point`, in words: none listed is one that kept
    the loop's 10 ms there -- or, with a retard held (the gate's format 14,
    release 18 on), one that was never weighed so."""
    for x in passes:
        if (x["rpm"], x["load"]) == (point["rpm"], point["load"]):
            return f"{x['now']:.2f} ms"
    return "not weighed" if HELD in point["load"] else "10 ms"


def table(shown):
    """The lines of the table for `shown`, [(number, budget, checks)]."""
    last = shown[-1][1]
    lim, flash = last["limits"], last["flash"]
    top = lim["stack_top"]
    near = nearest(last["passes"])
    plain = nearest([x for x in last["passes"] if HELD not in x["load"]])     # every release has been weighed so
    rpm = 6150                          # the gate's second point (`preflash.budget`)
    head = ["", "the original"] + [f"release {k}" for k, _, _ in shown] + ["the limit the gate holds"]
    rows = [
        [f"**Program memory** — flash in use, of {n(flash['size'])} bytes", n(flash["size"] - flash["erased_original"])]
        + [n(b["flash"]["size"] - b["flash"]["erased"]) for _, b, _ in shown] + [""],
        ["… erased flash left", n(flash["erased_original"])] + [n(b["flash"]["erased"]) for _, b, _ in shown] + [""],
        ["… bytes that differ from the original, maps and code", "—"]
        + [n(b["flash"]["changed"]) for _, b, _ in shown] + ["the recipe's and no other"],
        ["… the least room left under a bank's bound, bytes", "—"]
        + [tight(b["flash"]["left"]) for _, b, _ in shown] + ["none at or past the bound"],
        [f"**RAM** — the kept window's bytes laid out for our cells, of {last['ram']['of']}", "0"]
        + [str(b["ram"]["cells"]) for _, b, _ in shown] + ["no other byte of it given a value"],
        ["… the stack at its deepest, bytes", str(top - last["stack_original"])]
        + [str(top - b["stack"]) for _, b, _ in shown] + [str(top - lim["stack"])],
        ["**Processor** — what the interrupts leave the main loop, at the idle / at "
         f"{n(rpm)} rpm and full throttle", "{:.0f} % / {:.0f} %".format(*last["loop_original"])]
        + ["{:.0f} % / {:.0f} %".format(*b["loop"]) for _, b, _ in shown] + [""],
        ["… of its time in our own code, there", "0"]
        + [f"{b['cpu'][0]:.1f} % / {b['cpu'][1]:.1f} %" for _, b, _ in shown] + [f"{lim['cpu']:.0f} %"],
    ] + [
        [f"… a pass of the main loop at {n(x['rpm'])} rpm and {x['load']}"
         + (", the point nearest its limit" if x is near else ""), f"{x['was']:.2f} ms"]
        + [at(b["passes"], x) for _, b, _ in shown] + [f"{x['may']:.2f} ms"]
        for x in ([plain] if plain is near else [plain, near]) if x] + [
        ["**Bus** — the ECU's frames a second, at the idle", f"{last['bus']['frames'][1]:.0f}"]
        + [f"{b['bus']['frames'][0]:.0f}" for _, b, _ in shown] + [""],
        ["… their share of the bus's 500 kbit/s", f"{last['bus']['factory']:.1f} %"]
        + [f"{b['bus']['factory'] + b['bus']['own']:.1f} %" for _, b, _ in shown]
        + [f"the original's and {lim['bus']:.0f} %"],
    ]
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows]


def block(releases=None, verdicts=None):
    """What stands between the README's two marks."""
    every = budgets(releases, verdicts)
    if not every:
        return "No release has been weighed by the gate yet (`ecu/preflash.py`)."
    shown = every[-SHOWN:]
    k, last, checks = shown[-1]
    whole = last["bus"]["factory"] + last["bus"]["own"] + OTHERS
    ours = ", ".join(f"0x{i} {f:.0f}" for i, f in sorted(last["bus"].get("ours", {}).items()))
    near = nearest(last["passes"])
    return "\n".join(table(shown) + [
        "",
        f"Weighed by the gate at the desk, each image beside the original, among its {checks} checks "
        "([`ecu/preflash.py`](ecu/preflash.py)): the whole ECU on an emulator at the car's own pace. "
        "**An image over a limit gets no verdict and is not written.**",
        "",
        "- **The processor is the budget nearest its limit.** All of our code runs in the main loop, which "
        "starts a pass every 10 ms while the interrupts leave it the time; from some 4,500 rpm they do not, "
        "in the original either, and a pass grows by what ours takes."
        + (f" Release {k}'s nearest stands {near['may'] - near['now']:.2f} ms under what it may be." if near else "")
        + " Spark and injection are the interrupts' and wait for no pass.",
        "- **The bus**: every bit on the wire is counted, the stuffed ones too"
        + (f"; release {k}'s own frames a second: {ours}" if ours else "")
        + f". The car's other units take {OTHERS:.1f} % beside the ECU's, so with release {k} the bus stands at "
        f"about {whole:.0f} %. Ours have higher identifiers than any frame the car's units send, and so the "
        "lowest priority.",
        "- **The flash** is short only where a bank is full; the two fullest are named.",
        "",
        "How each figure is weighed and why the limits are what they are: [`ecu/README.md`](ecu/README.md), "
        "*What an image costs*. Written by `python3 ecu/budgets.py --write` from the verdicts in "
        "`ecu/preflash.json`, and checked in CI: a new release has to put its figures here. Do not edit by hand."])


def in_readme(text):
    """The README's own block, or None where the marks are not there."""
    if BEGIN not in text or END not in text:
        return None
    return text.split(BEGIN, 1)[1].split(END, 1)[0].strip("\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="put the table into the README")
    ap.add_argument("--check", action="store_true", help="exit 1 unless the README has it")
    a = ap.parse_args(argv)
    new = block()
    late = missing()
    if late is not None:
        print(f"release {late} has no budget in its verdict: run the gate on it (preflash.py ... --write)",
              file=sys.stderr)
    with open(README, encoding="utf-8") as f:
        text = f.read()
    if a.check:
        ok = late is None and in_readme(text) == new
        print("the README has it" if ok else "the README does not have it: python3 ecu/budgets.py --write")
        return 0 if ok else 1
    if a.write:
        if in_readme(text) is None:
            sys.exit(f"no {BEGIN} ... {END} in the README")
        head, rest = text.split(BEGIN, 1)
        with open(README, "w", encoding="utf-8", newline="\n") as f:
            f.write(head + BEGIN + "\n\n" + new + "\n\n" + END + rest.split(END, 1)[1])
        return 0 if late is None else 1
    print(new)
    return 0 if late is None else 1


if __name__ == "__main__":
    sys.exit(main())
