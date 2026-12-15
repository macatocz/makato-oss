# Design preparation and evidence

## Choose the work, then the guidance

- **Existing-design repair or review:** Use the approved brief, already-loaded design instructions,
  the target's tokens/components, and relevant neighboring UI as the design authority. Inspect only
  what the requested area and its directly affected consumers need. A missing `.impeccable.md` is
  not a reason to run brand discovery or redesign the product.
- **New creative direction:** Use `impeccable-frontend-design` when the task needs a new visual
  direction. Use `teach-impeccable` only for missing audience, purpose, or brand decisions, or an
  explicit design-context setup request. Do not invent user intent from code.
- **Component-pattern question:** Use `ui-design-brain` only when a chosen component's behavior or
  pattern needs guidance; read its relevant `components.md` entries, not the entire catalog. Reuse
  the repository's components before introducing a new pattern.
- **Penpot work:** Use `penpot-uiux-design` only to inspect or change a Penpot design file, not
  because a code task mentions UI, accessibility, or a design system.

Carry forward confirmed decisions; ask only about missing or contradictory information that blocks
the task. Preserve the target's stack, design authority, supported modes, and scope. Do not turn
report-only audit or critique into implementation. Existing approval, permission, audit-log,
return-contract, and verification-ownership requirements still apply.

## Evidence for UI changes

Before declaring a visual or interaction change complete, use `webapp-testing` or the repository's
required browser checks on the running app. Cover affected routes, states, themes, and supported
viewports, plus shared consumers that the change can affect. Keep a full device/browser matrix when
coverage itself is requested or repository policy requires it.

- Verify keyboard navigation and visible focus; check focus trapping/return when affected.
- Measure affected text/control contrast against the required WCAG level (AA minimum).
- Exercise changed touch behavior, responsive boundaries, async/error states, and reduced-motion
  behavior where applicable. Distinguish real-device checks from emulation.
- Reuse evidence only for the same operation, relevant inputs/versions, state, scope, and freshness.
  Refresh changed or uncovered cases after a repair; retain required broader gates.
- Report what ran and what could not be checked. Missing browser/device access is an unverified
  outcome, not a pass; screenshots alone do not prove keyboard behavior or contrast.

Use `e2e-testing-patterns` to author or repair repeatable Playwright suites, not for an interactive
spot-check. A Playwright import does not require a separate MCP browser session; required E2E gates
and runtime evidence for actual UI changes are not waived.
