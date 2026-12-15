---
name: normalize
description: Audits and realigns UI to match design system standards, spacing, tokens, and patterns. Use when the user mentions consistency, design drift, mismatched styles, tokens, or wants to bring a feature back in line with the system.
user-invocable: true
argument-hint: "[feature (page, route, component...)]"
version: "1.1.0"
---

## Audit Emission (MANDATORY)

This skill runs inside the makato-ux plugin, which requires JSONL audit entries at every
major boundary. Emit to the JSONL audit stream (stdout or the active session log file);
these are not written to the project source tree:

- **Session start**: `{"event":"skill_start","skill":"normalize","step":0}`
- **After each major step**: `{"event":"step_complete","skill":"normalize","step":<n>}`
- **Session end**: `{"event":"skill_end","skill":"normalize","outcome":"complete|halted"}`

Realign the requested feature with its existing design system and established patterns.

## MANDATORY PREPARATION

Read [shared preparation](shared/design-preparation.md). Use the existing design authority;
normalization is not a request for a new brand direction.

---

## Plan

Scope the work to the requested feature and directly affected shared consumers:

1. **Resolve the design authority**: Reuse already-loaded guidelines and approved decisions.
   Inspect the relevant tokens, component variants, and neighboring UI where evidence is
   missing; do not rediscover unrelated design-system areas.

   **CRITICAL**: Ask only when a missing or contradictory rule blocks the normalization.
   Do not guess new design principles or start a brand interview for a local inconsistency.

2. **Analyze the current feature**: Assess what works and what doesn't:
   - Where does it deviate from design system patterns?
   - Which inconsistencies are cosmetic vs. functional?
   - What's the root cause—missing tokens, one-off implementations, or conceptual misalignment?

3. **Create a normalization plan**: Define specific changes that will align the feature with the design system:
   - Which components can be replaced with design system equivalents?
   - Which styles need to use design tokens instead of hard-coded values?
   - How can UX patterns match established user flows?

   **IMPORTANT**: Great design is effective design. Prioritize UX consistency and usability over visual polish alone. Think through the best possible experience for your use case and personas first.

## Execute

Address the affected dimensions below; a local mismatch does not require redesigning every dimension:

- **Typography**: Use design system fonts, sizes, weights, and line heights. Replace hard-coded values with typographic tokens or classes.
- **Color & Theme**: Apply design system color tokens. Remove one-off color choices that break the palette.
- **Spacing & Layout**: Use spacing tokens (margins, padding, gaps). Align with grid systems and layout patterns used elsewhere.
- **Components**: Replace custom implementations with design system components. Ensure props and variants match established patterns.
- **Motion & Interaction**: Match animation timing, easing, and interaction patterns to other features.
- **Responsive Behavior**: Ensure breakpoints and responsive patterns align with design system standards.
- **Accessibility**: Verify contrast ratios, focus states, ARIA labels match design system requirements.
- **Progressive Disclosure**: Match information hierarchy and complexity management to established patterns.

**NEVER**:
- Create new one-off components when design system equivalents exist
- Hard-code values that should use design tokens
- Introduce new patterns that diverge from the design system
- Compromise accessibility for visual consistency

Broaden scope only when a shared token or component causes the same in-scope inconsistency.
Report unrelated findings rather than silently normalizing the rest of the product.

## Clean Up

After normalization, ensure code quality:

- **Consolidate reusable components**: If you created new components that should be shared, move them to the design system or shared UI component path.
- **Remove orphaned code**: Delete unused implementations, styles, or files made obsolete by normalization.
- **Verify quality**: Run the targeted lint/type/test checks required by repository policy
  and the caller's verification ownership. Verify visual or interaction changes in the running
  app as specified in shared preparation, including keyboard, focus, and contrast.
- **Ensure DRYness**: Look for duplication introduced during refactoring and consolidate.

Stop when the scoped inconsistencies and affected consumers are fixed and the required
evidence is complete; report any unavailable runtime checks.
