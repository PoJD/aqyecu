"""Integration tests use a private temporary Git remote and an offline fake Codex."""

from datetime import datetime, timedelta, timezone
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit
from repository import ROOT, Repository, Stop, valid_origin
import worker


def job(name):
    return {"id": name, "scope": f"Check the {name} example."}


def report(kind="finding"):
    result = dict.fromkeys(worker.LIMITS, "A bounded reproduction with 5/7 observations.")
    result.update(kind=kind, priority="P2" if kind == "finding" else "none")
    answer = {"result": result}
    if kind in ("finding", "clear"):
        answer["check"] = {"decision": "confirmed", "basis": "Repeated independently."}
    return answer


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True,
                                   stderr=subprocess.PIPE).strip()


class Local(Repository):
    def check_remote(self):
        # The test fixture uses only its own bare repository.
        if self.git("remote", "get-url", "origin").strip() != str(self.path.parent / "remote"):
            raise Stop("Expected the temporary test remote.")


class Sandbox(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name).resolve()
        self.home = home
        self.clone = home / "repo"
        self.clone.mkdir()
        remote = home / "remote"
        git(home, "init", "--bare", "-b", "main", str(remote))
        git(self.clone, "init", "-b", "main")
        git(self.clone, "config", "user.email", "test@example.invalid")
        git(self.clone, "config", "user.name", "Offline Test")
        git(self.clone, "remote", "add", "origin", str(remote))
        (self.clone / ROOT).mkdir(parents=True)
        for f in ["README.md", "latest.md", "disagreements.md"]:
            (self.clone / ROOT / f).write_text("# Title\n\nPrior reviews A034.\n")
        (self.clone / "code").write_text("pinned\n")
        git(self.clone, "add", ".")
        git(self.clone, "commit", "-m", "history")
        git(self.clone, "push", "-u", "origin", "main")
        self.repo = Local(self.clone)
        self.input = self.repo.head()
        self.plan = {"review": "A035", "revision": self.input,
                     "tasks": [job("one"), job("two"), job("three"), job("four"),
                               dict(job("five"), after=["one", "four"])]}

    def current(self):
        return audit.state_at(self.repo, self.repo.head())

    def start(self):
        audit.initialize(self.repo, self.plan)
        return audit.claim(self.repo, "A035")

    def test_scoped_output_and_concurrency(self):
        (self.clone / "code").write_text("unrelated staged change\n")
        git(self.clone, "add", "code")
        staged = git(self.clone, "write-tree")
        start, ids, token = self.start()
        self.assertEqual(ids, ["one", "two", "three"])
        self.assertEqual(audit.ready(start), [])
        with self.assertRaises(Stop):
            audit.initialize(self.repo, dict(self.plan, review="A036"))
        with self.assertRaises(Stop):
            audit.claim(self.repo, "A035")
        with self.assertRaises(Stop):
            audit.finish(self.repo, "A035", "one", "mismatch", report())
        commit = audit.finish(self.repo, "A035", "two", token, report())
        self.assertIn("A035.1", self.repo.read(commit, "runs/A035/two.md"))
        self.assertIn("runs/A035/STATUS.md", self.repo.read(commit, "latest.md"))
        self.assertEqual(audit.ready(self.current()), [])  # no refill
        with self.assertRaises(Stop):
            audit.finish(self.repo, "A035", "two", token, report())
        for name in ("three", "one"):
            audit.finish(self.repo, "A035", name, token, report())
        self.assertEqual(audit.ready(self.current()), ["four"])
        self.assertEqual(git(self.clone, "write-tree"), staged)
        self.assertEqual(git(self.clone, "rev-parse", "HEAD"), self.input)
        changed = git(self.clone, "diff", "--name-only", self.input, self.repo.head())
        self.assertTrue(all(path.startswith(ROOT) for path in changed.splitlines()))

    def test_limits_and_scope(self):
        self.assertTrue(valid_origin("git@github.com:PoJD/aqyecu.git", "aqyecu"))
        with self.assertRaises(Stop):
            Repository(self.clone)
        for path in ["../bad.md", "runs/../bad.md", "/runs/file.md", "runs/x.py", "runner/code.md"]:
            with self.assertRaises(Stop):
                self.repo.commit(self.input, {path: "bad"}, "bad")
        for plan in [dict(self.plan, review="A034"), dict(self.plan, revision="main"),
                     dict(self.plan, tasks=[job("one"), job("one")]), dict(self.plan, tasks=[job("summary")]),
                     dict(self.plan, tasks=[dict(job("test"), after=["test"])])]:
            with self.assertRaises(Stop):
                audit.initialize(self.repo, plan)
        self.assertEqual(self.repo.head(), self.input)

    def test_checkpoint_before_any_worker_and_ordered_dependencies(self):
        audit.initialize(self.repo, self.plan)
        active = 0
        high_water = 0
        order = []
        guard = threading.Lock()
        barrier = threading.Barrier(3)

        def fake(cwd, task, context, timeout):
            nonlocal active, high_water
            self.assertEqual((cwd / "code").read_text(), "pinned\n")
            self.assertFalse((cwd / ".git").exists())
            self.assertEqual(self.current()["jobs"][task["id"]]["state"], "running")
            with guard:
                order.append(task["id"])
                active += 1
                high_water = max(high_water, active)
            if task["id"] in ("one", "two", "three"):
                barrier.wait(timeout=10)
            if task["id"] in ("five", "summary"):
                self.assertIn(" · one · finding", context)
                self.assertIn(" · four · finding", context)
            with guard:
                active -= 1
            return report("summary" if task["id"] == "summary" else "finding")

        with patch.object(worker, "review", fake):
            self.assertEqual(audit.run(self.repo, "A035", 25, False), 0)
            self.assertEqual(len(order), 3)
            self.assertEqual(audit.run(self.repo, "A035", 25, True), 0)
            self.assertEqual(audit.run(self.repo, "A035", 25, True), 0)
        self.assertEqual(high_water, 3)
        self.assertEqual(order[3:], ["four", "five", "summary"])
        self.assertEqual(self.current()["jobs"]["summary"]["state"], "done")
        self.assertEqual(self.repo.read(self.repo.head(), "README.md").count("A035"), 2)
        for doc in ("latest.md", "disagreements.md"):
            index = self.repo.read(self.repo.head(), doc)
            self.assertIn("[Synthesis]", index)
            self.assertEqual(index.count("[A035."), 5)
            self.assertIn("Prior reviews A034.", index)
        audit.initialize(self.repo, dict(self.plan, review="A036"))
        self.assertEqual(self.current()["review"], "A036")

    def test_pending_journal_survives_failed_push(self):
        self.plan["tasks"] = [job("one")]
        state, _, token = self.start()
        with patch.object(worker, "review", return_value=report()):
            audit.work(self.repo, state, state["jobs"]["one"], token, self.clone, "", 10)
        real = self.repo.git

        def fail(*args, **kwargs):
            if args[0] == "push":
                raise Stop("disconnected")
            return real(*args, **kwargs)
        with patch.object(self.repo, "git", fail), self.assertRaises(Stop):
            audit.resume_saved(self.repo, "A035")
        self.assertEqual(self.current()["jobs"]["one"]["state"], "running")
        audit.resume_saved(self.repo, "A035")
        expected = self.repo.head()
        audit.resume_saved(self.repo, "A035")
        self.assertEqual(self.repo.head(), expected)
        self.assertEqual(audit.ready(self.current()), ["summary"])

    def test_competing_main_is_preserved(self):
        state, _, token = self.start()
        original = self.repo.commit
        other = self.home / "other"
        git(self.home, "clone", str(self.home / "remote"), str(other))
        git(other, "config", "user.name", "Other")
        git(other, "config", "user.email", "other@example.invalid")
        race = []

        def commit(*args):
            sha = original(*args)
            if not race:
                (other / "code").write_text("concurrent change\n")
                git(other, "commit", "-am", "unrelated")
                git(other, "push")
                race.append(True)
            return sha

        with patch.object(self.repo, "commit", commit):
            audit.finish(self.repo, "A035", "one", token, report())
        self.assertEqual(self.repo.git("show", self.repo.head() + ":code"), "concurrent change\n")
        self.assertEqual(self.current()["jobs"]["one"]["state"], "done")

    def test_watchdog_and_bounded_retries(self):
        self.plan["tasks"] = [job("one")]
        state, _, token = self.start()
        started = datetime.fromisoformat(state["jobs"]["one"]["started"])
        # Another task's update must not conceal a stuck owner.
        state["updated"] = (started + timedelta(minutes=19)).isoformat()
        self.assertEqual(audit.health(state, started + timedelta(seconds=1199))[0], 0)
        self.assertEqual(audit.health(state, started + timedelta(seconds=1200))[0], 2)
        audit.finish(self.repo, "A035", "one", token, {"failure": "interrupted"})
        _, _, new = audit.claim(self.repo, "A035")
        with self.assertRaises(Stop):
            audit.finish(self.repo, "A035", "one", token, report())
        audit.finish(self.repo, "A035", "one", new, {"failure": "timeout"})
        self.assertEqual(audit.health(self.current(), datetime.now(timezone.utc))[0], 3)
        self.assertEqual(audit.ready(self.current()), [])
        audit.retry(self.repo, "A035", "one")
        self.assertEqual(audit.ready(self.current()), ["one"])

    def test_unconfirmed_results_never_become_findings(self):
        state, _, token = self.start()
        result = report()
        result["check"]["decision"] = "unconfirmed"
        audit.finish(self.repo, "A035", "one", token, result)
        audit.finish(self.repo, "A035", "two", token, report("blocked"))
        self.assertFalse(self.current()["listed"])
        self.assertNotIn("A035", self.repo.read(self.repo.head(), "latest.md"))
        with self.assertRaises(Stop):
            audit.finish(self.repo, "A035", "three", token, {"result": report()["result"], "check": {}})
        self.assertIsNone(self.repo.read(self.repo.head(), "runs/A035/three.md"))


    def test_partial_delivery_while_another_worker_is_running(self):
        self.plan["tasks"] = [job("early"), job("slow")]
        audit.initialize(self.repo, self.plan)
        published = threading.Event()
        real_finish = audit.finish

        def on_push(*args):
            commit = real_finish(*args)
            if args[2] == "early":
                published.set()
            return commit

        def fake(cwd, task, context, timeout):
            if task["id"] == "slow":
                self.assertTrue(published.wait(10))
                self.assertEqual(self.current()["jobs"]["early"]["state"], "done")
                return report("clear")
            return report()

        with patch.object(audit, "finish", on_push), patch.object(worker, "review", fake):
            self.assertEqual(audit.run(self.repo, "A035", 25, False), 0)
        self.assertEqual(audit.ready(self.current()), ["summary"])
        self.assertNotIn("finding", self.current()["jobs"]["slow"])

    def test_automatic_retry_is_bounded(self):
        self.plan["tasks"] = [job("one")]
        audit.initialize(self.repo, self.plan)
        with patch.object(worker, "review", side_effect=subprocess.TimeoutExpired("codex", 1)) as fake:
            self.assertEqual(audit.run(self.repo, "A035", 1, True), 3)
            self.assertEqual(fake.call_count, 2)
        self.assertFalse(self.current()["listed"])
        self.assertEqual(self.current()["jobs"]["one"]["reason"], "timeout")
        self.assertIsNone(self.repo.read(self.repo.head(), "runs/A035/summary.md"))

    def test_invalid_claim_never_reaches_main(self):
        audit.initialize(self.repo, self.plan)
        head = self.repo.head()
        with self.assertRaises(Stop):
            audit.claim(self.repo, "A035", ["one", "four"])
        self.assertEqual(self.repo.head(), head)


