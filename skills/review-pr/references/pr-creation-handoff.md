# PR creation handoff

Use `create-pr` as the shared PR creation path so issue links, checks, and review
ownership remain consistent. Honor a user's explicit narrower request.

## Duties owned by create-pr

1. Run the relevant project checks and changed-content checks in
   [quality-validation.md](quality-validation.md); state skipped or unrelated failures.
2. Preserve issue references and apply [auto-closing-keywords.md](auto-closing-keywords.md)
   only when the PR targets the default branch.
3. Capture the verified URL and normalize the bare PR number. For the full workflow,
   start standalone `review-pr` exactly once. For a creation-only or snapshot request,
   finish at that endpoint. If sibling dispatch is unavailable, execute the bundled
   operational fallback under `create-pr/references/` and `create-pr/scripts/` using
   actual host tools. A description of a handoff does not start it.
4. Review owns baseline review, bounded polling, validated fixes, and closeout. Resolve
   material scope, correctness, authorization, and repository-policy escalations; record
   optional items deferred by the user or policy. Carry the requested endpoint and
   applicable authorization into review and finish at the verified outcome.
5. After a merge, verify it and complete only the authorized cleanup of this
   PR's exact head/worktree. Preserve unrelated branches, checkouts, and changes; a broader
   sweep requires separate explicit authorization.

## Caller contract

- Pass supplied issue references and draft status through unchanged. Do not duplicate
  `gh pr create` or start a second review monitor.
- Read the sibling skill when available; otherwise follow the executable fallback and
  report an unavailable dispatch/continuation facility precisely.
- Do not claim review ownership, active monitoring, passing CI, or a merge from merely
  printing a command or receiving a PR URL.
- Reuse an explicit authorization covering the PR, base, scope, and effect, including
  authorization conditioned on checks passing. Revalidate the current head before merging.
- Follow repository branch policy. Preserve local work and use a managed worktree when
  appropriate; cleanup is limited to task-created or explicitly approved targets.

Use review-pr's closeout reference or the synchronized create-pr fallback for the
merge gate, missing decisions, and cleanup.
