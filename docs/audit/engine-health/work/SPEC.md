# How to resume the independent R6 review

Use [STATUS.md](STATUS.md) on PoJD/aqyecu main as the entry point. This
workspace is for review only. Preserve the [audit rules](../README.md),
the existing reports and the maintainer's files. No live interfaces, writes
to the car, ECU images in Git, changes to project tools or new operating
approval. Keep repository text in English and the chat summary brief in Czech.

## Start a session

1. Fetch main and use a clean, current audit checkout. Check for a newer
   checkpoint and read [latest.md](../latest.md). Never reset someone's work.
   If a local result was not published, recover and reconcile it if available.
   GitHub only preserves what reached the remote.
2. Run the following in the audit checkout with Python 3.10+.

```sh
W=docs/audit/engine-health/work
Q="$W/scripts/queue.py"
python3 -I "$Q" check
python3 -I "$Q" next
```

3. Use only the requested task or the first ready task. Read its acceptance
   criteria, direct dependencies and relevant source slices. P01 is a
   standalone pilot. Stop after its checkpoint. On the first fresh resume
   verify that the remote result and counter pass `check`, the status shows
   one completed task and `next` selects I01. Do not silently repeat P01.
4. In coordinated runs dispatch I01 first. Give ready independent tasks to
   separate subagents with fresh contexts. Keep raw outputs with workers.
   Serialize publication, verify each checkpoint on main and resume from
   the remote queue on the next run. Do not retry a blocked publication
   without resolving its cause. Stop once F01 is done or no work is ready.
   After the pilot use batches of up to three tasks by default. End sooner
   if scope grows. Aim for 5–15 minutes per task. If necessary split a task
   before execution, keeping its ID for the synthesis and inserting its
   new prerequisites earlier in [queue.json](tasks/queue.json). Validate
   the queue and preserve all completed scopes. An explicit narrower user
   request takes precedence.
5. Give each delegated agent one task, the pinned inputs, the reporting
   format and the offline limits. Either the coordinator or the assigned
   agent may integrate, validate and publish that task. Assign one publisher
   per task. Use separate worktrees for concurrent writers. Return the task
   ID, remote commit, result path, counts by severity and any blocker.

## Reproducible inputs

The [manifest](MANIFEST.json) distinguishes the audit snapshot, source of
release 6, published digest, converter and display source, and Git blob
IDs of recordings. The digest is a registry value. It does not verify the
installed bytes. Separately check out the pinned revisions in a temporary
directory with siblings named aqyecu, canfuel and mfd15. Use detached Git
worktrees or fresh clones. Keep the current audit checkout for checkpoints.
For a focused task, materialize only the repositories and files it needs.

Run `python3 -I "$Q" inputs` from the audit checkout with sibling clones
containing the pinned commits to check all paths and Git blob IDs. This
reads Git tree metadata only. For analysis run the task script by absolute
path from the pinned aqyecu root, with the appropriate pinned siblings.
Verify each checkout's HEAD and clean tracked inputs first. Record the
source of each tool and any extra data. Read newer changes separately
using a bounded diff. Do not replace the manifest under existing results.
Start a separate snapshot if the target changes.

| Input notation | Meaning |
|---|---|
| 109-114 or 114 | Inclusive recording numbers, resolved in the manifest |
| H/ | aqyecu/docs/engine-health/ |
| C/ or M/ | canfuel/ or mfd15/ |
| A018 etc. | Numbered report(s) and associated replay, if present |
| Bare filename | docs/audit/engine-health/ |
| Other paths | Relative to the pinned aqyecu root |

## Evidence and output budget

Stream large files locally. Never dump a log, binary, full diff, entire
diary, unbounded test output or previous chat into the conversation.
Return counts, denominators, units, exclusions and uncertainties, with
at most a few short timestamped examples. Inspect further narrow windows
only when necessary. Use independent calculations for disputed claims.
Distinguish measured, simulated, inferred and unknown. Report negative
results and missing channels. Never translate absent evidence into a pass.

Save reproducible offline scripts in `scripts/ID*.py`. They must read project
data only and send output to scratch. Include exact commands, input references,
expected counts or tolerances and timestamps or source locations. No raw
captures, images, secrets, personal details or scratch dumps in the checkpoint.

## Publish task starts

The coordinator publishes a start checkpoint when taking a ready task,
before analysis. Use explicit IDs for parallel workers. From a current,
clean main checkout, with W and Q set as above, substitute the selected ID.

