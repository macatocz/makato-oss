# Skill Authoring Rules

## Directory Structure

Every skill lives in its own directory under `skills/`:

```text
skills/<skill-name>/
├── SKILL.md              # Main skill definition (required)
├── references/           # Read-only context files (optional)
└── templates/            # Output templates (optional)
```

## SKILL.md Structure

1. **YAML frontmatter** — `name`, description with activation scope, `version`
2. **Scope and contract** — inputs, boundaries, and the result a consumer needs
3. **Fitting form** — concise rules, a router, or an ordered/stateful workflow
4. **Point-of-use evidence** — references only when the chosen operation needs them

## Choose the Smallest Complete Form

- **Rules:** use for a bounded transformation or judgment. No invented numbered flow.
- **Router:** select an operation before loading its guidance or prerequisites.
- **Stateful workflow:** retain transitions, approvals, HALTs, permission boundaries,
  failure/resume behavior, retry limits, logs, R1, and artifact schemas where applicable.
- A concise utility and a stateful workflow can earn the same quality score. Neither
  benefits from unrelated phases, a philosophy section, or references it never needs.

## References, Templates, and User Input

- Add a reference only when it supplies missing evidence for a real operation. Name the
  load condition and the paths that skip it; reuse unchanged evidence across steps.
- Delete familiar basics rather than moving them to a reference for rubric credit.
- Add a template only for a consumed output shape or an otherwise ambiguous format.
- Use `AskUserQuestion` for known choices and approval gates. Keep exploratory questions
  free-form; never ask again for an answer already established by current evidence.
- Declare only the necessary tool permissions; an `allowed-tools` grant is not a badge.

## Versioning

- Bump `version` in frontmatter when behavior changes
- MAJOR: breaking change in output format or behavior
- MINOR: new capability or behavior change
- PATCH: wording fix, typo, reference update
- New skills always start at `"1.0.0"`

## Constraint Placement

- Place controls at the decision or operation they constrain, with the failure they prevent.
- A compact rule can carry its rationale inline; no heading named "Anti-patterns" is required.
- Preserve safety and machine contracts even when simplifying the surrounding prose.
- State scope boundaries near activation; do not repeat them in a closing checklist.
- Include upstream/downstream context only when it changes artifact loading or handoff.
- Do not impose a file length, step count, or fixed section inventory as a quality target.

## Testing

```bash
claude --plugin-dir ./plugins/<plugin-name>
```

Trigger the skill with one of the phrases embedded in its description to test.
