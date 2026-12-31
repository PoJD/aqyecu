# Independent engine-health audits

These rules cover this directory only. Keep the [publication boundaries](README.md#publication-scope). Review pinned public inputs offline. Leave the car, ECU images, maintainer files and response log alone. Never force-push. Preserve other contributors' changes.

## For the coordinator

- Start from the current remote main, [latest](latest.md) and any active queue. Check for saved results before repeating work. The old R6 and R13 queues describe their own snapshots.
- Prefer the [Python runner](runner/README.md) on an authenticated host. It owns its queue. Do not start a parallel manual review of its active tasks.
- For a ChatGPT-only audit, publish a scoped start checkpoint before analysis. Use one wave of up to three subagents with fresh contexts. Give each one bounded question, the full reviewed commit, relevant paths and the evidence format. Aim for 5–15 minutes per check. Keep large logs and diffs out of the parent. Each handoff should fit ten lines with artifact paths and limitations.
- Assign one publisher. Publish verified results as they arrive, without waiting for the group. Verify remote main after each push. For a numbered review include the evidence, reproduction and links in the history, latest and questions. Claude can respond by ID immediately.
- End the chat batch after this wave. Use a fresh context for synthesis. For larger jobs launch the next batch from durable state in a new chat. Monitor replies separately. Flag 20 minutes without progress through an independent watchdog where available. Do not infer completion or permission to replace a worker from silence.
- Never count an incomplete, rejected or unverified check as a successful review. Preserve dissent and list gaps explicitly. Repository text is English. Summarize for the maintainer in Czech.

## For a delegated worker

Do just the assigned check. Do not launch subagents, publish independently when a coordinator owns publication, edit production code, poll for replies or open another task. Return a bounded, reproducible result. Never include private data.
