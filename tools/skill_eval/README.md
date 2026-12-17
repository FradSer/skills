# Independent Codex task checks

Run a repository skill in a fresh `codex exec` process with its own Git fixture and
source snapshot. This is an explicit invocation check. It does not measure implicit
triggering, compare old and new quality, or validate real service accounts.

The catalog has 24 cases for 19 public skills and the internal skill creator.
The engineering cases cover a real caller failure, repeated zero-value regressions,
a saved TLC counterexample, model drift, benchmark comparability, local design
history, and a stale handoff. Lark and browser operations use local fixtures.
SwiftUI verification builds a small Swift package.

## Run

Inspect the cases without making model calls:

```bash
uv run --with pyyaml python -m tools.skill_eval.codex_eval --list
```

The following command makes authenticated model calls. Use it only when the user
has authorized independent Codex testing and the intended account is logged in:

```bash
codex --version
codex login status
uv run --with pyyaml python -m tools.skill_eval.codex_eval --workers 2
```

Use `--case blast-radius-empty-export`, `--skill statechart`, `--timeout 300`, or a fresh
`--output-dir .skill-evals/my-run` to bound a run. Workers are limited to 1–3;
account for other active agents before choosing a value. Existing output
directories are rejected. `--list` and ordinary repository unit tests make no
model calls.

The current implementation was exercised with Codex CLI 0.160.0 on macOS. It
depends on the current CLI JSONL events and named
[permission profiles](https://learn.chatgpt.com/docs/permissions). The runner
ignores user configuration and does not set a model override. Authentication
still uses the existing Codex account.

## Boundaries and evidence

The per-process permission profile extends workspace permissions, keeps Git
metadata, fixture executables, and input state read-only, and disables command
network access. The fixture directory has designated scratch, receipt, and cache
paths for writes. Only the
creator case permits edits to its CSV skill target; the invoked skill remains
read-only. Plugins, apps, hooks,
chronicle, and web search are disabled. User and system Git configuration are
excluded; fixture identity and hooks are local. System temporary directories
remain writable under the workspace profile.

Child environments retain only documented runtime variables and explicit fixture
settings. Approved runtime directories are readable; unrelated home files and the
Codex authentication directory are excluded from command access. The runner uses
the resolved Codex executable so the startup helper can execute within the same
profile. Parent-side Python, Swift, and Git verification also uses that profile.
The browser-challenge case sets fixture CDPATH to exercise the relative
script-path regression.

A passing case requires a successful command receipt reading the selected local
`SKILL.md`, a completed process/turn, a nonempty final response, unchanged source
hashes and protected inputs, and observable task assertions. A model saying it
used a skill or completed a task is insufficient. Deterministic checks verify
files, native CLI operation receipts, and applicable build and test results.
An independently editable log is insufficient. Observed operations must use
the protected fixture CLI without shell or PATH replacement. The challenge
wrapper may prepend the same protected fixture directory. Its log must show
only session closure after challenge detection. Lark help receipts corroborate
command logs without counting as a document fetch.

The corrective guard case reruns the submitted tests with each original
zero-value defect reintroduced in memory. This checks that both regressions
would fail the revised suite. The model maintenance case reruns a local six-state
conformance checker and requires an observed before-and-after run. The
statechart case interprets a saved synthetic result and has no TLC dependency.
The plan sync case reconciles two fictional transcripts in a read-only draft.
It checks decision scope and ownership without contacting any live chat.
New-file checks use fixed exclusions and ignore Git's editable exclude settings.
Qualitative correctness still needs review of the actual output.

Each run saves `manifest.json`, `summary.json`, and `report.md`. Each case saves
its prompt, fixture context, command, source hashes, thread id, raw events,
stderr, final response, and grading result. The manifest also records the
evaluation harness hashes. Timing and usage come from the
process and event stream; missing token counts stay null. Process failures,
timeouts, grading errors, and Git metadata permission blockers cannot pass.
Failed runs remain available; repairs use a new output directory and fresh
fixtures.

After correcting an evaluator, reassess saved evidence without making model
calls or overwriting the original result:

```bash
uv run --with pyyaml python -m tools.skill_eval.regrade .skill-evals/my-run
```

This writes separate assessment files with the grader hashes. It reruns applicable
local verification in the sandbox and keeps incomplete attempts as failures.
Saved fixtures removed from the catalog report `retired_case` with their
original records preserved.
Use a fresh Codex case to test any change to the skill itself.

Artifacts live under ignored `.skill-evals/` by default. They can contain the
task's generated content and full tool transcripts; retain them locally for
inspection. The runner does not publish its reports.
