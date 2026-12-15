---
name: context7
description: >-
  Retrieve version-specific library, framework, SDK, or API documentation via
  the Context7 MCP server. Use for explicit documentation requests or when new,
  changed, or uncertain version-sensitive behavior lacks adequate evidence for
  the target dependency version. Do not fetch solely for imports, unchanged
  known calls, or pure doc edits. Triggers: "library docs", "API reference",
  "how do I use X", "latest version", "check docs for", "current syntax",
  "framework docs", "SDK reference".
version: "1.3.0"
metadata:
  Authors: makato-doc contributors
  last_updated: "2026-12-15"
argument-hint: "<library-name> <topic>"
mcp_server: plugin:context7:context7
allowed-tools:
  - mcp__plugin_general_context7__resolve-library-id
  - mcp__plugin_general_context7__query-docs
---

# Context7

## Overview

Context7 fills missing library API facts. It is not a prerequisite for every code edit.

## Evidence routing

- **Explicit documentation request:** fetch the requested evidence, including “latest”
  only when asked. Do not substitute recollection for the requested lookup.
- **Implementation or review:** identify the selected repository's target dependency
  version from its manifest, lockfile, or installed package. For new, changed, or uncertain
  version-sensitive behavior, first use evidence already in the design/dispatch/result,
  pinned source or type declarations, or versioned official documentation.
- **Adequate evidence exists:** reuse it; do not fetch again for an unchanged known idiom,
  an internal import, or a pure Markdown edit. An import alone is not an API question.
- **A relevant fact is missing:** query Context7 for that version, symbol, and behavior.
  Do not silently substitute current/latest docs for the pinned version.

Return the dependency/version, symbol or behavior, and a source citation (URL/section or
repository path/revision). Carry these through existing handoff context; no separate cache
is needed. Recheck when the relevant version, API use, cited source revision, or assumptions
change. Reviewer access to the same adequate evidence does not require a second lookup.

If the MCP tools are unavailable, say so and use an available authoritative source. If no
source establishes the needed fact, report the version/symbol uncertainty; do not invent
tool results or claim the API was verified. Preserve the caller's existing blocker and
return contract when the unresolved fact prevents a correct implementation.

## Workflow

### Step 1 — Check library-registry.md (MANDATORY for listed libraries)

**MANDATORY TRIGGER**: When the target library matches any entry in
`library-registry.md` — Drizzle ORM, Prisma, Better Auth, NextAuth.js, Clerk,
Next.js, React, TanStack Query/Router/Start, Cloudflare Workers, AWS Lambda,
Vercel, Shadcn/ui, Radix UI, Tailwind CSS, Zustand, Jotai, Zod, React Hook
Form, Vitest, or Playwright — **load `library-registry.md` before calling
`query-docs`** and substitute the pre-optimized query string for the matching
user intent. Do NOT construct a freeform query for these libraries; the
pre-optimized strings encode which term combinations surface version-specific,
actionable snippets vs generic overview prose.

**Do NOT load `library-registry.md`** when the target library is not in the
list above; the file covers only its documented libraries and provides no
benefit for others.

**Do NOT load `navigation.md` or `README.md`** — those are human orientation
aids, not agent decision aids. `navigation.md` duplicates the structure summary
already in SKILL.md; loading it wastes context budget with no additional signal.

### Step 2 — Resolve the Library ID

Call `resolve-library-id` with the library name and the target-version API question.
Reuse a previously resolved ID only when its library and version still match.

```text
resolve-library-id(libraryName="react", query="<target version> useState hook")
```

**Selection decision tree** (apply in order — stop at first decisive criterion):

1. **Name match** — exact or canonical alias wins, regardless of reputation
2. **Source reputation** — High > Medium > Low > Unknown when names tie
3. **Benchmark score** — higher = better curated index when reputation ties
4. **Code snippet count** — higher = more actionable when all else ties

If no result matches the library name after one retry with an alternate alias
(e.g., `"@tanstack/react-query"` instead of `"tanstack query"`), use the recovery path
below; do not treat an unrelated library's documentation as evidence.

### Step 3 — Fetch Documentation

Call `query-docs` with the resolved library ID and a query built from
`+`-joined specific terms:

```text
query-docs(libraryId="<resolved ID>", query="<target version>+App+Router+layouts+pages")
```

**Query construction rule**: The Context7 index is term-frequency ranked, not
semantic. `+`-joined nouns outperform natural-language sentences because stop
words ("how", "do", "I", "with") dilute term weight without adding signal.