```sh
ID=I01
T=$(mktemp -d)
python3 -I "$Q" start "$ID" > "$T/start.json" &&
cp "$T/start.json" "$W/results/$ID.json" &&
python3 -I "$Q" status > "$T/STATUS.md" &&
cp "$T/STATUS.md" "$W/STATUS.md" &&
python3 -I "$Q" check
```

Publish the start record and STATUS.md together under the same path and
fast-forward rules as results. A batch may publish several starts together.
Verify on main before dispatch. If another publisher claimed the same ID,
do not overwrite it. A start is a timestamped claim, not a heartbeat.
It counts neither as completion nor as evidence. Plain `next` skips active
tasks. Use `next ID` and `template ID` for the assigned task. Replace the
start record with the done or blocked result in the completion commit.
Never publish partial calculations in the start record.

On restart check prior run and worker state. If the owner has stopped,
resume its existing active ID with explicit commands, or release only its
verified abandoned start record and regenerate STATUS.md in the same commit.
Do not infer abandonment from elapsed time alone. If ownership is uncertain,
keep the claim and process other ready work. A queue with active work and
no ready tasks still needs a follow-up check.

## One completion checkpoint per task

Generate a fresh record outside the repo. Use the actual ID from `next`.

```sh
ID=P01
T=$(mktemp -d)
python3 -I "$Q" template "$ID" > "$T/$ID.json"
```

Keep `task` and `basis` unchanged. The basis binds the manifest, task and
direct prerequisite records. Fill all five text fields. Use `done` only
when every acceptance criterion is addressed. Use `blocked` with the
specific missing input and recovery step in `follow_up` if work cannot
finish. An inconclusive observation may be a valid result if its limits
are documented and the task itself is complete. Retry with `next ID` and
`template ID` after resolving the blocker. A blocked task never unlocks
dependent work. Independent tasks may continue.

- `scripts` maps script filenames to full SHA-256 values from `sha256sum`.
  P01 requires a counter. Static reviews can leave this object empty.
- `findings` is an array, empty if none. Each object has `id` (ID.1, ID.2
  and so on), `severity` (critical, high, medium, low, info), `claim`,
  `evidence`, `impact` and `action`. Keep IDs stable. Escalate a credible
  immediate hazard promptly. Use high for a major decision risk, medium
  for a material interpretation issue, low for minor impact and info for
  observations. Document confidence separately from severity.
- For F01 create `FINAL.md` from [the outline](FINAL.template.md). Check
  every finding and outstanding disagreement before marking it done.

After reviewing the evidence and placing the scripts in their final paths,
copy the completed record and regenerate both indexes. Run commands in order
and stop on any failure. Inspect a pre-existing result before replacing it.

```sh
cp "$T/$ID.json" "$W/results/$ID.json" &&
python3 -I "$Q" status > "$T/STATUS.md" &&
python3 -I "$Q" findings > "$T/INDEX.md" &&
cp "$T/STATUS.md" "$W/STATUS.md" &&
cp "$T/INDEX.md" "$W/findings/INDEX.md" &&
python3 -I "$Q" check &&
python3 -I "$W/scripts/test_queue.py"
```

The checker verifies structure and consistency, not scientific correctness.
If an input or prior result changes, it rejects stale dependents. Preserve
their history, reassess affected work and regenerate records from the first
affected task onward. Never re-stamp old evidence without review.

The [publication scope](../README.md#publication-scope) allows Codex and
delegated audit agents to publish without further confirmation. Commit
the task, scripts and refreshed indexes together. Stage only the assigned
paths. Review the staged diff and every outgoing commit with renames
disabled so both sides of a move are visible. Every changed path must
start with `docs/audit/engine-health/`. If any path falls outside it,
isolate the audit edits on a clean copy of current main before publishing.

Push to main by fast-forward only. On a race, fetch the new head, preserve
other agents' work, reconcile the task and regenerate both indexes. Run
the checks and repeat the path review before retrying. If the task is
already published, verify it instead of overwriting it. Verify the remote
commit and re-run `check` against a fresh copy. Only then count the task
as remotely recoverable.

Report ID, outcome, blockers, remote commit and next ID in a few lines.
Routine checkpoints leave the A-series history, latest and disagreements
unchanged. For a verified numbered review publish those files together
with the report and replay, using the next free A-series number.
