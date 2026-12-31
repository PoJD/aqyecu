#!/usr/bin/env python3
"""Resumable, single-publisher independent reviews. Python 3.10+ and Git."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repository import CURRENT, ROOT, Repository, Stop, encode, require
import worker

STALE = 20 * 60
MAX_ATTEMPTS = 2
ID = r"A[0-9]{3,5}"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def plan_state(plan):
    require(isinstance(plan, dict) and {"review", "revision", "tasks"} <= plan.keys()
            <= {"review", "revision", "tasks", "canfuel"}, "Expected review, revision, tasks and optional canfuel.")
    require(re.fullmatch(ID, plan["review"]), "Invalid review ID.")
    for key in ("revision", "canfuel"):
        if key in plan:
            require(re.fullmatch("[0-9a-f]{40}", plan[key]), "Full commit IDs required.")
    require(isinstance(plan["tasks"], list) and 1 <= len(plan["tasks"]) <= 24,
            "Use 1–24 checks per numbered review.")
    jobs = {}
    for item in plan["tasks"]:
        require(isinstance(item, dict) and {"id", "scope"} <= item.keys() <= {"id", "scope", "after"},
                "Use id, scope and optional after.")
        name, deps = item["id"], item.get("after", [])
        require(re.fullmatch("[a-z][a-z0-9-]{0,30}", name) and name not in jobs and name not in ("summary", "status"),
                "Bad or duplicate task id.")
        require(isinstance(deps, list) and len(deps) <= 3 and len(set(deps)) == len(deps)
                and all(dep in jobs for dep in deps), "Specify up to three earlier prerequisites.")
        worker.clean(item["scope"], 900)
        jobs[name] = dict(item, after=deps, state="pending", attempts=0)
    jobs["summary"] = dict(id="summary", scope="Independent synthesis", after=list(jobs),
                           state="pending", attempts=0)
    return dict(review=plan["review"], revision=plan["revision"], canfuel=plan.get("canfuel"),
                jobs=jobs, updated=now(), listed=False)


def state_at(repo, head):
    raw = repo.read(head, CURRENT)
    if raw is None:
        return None
    review = json.loads(raw)["review"]
    require(re.fullmatch(ID, review), "Invalid current review.")
    state = json.loads(repo.read(head, f"runs/{review}/state.json"))
    require(state["review"] == review, "Review mismatch.")
    return state


def status(state):
    jobs = state["jobs"]
    complete = sum(t["state"] == "done" for t in jobs.values())
    lines = [f"# {state['review']} · {complete}/{len(jobs)} complete (including synthesis)", "",
             f"Reviewed revision `{state['revision']}` · checkpoint {state['updated']}", "",
             "Respond to published findings by ID in [the response log](../../../../engine-health/audit-responses.md).",
             "Pending, unconfirmed and blocked checks confer no approval. No vehicle changes.", "",
             "| Check | State | Attempts | Started (UTC) |",
             "| --- | --- | ---: | --- |"]
    for name, task in jobs.items():
        cell = name
        if task["state"] == "done":
            cell = f"[{name}]({name}.md) · {task.get('finding', task['kind'])}"
        lines.append(f"| {cell} | {task['state']} | {task['attempts']} | {task.get('started', '—')} |")
        if "reason" in task:
            lines.append(f"| ↳ {name} | {task['reason']} | | |")
    return "\n".join(lines) + "\n"


def checkpoint(s):
    s["updated"] = now()
    base = f"runs/{s['review']}/"
    return {base + "state.json": encode(s), base + "STATUS.md": status(s)}


def initialize(repo, plan):
    state = plan_state(plan)
    review = state["review"]

    def transaction(head):
        previous = state_at(repo, head)
        require(not previous or previous["jobs"]["summary"]["state"] == "done", "A review is still open.")
        repo.git("merge-base", "--is-ancestor", state["revision"], head)
        existing = repo.git("ls-tree", "-r", "--name-only", head, "--", ROOT).splitlines()
        require(not any(p.startswith((ROOT + review + "-", ROOT + f"runs/{review}/")) for p in existing)
                and review not in (repo.read(head, "README.md") or ""), "Review ID already used.")
        return {CURRENT: encode({"review": review}), **checkpoint(state)}, f"{review} · queue pinned checks"
    return repo.update(transaction)


def ready(s):
    jobs = s["jobs"]
    if any(t["state"] == "running" for t in jobs.values()):
        return []  # no refills while any worker from this wave is active
    return [t["id"] for t in jobs.values() if t["state"] == "pending"
            and all(jobs[d]["state"] == "done" for d in t["after"])][:3]


def claim(repo, review, expected=None):
    owner = secrets.token_hex(12)
    chosen = []

    def transaction(head):
        s = state_at(repo, head)
        require(s and s["review"] == review, "Active review changed.")
        chosen[:] = ready(s)
        require(expected is None or chosen == list(expected), "Ready set changed. Restart the wave.")
        require(chosen, "No ready work. Check active ownership and blockers.")
        for name in chosen:
            t = s["jobs"][name]
            t.pop("reason", None)
            t.update(state="running", owner=owner, started=now(), attempts=t["attempts"] + 1)
        return checkpoint(s), f"{review} · start {', '.join(chosen)}"
    commit = repo.update(transaction)
    return state_at(repo, commit), chosen, owner


def render_report(s, t, bundle):
    result = bundle["result"]
    caption = t.get("finding", s["review"]) + " · " + t["id"] + " · " + t["kind"]
    if "finding" in t:
        caption += " · " + result["priority"]
    lines = [f"# {caption}", "", f"Reviewed revision `{s['revision']}`. Offline evidence only.", ""]
    sections = {"Scope": t["scope"], **{key.capitalize(): result[key] for key in worker.LIMITS}}
    if "check" in bundle:
        sections["Independent verification"] = bundle["check"]["basis"]
    # Model text is always literal. It cannot inject links, headings or executable files.
    for title, body in sections.items():
        lines.extend(["## " + title, "", *("    " + line for line in body.splitlines()), ""])
    return "\n".join(lines) + "\n"


def list_review(repo, head, s, new_task):
    review = s["review"]
    link = f"[{review} · independent checks](runs/{review}/STATUS.md)"
    paths = {}
    for path in ["README.md", "latest.md", "disagreements.md"]:
        original = repo.read(head, path)
        require(original, f"Missing index {path}.")
        if s["listed"]:
            require(original.count(link) == 1, f"Index entry changed in {path}.")
        else:
            require(review not in original, f"ID collision in {path}.")
        if path == "README.md" and not s["listed"]:
            paths[path] = original.rstrip() + "\n- " + link + "\n"
        elif not s["listed"]:
            title, sep, body = original.partition("\n\n")
            require(sep, f"Unexpected layout in {path}.")
            paths[path] = (title + sep + "## " + link + "\n\nRespond to verified findings by ID "
                           "as they appear. Follow the link for current scope and completion.\n\n"
                           "## Previous reviews\n\n" + body)
        if path != "README.md" and ("finding" in new_task or new_task["id"] == "summary"):
            label = new_task.get("finding", "Synthesis")
            entry = f"[{label}](runs/{review}/{new_task['id']}.md)"
            anchor = "## " + link + "\n\n"
            content = paths.get(path, original)
            require(content.count(anchor) == 1, f"Missing audit anchor in {path}.")
            paths[path] = content.replace(anchor, anchor + entry + "\n\n", 1)
    s["listed"] = True
    return paths


def apply_result(repo, head, s, t, bundle):
    if "failure" in bundle:
        require(bundle["failure"] in ("timeout", "worker error", "interrupted"), "Unknown failure.")
        t["reason"] = bundle["failure"]
        t["state"] = "pending" if t["attempts"] < MAX_ATTEMPTS else "blocked"
        return {}
    result = worker.validate(bundle["result"], worker.SCHEMA)
    final = t["id"] == "summary"
    if result["kind"] == "blocked":
        t.update(state="blocked", reason="missing evidence")
        return {}
    require((result["kind"] == "summary") == final, "Invalid synthesis.")
    if not final:
        check = worker.validate(bundle["check"], worker.CHECK)
        if check["decision"] != "confirmed":
            t.update(state="blocked", reason="verification inconclusive")
            return {}
    t.update(state="done", kind=result["kind"])
    if t["kind"] == "finding":
        # IDs are allocated during the atomic publication, never by workers.
        count = sum("finding" in job for job in s["jobs"].values())
        t["finding"] = f"{s['review']}.{count + 1}"
    files = list_review(repo, head, s, t)
    report = f"runs/{s['review']}/{t['id']}.md"
    require(repo.read(head, report) is None, "A result exists. Reconcile before continuing.")
    files[report] = render_report(s, t, bundle)
    return files


def finish(repo, review, name, owner, bundle):
    def transaction(head):
        s = state_at(repo, head)
        require(s and s["review"] == review, "Review changed.")
        t = s["jobs"][name]
        require(t["state"] == "running" and t.get("owner") == owner, "Claim no longer matches.")
        files = apply_result(repo, head, s, t, bundle)
        t.pop("owner")
        t["finished"] = now()
        files.update(checkpoint(s))
        return files, f"{review} · {name} {t['state']} {t.get('finding', '')}".rstrip()
    return repo.update(transaction)


def retry(repo, review, name):
    def transaction(head):
        s = state_at(repo, head)
        require(s and s["review"] == review, "Review changed.")
        t = s["jobs"][name]
        require(t["state"] == "blocked", "Only a resolved blocked task can be retried.")
        t.update(state="pending", attempts=0)
        t.pop("reason", None)
        return checkpoint(s), f"{review} · retry {name} after resolving blocker"
    return repo.update(transaction)


def journal_file(repo, review, name, owner):
    require(re.fullmatch(ID, review) and re.fullmatch("[a-z][a-z0-9-]{0,30}", name)
            and re.fullmatch("[a-f0-9]{24}", owner), "Invalid claim identity.")
    return repo.journal / review / f"{name}-{owner}.json"


def work(repo, state, task, owner, cwd, context, timeout):
    path = journal_file(repo, state["review"], task["id"], owner)
    try:
        bundle = worker.review(cwd, task, context, timeout)
    except subprocess.TimeoutExpired:
        bundle = {"failure": "timeout"}
    except (Stop, ValueError, OSError, TypeError, KeyError) as exc:
        detail = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        print(f"{task['id']}: {detail} (check CLI, schema and budget)", file=sys.stderr)
        bundle = {"failure": "worker error"}
    # A worker can finish while another push is pending, or before the publisher exits.
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("x", encoding="utf-8") as handle:
        handle.write(encode(bundle))
        handle.flush()
        os.fsync(handle.fileno())
    temp.replace(path)
    return bundle


def resume_saved(repo, review):
    s = state_at(repo, repo.head())
    require(s and s["review"] == review, "Review changed.")
    for name, t in s["jobs"].items():
        if t["state"] == "running":
            record = journal_file(repo, review, name, t["owner"])
            if record.is_file():
                finish(repo, review, name, t["owner"], json.loads(record.read_text(encoding="utf-8")))


def context_for(repo, at, s, task):
    context = f"Review {s['review']} at {s['revision']}. Scope: {task['scope']}\n"
    if s.get("canfuel"):
        context += "Sibling ../canfuel at " + s["canfuel"] + "\n"
    reports = []
    for dep in task["after"]:
        report = repo.read(at, f"runs/{s['review']}/{dep}.md")
        require(report, f"Missing completed report {dep}.")
        reports.append(report)
    if task["id"] == "summary" and sum(map(len, reports)) > 48000:
        context += "\nBounded extracts only. State this limitation and do not infer missing details.\n"
        reports = [r.split("## Reproduction", 1)[0][:1050] + "\n" +
                   r.partition("## Limits")[2][:900] for r in reports]
    context += "\n".join(reports)
    require(len(context) <= 50000, "Split a large synthesis into smaller reviews.")
    return context


def run(repo, review, timeout, drain):
    resume_saved(repo, review)
    at = repo.head()
    state = state_at(repo, at)
    if not ready(state):
        return inspect(repo, review)
    with TemporaryDirectory() as tmp:
        cwd = Path(tmp) / "aqyecu"
        repo.snapshot(state["revision"], cwd)
        if state.get("canfuel"):
            sibling = Repository(repo.path.parent / "canfuel", "canfuel")
            sibling.snapshot(state["canfuel"], Path(tmp) / "canfuel")
        while ready(state):
            contexts = {n: context_for(repo, at, state, state["jobs"][n]) for n in ready(state)}
            state, names, owner = claim(repo, review, contexts)
            errors = []
            with ThreadPoolExecutor(max_workers=3) as pool:
                tasks = {pool.submit(work, repo, state, state["jobs"][name], owner, cwd,
                                     contexts[name], timeout): name for name in names}
                for future in as_completed(tasks):
                    try:
                        finish(repo, review, tasks[future], owner, future.result())
                    except (Stop, OSError, subprocess.TimeoutExpired) as exc:
                        # Keep trying the other durable results in this wave.
                        errors.append(f"{tasks[future]}: {exc}")
            require(not errors, "Publication interrupted. Run resume. " + " / ".join(errors))
            if not drain:
                break
            at = repo.head()
            state = state_at(repo, at)
            require(state["review"] == review, "Active review changed.")
    return inspect(repo, review)


def health(s, current):
    if s["jobs"]["summary"]["state"] == "done":
        return 0, "complete"
    active = [t for t in s["jobs"].values() if t["state"] == "running"]
    timestamps = [s["updated"], *(t["started"] for t in active)]
    oldest = min(datetime.fromisoformat(x) for x in timestamps)
    blocked = [t["id"] for t in s["jobs"].values() if t["state"] == "blocked"]
    if (current - oldest).total_seconds() >= STALE and (active or not blocked):
        return 2, "stalled for 20+ minutes. Check the owner and journal before recovery."
    if blocked:
        return 3, "blocked: " + ", ".join(blocked)
    return 0, "active" if active else "ready"


def inspect(repo, review, follow=False):
    while True:
        s = state_at(repo, repo.head())
        require(s and s["review"] == review, "No matching current review.")
        code, message = health(s, datetime.now(timezone.utc))
        if code or message == "complete" or not follow:
            print(status(s), end="")
            print(f"{review} {message}", file=sys.stderr if code else sys.stdout, flush=True)
            return code
        time.sleep(30)


def supervise(repo, review):
    """Run the queue in a separate process and alert independently of its progress."""
    cmd = [sys.executable, "-IB", str(Path(__file__).resolve()), "run", review, "--drain"]
    process = subprocess.Popen(cmd)
    last_alert = None
    while True:
        try:
            return process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            try:
                state = state_at(repo, repo.head())
                require(state and state["review"] == review, "No matching active review.")
                code, message = health(state, datetime.now(timezone.utc))
            except (Stop, ValueError, OSError, subprocess.SubprocessError) as exc:
                code, message = 1, f"Watchdog cannot read remote state ({type(exc).__name__})."
            if code and message != last_alert:
                print(f"\a{review} watchdog: {message}", file=sys.stderr, flush=True)
            last_alert = message if code else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("doctor", help="check origin, identity and a read-only structured CLI response")
    commands.add_parser("init").add_argument("plan", type=Path)
    for action in ["run", "watch", "resume", "recover", "retry", "supervise"]:
        cmd = commands.add_parser(action)
        cmd.add_argument("review")
        if action == "run":
            cmd.add_argument("--drain", action="store_true", help="launch subsequent independent waves")
            cmd.add_argument("--timeout", type=int, default=900, help="seconds per slot including verification")
        if action == "watch":
            cmd.add_argument("--follow", action="store_true")
        if action in ("recover", "retry"):
            cmd.add_argument("task")
        if action == "recover":
            cmd.add_argument("owner")
            cmd.add_argument("--confirmed-stopped", required=True, action="store_true")
    args = parser.parse_args()
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    repo = Repository(root)
    if args.action == "doctor":
        repo.head()
        repo.git("var", "GIT_AUTHOR_IDENT")
        repo.git("var", "GIT_COMMITTER_IDENT")
        worker.probe()
        print("Read-only probe passed. Push permission is checked on publication.")
    elif args.action == "init":
        initialize(repo, json.loads(args.plan.read_text(encoding="utf-8")))
    elif args.action == "run":
        require(1 <= args.timeout <= 900, "Use a task budget of 1–900 s.")
        return run(repo, args.review, args.timeout, args.drain)
    elif args.action == "supervise":
        require(re.fullmatch(ID, args.review), "Invalid review ID.")
        return supervise(repo, args.review)
    elif args.action == "watch":
        return inspect(repo, args.review, args.follow)
    elif args.action == "resume":
        resume_saved(repo, args.review)
        return inspect(repo, args.review)
    elif args.action == "retry":
        retry(repo, args.review, args.task)
    elif args.action == "recover":
        path = journal_file(repo, args.review, args.task, args.owner)
        require(not path.exists(), "Use resume to recover the saved result.")
        finish(repo, args.review, args.task, args.owner, {"failure": "interrupted"})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Stop, ValueError, OSError, subprocess.SubprocessError, KeyError, TypeError) as exc:
        sys.exit(f"Stopped: {exc}")