**Good**: `"Drizzle+adapter+PostgreSQL+schema+generation+configuration"`
**Poor**: `"how do I set up Drizzle adapter with PostgreSQL"`

## Result Quality Evaluation

Assess quality before using the returned content:

| Signal | Good — use directly | Poor — retry or fall back |
|--------|---------------------|--------------------------|
| Version tag in snippets | Matches target version | Mixed versions or version absent |
| Code compiles standalone | Yes with stated imports | Missing imports or deprecated API called |
| Snippet density | Multiple code examples | Long prose, few or no examples |
| Topic match | Directly answers query | Adjacent or overview-level topic |

**On poor result**: Narrow the query (add version string or specific method
name) and retry `query-docs` once. If still poor, use pinned source/types or versioned
official docs and report any remaining gap.

## Recovery Paths

**resolve-library-id returns no good name match**
→ Retry with an alternate alias from `library-registry.md` if the library is listed
→ If still no match: use another authoritative source; report any unresolved version/symbol

**query-docs returns off-topic or empty results**
1. Verify library ID begins with `/` — a truncated ID returns empty silently
2. Simplify to the specific version and symbol; keep the target version in scope
3. Retry once; if still off-topic, use another authoritative source and disclose the gap

**Resolved ID looks unfamiliar**
→ Trust the tool — IDs are canonical slugs from the Context7 indexing pipeline
→ Do not substitute a guessed path; the tool output is authoritative

## Anti-Patterns

**NEVER guess a library ID or accept the wrong version**
WHY: A plausible slug can return unrelated or latest-only docs. Resolve the ID when it is
not already evidenced for the same library/version, then verify the result covers the
target API. A resolved ID alone does not establish version compatibility.

**NEVER call `query-docs` more than 3 times per question**
WHY: Each call draws from the same indexed corpus. After 3 calls you exhaust the
high-ranking documents; result sets begin to overlap and the 4th call's marginal
document is typically less relevant. Spend the
budget on improving the query string, not increasing call count.

**NEVER write a natural-language sentence as the `query-docs` query**
WHY: The Context7 index is term-frequency ranked. A sentence like "how do I set up
authentication with the Drizzle adapter" dilutes signal with stop-words. The same
information encoded as `"Drizzle+adapter+PostgreSQL+schema+generation+configuration"`
surfaces version-specific setup snippets instead of introduction prose.

**NEVER skip Step 1 (library-registry.md) for listed libraries**
WHY: The query patterns in `library-registry.md` encode lessons from real retrieval
failures — the exact term combinations that surface actionable snippets rather than
generic overviews. Bypassing them means rediscovering those failures within the 3-call
budget, often leaving the user with low-quality docs or a wasted call allowance.

**NEVER use this skill for non-library topics**
WHY: The Context7 index is a library-documentation corpus. Queries about business
logic, architecture patterns, or code review return random documentation fragments
that happen to contain matching terms — they carry no authority on those topics and
will actively mislead. Use this skill only for library/framework/SDK/API lookups.

## Examples

**React useState:** resolve `react` → query `/websites/react_dev_reference`
for `useState+hook+functional+component+TypeScript`

**Next.js App Router:** resolve `Next.js` → load library-registry.md App Router
pattern → query `/vercel/next.js` for `App+Router+file+conventions+layouts+pages+routing`

**Drizzle ORM migrations:** resolve `drizzle-orm` → load library-registry.md
Drizzle migrations pattern → query `/drizzle-team/drizzle-orm` for
`drizzle-kit+migrations+generate+push+PostgreSQL`

**TanStack Query prefetch:** resolve `@tanstack/react-query` → load
library-registry.md TanStack Query prefetching pattern → query for
`prefetchQuery+Server+Components+hydration+Next.js`

## Reference File

**`library-registry.md`** — pre-optimized `+`-joined query strings and aliases for 22
listed libraries, organized by category (Database, Auth, Frontend, Infrastructure, UI,
State, Validation, Testing). MANDATORY when target library is listed (Step 1).
Covers: Drizzle, Prisma, Better Auth, NextAuth.js, Clerk, Next.js, React,
TanStack Query/Router/Start, Cloudflare Workers, AWS Lambda, Vercel, Shadcn/ui,
Radix UI, Tailwind CSS, Zustand, Jotai, Zod, React Hook Form, Vitest, Playwright.
