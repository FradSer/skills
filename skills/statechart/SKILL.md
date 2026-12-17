---
name: statechart
description: Check a TLA+ state machine or Lean proof and visualize its transitions, dependencies, and counterexamples in Mermaid. Use when asked to audit or explain a supplied formal model or proof.
disable-model-invocation: true
license: MIT
metadata:
  source: https://github.com/cursor/plugins/tree/21fd23b108e61ccfbc99f48a07a3168dbec8e052/pstack/skills/statechart
---

# Statechart

Generate a Mermaid diagram and evidence report for the named TLA+ model and config or Lean theorem. Keep the project's behavioral properties, bounds, imports, and toolchain pin. Use an empty output directory outside the checkout. Run only trusted project sources and view modules. A view module is executable code.

Use [the statechart launcher](scripts/statechart), which runs on Node 22.18–22.x or 23.6+, Bun 1.1.5+, or Deno 2+.

## TLA+

Find the project's existing TLC jar and Java executable. Set `TLA2TOOLS_JAR` to the absolute path to the approved jar, and set `JAVA` to the absolute path to an existing Java executable if `java` on PATH cannot run it. The compatibility alias `TLA2TOOLS` is also accepted. TLC 1.7.4 and Java 21 were used for verification. The [TLC 1.7.4 release](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4) jar has SHA-256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`. The launcher uses existing tools and never installs them.

```sh
"$SKILL_DIR/scripts/statechart" Model.tla --config Model.cfg --out "$RESULT_DIR"
```

Read `report.md` and `chart.mmd`. Report the config, what each bound and symmetry reduction covers, and the shortest reported path to each violation found. A property or unvisited state marked unchecked is unresolved. A finite model result covers the explored model states. Run an implementation regression separately when the user needs evidence about actual behavior.

## Lean 4

Use the version in the package's `lean-toolchain`. The launcher recognizes v4.34.1 and v4.36.0. Standalone files without a pin use the installed supported version. Set `LEAN_SYSROOT` to an existing release directory with `bin/lean` and `bin/lake` when PATH is insufficient. Use a disposable copy of a Lake package because `lake setup-file` can build dependencies and write manifests. When dependencies are unavailable or the extractor rejects the file, report the precise blocker and only describe evidence from checks that actually ran.

```sh
"$SKILL_DIR/scripts/statechart" Module.lean Namespace.theoremName --out "$RESULT_DIR"
```

Review `lemmas.mmd`, `proof.mmd`, and `report.md`. Separate conclusions from gaps such as `sorry`, custom axioms, or native computations. Pass `--tactics` when raw tactics would help a technical reader.

## Deliver

Exit 0 means the selected check passed. Exit 1 means the report has findings. Exit 2 means the check could not complete. Read the report before summarizing. Report what the artifact establishes, where it is saved, and any gaps. Read [rendering guidance](references/render.md) when relabeling states or exporting images.

If the user asks for an offline explanation or tools are missing, compare the supplied model with any saved checker log or proof report. Draw only the transitions or dependencies the saved evidence supports. Cite the exact states or proof result, distinguish a partial trace from a full graph, and say that the result was not rerun. If no run artifact is available, label a diagram derived from source as an illustration and leave the check result unresolved.

The runtime is adapted from Lauren Tan's pstack. [MIT license](LICENSE)
