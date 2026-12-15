# Routing Registration — two independent paths

A **technical** skill (see the one-minute test in `skill-bundles-rules.md`) must be
registered on **both** routing paths, or a coder will only see it in narrow cases.
The paths are independent; a skill can match on either.

| Path | Config | Fires when | Reaches the coder for |
|------|--------|-----------|-----------------------|
| Glob bundle | `plugins/<plugin>/config/skill-bundles.yml` | a changed file matches a glob (+ optional `contains`) | work that **touches existing files** of that domain |
| Task-archetype | `plugins/makato-plan/config/task-skill-map.json` | a sub-task title matches an archetype key at decompose time | **green-field** work where the domain files don't exist yet |

Register both so the skill surfaces whether the coder edits existing code OR the
decomposer classifies a from-scratch task. Registering only one leaves a gap.

## Glob Bundle — Domain or Targeted Authoring

A domain skill must match the source files a user writes when that domain is in play.
A plugin's own `SKILL.md` files are not a substitute. Do not generate blanket
`<prefix>-skills` bundles or append every technical skill to prompt-authoring matches.

Add or extend a domain bundle:

```yaml
  - name: <prefix>-<domain>          # e.g. langgraph, database-orm, fastapi
    globs:
      - "**/*graph*.py"              # the user-code files this domain lives in
    contains:                        # REQUIRED when the glob is wide (0 literal segments)
      - "from langgraph"
    task_contains:                   # RECOMMENDED — mirrors the task-map trigger
      - "langgraph"
      - "StateGraph"
    skills:
      - <skill-name>
```

Decision:

- **User-authored source files** (library/framework/SDK patterns, file formats,
  lint/type/security fixes) → route to those domain files with useful precision filters.
- **A specific plugin-authoring operation** → optionally route only the guidance needed
  for that artifact, using a targeted authoring bundle. No per-plugin bundle is required.
- A narrow glob passes a mechanical precision gate; it does not justify unrelated
  skills or automatic fan-out across a plugin.

If a matching domain bundle already exists (e.g. `langgraph`, `database-orm`,
`fastapi`), append `<skill-name>` to its `skills:` list rather than creating a new
one. Never leave a wide glob (`**/*`, `**/*.py`) without a `contains` or
`task_contains` filter — the pre-commit gate rejects it.

## Task-archetype map — `task-skill-map.json`

Schema: `{ "<archetype>": ["<plugin>:<skill-id>", ...] }`. Keys are verb-first task
archetypes matched case-insensitively as substrings against sub-task titles by
`decompose`. Add the new skill to every archetype whose work would call for it, and
add a new archetype key if none fits:

```json
  "implement-langgraph-agent": ["makato-langgraph:langgraph-fundamentals", "makato-langgraph:langgraph-agent-patterns"],
  "<new-archetype>": ["<plugin>:<skill-name>"]
```

- Use the fully-qualified `<plugin>:<skill-id>` form — a bare id will not resolve.
- Prefer extending existing archetype keys over inventing near-duplicates.
- The file requires ≥ 200 entries; you are adding to it, never trimming it.

## Skip both paths for interactive/meta skills

If the one-minute test says the skill is interactive/meta (interview-first,
approval-gated, orchestrator, issue/PR/board manager), register on **neither** path
and state that decision in the Step 16 summary. Injecting such a skill into a
headless agent is pure noise.
