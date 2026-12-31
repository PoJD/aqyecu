"""A036.8b.1 and A036.8c.1 after the fixes. Run from the repository root.
python3 -IB docs/audit/engine-health/A036-R1-records.py

No original image, file writes, drive simulation, process pool or device.
The legacy input is frozen so a new lab/beside.json cannot remove the test.
Synthetic run outputs exercise the real matching, verdict and show functions.
"""
import contextlib
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path("lab").resolve()))
import beside as b


def check_legacy():
    # Fields consumed by again() from "19 20 166 1/3+1" at f549d0f5.
    band = dict(cylinder=2, state="open", rpm=2400, pieces=[30, 40, 41])
    item = dict(capture=166, piece_s=30.0, skip=1, every=3,
                expected=["3 full 5880-6600 load 117- = -1.5"], passed=False)
    # Isolate each reason for refusal as well as replaying the original.
    cases = [("legacy", band),
             ("integer pieces", dict(band, weights=[[2400, 50]])),
             ("no weights", dict(band, pieces=[[30, 30.0]]))]
    for label, saved in cases:
        with patch.object(b.drive, "pieces", side_effect=AssertionError("unexpected drive access")), \
             patch.object(b, "ProcessPoolExecutor", side_effect=AssertionError("unexpected work")):
            try:
                b.again(None, None, dict(item, named=[saved]))
            except SystemExit as exc:
                msg = str(exc)
                assert "older rule" in msg and "anew" in msg
                assert msg.index("`run`") < msg.index("`again`")
                print(label, "refused before drive access:", msg)
            else:
                raise AssertionError(f"{label} accepted")


def check_show(n):
    band = dict(cylinder=2, state="open", rpm=2400, pieces=[[0, 30.0]], weights=[[2400, 50]])
    item = dict(date="synthetic", pieces=1, named=[band], capture=166, expected=[],
                piece_s=30, skip=0, every=1,
                rules={"B3": "does not hold: cylinder 2 open 2400-2800 rpm +3.00"})
    # One short piece per side and draw. Supply raw run outputs behind the pool.
    state = np.array([b.drive.STATES.index("open")])
    data = {"burns": np.array([[0.0, 2, 15.0]] * n), "rpm": np.array([2440.]),
            "load": np.array([80.])}
    with patch.object(b.drive, "pieces", return_value=([(None, 0, 3000)], {})), \
         patch.object(b, "ProcessPoolExecutor", return_value=contextlib.nullcontext()), \
         patch.object(b.drive, "back", side_effect=lambda _, work: [(None, None, data)] * len(work)), \
         patch.object(b.drive, "state_of", return_value=state):
        item["again"] = b.again(None, None, item, draws=8, out=io.StringIO())
    answer, = item["again"]
    assert answer["draws"] == 8 and answer["burns"] == [n] * 8
    item["passed"] = b.passed(item["rules"], item["named"], item["again"])
    if n == 9:
        expected = (None, None, b.UNTOLD, False)
        status, line = "NOT PASSED", "no figure on 8 draws of 9-9 burns in common, NOT TOLD"
    else:
        assert n == 10
        expected = (0.0, 0.0, b.LEVEL, True)
        status, line = "PASSED", "+0.00 +- 0.00 on 8 draws of 10-10 burns in common, LEVEL"
    assert (answer["deg"], answer["err"], answer["answer"], item["passed"]) == expected
    ledger = json.loads(json.dumps({"synthetic": item}, allow_nan=False))
    buf = io.StringIO()
    with patch.object(b, "kept", return_value=ledger), contextlib.redirect_stdout(buf):
        rc = b.main(["show"])
    text = buf.getvalue()
    assert rc == 0 and text.startswith(f"synthetic: {status} (")
    assert f"cylinder 2 open 2400 rpm: {line}" in text
    print(status, line)


if __name__ == "__main__":
    check_legacy()
    check_show(9)
    check_show(10)
