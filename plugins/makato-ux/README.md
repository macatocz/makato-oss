# makato-ux

**Goal:** Turn working backend code into a shippable, production-grade user interface.

**How:** Reads existing code, spec artifacts, and design system tokens, then applies
production-grade frontend patterns to produce a deployable UI layer — HTML/CSS, React
components, and JavaScript — verified by browser-based testing through Playwright MCP.

**Why:** Engineers who build clean backend code still face the gap between a working API
and a user-facing product. This plugin closes that gap without requiring dedicated UX
specialists, so a single session can take built code to a shippable interface.

## What Belongs Here

- Frontend deployment — bundling, hosting, and CI/CD for UI artifacts
- UI design — translating specs and design tokens into styled components
- Webapp testing — browser-based functional and visual regression tests via Playwright
- HTML/CSS creation — markup and styling for UI surfaces
- React and JavaScript — component authoring, state management, and interactivity

## What Does NOT Belong Here

- Prototypes and mockups — exploratory HTML for UX validation (use `makato-plan/create-prototype`)
- Diagrams and flowcharts — architecture or workflow visualizations (use `makato-plan`)
- Backend or API implementation — server logic, database, infrastructure (use `makato-build`)
- Story decomposition or planning (use `makato-plan`)

## Workflow

```text
makato-plan artifacts          makato-build artifacts
(prototype.html, ux.md)  ───►  (working code, prd.md, design.md)
                                        │
                                        ▼
                          ┌─────────────────────────┐
                          │     frontend-design      │
                          │     (interactive)        │
                          │                          │
                          │ In:  spec artifacts,     │
                          │      design tokens,      │
                          │      existing codebase   │
                          │ Out: HTML/CSS/React,     │
                          │      WCAG AA, responsive │
                          └────────────┬────────────┘
                                       │
                                       ▼
                          ┌─────────────────────────┐
                          │     webapp-testing       │
                          │     (interactive)        │
                          │                          │
                          │ In:  running dev server  │
                          │ Out: screenshots, DOM    │
                          │      snapshots, pass/    │
                          │      fail summary        │
                          └────────────┬────────────┘
                                       │ if repeatable coverage is needed:
                                       ▼
                          ┌─────────────────────────┐
                          │  e2e-testing-patterns    │
                          │     (interactive)        │
                          │                          │
                          │ In:  app URL + scenarios │
                          │ Out: Playwright POM      │
                          │      suite, fixtures,    │
                          │      CI config           │
                          └─────────────────────────┘
```

**Phase summaries:**

- `frontend-design`: Approved brief + existing design tokens → production UI code.
- `webapp-testing`: Running app + affected flows/states → browser verification evidence.
- `e2e-testing-patterns`: Scenarios + test repository → repeatable Playwright tests; not a mandatory extra browser session.

For an existing-layout fix, use the relevant repair skill (`arrange`, `adapt`, `normalize`,
or `polish`) with the existing design authority. Use
[`ui-design-brain`](skills/ui-design-brain/SKILL.md) only for the chosen component's pattern,
[`impeccable-frontend-design`](skills/impeccable-frontend-design/SKILL.md) for a new creative
direction, and [`penpot-uiux-design`](skills/penpot-uiux-design/SKILL.md) only for Penpot work.
Runtime checks for UI changes still cover affected keyboard behavior, focus, contrast,
states, and supported layouts; report unavailable evidence.

## Skills

| Skill | Description | Input | Output | Version |
|-------|-------------|-------|--------|---------|
| [`frontend-design`](skills/frontend-design/SKILL.md) | Implement or restyle production UI in the existing stack and design system. | Approved brief, tokens, existing code | Production UI code and scoped runtime evidence | 1.3.0 |
| [`e2e-testing-patterns`](skills/e2e-testing-patterns/SKILL.md) | Author or repair repeatable Playwright suites, fixtures, and CI configuration. | Test scenarios and test repository | Repeatable E2E coverage and test results | 1.2.0 |
| [`webapp-testing`](skills/webapp-testing/SKILL.md) | Verify or debug a running app through the browser; does not author suites. | Running app URL and affected flows/states | Tested scope, evidence, failures, and unavailable checks | 1.3.0 |

## Notable Governance Files

| File | Purpose |
|------|---------|
| [`AGENTS.md`](AGENTS.md) | Contributor guide, PR checklist, decision rules |
| [`CLAUDE.md`](CLAUDE.md) | @-includes AGENTS.md so subagents inherit contributor guidance |
| [`CHANGELOG.md`](CHANGELOG.md) | Release-please managed changelog |
| [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) | Plugin manifest consumed by Claude Code |
| [`.mcp.json`](.mcp.json) | Playwright MCP server declaration |

## Plugin Connections

| Direction | Plugin | What flows |
|-----------|--------|-----------|
| Consumes from | `makato-build` | Working backend code and spec artifacts (`prd.md`, `design.md`) consumed as input for `frontend-design` |
| Consumes from | `makato-plan` | `prototype.html` as UI reference; `ux.md` for screen inventory and interaction patterns consumed by `frontend-design` |
| Complementary | `makato-observability` | E2E tests written with `e2e-testing-patterns` can assert on OTel spans wired by `makato-observability` |

## Prerequisites / MCP Servers

| Server | Purpose | Required |
|--------|---------|----------|
| `playwright` | Interactive browser verification through `webapp-testing` | For MCP-driven runtime checks; E2E suite authoring uses the project's Playwright test runner |

Install the Playwright MCP server before using any skill that drives a browser:

```bash
npx @playwright/mcp@latest install
```

## Installation

```bash
claude --plugin-dir ./plugins/makato-ux
```

## Version

0.1.0
