---
name: skill-judge
description: >-
  Use when reviewing or auditing a SKILL.md file, scoring skill quality, asking "is this a good
  skill?", improving skill design, or checking if a skill follows patterns. Triggers on: SKILL.md,
  skill review, skill audit, skill score, skill judge, evaluate skill. Do NOT use for general code
  review or security audits.
version: "2.9.0"
license: MIT
compatibility: "Claude Code; no additional tool dependencies"
argument-hint: "[path/to/SKILL.md or skill-name]"
allowed-tools: Read Bash Glob
hooks: ["skill review", "skill audit", "evaluate skill", "skill score", "skill judge", "is this a good skill", "improve skill", "fix skill", "rewrite skill", "skill quality", "skill check"]
metadata:
  Authors: makato
  version: "2.9.0"
  last_updated: "2026-12-15"
  mcp_server: none
---

# Skill Judge

Evaluate a skill against its purpose and the consuming repository's contract. This is
read-only and advisory: scores never block a PR or authorize changes to the target.

For every evaluable skill, produce all eight dimension scores (D1–D8, **120 points**),
the grade, and the canonical report. Do not ask for confirmation or edit the target.
If the file is missing or empty, emit `Cannot evaluate` with its resolved path, the
missing/empty condition, and the needed non-empty `SKILL.md`; no score or report body.

## Evidence Pass

Read the entry point once. In that pass, collect line evidence for scope, inputs,
outputs, constraints, state transitions, references, and failure behavior. Classify
sections as **[E] Expert**, **[A] Activation**, or **[R] Redundant**, then score every
dimension from those same observations. Count the classifications for the report's
E:A:R ratio; do not optimize a quota or penalize necessary activation and safety rules.

Choose the fitting form before scoring: concise rules, routing, or a stateful workflow.
These are equally valid. A small utility need not invent phases, decision trees,
references, or a philosophy section; a workflow must keep the controls its transitions
need. Length, section names, and number of tools/references earn no points.

Reopen input only when it changed, new evidence exposes a gap, or the user requests an
independent review. Do not reread for each dimension or automatically rescore until a
delta threshold is reached. A comparison uses one independent evidence pass per skill,
against the same absolute criteria; a requested re-evaluation reports changed evidence
and per-dimension deltas without anchoring to the old scores.

## Scoring Rubric

### D1: Knowledge Delta (20 points)

| Score | Evidence |
| ----- | -------- |
| 16–20 | Information changes relevant decisions; no material redundant teaching |
| 11–15 | Useful task/domain knowledge with minor repetition |
| 6–10 | Generic mechanics obscure the useful knowledge |
| 0–5 | Mostly familiar basics, with little task-specific value |

Keep non-obvious constraints and needed activation reminders. Delete generic tutorials;
moving them to references does not create knowledge delta. Do not assume knowledge is
expert because it sounds polished, or redundant without considering its consumer.

### D2: Mindset vs Mechanics (15 points)

| Score | Evidence |
| ----- | -------- |
| 12–15 | The rules, judgment, or procedure needed for the task are clear and non-obvious |
| 8–11 | Useful guidance with a material gap in a decision or operation |
| 4–7 | Procedures add little beyond familiar mechanics |
| 0–3 | Generic instructions do not guide the task |

Require order only when it matters. Use known-choice controls for choices and approvals;
free-form discovery is valid. Do not deduct for lacking both a framework and a workflow.

### D3: Anti-Pattern Quality (15 points)

| Score | Evidence |
| ----- | -------- |
| 12–15 | Material failure modes are prevented by specific controls with clear consequences |
| 8–11 | Relevant controls exist but some rationale or coverage is missing |
| 4–7 | Mostly vague warnings |
| 0–3 | Material hazards are left unaddressed |

Inline rules, safe operations, and concise failure explanations count. An explicit NEVER
list or separate anti-patterns heading is not required; do not invent hazards to fill one.

### D4: Specification Compliance (15 points)

Check YAML validity and the **actual target contract**. Makato requires `name`,
`description`, and semver `version`; the name must match the directory. The description
must distinguish what the skill does and when it applies. Optional metadata, compatibility,
tool permissions, or argument hints are not universal activation requirements.

