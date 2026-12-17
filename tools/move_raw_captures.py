#!/usr/bin/env python3
"""Move the unfiltered captures from canfuel's release to this repository's.

One-shot, for the laptop (a cloud session can neither create a release nor
fill one): every asset of `PoJD/canfuel`, release `raw-captures`, is
downloaded, uploaded to `PoJD/aqyecu`, release `raw-captures`, downloaded
back from there and compared by SHA-256 before the next one is touched.
Nothing is deleted from canfuel -- the maintainer removes the old release
by hand once this has printed that every asset matches.

    python tools/move_raw_captures.py            # everything not yet moved
    python tools/move_raw_captures.py --dry-run  # only say what would move

Needs the GitHub CLI (`gh`), signed in. It can be stopped and run again: an
asset already in the target with the same size is checked, not sent again.
Delete this file once the old release is gone (CLAUDE.md: a one-shot
procedure that has been followed is deleted).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile

SOURCE = "PoJD/canfuel"
TARGET = "PoJD/aqyecu"
TAG = "raw-captures"


def gh(*args, check=True):
    return subprocess.run(["gh", *args], check=check, text=True,
                          capture_output=True).stdout


def assets(repo):
    """name -> size for the release's assets, or None when there is no release."""
    r = subprocess.run(["gh", "release", "view", TAG, "--repo", repo,
                        "--json", "assets"], text=True, capture_output=True)
    if r.returncode != 0:
        return None
    return {a["name"]: a["size"] for a in json.loads(r.stdout)["assets"]}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(repo, name, into):
    os.makedirs(into, exist_ok=True)
    gh("release", "download", TAG, "--repo", repo, "--pattern", name,
       "--dir", into, "--clobber")
    return os.path.join(into, name)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    src = assets(SOURCE)
    if src is None:
        sys.exit(f"no release {TAG} in {SOURCE}")
    dst = assets(TARGET)
    if dst is None:
        print(f"{TARGET} has no release {TAG}: creating it")
        if not args.dry_run:
            gh("release", "create", TAG, "--repo", TARGET,
               "--title", "Raw CAN captures",
               "--notes", "Unfiltered CAN captures from the car, gzip, one "
                          "per recorded session (CLAUDE.md, Sessions at the car).")
        dst = {}

    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (name, size) in enumerate(sorted(src.items()), 1):
            print(f"[{i}/{len(src)}] {name} ({size / 1e6:.1f} MB)", flush=True)
            if args.dry_run:
                print("    would " + ("verify" if dst.get(name) == size else "move"))
                continue
            there = fetch(SOURCE, name, os.path.join(tmp, "src"))
            want = sha256(there)
            if dst.get(name) != size:
                gh("release", "upload", TAG, there, "--repo", TARGET, "--clobber")
            back = fetch(TARGET, name, os.path.join(tmp, "dst"))
            ok = sha256(back) == want
            print(f"    sha256 {want[:16]}... {'matches' if ok else 'DOES NOT MATCH'}")
            if not ok:
                bad.append(name)
            os.remove(there)
            os.remove(back)
    if args.dry_run:
        return 0
    if bad:
        print("NOT MATCHING, the old release must stay: " + ", ".join(bad))
        return 1
    print(f"all {len(src)} assets are in {TARGET} and match; "
          f"the release in {SOURCE} can be deleted by hand")
    return 0


if __name__ == "__main__":
    sys.exit(main())
