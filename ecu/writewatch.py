#!/usr/bin/env python3
"""Follow an ECU write's output and print only what the maintainer is told.

`flash_m59.py write` runs in the background with its output in a file; this
follows that file and prints one line per event, for the Monitor tool:

  * the transfer, every 5 %: ecuflash's bare "N%" lines and its
    "transfer N%" lines, counted only after "requesting download" -- the
    slow init prints a 10 % ... 100 % bar of its own at every wake, which
    is not the write;
  * the phases: security granted, erase complete, transfer exit, the
    checksum, the verdict;
  * every error at once -- except the two refusals every write on this ECU
    has shown and gone on past (`10 81` refused with 7F 10 12, the erase
    asking for security first);
  * the end: flash_m59's verdict (SUCCEEDED, FAILED, CANCELLED, no verdict)
    or an `EXIT N` line, after which it exits. **The file is flash_m59's
    output, redirected, not `ecuflash.log`**, which holds the tool's own
    words alone and ends with "[exit N, not used]" and no verdict (the
    audit's E09.2): on that one the watch says so and stops, `GRACE_S`
    after the line, instead of waiting for ever.

    python ecu/writewatch.py LOG [--from-start] [--step 5]

By default it reads what is already in the file without printing it (to
know where the write stands), then prints only what is new, so a watch
re-armed in the middle of a write repeats nothing; `--from-start` prints it
all. ecuflash ends its progress lines with a carriage return, not a newline:
both end a line here.
"""
import argparse
import os
import re
import sys
import time

TRANSFER = re.compile(r"(?:^|transfer )(\d{1,3})%")
DOWNLOAD = "requesting download"
EXIT_TRANSFER = "requesting transfer exit"
BENIGN = (
    "10 81 was refused with 7F 10 12",
    "SecurityAccessDenied_SecurityAccessRequested",
    "Erase asked for security",
)
PHASES = (
    "Security access granted",
    "Erase complete",
    "requesting transfer exit",
    "checksum matched",
    "Writing ECU flash memory succeeded",
)
ERROR = re.compile(r"error|fail|refus|negative|timeout|timed out|traceback|"
                   r"exception|abort|denied|mismatch|no answer", re.I)
#: flash_m59's last line in the tool's own log (`flash_m59.run()`)
TOOL_EXIT = re.compile(r"^\[exit (-?\d+), not used\]")
#: and how long a verdict is waited for behind it
GRACE_S = 10.0
END = re.compile(r"write SUCCEEDED|write FAILED|CANCELLED before erasing|"
                 r"no verdict line found|^EXIT -?\d+")


class Watch:
    """Turns the log's lines into events; `done` once the write has ended."""

    def __init__(self, step=5):
        self.step = step
        self.shown = None
        self.done = False
        self.transferring = False
        self.tool_exit = None            # ecuflash's exit code, once its log has said it

    def feed(self, line):
        line = line.strip()
        if not line:
            return []
        out = []
        if DOWNLOAD in line:
            self.transferring = True
        elif EXIT_TRANSFER in line:
            self.transferring = False
        m = TOOL_EXIT.search(line)
        if m:
            self.tool_exit = int(m.group(1))
            return []
        m = TRANSFER.search(line)
        if m and not self.transferring:
            return []
        if m:
            p = int(m.group(1))
            if self.shown is None or p >= self.shown + self.step or \
                    (p == 100 and self.shown != 100):
                self.shown = p if p == 100 else p - p % self.step
                out.append(f"transfer {p} %")
            return out
        if END.search(line):
            self.done = True
            return [line]
        if any(b in line for b in BENIGN):
            return []
        if any(ph in line for ph in PHASES) or ERROR.search(line):
            out.append(line)
        return out


def lines_of(text):
    return re.split(r"\r\n|\r|\n", text)


def follow(path, watch, from_start, poll=0.5, grace=GRACE_S):
    while not os.path.exists(path):
        time.sleep(poll)
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        tail = ""
        quiet = not from_start
        waited = 0.0
        while not watch.done:
            chunk = f.read()
            if quiet:
                parts = lines_of(chunk)
                tail = parts.pop()
                for line in parts:
                    watch.feed(line)
                quiet = False
                continue
            if not chunk:
                if watch.tool_exit is not None:
                    if waited >= grace:
                        watch.done = True
                        print(f"ecuflash ended (exit {watch.tool_exit}) and this file holds no "
                              "verdict: it is the tool's own log; the verdict is in "
                              "flash_m59.py's output", flush=True)
                        return
                    waited += poll
                time.sleep(poll)
                continue
            waited = 0.0
            parts = lines_of(tail + chunk)
            tail = parts.pop()
            for line in parts:
                for ev in watch.feed(line):
                    print(ev, flush=True)
                if watch.done:
                    break
        if tail and not watch.done:
            for ev in watch.feed(tail):
                print(ev, flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("log")
    ap.add_argument("--from-start", action="store_true")
    ap.add_argument("--step", type=int, default=5)
    a = ap.parse_args(argv)
    follow(a.log, Watch(a.step), a.from_start)
    return 0


if __name__ == "__main__":
    sys.exit(main())
