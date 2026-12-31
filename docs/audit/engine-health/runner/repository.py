"""Git transport for the independent review. No writes to the user's checkout."""

import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = "docs/audit/engine-health/"
CURRENT = "runs/current.json"
MAIN = "refs/heads/main"


class Stop(RuntimeError):
    """Stop without taking over a claim or replacing any remote work."""


def require(condition, message):
    if not condition:
        raise Stop(message)


def encode(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def valid_origin(url, name):
    return url.removesuffix(".git") in {
        prefix + "PoJD/" + name for prefix in
        ("https://github.com/", "git@github.com:", "ssh://git@github.com/")
    }


def safe_path(path):
    clean = PurePosixPath(path)
    return (not clean.is_absolute() and str(clean) == path and ".." not in clean.parts
            and re.fullmatch(r"[a-zA-Z0-9._/-]+\.(?:json|md)", path)
            and (path.startswith("runs/") or path in ("README.md", "latest.md", "disagreements.md")))


class Repository:
    def __init__(self, path, name="aqyecu"):
        self.path = Path(path).resolve()
        self.name = name
        self.check_remote()
        self.journal = Path(self.git("rev-parse", "--path-format=absolute",
                                     "--git-common-dir").strip()) / "aqy-audit"

    def check_remote(self):
        for opts in ([], ["--push"]):
            urls = self.git("remote", "get-url", *opts, "--all", "origin").splitlines()
            require(len(urls) == 1 and valid_origin(urls[0], self.name),
                    f"Expected a single origin for PoJD/{self.name} (fetch and push).")

    def git(self, *args, data=None, index=None, timeout=90):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
            env.pop(key, None)
        if index:
            env["GIT_INDEX_FILE"] = str(index)
        p = subprocess.run(["git", "-C", str(self.path), *args], env=env, input=data,
                           capture_output=True, encoding="utf-8", timeout=timeout)
        if p.returncode:
            # Do not publish stderr or an origin containing credentials.
            raise Stop(f"git {args[0]} failed ({p.returncode}). Check the clone, network and permissions.")
        return p.stdout

    def head(self):
        refs = self.git("ls-remote", "--exit-code", "origin", MAIN).split()
        require(len(refs) == 2 and refs[1] == MAIN, "No unique origin/main.")
        sha = refs[0]
        try:
            self.git("cat-file", "-e", sha + "^{commit}")
        except Stop:
            self.git("fetch", "--no-tags", "--no-write-fetch-head", "origin", sha)
        return sha

    def read(self, commit, path):
        name = ROOT + path
        if not self.git("ls-tree", "--name-only", commit, "--", name).strip():
            return None
        return self.git("show", f"{commit}:{name}")

    def snapshot(self, revision, dest):
        require(re.fullmatch("[0-9a-f]{40}", revision), "Pin the full input commit.")
        self.git("merge-base", "--is-ancestor", revision, self.head())
        dest.mkdir()
        with TemporaryDirectory() as tmp:
            idx = Path(tmp) / "index"
            self.git("read-tree", revision, index=idx)
            self.git("checkout-index", "--all", "--prefix=" + dest.as_posix() + "/",
                     index=idx, timeout=300)

    def commit(self, base, paths, message):
        require(self.name == "aqyecu" and paths and all(safe_path(p) for p in paths),
                "Refusing an out-of-scope publication.")
        with TemporaryDirectory() as tmp:
            idx = Path(tmp) / "index"
            self.git("read-tree", base, index=idx)
            for path, content in paths.items():
                blob = self.git("hash-object", "-w", "--stdin", data=content).strip()
                self.git("update-index", "--add", "--cacheinfo", "100644", blob,
                         ROOT + path, index=idx)
            tree = self.git("write-tree", index=idx).strip()
        names = self.git("diff", "--no-renames", "--name-only", "-z", base, tree)
        changed = set(names.rstrip("\0").split("\0"))
        require(changed and changed <= {ROOT + p for p in paths}, "Unexpected or empty diff.")
        return self.git("commit-tree", tree, "-p", base, "-m", message).strip()

    def update(self, change):
        """Reapply a pure transition to the actual main after a race. Never force."""
        for _ in range(4):
            base = self.head()
            files, message = change(base)
            new = self.commit(base, files, message)
            self.check_remote()
            try:
                self.git("push", "--quiet", "origin", f"{new}:{MAIN}")
            except (Stop, subprocess.TimeoutExpired):
                latest = self.head()
                if latest == base:
                    raise
                if self.git("merge-base", new, latest).strip() != new:
                    # Only retry a competing fast-forward. Recheck all ownership in change().
                    self.git("merge-base", "--is-ancestor", base, latest)
                    continue
            self.git("merge-base", "--is-ancestor", new, self.head())
            for path, content in files.items():
                require(self.read(new, path) == content, f"Remote validation failed for {path}")
            print(f"{new[:12]}  {message}", flush=True)
            return new
        raise Stop("Repeated main changes. Retry from remote state.")
