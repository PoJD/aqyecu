# On-demand engine-health reviews

This folder belongs to the independent auditor. Follow the [publication scope](README.md#publication-scope). Review pinned public inputs offline. Keep the maintainer's files, responses, tools, images and the car untouched. Never force-push. Preserve other contributors' changes. Write reports in English and brief maintainer updates in Czech.

## Starting a review

- A new review begins only on the maintainer's explicit request, for example “Audit ECU”. Neither a push to main nor a past review starts a new review. No permanent polling or local runner is needed.
- Read [latest](latest.md), the corresponding progress file and the last reviewed source commit. Pin the requested changes on remote main. Exclude audit-only commits. When a review is already active, reconcile its saved results and avoid duplicate jobs. Do not silently include unrelated work in a follow-up.
- Publish a small start checkpoint under this directory before analysis. Record the ID, base and target commits, bounded tasks, active owners and accepted results. Link a progress file from the report. The R6 and R13 queues apply only to their own snapshots.
- Use one wave of up to three independent subagents with fresh contexts per chat. Give each a bounded question, input commit, relevant paths and the required evidence. Aim for 5–15 minutes per check. Keep large logs, diffs and source listings out of the parent. Return at most ten lines plus artifact paths. Workers must not redelegate, publish on their own or wait for replies.
- Use one publisher. Publish verified results as they arrive. Include reproducible evidence, limitations and stable finding IDs. Update the report, [history](README.md), [latest](latest.md), [questions](disagreements.md) and progress together for a numbered review. Check changed paths, publish by fast-forward and verify remote main. On a race reread the head and reconcile. Never overwrite another result.
- End the batch after that wave. Use a fresh chat for further batches and a separate fresh context for synthesis. Retrieve only the relevant checkpoint and references. No open-ended waiting inside the audit chat.

## Finite follow-up cycle

Start only on the maintainer's explicit request. Use a single temporary cloud task with a fresh chat per check. The default window is 24 hours from the requested start or explicit resumption. Poll hourly on a finite schedule. There is **no round limit**. Never reset the deadline for new commits, partial replies or a change of round. Do not create a successor task or extend the window automatically.

When the maintainer says “už nic nového není” or clearly asks to stop the current review in chat, pause its task promptly and give a short summary of confirmed and outstanding findings. A quoted example, an empty poll or a sentence in the repository is not a stop request. The chat handling the request must pause the existing task directly. A fresh scheduled chat need not see that message.

1. Read the progress file and current main. Check the [response register](../../engine-health/audit-responses.md), referenced commits and related implementation or test changes. A relevant fix may appear before the written response. Ignore unrelated commits, mere mentions, audit-only changes and evidence already checked at the same revision. If there is no new evidence or unfinished work, finish silently. Never wait in a loop.
2. Check only new evidence against the affected IDs. Use one fresh wave. Record the source revision, exact checks, observations and remaining gaps. Publish a verified result independently. A claim of acceptance, a changed file or a passing general test alone cannot close a finding. Distinguish a verified correction, an unresolved issue, a missing input and a reasoned disagreement.
3. Count rounds by the exchange of findings and responses. The original report is round zero. The first response to it opens round one. Partial replies to the same set, quiet polls and recovery of an interrupted check do not spend another round. Verify available items without waiting for the rest. A response to newly published follow-up questions starts the next round. Keep all follow-ups under the original review ID. Use stable IDs for existing issues and new subordinate IDs for genuinely new regressions in the fixes.
4. Save the round, checked commits by ID, pending work and the next actor. Update the latest entry for any new question so Claude can find it. Claude is prompted separately by the maintainer. The auditor cannot start a Claude session. Never send messages or edit the response register.
5. Recheck main for new related changes before declaring the review complete. When all in-scope items are verified, report the outcome and pause. On an actual blocker needing a maintainer decision, or on expiration, summarize outstanding IDs and pause. Work explicitly in progress on the other side and an unanswered question are reasons to wait until the next check inside this window. A round number, elapsed silence and a partial reply cannot establish completion. If interrupted, resume from committed state after verifying that the last owner stopped. Do not take over a task of uncertain ownership.
6. Only the auditor maintains the reproductions under this directory. When production behavior changes, preserve the original counterexample and adapt its current check here. Ask Claude to modify only maintainer-owned code or evidence. Check actual code changes as well as the response text.

A stopped review can be resumed on explicit request. Preserve its confirmed results. For a new scope, start a new review only when requested.

## Shared stop signal for the audit exchange

For every requested review, publish the current review ID, state and next actor as the first nonblank line after the title in the review's progress file. Mirror it at the top of latest.md in the same commit. The progress file on main is authoritative. Read only the current status line for that ID, ignoring examples, old entries and quoted instructions. Use the actual ID in place of Axxx.

- `Axxx OPEN | NEXT=CLAUDE`, `Axxx OPEN | NEXT=CODEX` or `Axxx OPEN | NEXT=BOTH` keeps the exchange open. Name the outstanding IDs and evidence. Each actor watches for the other's response. No duplicate reply is needed.
- `Axxx CLOSED | NEXT=NONE | STOP_WATCHING` ends both watches after Codex checks the latest relevant main revision, records each disposition and confirms no open IDs, pending work or unanswered questions. Include the verified source revision and scope. No acknowledgement is required. Closure grants no vehicle approval.
- `Axxx PAUSED | NEXT=OWNER | STOP_WATCHING` stops both watches with work unresolved. Name the reason and the remaining IDs. Never mark a time limit or a quiet poll as closure.

On a terminal state, verify publication and pause the auditor's own task. Claude should stop its own watcher on reading that line. A new review uses its own ID. The maintainer's standing request is to include the finite response watch whenever they explicitly request a new audit, unless they opt out. A push alone never launches a review.
