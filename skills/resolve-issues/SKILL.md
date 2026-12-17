---
name: resolve-issues
description: Resolves GitHub issues using isolated worktrees and test-driven development,
  then delegates PR creation to create-pr. Use when the user asks to "resolve an issue",
  "fix issue", or wants to implement fixes or features linked to tracked GitHub issues.
disable-model-invocation: true
---

# Resolve GitHub issues

Use this skill for an explicit request to implement a tracked issue. Start with
read-only issue, branch, worktree, and repository-guidance checks; confirm the issue's
acceptance criteria and dependencies before changing files.

Preserve unrelated work. Use or create an isolated worktree when requested, when
the current checkout contains unrelated changes, or when parallel work needs isolation.
Follow the repository's naming conventions and use an issue-specific branch.
See [workflow-details.md](references/workflow-details.md) for setup and reuse, and
[repository-templates.md](references/repository-templates.md)
only when repository templates or contributing rules are present. Verify the issue's
acceptance criteria and preserved behavior through the relevant checks in
[quality-validation.md](references/quality-validation.md). Reproduce a defect with an
existing check or a regression test when practical, and rerun after the fix.
Use direct evidence for criteria that require manual, device, or hosted verification.
Read
[commit-standards.md](references/commit-standards.md) when making commits, and
[examples.md](references/examples.md) when a concrete commit message model is needed.

Before any remote push or issue/PR mutation, verify the target branch and remote and
use the authorization already given for that exact action. Push the branch only after
the local checks pass. Delegate PR creation to `create-pr` exactly as specified in
[pr-creation-handoff.md](references/pr-creation-handoff.md); never call `gh pr create`
from this skill. `create-pr`/`review-pr` own the review, merge, and authorized cleanup. Pass the user's requested endpoint and any existing
conditional merge authorization through the handoff. Use this skill's cleanup
fallback only after verifying the merge and the exact worktree. Preserve unrelated
work and uncommitted changes.
