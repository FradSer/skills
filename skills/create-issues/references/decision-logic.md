# Decision Logic

## Choose the requested record

File an issue when that is the user's request, including from a PR branch. Use branch
and issue context to add relevant links. If the user requests PR feedback, use the
authorized PR comment path. Clarify the destination only when it is materially
ambiguous and the available context cannot resolve it.

## Issue Types

1. **Epic issues**: Multi-PR initiatives (no auto-close keywords).
2. **PR-scoped issues**: Single PR resolution (use auto-close keywords — only fire on the default branch; see `auto-closing-keywords.md`).
3. **Review issues**: Non-blocking feedback from PR reviews.

## Issue Creation Process

1. **Analyze context** from current repository state and existing issues.
2. **Determine issue type** based on scope and complexity.
3. **Use applicable labels** and create missing labels only when authorized:
   ```bash
   gh label create "priority:high" --description "High priority - this sprint" --color "d73a4a"
   gh label create "priority:medium" --description "Medium priority - next sprint" --color "fbca04"
   gh label create "priority:low" --description "Low priority - backlog" --color "0075ca"
   # If a label already exists, inspect the command's explicit already-exists result;
   # do not suppress authentication, validation, or network failures.
   ```
4. **Create issue** with proper structure and labels.
5. **Link related items** if applicable.
