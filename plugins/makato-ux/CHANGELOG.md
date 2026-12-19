# Changelog — makato-ux

## [Unreleased]

### Fixed

- An OMP extension (`omp/repair-symlinks.mjs`) restores the relative `shared/` links that
  OMP's install copy rewrites as absolute links into the marketplace clone or local checkout.

### Changed

- **`critique` v1.2.0** scores task-flow efficiency next to the visual and UX dimensions:
  per primary goal, main-path steps against the budget, typing where a proposal exists, primary
  actions per surface, and missing decision context. A breach of an acceptance criterion or a
  documented persona need is at least P1.
- **`frontend-design` v1.4.0** and **`impeccable-frontend-design` v1.2.0** build the user's path
  first: prefilled, editable values (AI values marked as proposals), only required fields, one
  primary action per surface, and explicit approval. `frontend-design` validation counts each
  goal's steps against its budget.

- Existing-design UX passes share scoped preparation instead of requiring a full
  frontend/brand-discovery workflow. Adapt, normalize, and polish focus checks on
  affected supported states while retaining runtime, keyboard, focus, and contrast evidence.
- Frontend implementation, component-pattern lookup, Penpot design work, E2E suite
  authoring, and interactive browser verification have distinct routing; generic UX
  specs and skill-file maintenance no longer inject unrelated UI workflows.

- `webapp-testing` v1.2.0 selects localhost only after verifying a co-located
  public-to-local port mapping and app response; keeps an explicit runtime URL
  override and distinguishes browser TLS/network limitations from app failure.

- `frontend-design` skill updated to v1.1.0 — merged studio-lead framing and anti-default
  design guidance into the existing production-UI workflow. Added subject-grounding (name
  the concrete subject when the brief leaves it open), a named catalogue of the three AI
  design defaults to avoid, a brainstorm-then-critique planning pass (color/type/layout/
  signature token system) before implementation, a signature-element concept, a copy/writing
  step, motion restraint, and a self-critique closing the validation step. Preserved the
  routing boundaries, design-system discovery, WCAG/responsive/no-CDN validation, and
  framework specifics.

## [0.4.0] — 2026-07-09

### Added

- `config/skill-bundles.yml` (#145) — bundles `ux-skills`, `ux-frontend`, `ux-styles`, `ux-e2e`, `ux-design-spec` route React/TSX files, CSS/SCSS stylesheets, Playwright spec files, design spec markdown, and UX skill files to the appropriate UX skills.

## [0.3.0] — 2026-07-09

### Changed

- `penpot-uiux-design` skill updated to v1.1.0 — cloud Penpot MCP (HTTP token auth, no local server) as
  primary setup path; added `mcp__penpot__high_level_overview` to tool table and workflow step 1; removed
  unavailable `mcp__penpot__import_image`; added two API gotchas (`return` requirement, `high_level_overview`
  deferred load); simplified setup section for cloud-first usage

## [0.2.0] — 2026-06-15

### Added

- `frontend-design` skill — create production-grade HTML/CSS/React interfaces with bold intentional aesthetics
- `e2e-testing-patterns` skill — build reliable Playwright E2E test suites with POM, fixtures, and network mocking
- `webapp-testing` skill — verify and debug local web apps using the Playwright MCP browser

## [0.1.0] — 2026-06-14

### Initial release

- Initial plugin with governance files
- Plugin manifest (plugin.json)
- Contributor guide (AGENTS.md)
- MCP server declarations (playwright)