- **14–15:** valid required fields and precise activation scope.
- **11–13:** a required field is missing or activation is weak.
- **6–10:** serious integration/activation mismatch.
- **0–5:** malformed YAML; no frontmatter or wrong `SKILL.md` case scores **0**.

Check tool permissions against actual operations, not a blanket grant. Flag
`disable-model-invocation: true` when it conflicts with promised automatic activation;
intentional manual-only activation is not a defect. Do not claim loader behavior without
evidence from that harness.

### D5: Progressive Disclosure (15 points)

| Score | Evidence |
| ----- | -------- |
| 14–15 | Only needed guidance loads; a self-contained utility needs no references |
| 11–13 | Useful separation with minor unnecessary loading |
| 6–10 | References have no actionable load condition or repeat the entry point |
| 0–5 | Unrelated material obscures the operation |

For each used reference, check the operation/evidence gap that triggers it and which paths
skip it. Exact words such as MANDATORY or "Do NOT Load" are not required. An archival plan
may be read only for design/provenance work; it need not load on ordinary execution.
Do not award credit for a directory or punish its absence.

### D6: Freedom Calibration (15 points)

**14–15:** judgment remains flexible, but fragile operations and state transitions are
precise. **11–13:** minor mismatch. **6–10:** some risky freedom or needless rigidity.
**0–5:** unsafe or obstructive calibration.

For stateful work, preserve approval scope, permissions, HALTs, resume/freshness checks,
retry limits, logs, and R1/artifact contracts. A shorter prompt that drops one is worse.
For a bounded utility, do not require a state machine that the task does not need.

### D7: Pattern Recognition (10 points)

Choose the closest existing report label by function, not length:

| Pattern | Fitting use |
| ------- | ----------- |
| Mindset | Judgment or compact decision rules |
| Navigation | Distinct operations with conditional guidance |
| Philosophy | Creative principles and craft choices |
| Process | Ordered work with dependencies or phase/state gates |
| Tool | Precise operations on a format or target |

**9–10:** form fits the purpose; **7–8:** minor unnecessary structure; **4–6:** partial
fit; **0–3:** form obstructs the task. Do not deduct for missing other patterns.

### D8: Practical Usability (15 points)

**14–15:** sufficient inputs, actionable guidance, correct output, and relevant failure
handling. **11–13:** common path works but a relevant edge case is missing. **6–10:**
material gaps. **0–5:** contradictory or unusable.

Trace a plausible consumer path and its meaningful failure case. Check examples only
where they resolve ambiguity; do not demand examples, fallbacks, or branches with no
task-specific purpose. Static prompt inspection does not prove runtime success or savings.

## Evidence Gaps and References

Load only the reference that answers an unresolved evaluation question:

| Reference | Load when | Skip when |
| --------- | --------- | --------- |
| `references/dimensions.md` | A dimension's criteria remain ambiguous or need domain calibration | The rubric and collected evidence suffice |
| `references/failure-patterns.md` | Observed content suggests a failure pattern whose cause or remedy is unclear | No such uncertainty remains |
| `references/evaluation-protocol.md` | A comparison, re-evaluation, or independent-review request needs protocol clarification | The evidence-pass rules above suffice |
| `references/quick-reference.md` | Producing the canonical scored report | Orientation or a `Cannot evaluate` result |

An unfamiliar domain is a confidence limit, not a reason to fabricate expertise: cap
D1/D2/D3 at 10 and flag “domain expertise required” for each. Keep the published weights
and total; do not silently reweight the score or infer domain facts from a rubric.

## Report and Stop

Total **D1+D2+D3+D4+D5+D6+D7+D8**. Grade **A 108–120; B 96–107; C 84–95;
D 72–83; F <72**. Preserve these dimensions, maxima, grade bands, and report fields.

Use `references/quick-reference.md` for the canonical Markdown report and checklist.
Cite collected line evidence for findings. Offer only justified improvements, not extra
sections to inflate a score. Report any unavailable evidence, then stop after the requested
assessment. A new review requires changed input, new evidence, or an explicit request.
