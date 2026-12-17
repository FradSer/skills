---
name: review-pr
description: 'Reviews a pull request and resolves reviewer feedback: monitors CI and
  review comments, applies verified fixes, and closes out before any merge. Use for
  "review a PR", "monitor PR review comments", "address reviewer feedback on #123",
  or "watch CI on a pull request".'
disable-model-invocation: true
---

# Review a pull request

Use for an explicit request to review, monitor, or address feedback on a PR. Normalize
the supplied URL/number to a bare numeric `PR` before any `gh api` call and resolve
`REPO=<owner>/<repo>` from metadata or the origin remote. Resolve `SKILL_DIR` once and
use absolute script paths. Honor review-only and snapshot scope. Only make the commits,
pushes, PR updates, merge, or cleanup the user authorized.

Read [runbook.md](references/runbook.md) for dispatch and sentinel details, then read
the relevant sections of [review-loop.md](references/review-loop.md) for baseline
review, polling, and triage. Verify findings against the current diff. Inspect CI logs,
correct in-scope failures, and rerun the affected checks. Diagnose transient failures
with bounded retries. Pause affected actions when access, secrets, or infrastructure
keep verification blocked. An incomplete poll cannot establish review readiness.

Discover the host's continuation facility before the first poll, then arm one wake source per
cycle and re-arm it after every processed batch. The facility must return a poll's output to a
later turn, or hold one bounded poll while this turn waits. In Pi, an asynchronous subagent
whose answer arrives in a later turn is such a facility. Use only a facility the host exposes.
Use a bounded current-turn poll when there is no cross-turn facility. If repeat polls
cannot be observed, report the latest result and the monitoring limit. Pass ACK IDs only
after triage so unacknowledged events replay from the persisted state. Keep the watch armed
while the PR is open and ongoing monitoring is in scope. A settled gate does not end an
ongoing watch. Stop when the requested endpoint is reached, when the PR merges or closes,
when the user stops watching, or at the documented deadline. Before ending a turn with
a live watch, verify the next poll is armed. `scripts/watch-guard.sh --check` reports a
watch that has not polled for three intervals.

When the gate holds, use [closeout.md](references/closeout.md) to verify and deliver
the requested result. Keep the watch armed until the applicable endpoint. Publish PR
updates only when authorized. If the user authorized merge after the checks pass,
revalidate the gate at the current head and complete the merge without asking again.
Report the actual merge state and any authorized cleanup separately. For review-only
work, deliver the findings and checks at the requested checkpoint.

## References

- [Runbook](references/runbook.md) — continuation contract and fallback dispatch
- [Review loop](references/review-loop.md) — script, triage, and stop rules
- [Closeout](references/closeout.md) — summary, confirmation, merge, and cleanup
- [PR handoff](references/pr-creation-handoff.md) — the caller contract and merge gate for this PR
- [Commit standards](references/commit-standards.md) and [repository templates](references/repository-templates.md) when fixing code
- [Quality validation](references/quality-validation.md) when rerunning checks on a fix
- [Examples](references/examples.md) when a concrete output model is needed
