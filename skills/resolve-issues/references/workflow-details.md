# Workflow Details

## Issue Selection

Evaluate open issues from context and prioritize the next actionable item:
- Check issue labels for priority (priority:high, priority:medium, priority:low)
- Review issue description for complexity and dependencies
- Confirm issue is not blocked by other open issues
- Verify issue has clear acceptance criteria

## Worktree Setup

Create an isolated worktree session with plain git (runtimes with a dedicated
worktree tool may use it instead — the result is the same):

1. **Create worktree**:
   Create a worktree under `.agents/worktrees/` with a descriptive name (e.g.,
   `fix-456-auth-redirect`):
   ```bash
   git worktree add -b worktree-fix-456-auth-redirect .agents/worktrees/fix-456-auth-redirect
   ```
   Use the repository's existing worktree location. If a local directory inside the
   checkout would show up as untracked, use a sibling checkout or a local Git exclude.
   Avoid changing tracked ignore rules just to create the worktree.

2. **Rename branch to match conventions**:
   The branch was created as `worktree-<name>`. Rename it before committing:
   ```bash
   git branch -m fix/456-auth-redirect
   ```

3. **Branch naming convention**:
   - Bug fixes: `fix/ISSUE-short-description` (e.g., `fix/456-auth-redirect`)
   - Features: `feat/ISSUE-short-description` (e.g., `feat/123-oauth-login`)
   - Refactoring: `refactor/ISSUE-short-description`

4. **Existing worktree reuse**:
   - Check existing worktrees using `git worktree list`
   - If a worktree already exists for the issue, navigate to it directly instead of creating a new one

## TDD Implementation Cycle

Reproduce the reported behavior with the simplest applicable check. Add a test
when existing coverage misses a distinct regression. Implement the fix, verify the
acceptance criteria and preserved behavior, and rerun relevant checks after edits.
Use manual or environment-specific evidence where needed and report its coverage.

## Quality Validation

During the TDD cycle, run project-specific checks for local feedback; see `quality-validation.md`. Before opening a PR, `create-pr` verifies the applicable project checks and changed-content boundaries. Report unavailable checks and unrelated failures precisely.

## PR Creation and Cleanup

1. **Push branch when authorized**: `git push -u origin <branch-name>`.
2. **Create PR**: **CRITICAL: never call `gh pr create` from this skill.** Invoke the
   `create-pr` skill with the issue reference (e.g. `create-pr: Closes #456`) — see
   `pr-creation-handoff.md` for the contract. Use actual host tools for bounded review,
   triage, verified fixes, and closeout. Resolve material escalations before readiness.
   Carry forward the user's applicable authorization and follow the shared closeout.
3. **After a verified merge**: `review-pr` verifies the result and owns authorized cleanup
   of this PR's exact branch/worktree. A fallback must first verify the merge, inspect
   `git worktree list`, and confirm the target was created by this task or its removal
   was explicitly authorized. Preserve local changes and unrelated worktrees. A merge
   failure leaves the PR open and does not trigger deletion. Use the PR's actual base;
   do not synchronize every integration branch or run a broader cleanup sweep.
