# Context7 Skill

## Purpose

Fetches **version-specific documentation** for external libraries and frameworks using the
Context7 API. Use it for explicit documentation requests or a missing API fact in new,
changed, or uncertain version-sensitive behavior.

Reuse adequate evidence for the target dependency version. Imports, unchanged known calls,
and pure documentation edits do not by themselves require live retrieval.

## Quick Start

### Using the Context7 Skill

Invoke via the makato-doc `context7` skill. See `SKILL.md` for full workflow,
decision trees, anti-patterns, and the MANDATORY trigger for `library-registry.md`.

**Example**:
```text
Use context7 to fetch documentation for Drizzle ORM: modular schemas with PostgreSQL
```

## Supported Libraries

See `library-registry.md` for the complete list of supported libraries including:
- **Database & ORM**: Drizzle, Prisma
- **Authentication**: Better Auth, NextAuth.js, Clerk
- **Frontend**: Next.js, React, TanStack Query/Router/Start
- **Infrastructure**: Cloudflare Workers, AWS Lambda, Vercel
- **UI**: Shadcn/ui, Radix UI, Tailwind CSS
- **State**: Zustand, Jotai
- **Validation**: Zod, React Hook Form
- **Testing**: Vitest, Playwright

## Workflow

```text
Explicit docs request or missing target-version API fact
    ↓
Check library-registry.md only for a listed library
    ↓
Resolve the library ID (or reuse a matching evidenced ID)
    ↓
Query the target version and symbol
    ↓
Return dependency/version, symbol/behavior, source citation, or an explicit gap
```

## Files

- **`SKILL.md`** - Context7 API documentation and usage
- **`library-registry.md`** - Supported libraries, aliases, and query patterns
- **`README.md`** - This file (overview and quick start)

## Adding New Libraries

To add a new library to the registry:

1. Edit `library-registry.md`
2. Add entry under appropriate category:
   ```markdown
   #### Library Name
   - **Aliases**: `alias1`, `alias2`, `package-name`
   - **Docs**: https://example.com/docs
   - **Context7**: `use context7 for library-name`
   - **Common topics**: topic1, topic2, topic3
   ```
3. (Optional) Add query optimization patterns

## Related

- **SKILL.md** — full workflow, anti-patterns, decision trees, recovery paths
- **library-registry.md** — pre-optimized query strings for 22 listed libraries
