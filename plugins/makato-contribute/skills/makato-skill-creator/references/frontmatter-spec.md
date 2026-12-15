# SKILL.md Frontmatter Specification

## Required Fields

| Field | Type | Rules |
|-------|------|-------|
| `name` | string | Kebab-case, must match the skill directory name |
| `description` | string | What the skill does and when to use it. Include trigger words inline. Under 200 characters recommended. |
| `version` | string | Semver in quotes, e.g., `"1.0.0"` |

## Optional Fields

| Field | Type | Rules |
|-------|------|-------|
| `argument-hint` | string | Hint shown in autocomplete (e.g., `[issue-number]`) |
| `disable-model-invocation` | boolean | Prevent Claude from auto-invoking |
| `user-invocable` | boolean | Hide from `/` menu if false |
| `allowed-tools` | string or list | Only the tools and permission scopes the skill needs |
| `deprecated` | boolean | Mark skill as deprecated |
| `deprecated_since` | string | Version when deprecation started |

`compatibility`, `metadata`, and `argument-hint` describe real integration needs; they are
not universally required. Follow the target plugin's contract rather than inventing fields
to satisfy a judge. The suite validator requires `name`, `description`, and `version`.

## Format Example

```yaml
---
name: my-skill-name
description: One-line description with trigger words inline. Use when user wants to do X or says Y.
version: "1.0.0"
argument-hint: "[target]"
---
```

## Description Best Practices

The `description` field is how Claude decides when to load the skill. Follow Anthropic's pattern:

- State what the skill does and when it applies; embed useful trigger words naturally
- Put the key use case first
- Use a quoted string or a correctly indented YAML block scalar for multi-line content

## Validation Rules

- `name` must match regex: `^[a-z][a-z0-9-]*$`
- `name` must exactly match the directory name containing SKILL.md
- `version` must be valid semver (MAJOR.MINOR.PATCH) wrapped in quotes
- `description` should be concise and include trigger words inline
- Do not set `model:` — a skill runs on its session's model, chosen by the workflow-schema role (`skill_execution.role` → OMP `modelRoles`); a per-skill model would also switch models mid-session and discard the prompt cache. `tests/test_model_roles_config.py` rejects any `model:` or `modelRole:` key in SKILL.md frontmatter.

## Common Mistakes

- Unquoted `colon: space` in a plain scalar can break YAML — quote it or use a block scalar
- Using underscores in name: `my_skill` → INVALID (must be kebab-case)
- Missing or malformed semver — use a quoted string such as `"1.0.0"`
- Using a separate `triggers` field instead of activation criteria in the description
