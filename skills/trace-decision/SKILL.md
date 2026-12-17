---
name: trace-decision
description: "Trace the design rationale for a behavior, threshold or compatibility path through project history. Answer why it was introduced, what changed and whether the original constraints still apply."
license: MIT
disable-model-invocation: true
---

# Trace a Design Decision

Identify the decision in question, the relevant code and the release or revision the user means. Start with available ADRs or design notes and the changes that introduced and revised the behavior. Use read-only history and authorized discussions when they record the choice. Follow renamed files and relevant call sites when the record moves.

Explain the context at the time, the trade-off the record supports and later changes that may affect the rationale. Cite the relevant document, commit or discussion for each material claim. Label plausible explanations as inferences and say when the record leaves the motive unknown. If the user asks whether the choice still makes sense, check its assumptions against current behavior and constraints. Keep the investigation read-only.

Adapted from Lauren Tan's [pstack](https://github.com/cursor/plugins/blob/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack/skills/why/SKILL.md). See [LICENSE](LICENSE).
