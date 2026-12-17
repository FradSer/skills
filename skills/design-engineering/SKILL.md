---
name: design-engineering
description: Specialized UI implementation for product interfaces, including web and React Native motion, Swift, performance audits, prototypes, stress tests and library selection. Prefer impeccable for general design and polish when available.
---

# Design engineering

Use the product's audience, behavior, platform, design tokens and accessibility requirements to judge the result. Select the references relevant to the requested deliverable. Treat example sequences, counts and visual choices as guidance. Keep any required project formats.

| Mode / Request | Primary Workflow | Craft & Domain References | Output Contract |
| --- | --- | --- | --- |
| **Holistic screen/flow review** | Router review engine | Relevant domains and [Review Animations](references/emil/review-animations/overview.md) | Prioritized findings and coverage |
| **Change / PR / branch review** | [Change review](references/interface-review/overview.md) | [upstream.md](upstream.md), [review-format.md](review-format.md), 6 domains | Resolved blast radius + change findings |
| **Single domain review** | Matching domain pack | [Accessibility](references/accessibility/overview.md), [Layout](references/layout/overview.md), [Writing](references/writing/overview.md), [Typography](references/typography/overview.md), [Colors](references/colors/overview.md), or [UI](references/ui/overview.md) | That domain's reporting format |
| **Motion-specific review** | [Review Animations](references/emil/review-animations/overview.md) | [UI animations](references/ui/animations.md), [Performance cheatsheet](references/emil/performance-cheatsheet.md) | Observed motion issues and impact |
| **Motion audit & planning** | [Improve Animations](references/emil/improve-animations/overview.md) | [UI performance](references/ui/performance.md), [Audit catalog](references/emil/improve-animations/AUDIT.md) | Prioritized findings + self-contained plans under `plans/` |
| **Motion opportunity sweep** | [Opportunities](references/emil/find-animation-opportunities/overview.md) | [Animation vocabulary](references/emil/animation-vocabulary/overview.md) | Justified proposals |
| **Web motion implementation** | [Animate](references/emil/animate/overview.md) | [UI animations](references/ui/animations.md), [Enter/exit](references/ui/enter-exit.md), [Icon transitions](references/ui/icon-transitions.md) | Working motion code passing craft bar |
| **React Native / Expo motion** | [Animate Expo](references/emil/animate-expo/overview.md) | Reanimated 4, Gesture Handler, Haptics | UI-thread native motion implementation |
| **Apple-style fluid interface** | [Apple Design](references/emil/apple-design/overview.md) | Fluid physics, momentum, springs, rubber-banding | Fluid web implementation with velocity handoff |
| **Mobile web / PWA feeling** | [Mobile Native](references/emil/mobile-native/overview.md) | Viewport, touch-action, safe areas, 16px inputs | Targeted platform CSS/meta fixes |
| **Alternative exploration** | [Variants](references/variant/overview.md) & [Prototype](references/emil/prototype/overview.md) | Divergence axes, isolated harness, unified picker | Comparable alternatives and trade-offs |
| **Stress testing real data** | [Break](references/break/overview.md) & [Break UI](references/emil/break-ui/overview.md) | Adversarial [Catalog](references/emil/break-ui/CATALOG.md), scenarios | Rendered scenario harness & observed breaks |
| **Component state workbench** | [State machine](references/state-machine/overview.md) | Isolated fixture workbench, switcher | Single component flipped through real states |
| **Implement design frames** | [Build design](references/build-design/overview.md) | Figma MCP, tokens, components | Scoped implementation, measured comparison |
| **Explain construction / effect** | [Explanation](references/explain-interface/overview.md) | Layer stack, paint order, techniques | Evidence-based recipe in words; no verdict |
| **Select UI dependencies** | [Library Selection](references/emil/pick-ui-library/overview.md) | Curated modern libraries (Base UI, Sonner, cmdk) | Opinionated dependency recommendation |
| **Toast notifications** | [Sonner](references/emil/ask-sonner/overview.md) | Headless / styling escalation ladder | Clean toast integration & troubleshooting |
| **Modern Swift implementation** | [Swift](references/emil/write-swift/overview.md) | Swift 6.3/6.4, value types, concurrency | Idiomatic Swift architecture & views |
| **Animation performance & frame budgets** | [Animation Performance](references/emil/animation-performance/overview.md) | [Performance cheatsheet](references/emil/performance-cheatsheet.md), [UI performance](references/ui/performance.md) | Diagnostic cause + GPU/composite fix |
| **Technical drawing & linework** | [Technical drawing](references/technical-drawing/overview.md) | Geometry, orthographic views, viewer | Exact vector drawings & viewer bundle |

## Implementation and verification

Exercise the changed interaction on the intended platform. Inspect transitions in motion, including interruptions, repeated input and reduced motion. Preserve immediate feedback, keyboard access, visible focus, contrast and accessible names. Respect `prefers-reduced-motion` or the platform equivalent. Check relevant narrow layouts, zoom, localization and touch input.

Use the [motion design guide](references/emil/emil-design-eng/overview.md) to match motion to a perceptible purpose. Prefer existing timing and easing tokens. For example, try `cubic-bezier(0.23, 1, 0.32, 1)` for a quick entrance if no product curve exists. Measure suspected frame drops before assigning a cause.

For alternatives, compare working examples against the same requirements. An isolated route with `?__variant=<name>` can help reproduce differences. Use a [variant picker](references/variant/picker.md) or [prototype picker](references/emil/prototype/PICKER.md) when useful. If implementation is requested, carry the best supported choice through verification unless the user reserved the decision.

For stress tests, exercise the actual component with [representative scenarios](references/break/scenarios.md), including empty and extreme data. Verify the observed failure and retest the same case after an authorized fix.

## Review

Report observed issues in order of user impact with location, evidence and a practical correction. Prioritize accessibility barriers, data loss and blocked interactions. Distinguish regressions from pre-existing issues and taste preferences. State the scope tested and remaining gaps. Use the [change review format](review-format.md) for that workflow. Keep an audit read-only unless the user asks for edits.
