---
name: audit-benchmark
description: "Check whether a benchmark or claimed speedup is credible. Compare equivalent work, validate outputs and errors, measure run-to-run variation and relate the result to the user-facing path."
license: MIT
disable-model-invocation: true
---

# Audit a Benchmark

Define the claim and the workload it covers. Inspect where timing starts and stops, then check that both runs complete equivalent work and produce correct outputs. Record failures, timeouts, dropped inputs and retries separately. A cached, rejected or skipped request may finish fast while doing less work.

Match relevant hardware, builds, settings, inputs, cache temperature, and load. Separate cold starts from warm throughput. Use repeat runs and interleave alternatives when environment drift could bias the comparison. Report units, sample counts, distribution and variation. A single run can support a labeled spot check.

Investigate the limiting resource when the claimed gain seems implausible or a decision depends on the cause. Keep profiling overhead out of reported timing. Measure the end-to-end path when a local gain is used to justify a user-facing improvement. For model comparisons, keep the evaluation set and quality criteria comparable and report quality alongside latency.

Give a verdict supported by the measurements, the conditions under which it holds and any material gap. Mark the outcome inconclusive when the observed variation, failed work or incompatible conditions prevent a sound comparison.

Adapted from Lauren Tan's [pstack](https://github.com/cursor/plugins/blob/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack/skills/benchmark-checklist/SKILL.md). See [LICENSE](LICENSE).
