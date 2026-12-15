# Question Planner

Use this reference when an identified material risk needs another questioning angle.
Choose only the lens that can expose missing evidence; there is no rotation schedule,
required opening sequence, or question count. Skip lenses whose evidence is already clear.

---

## The Four Lenses

### User Lens

Probes user-observable outcomes, personas, and friction points. Use when the artifact
makes claims about what users experience, who benefits, or how users will behave.

**Example question prompts:**
- Who is the primary actor performing this action, and what do they want to achieve?
- What does a frustrated user encounter when the happy path is not available?
- Which persona bears the most friction from this design, and is that friction justified?
- What does the user see immediately after the key action completes?
- Where does this feature sit in the user's journey — is it a first-time or repeat interaction?

---

### Tech Lens

Probes technical feasibility, dependencies, and architectural risk in design/spec work.
In PRD/brainstorm work, ask only about user-visible consequences; park implementation
choices for architecture even when a technical lens suggested the concern.

**Example question prompts:**
- What external systems or services does this depend on, and what happens if they are unavailable?
- Where does state live, and who is authoritative when two systems disagree?
- What is the failure mode when the primary path times out or returns an error?
- Is there a precedent in the codebase for this pattern, or does this introduce a new abstraction?
- What is the expected scale (requests/day, data volume, concurrency) and does the design support it?

---

### Risk Lens

Probes assumptions, unknowns, edge cases, and rollback scenarios. Use when the artifact
makes implicit assumptions about system state, user behavior, or external conditions.

**Example question prompts:**
- What is the worst-case scenario if this feature ships with a subtle defect?
- What assumption in this design has the highest probability of being wrong?
- How do we roll back if this change causes degraded behavior in production?
- What security or privacy implications follow from the data flows described here?
- Which edge case is most likely to be discovered only after launch?

---

### Business Lens

Probes value delivery, success metrics, scope boundaries, and stakeholder alignment.
Use when the artifact makes claims about business outcomes, prioritization, or ROI.

**Example question prompts:**
- What measurable outcome confirms this feature delivered its intended value?
- Who outside the immediate team needs to approve or be informed about this decision?
- What scope is explicitly out of bounds, and why was it deferred?
- How does this feature interact with existing pricing, licensing, or contractual constraints?
- What does "done" mean to the product owner in a sprint demo — what do they click and what do they see?

---

## Selecting a Useful Lens

| Unresolved evidence | Useful lens |
| ------------------- | ----------- |
| Actor, outcome, or friction contradicts another artifact | User |
| Service boundary, integration, or feasibility is unsupported in a design/spec | Tech |
| An assumption could cause material harm or block a downstream commitment | Risk |
| Value, scope, success criteria, or stakeholder authority is unclear | Business |

Use one concrete scenario and one recommended answer per Q#. Continue on a dependent
question only if it can change that decision. Once the material risk is decided (D#)
or explicitly parked (Q#, `[T]` for a deferral), choose the next unresolved risk.
Stop when none remains; broad coverage does not require asking every example above.
