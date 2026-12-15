# Dimension Deep-Dive Reference

Load only to resolve an unclear scoring criterion. Apply the entry point's rubric and
fixed weights; examples here illustrate evidence, not mandatory sections or structures.

## D1: Knowledge Delta

**Red flags** (judge their material share and relevance, not their mere presence):

- "What is [basic concept]" sections
- Step-by-step tutorials for standard operations
- Explaining how to use common libraries
- Generic best practices ("write clean code", "handle errors")
- Definitions of industry-standard terms

**Green flags** (high knowledge delta):

- Decision trees for non-obvious choices ("when X fails, try Y because Z")
- Trade-offs only an expert would know ("A is faster but B handles edge case C")
- Edge cases from real-world experience
- "NEVER do X because [non-obvious reason]"
- Domain-specific thinking frameworks

**Cross-skill duplication**: If a skill contains step-by-step mechanics for an external system (API
commands, auth flows, host detection), check whether another skill in the installation already owns
that domain. Duplicated mechanics are not expert knowledge — they are a copy of another skill's
knowledge, and they drift when the owning skill updates. Score as [R] Redundant.

**Evaluation questions**:

1. For each section, ask: "Does Claude already know this?"
2. "Is this explaining TO Claude or FOR Claude?"
3. "Does another skill already own these mechanics?"
4. Classify the collected evidence as Expert, Activation, or Redundant in one pass

---

## D2: Mindset + Appropriate Procedures

**Key distinction**:

| Type                       | Example                                               | Value                           |
| -------------------------- | ----------------------------------------------------- | ------------------------------- |
| Thinking patterns          | "Before designing, ask: What makes this memorable?"   | High — shapes decision-making   |
| Domain-specific procedures | "OOXML workflow: unpack → edit XML → validate → pack" | High — Claude may not know this |
| Generic procedures         | "Step 1: Open file, Step 2: Edit, Step 3: Save"       | Low — Claude already knows      |

**Valuable procedures** — non-obvious ordering, critical steps, proprietary workflows.

**Redundant procedures** — generic file ops, standard programming patterns, well-documented
libraries, or mechanics that another skill already owns (see Pattern 12: The Copy-Paste
Integration).

**Expert thinking patterns look like**:

```markdown
Before [action], ask yourself:

- **Purpose**: What problem does this solve? Who uses it?
- **Constraints**: What are the hidden requirements?
- **Differentiation**: What makes this solution memorable?
```

**The test**: Does the skill supply the judgment or procedure its task needs? A concise
rule can score as highly as a workflow. Require both only when the consumer needs both;
do not add a thinking framework merely to surround correct operations.

**Preference persistence**: When a skill collects user input, check whether the answer's lifetime
matches its storage:

| Scope   | Lifetime              | Storage                                        | Example                             |
| ------- | --------------------- | ---------------------------------------------- | ----------------------------------- |
| Session | Dies with the process | Conversation context                           | "Which file to analyze?"            |
| Project | Same within a repo    | `~/.claude/projects/<repo>/memory/`            | "Quick or Full scan for this repo?" |
| User    | Same everywhere       | `~/.config/claude-skills/<name>/settings.json` | "Preferred output format"           |

Reuse an established answer while its evidence is current. Do not re-ask it without a
contradiction or scope change; do not persist a transient approval as a standing preference.
Add storage only when an existing contract or a real cross-session need requires it.

---

## D3: Anti-Pattern Quality

Evaluate the material failure modes of this task and the controls that prevent them.
Inline controls count; an explicit NEVER list is not required.

**Expert anti-patterns** (specific + reason):

```markdown
NEVER use generic AI-generated aesthetics:

- Overused fonts (Inter, Roboto, Arial)
- Cliched colors (purple gradients on white)
- Default border-radius on everything
```

**Weak anti-patterns** (no value):

```markdown
Avoid mistakes. Be careful with edge cases. Don't write bad code.
```

