---
name: assess-impact
description: "Assess the blast radius of a code change across callers, services, data and devices. Verify the assumptions that determine whether it is safe to ship."
license: MIT
disable-model-invocation: true
---

# Assess Change Impact

Trace the requested change against the intended base. Identify the behavior that changed and the downstream contracts it can affect. Follow the actual dependency across boundaries such as stored data, serialized messages, shared configuration and asynchronous callbacks. Check the library version, flags and enabled targets when they change which path runs.

Find the assumptions that determine whether the change is safe. For each material risk, choose the smallest decisive check. Exercise the actual caller or component on the relevant path, including a representative failure input when useful. Prefer a focused local test or a run through the affected interface. Keep live mutations and changes to shared environments within the user's authorization.

Report the changed behavior, confirmed breakage, risks cleared by a check and remaining unknowns. Cite locations and name the revision, inputs and environment for each decisive check. Distinguish source inspection, model or fixture results, and observed behavior on the target. A review-only request leaves product code untouched.

Adapted from Lauren Tan's [pstack](https://github.com/cursor/plugins/blob/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack/skills/blast-radius/SKILL.md). See [LICENSE](LICENSE).
