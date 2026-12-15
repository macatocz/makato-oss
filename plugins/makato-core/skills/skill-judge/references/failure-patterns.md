# Common Failure Patterns

Consult a pattern when observed evidence leaves its cause or remedy unclear. These are
diagnostic examples, not mandatory tests or a section inventory for every skill.

## Pattern 1: The Tutorial

```text
Symptom: Explains what PDF is, how Python works, basic library usage
Root cause: Author assumes Skill should "teach" the model
Fix: Claude already knows this. Delete all basic explanations.
     Focus on expert decisions, trade-offs, and anti-patterns.
```

## Pattern 2: The Dump

```text
Symptom: Unrelated or repeated detail obscures the task and loads on paths that do not need it
Root cause: No operation-specific evidence routing
Fix: Keep shared constraints inline; load detail only for the operation needing it.
     Length alone is not the defect; preserve necessary state and safety contracts.
```

## Pattern 3: The Orphan References

```text
Symptom: References have no meaningful use condition, or all paths load every reference
Root cause: Files were split without deciding what evidence each operation needs
Fix: Name the operation/evidence gap that needs the reference and the paths that skip it.
     A self-contained skill needs no references; archive-only provenance may have its own trigger.
```

## Pattern 4: The Checkbox Procedure

```text
Symptom: Mechanical steps add no decision, required ordering, or validation
Root cause: A numbered workflow is being imposed on a bounded rule or utility
Fix: Use concise rules or routing where sufficient.
     Keep ordered procedures when state, dependencies, permissions, or output correctness need them.
```

## Pattern 5: The Vague Warning

```text
Symptom: "Be careful", "avoid errors", "consider edge cases"
Root cause: Author knows things can go wrong but hasn't articulated specifics
Fix: Specific NEVER list with concrete examples and non-obvious reasons
     "NEVER use X because [specific problem that takes experience to learn]"
```

## Pattern 6: The Invisible Skill

```text
Symptom: Great content but skill rarely gets activated
Root cause: Description is vague, missing keywords, or lacks trigger scenarios
Fix: Description must answer WHAT, WHEN, and include KEYWORDS
     "Use when..." + specific scenarios + searchable terms

Example fix:
BAD:  "Helps with document tasks"
GOOD: "Create, edit, and analyze .docx files. Use when working with
       Word documents, tracked changes, or professional document formatting."
```

## Pattern 7: The Wrong Location

```text
Symptom: "When to use this Skill" section in body, not in description
Root cause: Misunderstanding of three-layer loading
Fix: Move all triggering information to description field
     Body is only loaded AFTER triggering decision is made
```

## Pattern 8: The Over-Engineered

```text
Symptom: Auxiliary files or headings serve no consumer or operation
Root cause: Treating every skill as a large software project
Fix: Remove unused scaffolding, not approved plan records or required contracts.
     Do not create a replacement reference for content that can simply be deleted.
```

## Pattern 9: The Freedom Mismatch

```text
Symptom: Rigid scripts for creative tasks, vague guidance for fragile operations
Root cause: Not considering task fragility
Fix: High freedom for creative judgment; precise operations and gates for fragile work.
     Retain required parameters and state/approval contracts.
```

## Pattern 10: The Unstable Path

```text
Symptom: Skill derives file paths for persistent state using `pwd`
Check: If two sessions invoked this skill from different directories in
       the same repo, would they share the same state file?
Root cause: Project-scoped state is keyed to the working directory, not the repo
Fix: Use `git rev-parse --show-toplevel` instead of `pwd` for repo-stable paths
```

## Pattern 11: The Repeat Questioner

```text
Symptom: Re-asks an answer already established by current evidence
Check: Is there a contradiction, stale input, or evidenced scope change?
Root cause: Session questions, durable facts, and scoped approvals are conflated
Fix: Carry current facts forward; ask only about uncovered or changed decisions.
     Persist only what a real cross-session contract needs. Never turn a one-time approval
     into blanket permission for another action.
```

## Pattern 12: The Copy-Paste Integration

```text
Symptom: Skill contains step-by-step API commands, authentication flows, or
         host-detection logic for an external system that another skill already owns
Check: Does another skill in the same installation already own these mechanics?
       (e.g. a `github` skill owns GHE detection, a `jira` skill owns Jira API calls)
Root cause: Author embedded the full "how" instead of declaring the "what"
Fix: Trim to intent — state what data is needed and let the owning skill
     handle the mechanics. "Fetch the issue's summary and acceptance criteria"
     not "curl -H 'Authorization: Bearer $JIRA_PAT' https://..."
Signal: If a skill's instructions would break when the owning skill updates
        its API calls, authentication method, or host detection, the coupling
        is a drift risk — the copy will silently go stale.
```
