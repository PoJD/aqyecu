"""A029 C77 on 154af1ea. From the repository root with canfuel alongside:
python3 -I docs/audit/engine-health/A029-idle.py [ORIGINAL]
No writes. ORIGINAL adds the local reset and warm-idle check, without side inputs.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(p).resolve()) for p in ("ecu", "tools")]
import idleair as air
import idledips
import m59img
import m96cpu


def reset(release, expected):
    rec = json.loads(Path("ecu/tel_releases.json").read_text())[str(release)]
    changes = m59img.RECIPES[rec["recipe"]]["code"]
    block = bytearray(m59img.IDLE_AIR_OLD)
    for i, orig in enumerate(block):
        old, block[i] = changes.get(0xC40E + i, (orig, orig))
        assert old == orig
    assert len(block) == 54 and m59img.own_air(release) == expected
    # Execute the preceding loop too. It is the only initializer of F0 in R18.
    code = m59img.IDLE_AIR_BEFORE + block
    for fill in (0x00, 0x55, 0xFF):
        cpu = m96cpu.Cpu(m96cpu.Flat(code))
        cpu.reset()
        cpu.due = float("inf")
        cpu.m[0xC400:0xCF00] = bytes([fill]) * 0xB00
        cpu.m[0xF0:0xF4] = bytes([fill]) * 4
        end = cpu.pc + len(code)
        for _ in range(64):
            cpu.step()
            if cpu.pc == end:
                break
        assert cpu.pc == end
        assert [cpu.rw(a) for a in (0xC4CE, 0xCE9E, 0xC4D2, 0xC4D6)] == [expected] * 4
        assert [cpu.rw(a) for a in (0xC4DA, 0xC4DE)] == [0x8000] * 2
        assert not any(cpu.rw(a) for a in (0xC4D0, 0xC4D4, 0xC4D8, 0xC4DC))
    print(f"R{release} reset 0x{expected:04X}, A/C 0x8000, remainders zero, 3 fills")
    return rec


def capture(n):
    path, = Path("test/fixtures").glob(f"{n}_*_z1.txt")
    track = air.Track()
    converter = idledips.TelTrack()
    segments = {}
    words, digits = [], set()
    for t, f in air.frames(path):
        read = air.feed(track, t, f)
        if read is None:
            continue
        assert f.can_id == 0x6B6 and f.data[0] >> 4 == 2
        word = int.from_bytes(f.data[3:5], "little")
        assert word == track.word + 0x8000
        words.append(word)
        coolant = None if track.coolant is None else 75 * track.coolant - 4800
        converter._air(f.data, track.since is not None, coolant)
        digit = converter.learn() // 100 % 10
        digits.add(digit)
        if read:
            segments.setdefault(track.since, []).append((t, track.reg, track.word, track.basis, digit))
    print(f"{n}: {len(words)} pages, {words[0]:04X} -> {words[-1]:04X}, "
          f"Learn air digits {sorted(digits)}, changes {track.changes}")
    for start, rows in segments.items():
        first, last = rows[0], rows[-1]
        print(f"  gate {start:.3f}, judged {first[0]:.3f}..{last[0]:.3f}, regulator "
              f"{air.g_s(first[1]):+.3f} -> {air.g_s(last[1]):+.3f}, "
              f"word {first[2]} -> {last[2]} counts, basis {last[3]}")
    if n == 158:
        assert set(words) == {0x7800} and track.learnt and track.basis == "word"
        print(air.verdict(track))
    if n == 159:
        first = next(iter(segments.values()))
        assert digits == {2} and all(row[3] == "word" for row in first)
        assert abs(air.g_s(first[0][1])) > 0.5
        assert first[-1][0] < next(t for t, ok, basis, *_ in track.changes if ok and basis == "idle")
        distance = abs(words[-1] - words[0])
        assert words[0] == 0x7800 and words[-1] == 0x753D and distance > air.STEP
        print(f"  endpoint {air.g_s(track.word):.4f} g/s, {distance} counts from reset, "
              f"{distance / air.STEP:.3f} steps")


def local(path, rec):
    os.environ.pop("M59_DESK_EXTRAS", None)
    import preflash
    orig = Path(path).read_bytes()
    assert sha256(orig).hexdigest() == m59img.ORIGINAL_SHA256
    img = m59img.shaped(orig, rec["recipe"])[0]
    assert sha256(img).hexdigest() == rec["sha256"]
    preflash._original = orig
    ok, detail = preflash.air_rest(preflash.Image(img, orig), None, None)
    print("air_rest only, without desk extras:", ok, detail)
    assert ok


if __name__ == "__main__":
    reset(17, 0x8000)
    r18 = reset(18, 0x7800)
    for number in range(155, 162):
        capture(number)
    if len(sys.argv) > 1:
        local(sys.argv[1], r18)
