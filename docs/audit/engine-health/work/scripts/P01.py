"""P01 only. From pinned aqyecu run python3 -I /absolute/path/to/P01.py.

Stream the six manifest blobs. Emit JSON lines to stdout, all offsets in ms
from the first frame of each file. No ECU or acquisition modules imported.
"""
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha1
import json
from pathlib import Path
import re

WORK = Path(__file__).resolve().parents[1]
HEADER = b"# host clock at the first frame: "
FRAME = re.compile(rb"t([0-7][0-9A-F]{2})8([0-9A-F]{16})([0-9A-F]{4})\n")
PERIOD = 60001  # canfuel/tools/canlog.py:60-75, USBtin Z1
BUS_LIMIT = 100
MARKER_LIMIT = 240  # 1.5 times the observed 160 ms mode
# plan.md at the manifest's captures_added, lines 128-167. Order 1,3,4,2.
B = (128, 138, 134, 128)
PLAN = {109: B, 110: (128, 134, 134, 132), 111: (132, 138, 130, 128),
        112: (132, 134, 138, 124), 113: (130, 128, 130, 128), 114: B}


def crc8(data):
    """CRC-8/SMBUS over the first seven status bytes, ecu/m59tel.py:1175."""
    value = 0
    for byte in data:
        value ^= byte
        for _ in range(8):
            value = ((value << 1) ^ (7 if value & 128 else 0)) & 255
    return value


def marker(payload, t, expected):
    # Format and field positions only, ecu/m59tel.py:240-243,2461-2474.
    data = bytes.fromhex(payload.decode())
    if data[0] >> 4 != 6 or crc8(data[:7]) != data[7]:
        raise ValueError(f"unusable 6B2 at {t} ms")
    four = tuple(data[2:6])
    return dict(first=t, last=t, n=0, raw=data.hex(), release=data[1],
                source=("IMAGE", "TEMP", "SAVED", "FALLBACK")[data[0] & 3],
                locked=bool(data[0] & 4), rejected=bool(data[0] & 8),
                number=data[6], four=four, matches_four=four == expected,
                matches_temp=(data[0] & 3) == 1)


def scan(cap, entry):
    path = Path(entry["path"])
    digest = sha1(f"blob {path.stat().st_size}\0".encode())
    prev = last_status = last_payload = None
    t = backwards = wraps = max_gap = 0
    gaps, runs, number_drops = [], [], []
    intervals = Counter()
    rpm = Counter()
    with path.open("rb") as stream:
        header = next(stream)
        digest.update(header)
        if not header.startswith(HEADER):
            raise ValueError(f"{path}: missing host anchor")
        host = datetime.fromisoformat(header[len(HEADER):].decode().strip())
        if host.utcoffset() is None:
            raise ValueError(f"{path}: no host offset")
        for n, line in enumerate(stream, 1):
            digest.update(line)
            m = FRAME.fullmatch(line)
            if not m or int(m[3], 16) >= PERIOD:
                raise ValueError(f"{path}:{n+1}: unexpected frame or stamp")
            raw = int(m[3], 16)
            if prev is None:
                first = raw
            else:
                dt = (raw - prev) % PERIOD
                if raw < prev:
                    backwards += 1
                    if dt > BUS_LIMIT:
                        # Ambiguous backward jumps must not inflate the span.
                        raise ValueError(f"{path}:{n+1}: possible Z1 reset {prev}->{raw}")
                    wraps += 1
                max_gap = max(max_gap, dt)
                if dt > BUS_LIMIT:
                    gaps.append([t, t + dt])
                t += dt
            prev = raw
            if m[1] == b"280":
                # Zero vs nonzero only, tools/ecuframe.py:573-575.
                rpm[(len(gaps), m[2][4:8] == b"0000")] += 1
            if m[1] != b"6B2":
                continue
            if last_status is not None:
                intervals[t-last_status] += 1
            if m[2] != last_payload:
                run = marker(m[2], t, PLAN[cap])
                if runs and run["number"] < runs[-1]["number"]:
                    number_drops.append([runs[-1]["last"], t])
                runs.append(run)
                last_payload = m[2]
            last_status = t
            runs[-1]["last"] = t
            runs[-1]["n"] += 1
    if digest.hexdigest() != entry["blob"]:
        raise ValueError(f"{path}: blob mismatch")
    return dict(cap=cap, host=host.isoformat(), frames=n, span=t,
                z1=[first, prev], wraps=wraps, suspect_z1_resets=backwards - wraps,
                max_gap=max_gap, gaps=gaps, expected=PLAN[cap], runs=runs,
                request_drops=number_drops, marker_count=sum(r["n"] for r in runs),
                marker_mode=intervals.most_common(1)[0][0] if intervals else None,
                marker_max=max(intervals, default=None),
                marker_gaps=sum(v for k, v in intervals.items() if k > MARKER_LIMIT),
                rpm_nonzero_zero_by_segment=[[rpm[i, False], rpm[i, True]]
                                             for i in range(len(gaps)+1)])


def main():
    captures = json.loads((WORK / "MANIFEST.json").read_text())["captures"]
    previous_end = None
    for cap in PLAN:
        row = scan(cap, captures[str(cap)])
        host = datetime.fromisoformat(row["host"])
        if previous_end is not None:
            row["approx_between_files"] = (host - previous_end) // timedelta(milliseconds=1)
        previous_end = host + timedelta(milliseconds=row["span"])
        print(json.dumps(row))


if __name__ == "__main__":
    main()
