# makato-doc

Documentation-authoring skills for the makato suite — library reference lookup, README
crafting, markdown authoring/linting, and Strunk-style prose editing. Extracted from
`makato-core` so documentation concerns live in one plugin and can be applied as
cross-cutting obligations across the suite.

## When to use

1. `context7` — fetch requested library documentation, or fill a missing API fact for new,
   changed, or uncertain version-sensitive behavior. Reuse adequate target-version evidence.
2. `crafting-effective-readmes` — create, update, or review any `README.md`.
3. `markdown` — author and lint `.md` files (fences, tables, markdownlint compliance).
4. `writing-clearly-and-concisely` — tighten prose in docs, commit messages, and error text.

See [AGENTS.md](AGENTS.md) § *Documentation-skill obligations* for the evidence and handoff
policy. An import or an unchanged known library call does not trigger a lookup.

## Skills

| Skill | Description | Input | Output | Version |
|-------|-------------|-------|--------|---------|
| [`context7`](skills/context7/SKILL.md) | Retrieve version-specific library documentation for explicit requests or API facts not covered by existing evidence. | Library, target version, and specific API question; requires Context7 MCP server for retrieval. | Documentation snippets with version/symbol/source citations, or an explicit evidence gap. | 1.3.0 |
| [`crafting-effective-readmes`](skills/crafting-effective-readmes/SKILL.md) | Guide for creating, updating, or reviewing README files for any project type (OSS, internal, personal, config). Applies template selection, style guide, and section-checklist workflow. (interactive) | Path to existing README or `new`; project type is inferred or asked. Loads internal templates and style guide from skill directory. | Written or updated `README.md` file on disk. | 1.4.1 |
| [`markdown`](skills/markdown/SKILL.md) | Author and lint `.md` files, fix markdownlint errors, and set up markdown tooling. Runs prettier then markdownlint in fixed order; loads `lint-rules.md` reference for violation diagnosis. (interactive) | File or directory path to format/validate; requires prettier and markdownlint-cli to be installed. | Formatted `.md` files on disk with lint violations fixed; suppression annotations added where warranted. | 1.4.0 |
| [`writing-clearly-and-concisely`](skills/writing-clearly-and-concisely/SKILL.md) | Edit prose for clarity using Strunk's rules, avoiding common AI writing patterns (passive voice, sentence-length convergence, puffery). Covers commit messages, error messages, and documentation. (interactive) | Text inline or a file path to edit. Loads `elements-of-style/` sections on demand. | Edited prose returned inline or written to file via Edit tool. | 1.4.0 |

## Skill routing

`config/skill-bundles.yml` maps file paths and task intent to these skills for automatic injection:

| Bundle | Fires on | Injects |
|--------|----------|---------|
| `doc-code-docs` | explicit library-documentation requests in task text; no source-file or import trigger | `context7` |
| `doc-readme` | `README.md`, `plugins/*/README.md` | `crafting-effective-readmes`, `writing-clearly-and-concisely` |
| `doc-markdown` | `plugins/**/*.md` mentioning markdownlint / MD013 / MD040 | `markdown` |
| `doc-skills` | this plugin's own skill files | README, Markdown, and prose guidance; no automatic API lookup |

Roles inspect the actual API change and reuse evidence from the design, dispatch, or previous
result. New or changed version-sensitive behavior needs evidence for the selected repository's
pinned version; use Context7 when that evidence is missing. Pass the dependency/version,
symbol/behavior, and source citation to the next role, refreshing it when relevant inputs change.

## Dependencies

- Context7 MCP server (`plugin:context7`) — required by the `context7` skill. No MCP servers are
  bundled with makato-doc itself.

## Relationship to other plugins

| Direction | Plugin | What |
|-----------|--------|------|
| Produces for | `makato-build` | target-version API evidence when needed; `markdown` / `crafting-effective-readmes` / `writing-clearly-and-concisely` for doc tasks |
| Produces for | `makato-change` | same documentation obligations during change execution |
| Produces for | `makato-plan` | `context7` for library lookups; doc skills for artifact authoring |
| Sibling of | `makato-core` | core keeps suite infrastructure (`create-issue`, `makato-guide`, `map-codebase-context`) |
