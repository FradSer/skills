---
name: sync-formal-model
description: "Check whether existing formal verification still describes the code after changes. Refresh the affected model or harness, rerun checks and distinguish model drift from implementation bugs."
license: MIT
disable-model-invocation: true
---

# Sync Formal Models

Find the existing model, proof, harness or verification entry point. Record what code and property it covers, the command and toolchain, and the bounds and assumptions. Use the last verified revision as the baseline when available. If it is missing, use the nearest recorded change as a lead and mark the baseline uncertain. A separate verification skill is optional.

Run the original checks and inspect subsequent changes to the covered code, including moved logic and new writers to the same state. Map affected behavior to model transitions, proof assumptions or harness inputs. Change the verification to reflect current code. Preserve the property and bounds unless evidence shows the intended contract or scope changed. Record why any such change is needed.

Rerun checks with the project's tools. For a failure, map the counterexample to concrete steps and see which steps the implementation permits. Correct a model that invents a step and report a reachable behavior that violates the property. For a material update, confirm the check can still reject a representative bad case in a scratch copy when feasible. Keep product fixes in their authorized scope.

Report each check as current, updated, a bug, or blocked. Name the covered revision, rerun result and remaining bounds. A passing check establishes the property under the model's assumptions. Connect that result to code or device behavior with separate evidence when the claim requires it.

Adapted from Lauren Tan's [pstack](https://github.com/cursor/plugins/blob/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack/skills/maintain-formal-verification-skill/SKILL.md). See [LICENSE](LICENSE).
