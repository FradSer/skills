# Phase 2 — Outline

Drafts an outline from the model's parametric knowledge, then refines it using the research conversations so the structure reflects what was actually learned.

Arguments consumed by this phase: `--output-dir PATH | --save`, `--force`.

## Prerequisites

- Read [engine.md](engine.md).
- Requires valid `research/sources.json`. Apply the engine's stage-gating contract to unmet prerequisites.

## Completion Contract

Check `outline.md` against the engine's reuse rules. It needs at least two sections grounded in the current research.

## Procedure

1. Resolve the output dir per the engine contract.
2. Read `research/sources.json` and any available `research/conversations.jsonl` as refinement input.
3. **Draft** — generate `outline-draft.md` from parametric knowledge alone using markdown `## Section` headings. This is the prior structure.
4. **Refine** — reorganize the draft using collected evidence. Merge redundant sections, add topics that research surfaced, and drop sections that lack support. Write the result to `outline.md`.
5. Mark "Introduction", "Conclusion", "Summary" headings as placeholders if present — they are filled during polish, not here.
6. Verify `outline.md` has >=2 sections. Update `run-config.json`: `phases.outline = "completed"`, section count.

## Output

Report: draft section count, refined section count, sections added/removed during refinement, path to `outline.md`.
