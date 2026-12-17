---
name: create-issues
description: Creates GitHub issues following test-driven development principles and
  proper labeling conventions. This skill should be used when the user asks to "create
  an issue", "file a bug", or needs to document new requirements, epics, or PR-scoped
  tasks.
disable-model-invocation: true
---

# Create GitHub issues

Use this skill for an explicit request to file a bug, feature, epic, or review issue.
`$ARGUMENTS` is the source for the issue intent; preserve supplied issue links and
references. Begin with read-only repository/branch and authentication checks, search
open issues for duplicates, and read repository guidance/templates before drafting.

Route only the material needed for the request:

- Read [decision-logic.md](references/decision-logic.md) when the issue type or
  relationship to an active PR affects the requested record.
- Read [repository-templates.md](references/repository-templates.md) when templates or
  contributing rules may apply; read [issue-structure.md](references/issue-structure.md)
  to shape the body.
- Read [auto-closing-keywords.md](references/auto-closing-keywords.md) for a PR-scoped
  issue. Auto-close works only when the eventual PR merges into the repository default
  branch; warn when that condition is unknown or false. Epics never use close keywords.
- Read [pr-creation-handoff.md](references/pr-creation-handoff.md) when the issue will be
  implemented through the PR path, so the delegation to `create-pr` and the
  user's requested endpoint and any authorization are carried forward.

Create the requested issue once in the verified repository and read back its URL,
number, body, and requested metadata. Reuse applicable authorization. An explicit
request to file an issue authorizes that issue with the supplied or applicable existing
metadata. Comments, new labels, assignments, milestones, and other extra mutations
need their own applicable authorization. Report material conflicts and failed writes.
If a create request times out, search for the result before retrying. TDD/commit guidance is conditional
support for the eventual implementation; read [requirements.md](references/requirements.md)
only when the issue needs those rules. When the issue prescribes the commits that will
resolve it, read [commit-standards.md](references/commit-standards.md) and
[examples.md](references/examples.md).
