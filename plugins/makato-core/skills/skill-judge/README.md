# Skill Judge

Skill Judge gives authors an advisory, read-only assessment of a `SKILL.md`. It reports
all eight dimensions, a score out of 120, a grade, evidence, and useful improvements.
It never changes the target or blocks a PR.

## Usage

Ask “Evaluate the skill at `plugins/makato-core/skills/skill-judge/SKILL.md`”, or invoke
`/skill-judge` with the target path. Comparisons assess each skill independently;
requested re-evaluations report changed evidence and per-dimension deltas.

No extra dependencies are needed beyond the host's skill/file tools.

## What It Measures

| Dimension | Maximum | Focus |
| --------- | ------- | ----- |
| D1: Knowledge Delta | 20 | Useful information rather than familiar basics |
| D2: Mindset vs Mechanics | 15 | The rules, judgment, or ordering the task needs |
| D3: Anti-Pattern Quality | 15 | Controls for material failure modes |
| D4: Specification Compliance | 15 | Actual target fields, activation, and permissions |
| D5: Progressive Disclosure | 15 | Evidence loaded only on paths needing it |
| D6: Freedom Calibration | 15 | Flexible judgment, precise fragile operations |
| D7: Pattern Recognition | 10 | Form fits function |
| D8: Practical Usability | 15 | Sufficient inputs, outputs, and relevant failure handling |

Grades remain **A 108–120, B 96–107, C 84–95, D 72–83, F <72**.

A concise utility can earn the same score as a stateful workflow. The utility need not
invent steps, a philosophy section, a NEVER list, or reference files. The workflow must
retain its approvals, state transitions, HALTs, permission boundaries, retry limits,
logs, and return/artifact contracts. Neither length nor section count earns points.

## Evidence and Output

The judge collects evidence once and uses it across dimensions. It reopens input only
after relevant changes, new evidence, or an explicit independent-review request.
References answer specific evidence gaps, not a mandatory reading circuit.

The report keeps its Summary fields, Dimension Scores, Critical Issues, Top 3
Improvements, Detailed Analysis, and closing checklist. A missing or empty target
produces `Cannot evaluate` rather than a fabricated score.

- [Scoring rules and evidence routing](SKILL.md)
- [Canonical report template and calibration](references/quick-reference.md)
- [Dimension clarification](references/dimensions.md)
- [Failure-pattern diagnostics](references/failure-patterns.md)
- [Comparison and re-evaluation protocol](references/evaluation-protocol.md)

Scores from prompt inspection are not proof of runtime quality, cost, or token savings.