class ProcessTests(unittest.TestCase):
    def test_independent_watchdog_alerts_once_without_taking_over(self):
        repo = Mock()
        s = audit.plan_state({"review": "A037", "revision": "a" * 40, "tasks": [job("one")]})
        s["updated"] = (datetime.now(timezone.utc) - timedelta(minutes=21)).isoformat()
        with patch.object(audit, "state_at", return_value=s), patch.object(subprocess, "Popen") as popen:
            tick = subprocess.TimeoutExpired("audit", 30)
            popen.return_value.wait.side_effect = [tick, tick, 3]
            with patch.object(sys, "stderr", new=io.StringIO()) as alerts:
                self.assertEqual(audit.supervise(repo, "A037"), 3)
                self.assertEqual(alerts.getvalue().count("watchdog: stalled"), 1)
        repo.update.assert_not_called()

    def test_real_timeout(self):
        with tempfile.TemporaryDirectory() as cwd:
            with self.assertRaises(subprocess.TimeoutExpired):
                worker.execute([sys.executable, "-c", "import time; time.sleep(60)"], cwd, "", 0.15)

    def test_output_budget(self):
        for text in ("", "x" * 800, "/home/user/secrets", "https://example.invalid", "key\0"):
            with self.assertRaises(Stop):
                worker.clean(text, 700)

    @unittest.skipUnless(os.name == "posix", "uses a temporary script executable")
    def test_codex_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            executable = Path(tmp) / "codex"
            executable.write_text(f"""#!{sys.executable}
import json, sys, pathlib
args = sys.argv[1:]
assert args[0:2] == ["exec", "--ephemeral"] and args[-1] == "-"
assert args[args.index("--sandbox") + 1] == "read-only"
spec = json.loads(pathlib.Path(args[args.index("--output-schema") + 1]).read_text())
msg = sys.stdin.read()
out = pathlib.Path(args[args.index("--output-last-message") + 1])
if "status" in spec["properties"]:
    out.write_text(json.dumps({{"status":"ready"}}))
elif "decision" in spec["properties"]:
    assert "Independently verify" in msg
    out.write_text(json.dumps({report()['check']!r}))
else:
    assert "Check data" in msg
    out.write_text(json.dumps({report()['result']!r}))
""")
            executable.chmod(0o700)
            with patch.dict(os.environ, PATH=tmp + os.pathsep + os.environ["PATH"]):
                worker.probe()
                answer = worker.review(tmp, job("one"), "Check data", 15)
                self.assertEqual(answer, report())


if __name__ == "__main__":
    unittest.main()