**The test**: Would an expert say "yes, I learned this the hard way"? Or "this is obvious to
everyone"?

---

## D4: Specification Compliance

**Frontmatter requirements** come from the target repository and harness. In Makato:

- `name`: kebab-case matching the directory
- `description`: precise purpose and activation scope with useful trigger words
- `version`: semver

Do not require optional metadata or claim a loader rejects missing fields without evidence.

**Description activation flow**:

```text
User Request → Agent sees ALL descriptions → Decides which to activate
               (only descriptions, not bodies!)

If description doesn't match → Skill NEVER gets loaded
If description is vague → Skill might not trigger when it should
```

**Description must answer THREE questions**:

1. **WHAT**: What does this Skill do?
2. **WHEN**: In what situations should it be used?
3. **KEYWORDS**: What terms should trigger this Skill?

**Good description**:

```yaml
description: >-
  Create, edit, and analyze .docx files. Use when working with Word documents,
  tracked changes, or professional document formatting.
```

**Description quality checklist**:

- [ ] Lists specific capabilities (not just "helps with X")
- [ ] Includes explicit trigger scenarios ("Use when...", "When user asks for...")
- [ ] Contains searchable keywords (file extensions, domain terms, action verbs)
- [ ] Includes scenarios where this skill MUST be used

---

## D5: Progressive Disclosure

**Evidence routing**:

- Keep entry-point constraints needed on every path inline.
- Load operation-specific detail only when the selected operation needs that evidence.
- Skip references whose relevant contents are already current in the evidence pass.
- A self-contained utility can earn full points without references.
- Do not use a line limit, folder count, MANDATORY keyword, or exact skip phrase as a proxy
  for useful disclosure.

**Good trigger**:

```markdown
For tracked-change edits, read `references/ooxml.md` to preserve change IDs.
Skip it for plain-text extraction, which does not touch revision markup.
```

**Bad loading trigger** (just listed):

```markdown
## References

- docx-js.md - for creating documents
```

---

## D6: Freedom Calibration

**The freedom spectrum**:

| Task Type              | Freedom | Why                                                 |
| ---------------------- | ------- | --------------------------------------------------- |
| Creative/Design        | High    | Multiple valid approaches, differentiation is value |
| Code review            | Medium  | Principles exist but judgment required              |
| File format operations | Low     | One wrong byte corrupts file                        |

**The test**: Ask "if Agent makes a mistake, what's the consequence?"

- High consequence → Low freedom (exact scripts)
- Low consequence → High freedom (principles)

---

## D7: Pattern Recognition

**Patterns describe function, not a minimum section set or line count**:

| Pattern | Use When |
| ------- | -------- |
| Mindset | Judgment or compact decision rules |
| Navigation | Distinct operations needing different guidance |
| Philosophy | Creative principles and craft choices |
| Process | Ordered work with dependencies or state/approval gates |
| Tool | Precise operations on formats or targets |

---

## D8: Practical Usability

**Check for**:

- Inputs, scope, and output are sufficient for the actual consumer
- Branches and examples resolve real ambiguity rather than fill a checklist
- Relevant failure cases are handled, without invented fallbacks
- State transitions preserve approvals, HALTs, retry limits, logs, and return contracts
- Persistent state resolves to its intended repository/worktree scope even from a nested
  directory; do not assume working directories identify the repository
- Distinguish static usability evidence from a demonstrated runtime outcome

**Good usability** (decision tree + fallback):

```markdown
| Task           | Primary Tool | Fallback  | When to Use Fallback |
| -------------- | ------------ | --------- | -------------------- |
| Read text      | pdftotext    | PyMuPDF   | Need layout info     |
| Extract tables | camelot-py   | tabula-py | camelot fails        |

Common issues:

- Scanned PDF: pdftotext returns blank → Use OCR first
- Encrypted PDF: Permission error → Use PyMuPDF with password
```
