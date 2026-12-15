# Skill Evaluation Quick Reference

Use this checklist for the target's actual scope; an inapplicable item does not lower
the score. Neither a reference directory nor a numbered workflow is required.

```text
SKILL EVALUATION QUICK CHECK

KNOWLEDGE: Guidance changes relevant decisions; familiar basics do not obscure it.
METHOD: Rules, routing, or workflow fit the task; no invented phases or framework.
CONTROLS: Material failure modes have specific safeguards and clear consequences.
SPECIFICATION: Required target fields parse; activation and permissions fit actual use.
DISCLOSURE: Only needed evidence loads; a self-contained utility needs no references.
FREEDOM: Judgment stays flexible; fragile operations and state gates stay precise.
PATTERN: Form fits its function, without a line-count or heading quota.
USABILITY: Inputs, output, and meaningful failures are clear for the actual consumer.
STATEFUL WORK: Preserve approvals, HALTs, permissions, retries, logs, and R1/artifact contracts.
EVIDENCE: Reuse the single evidence pass; distinguish static findings from runtime proof.
```

## Report Template

Write the report directly as markdown — do not wrap it in a code fence.

```markdown
# Skill Evaluation Report: [Skill Name]

## Summary

- **Total Score**: X/120 (X%)
- **Grade**: [A/B/C/D/F]
- **Pattern**: [Mindset/Navigation/Philosophy/Process/Tool]
- **Knowledge Ratio**: E:A:R = X:Y:Z
- **Verdict**: [One sentence assessment]

## Dimension Scores

| Dimension                    | Score | Max | Notes |
| ---------------------------- | ----- | --- | ----- |
| D1: Knowledge Delta          | X     | 20  |       |
| D2: Mindset vs Mechanics     | X     | 15  |       |
| D3: Anti-Pattern Quality     | X     | 15  |       |
| D4: Specification Compliance | X     | 15  |       |
| D5: Progressive Disclosure   | X     | 15  |       |
| D6: Freedom Calibration      | X     | 15  |       |
| D7: Pattern Recognition      | X     | 10  |       |
| D8: Practical Usability      | X     | 15  |       |

## Critical Issues

[Must-fix problems that significantly impact the Skill's effectiveness]

## Top 3 Improvements

1. [Highest impact improvement with specific guidance]
2. [Second priority improvement]
3. [Third priority improvement]

## Detailed Analysis

[For each dimension scoring below 80%:
- What's missing or problematic
- Specific examples from the Skill
- Concrete suggestions for improvement]
```

Include the Quick Reference checklist (above) at the end of the report. Copy the checklist
block verbatim — it already has its own ` ```text ` fence; do NOT wrap it in another code fence.

Keep the Summary fields, D1–D8 rows, maxima, grade bands, and section headings stable.
Cite line evidence in Notes/findings. Under “Top 3 Improvements”, include at most three
justified changes; write “None identified” rather than inventing work. Explain scores
below 80% of that dimension's maximum (including D7's 10-point maximum).

---

## Calibration Benchmarks

Apply the same maxima to both forms; these are calibration cases, not measured outcomes:

| Form | Full-credit evidence | Wrong deduction |
| ---- | -------------------- | --------------- |
| Concise read-only utility | Clear input/scope, exact result, relevant exclusions and failure behavior | No phases, philosophy, separate NEVER list, or references |
| Stateful approval workflow | Correct transitions, scoped approval, resume invalidation, bounded repair, logs and consumed outputs | Necessary state controls make it longer than a utility |

Do not add scaffolding to the utility or remove workflow gates to make their lengths match.

## The Meta-Question

> **"Would an expert say: 'Yes, this captures knowledge that took me years to learn'?"**

If yes → genuine value. If no → it's compressing what Claude already knows.
