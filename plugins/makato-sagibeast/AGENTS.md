# makato-sagibeast — Contributor Guide

## Hard Constraints

- **Skills must produce outputs usable within a contract management workflow.** General-purpose UX creation or generic document editing with no contract-management context does not belong here.
- **General-purpose database schema definition belongs in `makato-database`.** Only CMAI-related schemas may live here.
- **Skills already covered by `makato-build`, `makato-plan`, or `makato-change` must not be duplicated** in this plugin.
- **Never add skills for non-contract-management domains** without explicit scope approval.
- **Skills must emit JSONL audit entries** — session start, each major step, session end.

## Goal

Provide skills for the Sagibeast (CMAI) platform covering contract document processing (Word/PDF/Excel), testbox environment provisioning and connection, and integration with the CMAI contract management system.

**How:** Through structured prompts and workflows that guide contract creation, document extraction and sorting, review and lifecycle management, time and financial-claims evaluation — plus the testbox-provisioning and connection skills that give CMAI agents the development environments they run those contract workflows in.

**Why:** Reduces manual effort and errors in contract workflows by giving CMAI agents the skills to handle contracts end-to-end.

## What Belongs Here

- Drafting contracts and contract templates from structured inputs
- Summarizing contracts and generating manager-level briefings
- Evaluating financial claims, pricing, and cost items within contracts
- Analyzing facts (skutečnost) and critical paths in contract timelines
- Document extraction and recognition (OCR, PDF, Office documents) applied to contracts
- Citation and retrieval of contract knowledge from a vector database
- Price evaluation — querying price databases and validating typical market prices
- Sorting and classifying contract documents into structured categories
- Testbox VM provisioning and connectivity for CMAI agents
- Operating the Sagibeast Vast.ai deployment that hosts CMAI (runtime refresh, instance migration)
- Interactive visualizations of CMAI architecture and contract-workflow diagrams for review and onboarding

## What Does NOT Belong Here

- General-purpose UX creation or visual design skills
- Database schema definition (general-purpose; CMAI-related schemas may live here)
- Generic document editing tools with no contract-management context
- Skills that produce outputs not usable within a contract management workflow
- Skills already covered by other makato plugins (build, plan, change)

## Decision Test

"Does this skill help manage a contract lifecycle in the Sagibeast/CMAI platform?"
- Yes → it belongs here
- No → it belongs elsewhere

## Skill Authoring

- Self-contained: all references/templates inside the skill directory
- No `../` paths in skill files. To share content across skills, add a `shared/` symlink at the skill root pointing to the plugin's `shared/` directory (Claude Code preserves within-plugin symlinks in the install cache).
- References loaded at point of use, not front-loaded
- Frontmatter required: name, description, version
- Skills using shared document utilities (OCR, PDF, Office) should reference `shared/`

## File Structure

```
plugins/makato-sagibeast/
├── .claude-plugin/
│   └── plugin.json
├── .mcp.json               ← placeholder for CMAI external system connections
├── shared/                 ← empty — add shared document utilities (OCR, PDF, Office) here when needed
├── skills/
│   ├── dotx-schema-extractor/      # Extract structured schema from Word (.dotx) templates
│   ├── manage-microsoft-excel/     # Excel document processing for contract data
│   ├── manage-pdf/                 # PDF processing (OCR, extraction, redaction) for contracts
│   ├── sagibeast-connect-testbox/  # Connect to an existing CMAI testbox VM
│   ├── sagibeast-create-testbox/   # Provision a new CMAI testbox VM
│   ├── sagibeast-migrate-instance/ # Move a live deployment between Vast.ai instances
│   ├── sagibeast-refresh-runtime/  # Refresh code and recreate containers on a deployment
│   └── visualize-diagram/          # Interactive HTML from a CMAI architecture diagram
├── AGENTS.md
├── CHANGELOG.md
├── CLAUDE.md
└── README.md
```

## Versioning

- No `version` in plugin.json (repo versioned via release-please + git tags)
- Skill versions: bumped in SKILL.md frontmatter per feature PR
- CHANGELOG.md: updated with each PR

## PR Checklist

- [ ] Serves the plugin goal: contract management for Sagibeast/CMAI
- [ ] Skills are self-contained (no `../` paths)
- [ ] CHANGELOG updated
- [ ] Conventional commit title: `type(makato-sagibeast): description`
