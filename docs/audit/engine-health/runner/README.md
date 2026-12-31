# Independent audit runner

Use [audit.py](audit.py) from a trusted local clone of `PoJD/aqyecu`. Python coordinates the queue. Every investigation, verification and synthesis uses a fresh, read-only `codex exec --ephemeral` session. Nothing resumes the chat that requested the review.

## First run

Use Python 3.10+, Git 2.31+ and a recent Codex CLI with structured output and `--ignore-user-config`. Use a machine with a writable Codex state directory, working CLI login, Git identity and permission to push to the repository. A ChatGPT GitHub connection alone does not provide shell Git credentials. Both fetch and push must point directly to the single GitHub origin for this repository. Leave enough scratch space for a clean snapshot of the pinned tree, plus the optional canfuel tree.

Run from the root of a full clone. The first two commands make no repository changes. The tests use temporary repositories and a fake CLI. The doctor makes one small real Codex request. It checks read access, identity and the structured response. It cannot prove push access.

```sh
R=docs/audit/engine-health/runner
python3 -IB "$R/test_runner.py"
python3 -IB "$R/audit.py" doctor
```

Choose the next free A-series number and **freeze the full reviewed commit**. Prepare a small local JSON file. The following is an example, with placeholders for the pinned hashes. Omit `canfuel` if no task needs the sibling. Otherwise a full local clone of `PoJD/canfuel` must be beside `aqyecu`.

```json
{
  "review": "A037",
  "revision": "<40 lowercase hex digits from aqyecu main>",
  "canfuel": "<40 lowercase hex digits from canfuel main>",
  "tasks": [
    {"id": "reader", "scope": "Check the page 13 reader at a late baseline against the public counterexample in A036.5. Trace the recovered times and missing count."},
    {"id": "label", "scope": "Check the source label of the displayed timestamp in the mixed group on capture 167. Compare to A036.6."},
    {"id": "crosscheck", "after": ["reader", "label"], "scope": "Check that the two corrected outputs agree about association coverage and the number of records."}
  ]
}
```

Use 1–24 checks per review. Give each a single question, the input paths or earlier finding, a measurable acceptance criterion and a limit on scope. IDs are lowercase letters, digits and hyphens starting with a letter, at most 31 characters. Reserve `summary` and `status`. List at most three earlier IDs in `after`. The final synthesis is automatic. Keep the plan public-safe. It is included in the start commit.

**The commands below publish directly to main.** Run only for an authorized review. The example uses a local file named `audit-plan.json`. Replace A037 with the same unused ID as in that file.

```sh
python3 -IB "$R/audit.py" init audit-plan.json
python3 -IB "$R/audit.py" supervise A037
```

`init` checks the review ID, dependencies and pinned revision, then publishes a queue and status. `supervise` runs the queue in a child process and checks the remote from the parent every 30 seconds. Keep the host running. It prints an alert to **stderr** on a blocked task, an unreadable remote or 20 minutes without progress, including a single stalled worker while others finish. Route stderr to the host's notifier if needed. No web service, cron job, GitHub workflow or chat notification is installed by this script.

For a single wave, use `run A037`. To advance all ready waves without the parent monitor, use `run A037 --drain`. The optional `--timeout SECONDS` sets a budget of 1–900 seconds per slot for analysis and verification combined. An external supervisor can run `watch A037 --follow` independently. Without `--follow`, `watch` prints one status. Exit codes are 0 for healthy or complete, 1 for an error, 2 for stale and 3 for blocked. A healthy partial run can still have pending work. Check the synthesis row for completion.

## What survives interruption

- The current review is in `runs/current.json` relative to the audit directory. Its durable queue and human-readable index are `runs/REVIEW/state.json` and `runs/REVIEW/STATUS.md` on remote main. A new review cannot displace an unfinished one.
- At most three task claims are committed together before starting workers. No replacements enter a wave in progress. Each slot runs one investigation and, for a proposed finding or negative result, a separate independent check. At most three Codex processes work concurrently. A later wave gets fresh processes. No conversation holds the queue.
- Workers read clean snapshots without the user's Git index or working files. The publisher uses a private Git index, fast-forward pushes and an ownership check on every retry. A competing main commit is preserved. No force pushes, code edits or tracked ECU images. The checkout can remain behind main. Fetch before viewing new reports locally.
- A completed slot saves a structured result under the clone's Git common directory in `aqy-audit/REVIEW/`. One publisher checkpoints each confirmed result immediately, even while others run. The report includes reproduction steps, independent evidence and limits. Model output is treated as text. No generated program is launched by the publisher. A separately reviewed script may be attached under the normal audit rules.
- Each verified finding gets the next ID in publication order. The report and links in [latest](../latest.md), [questions](../disagreements.md) and [history](../README.md) are updated in the same commit when appropriate. Claude can respond as soon as the ID appears. The synthesis runs alone after every check finishes. It only summarizes the published evidence. A large synthesis uses marked extracts.
- A worker error or timeout gets one automatic retry in a subsequent wave. An inconclusive verification, insufficient evidence or two failed attempts blocks the task. Dependent work remains pending. Other ready checks can proceed. A blocked result cannot become a pass.

## Recovery

Use the same clone if possible. Check remote ownership before restarting. Preserve the local journal until every relevant commit is verified.

```sh
python3 -IB "$R/audit.py" watch A037
python3 -IB "$R/audit.py" resume A037
python3 -IB "$R/audit.py" supervise A037
```

`resume` republishes saved results for matching active claims. It does not rerun checks. `run` performs the same recovery first. A failed push leaves the journal in place. Correct connectivity, permissions or the conflicting index before retrying. When verification is inconclusive, inspect the local JSON for details. Once the missing input or runner problem is resolved, use `retry A037 reader` then `supervise A037`.

If the worker and its publisher have **confirmed stopped** and no result can be recovered, read the exact owner token for that task from remote state. Use `recover A037 reader OWNER --confirmed-stopped` then `supervise A037`. This releases only the matching claim. Time alone never transfers ownership. The original worker cannot overwrite a later claim. A dead host can lose unsent local work. Remote completed checks remain available from a new clone.

## Isolation and follow-up

Use an isolated host with only public project inputs. Keep private captures, images, credentials and unrelated files outside its readable scope. A read-only sandbox restricts writes and the output filter rejects common sensitive strings. Neither guarantees confidentiality of readable inputs. Use only a trusted pinned revision. Review conclusions independently before any downstream decision. This tool cannot authorize a change to the car.

Monitor Claude's [response register](../../../engine-health/audit-responses.md) separately, by review and finding ID. A new check should read only recent changes, report new verdicts once, and finish. Stop the monitor after all findings have a substantive response. Keep waiting and follow-up analysis outside the audit workers.
