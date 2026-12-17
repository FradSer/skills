# Skills by Frad ![](https://img.shields.io/badge/Agent-Skills-blue)

[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT) [![Twitter Follow](https://img.shields.io/twitter/follow/FradSer?style=social)](https://twitter.com/FradSer)

**English** | [简体中文](README.zh-CN.md)

A collection of agent skills: specialized workflows and domain knowledge that can be used across agent runtimes.

The distributable catalog below contains 19 skills. The repository's internal
[skill-creator](.agents/skills/skill-creator/SKILL.md) supports authoring and validation.

## Invocation in Codex

`design-engineering`, `lark`, `marketing`, and `swiftui` allow automatic matching to a
task. The other skills require an explicit mention, such as `$assess-impact`. Select a skill with
`$` or `/skills` in Codex CLI and the IDE, or with `@` in the desktop app.

Each skill declares this policy in `agents/openai.yaml`; keep that directory
when installing or symlinking a skill. The existing `disable-model-invocation`
frontmatter is separate metadata for other runtimes. Restart Codex if the
updated invocation policy is not reflected in a new session.

## Available Skills

Seven on-demand skills adapt [pstack](https://github.com/cursor/plugins/tree/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack) by Lauren Tan (MIT).
The internal skill creator includes [paired evaluations](.agents/skills/skill-creator/references/evaluation.md).
SwiftUI includes a [visual parity check](skills/swiftui/references/visual-parity.md) for E2E screenshots.
Run the installation commands from this repository's root.

### [add-guardrails](skills/add-guardrails/)

Turn recurring agent mistakes into enforceable checks and verify them against prior failures.

**Installation:**
```bash
pnpm dlx skills add . --skill add-guardrails
```

### [assess-impact](skills/assess-impact/)

Trace affected callers, contracts and downstream behavior before a change. Select checks for the risks found.

**Installation:**
```bash
pnpm dlx skills add . --skill assess-impact
```

### [audit-benchmark](skills/audit-benchmark/)

Check whether a benchmark supports a performance claim and identify measurement gaps.

**Installation:**
```bash
pnpm dlx skills add . --skill audit-benchmark
```

### [create-prd](skills/create-prd/)

Creates or revises PRDs while preserving supplied requirements and formats. Supports local Markdown and authorized Feishu/Lark document operations through `lark-cli`.

**Installation:**
```bash
pnpm dlx skills add . --skill create-prd
```

### [design-engineering](skills/design-engineering/)

Designs, builds, polishes, and reviews product interfaces with coherent visual taste, purposeful motion, accessibility, and usability. Retains the upstream interface-quality and design-engineering workflows as references.

**Installation:**
```bash
pnpm dlx skills add . --skill design-engineering
```

### [lark](skills/lark/)

Routes Lark/Feishu requests through `lark-cli` and loads the relevant embedded domain guidance using `lark-cli skills read <sub-skill>`.

**Installation:**
```bash
pnpm dlx skills add . --skill lark
```

### [loop](skills/loop/)

Repeats a prompt or skill on a fixed or variable interval using the host's supported scheduler, with a stopping condition and cancellation instructions.

**Installation:**
```bash
pnpm dlx skills add . --skill loop
```

### [marketing](skills/marketing/)

Routes marketing requests to 50 bundled workflows for positioning, copy, SEO and AI search, conversion, ads, lifecycle email, pricing, launch, analytics, and growth, while exposing only one skill.

**Installation:**
```bash
pnpm dlx skills add . --skill marketing
```

### [missav](skills/missav/)

Browses missav.ws listings with agent-browser, extracts listing and detail data, and ranks recommendations against user preferences. Preference persistence follows the user's request.

**Installation:**
```bash
pnpm dlx skills add . --skill missav
```

### [patent-architect](skills/patent-architect/)

Researches prior art and drafts Chinese technical patent materials with traceable sources and explicit evidence limits.

**Installation:**
```bash
pnpm dlx skills add . --skill patent-architect
```

### [resume-task](skills/resume-task/)

Reconcile a handoff with live progress and authority before resuming interrupted work.

**Installation:**
```bash
pnpm dlx skills add . --skill resume-task
```

### [statechart](skills/statechart/)

Check TLA+ models or Lean proofs and visualize the results in Mermaid.

**Installation:**
```bash
pnpm dlx skills add . --skill statechart
```

### [storm](skills/storm/)

Researches and writes source-grounded long articles through resumable research, outline, write, and polish phases. Supports available retrieval tools or supplied sources.

**Installation:**
```bash
pnpm dlx skills add . --skill storm
```

### [swiftui](skills/swiftui/)

Builds, refactors, and reviews SwiftUI for the project's deployment target. Covers state, concurrency, navigation, accessibility, performance, and Liquid Glass where available.

**Installation:**
```bash
pnpm dlx skills add . --skill swiftui
```

### [sync-formal-model](skills/sync-formal-model/)

Check whether formal models and proof workflows still match the implementation.

**Installation:**
```bash
pnpm dlx skills add . --skill sync-formal-model
```

### [sync-plan](skills/sync-plan/)

Reconcile the latest decisions between a side chat and the main conversation. Use `$sync-plan` to compare, pull an update or send a requested change. Use `$resume-task` when taking over execution.

**Installation:**
```bash
pnpm dlx skills add . --skill sync-plan
```

### [trace-decision](skills/trace-decision/)

Reconstruct a design decision from read-only project history and check whether its constraints still apply.

**Installation:**
```bash
pnpm dlx skills add . --skill trace-decision
```

### [tropes](skills/tropes/)

Reviews writing for formulaic phrasing while preserving the author's facts, voice, and format. Reads optional layered writing preferences without changing them.

**Installation:**
```bash
pnpm dlx skills add . --skill tropes
```

### [update-readme](skills/update-readme/)

Updates the requested README files from repository evidence while preserving existing structure and supplied formatting. Keeps existing translations consistent when relevant.

**Installation:**
```bash
pnpm dlx skills add . --skill update-readme
```

## Adding a Skill

1. Create a directory under `skills/<skill-name>/`.
2. Add `SKILL.md` with YAML frontmatter (`name`, `description`) and the skill body.
3. Optionally add `evals/evals.json` for evaluation cases.
4. Run the `update-readme` skill to sync both README files.

## Validation

Run the repository suite with `uv run --with pyyaml --with "pillow>=10" python -m unittest discover -s tests -v`.
The default suite uses temporary repositories and mocked services; it does not publish
issues or PRs, push to hosted remotes, or validate live accounts and devices. Installation
checks require an explicit opt-in documented in the corresponding test.

For authorized independent model testing, use the [Codex task runner](tools/skill_eval/README.md).
It invokes all 19 source skills in fresh CLI sessions on local cases,
retains raw invocation and output evidence, and keeps external services in fixtures.
These cases check explicit task behavior; they do not establish implicit trigger
accuracy or live account integration.

Use concise descriptions and load supporting references only when relevant to the task.
Keep existing invocation policies when revising skills. See the
[official skill guide](https://learn.chatgpt.com/docs/build-skills) for authoring guidance.

## License

[MIT](LICENSE)
