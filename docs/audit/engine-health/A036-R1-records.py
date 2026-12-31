"""Public A036.8 record handling at f549d0f5. Run from the repository root.
python3 -IB docs/audit/engine-health/A036-R1-records.py

No original image, file writes, drive simulation, process pool or device.
Only the scheduling inputs to again() and the in-memory ledger for show()
are substituted. The real selection, draw, verdict and rendering code run.
"""
import contextlib
import io
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path("lab").resolve()))
import beside as b

KEY = "19 20 166 1/3+1"


def check_legacy():
    item = b.kept()[KEY]
    assert item["named"][0]["pieces"] == [30, 40, 41]
    assert not item["passed"]
    # This failure precedes any use of a drive piece or either image.
    with patch.object(b.drive, "pieces", return_value=([], {})), \
         patch.object(b, "ProcessPoolExecutor", side_effect=AssertionError("unexpected work")):
        try:
            b.again(None, None, item)
        except TypeError as exc:
            assert "unpack" in str(exc)
            print("legacy again:", exc)
        else:
            raise AssertionError("Recheck legacy handling")


def check_show(n):
    band = dict(cylinder=2, state="open", rpm=2400, pieces=[[0, 30.0]])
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
    assert answer["burns"] == [n] * 8
    item["passed"] = b.passed(item["rules"], item["named"], item["again"])
    supported = n >= b.DRAW_BURNS
    assert item["passed"] == supported
    assert answer["answer"] == (b.LEVEL if supported else b.UNTOLD)
    if not supported:
        assert answer["deg"] is None and answer["err"] is None
    buf = io.StringIO()
    with patch.object(b, "kept", return_value={"synthetic": item}), contextlib.redirect_stdout(buf):
        try:
            rc = b.main(["show"])
        except TypeError as exc:
            assert not supported and "NoneType" in str(exc)
            result = str(exc)
        else:
            assert supported and rc == 0 and b.LEVEL in buf.getvalue()
            result = "ok"
    print(n, "burns per draw:", answer["answer"], "passed", item["passed"], "show:", result)


if __name__ == "__main__":
    check_legacy()
    check_show(9)
    check_show(10)
