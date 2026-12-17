Feature: STORM long-form article generation as a portable skill

  Scenario: Retrieval limitations stay visible
    Given the runtime has no search or fetch capability
    When the research phase starts
    Then it reports the missing retrieval capability
    And it does not present parametric claims as source-grounded findings

  Scenario: The storm skill is a single self-contained directory
    Given the skills repository distributes one skill per directory
    When the storm skill is packaged from the dotclaude plugin
    Then skills/storm/SKILL.md is the only user-facing entry point
    And the engine methodology lives under skills/storm/references/
    And the four phase workflows live under skills/storm/references/
    And skills/storm does not contain a nested plugin

  Scenario: The skill does not depend on a specific agent runtime
    Given the original plugin referenced Task subagents and ToolSearch
    When the workflow text is reviewed for runtime coupling
    Then it names no proprietary tool such as "ToolSearch" or "AskUserQuestion"
    And parallelism is expressed as spawn-subagents-if-available with a sequential fallback
    And retrieval is expressed as probe-available-search-tooling with web search as fallback
    And a missing topic is resolved by asking the user through any available prompt mechanism

  Scenario: Each phase is independently runnable and resumable
    Given a run directory already holds completed artifacts
    When the skill is re-invoked without --force for a completed phase
    Then that phase is skipped and its artifact is loaded instead
    And run-config.json records the phase as skipped
    When the skill is re-invoked with --force for a single phase
    Then only the selected phase runs again with valid prerequisite artifacts

  Scenario: A complete article builds missing prerequisites
    Given the research phase has not produced research/sources.json
    And authorized sources are available
    When the user requests a complete article
    Then the run collects sources, outlines, writes, and verifies the polished article
    And it uses only sources collected under the requested retrieval scope

  Scenario: An isolated phase preserves the requested scope
    Given the research phase has not produced research/sources.json
    When the user requests only the outline phase
    Then the run identifies the missing input
    And it leaves research and outline artifacts untouched

  Scenario: Missing evidence blocks the final article
    Given authorized retrieval produces no usable sources
    When the user requests a complete article
    Then the run reports the failed research prerequisite
    And it does not present parametric claims as a finished article

  Scenario: Citations stay verifiable end to end
    Given sources collected during research carry sequential ids
    When sections are written with inline citations
    Then every [n] resolves to an id in research/sources.json
    And uncited sources never appear in the References section
    And cited snippets have their embedded [n] stripped before reuse
