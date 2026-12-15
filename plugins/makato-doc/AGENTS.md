# makato-doc — Contributor Guide

## Hard Constraints

- **Never author source code.** Documentation skills produce prose, markdown, and structure — not implementation code.
- **Suite infrastructure (issue filing, plugin discovery, codebase navigation) belongs in `makato-core`, not here.** Do not duplicate those utilities.
- **Workflow logic and domain-specific skills belong in their respective plugins.** makato-doc handles documentation only.
- **Documentation written must not contradict the source of truth** (`AGENTS.md`, skill SKILL.md frontmatter, `CHANGELOG.md`). When in doubt, read before writing.
- **Skills that run as standalone build sessions must emit JSONL audit entries** — session start, each major step, session end. Doc-utility skills (context7, markdown, crafting-effective-readmes, writing-clearly-and-concisely) are invoked from within makato-build or makato-change sessions; the invoking skill's `build.jsonl` already covers the audit trail for those invocations. The self-emit requirement applies to any future doc skill that runs as a standalone build session (i.e. has its own `session start`/`session end` lifecycle rather than being called as a sub-step).

## Goal

Provide the documentation-authoring skills every makato plugin relies on — library
reference lookup, README crafting, markdown authoring/linting, and prose editing.
These skills were extracted from `makato-core` so that documentation concerns live in
one plugin and can be treated as cross-cutting obligations for the whole suite.

## What Belongs Here

- Skills that produce or improve human-facing documentation and prose
- Skills that fetch external reference material used while writing code or docs
- Shared style guides / templates backing those skills (inside each skill directory)

## What Does NOT Belong Here

- Suite infrastructure (issue filing, plugin discovery, codebase navigation → `makato-core`)
- Workflow logic or domain-specific skills (belong in a workflow/domain plugin)
- Anything that authors code rather than documentation

## Documentation-skill obligations

Use these skills for their stated scope. API evidence is mandatory when needed for
correctness; an external lookup is not mandatory merely because a file imports a library.

| Skill | When it is mandatory |
|-------|----------------------|
| `context7` | Explicit library-documentation requests, or new, changed, or uncertain version-sensitive API behavior that lacks adequate evidence for the target dependency version. |
| `crafting-effective-readmes` | Whenever a `README.md` is created or updated. |
| `markdown` | Whenever any `.md` file is authored or edited (structure, fences, lint compliance). |
| `writing-clearly-and-concisely` | Whenever prose is written or edited in any `.md` (or commit/error messages). |

For API work, establish the target version from the selected repository's manifest, lockfile,
or installed dependency; use “latest” only when requested. Reuse supplied evidence, pinned
source/types, or versioned official documentation when it covers the symbol and behavior in
question. Use Context7 to fill a missing API fact, not to recheck an unchanged known idiom,
internal import, or pure Markdown edit.

Carry a short dependency/version, symbol/behavior, and source citation through existing
design, dispatch, and result context so implementers and reviewers can reuse it. Refresh
only when the relevant dependency version, API use, source revision, or assumptions change.
An explicit documentation request still fetches the requested evidence. If Context7 is
unavailable or its result does not establish the target version, report that gap, use an
available authoritative source, and never describe an unverified API as checked.

`config/skill-bundles.yml` routes explicit lookup requests via task text (`doc-code-docs`),
README work via `doc-readme`, and lint-bearing Markdown via `doc-markdown`. File paths and
imports alone cannot establish that an API lookup is needed; the role applying this policy
makes that decision.

## Skill Authoring

- Self-contained: all references/templates inside the skill directory
- No `../` paths outside the skill dir (except `../shared/` within this plugin, if added)
- Frontmatter required: name, description, version (semver)

## File Structure

```
makato-doc/
├── .claude-plugin/plugin.json
├── config/skill-bundles.yml
├── skills/
│   ├── context7/                      # Library documentation lookup via Context7 MCP
│   ├── crafting-effective-readmes/    # README authoring guide
│   ├── markdown/                      # Markdown authoring + linting
│   └── writing-clearly-and-concisely/ # Strunk-style prose editing
├── CLAUDE.md
├── AGENTS.md
├── CHANGELOG.md
└── README.md
```

## PR Checklist

- [ ] Serves documentation authoring, not code authoring or suite infrastructure
- [ ] Skills are self-contained (no `../` escapes)
- [ ] Skill frontmatter present (name, description, version-semver)
- [ ] `config/skill-bundles.yml` bundles keep plugin-prefixed names; wide globs carry `contains:`
- [ ] Documentation-skill triggers and API evidence handoffs match the policy above
