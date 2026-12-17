---
name: add-guardrails
description: "Turn recurring agent mistakes into enforceable safeguards. Find the repeating failure, choose a proportionate fix and show that it catches the original case."
license: MIT
disable-model-invocation: true
---

# Add Guardrails

Start with the user's examples and relevant project records. Identify repeated failures with a shared cause and describe the behavior that must hold. Prefer the highest level that can prevent the mistake without expanding the change.

- Give state and decisions one owner when contradictory paths cause the failure.
- Use types or validation at the boundary where invalid input is still accepted.
- Add a focused lint or CI check when the unwanted pattern can be detected directly.
- Cover observable behavior with a regression test when enforcement depends on execution.
- Keep judgment calls in the existing instructions or documentation.

Reproduce a representative past failure with the chosen check. Apply the correction within scope and rerun the same check on both the corrected case and valid existing behavior. If exact reproduction is unavailable, state what the evidence establishes. Report which recurrence is prevented, how enforcement works and which judgment still belongs to the agent.

Adapted from Lauren Tan's [pstack](https://github.com/cursor/plugins/blob/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack/skills/correct/SKILL.md). See [LICENSE](LICENSE).
