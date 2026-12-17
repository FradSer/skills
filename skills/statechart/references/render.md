# Prepare diagrams for review

A TLA+ run writes `chart.mmd` and a Lean run writes `lemmas.mmd` and `proof.mmd`. Share native Mermaid when the viewer supports it. Use an available project-standard Mermaid renderer when the user needs an SVG or image. Review the rendered diagram for missing labels, clipped paths, or unclear links. Share the source and rendering error if rendering is unavailable.

To name states with product terms, pass `--view` an existing trusted JavaScript module. Write temporary view modules yourself and keep output out of source directories.

## TLA+

Export `state(vars)` to label a state. Return a string for one label, an array for a hierarchy, or a mapping for parallel regions. Optionally export `step(action, from, to)` for transition labels, `group(vars)` and `colors` for grouping and colors, and `title`. Use stable, distinct labels for states that differ on important properties. Preserve all counterexample steps. Use the report to distinguish `breaks`, `mayBreak`, and unverified regions.

## Lean

A Lean view can export `title`, `lemma(info)`, `group(info)`, `branch(info)`, and `caseLabel(tag, info)`. Plain-language labels can supplement proof names. Keep the dependency path to any gap or axiom visible.
