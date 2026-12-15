---
name: makato-skill-creator
description: "Create a complete skill in an existing makato plugin: choose fitting rules, routing, or workflow; review the plan; build after approval and validate suite conventions. Keywords: create skill, new skill, add skill to plugin, write a skill"
version: "1.4.0"
allowed-tools: Read Write Glob Bash(./scripts/*) Bash(./plugins/*/pre-commit/*) Bash(python3 *) Bash(cp *) Bash(open *) Bash(xdg-open *)
---
# makato-skill-creator

## When to Use

Use when a contributor wants to add a working skill to an existing makato plugin.
Produce the smallest complete form that serves its purpose: rules, a router, or a
stateful workflow. References and templates are optional, not evidence of quality.

## Workflow

This skill follows **Plan → Present → Build**. Temporary plan/review files may be created
in Present; no skill or plugin files are created or changed until the user explicitly
approves the plan. Missing approval in a headless run returns to the coordinator;
silence, empty feedback, or a failed browser launch is not approval.

---

### Phase 1: Plan

#### Step 1: Identify Target Plugin

If the request already names a plugin, validate it without asking again. Otherwise use
`AskUserQuestion` with selectable options enumerated from
`plugins/*/.claude-plugin/plugin.json`. If no plugins are found, warn and ask for the target.

Validate:

1. The plugin exists: check `plugins/<name>/.claude-plugin/plugin.json`
2. Read the plugin's `plugin.json` to get: name, description (goal statement), existing skills
3. Read the plugin's `AGENTS.md` to understand what belongs and the decision test

If the plugin doesn't exist, suggest using `makato-plugin-creator` first.

#### Step 2: Define the Skill's Purpose

Ask the user:

1. **What should this skill accomplish?** (the transformation or outcome)
2. **What inputs does it need from the user?** (questions to ask, files to read, context needed)
3. **What outputs does it produce?** (files, artifacts, decisions, suggestions)
4. **What is the skill name?** (kebab-case, e.g., `review-spec`, `generate-tests`)

Validate the skill name:

- Load @references/naming-conventions.md
- Must match pattern: `^[a-z][a-z0-9-]*$`
- Must not already exist in the plugin's `skills/` directory

#### Step 3: Goal Alignment Check

Load @references/decision-test-pattern.md

Apply the decision test:

- Read the parent plugin's goal statement from `plugin.json` description field
- Ask: **"Does this skill demonstrably serve the goal: '`<goal>`'?"**
- If clearly aligned → proceed
- If unclear → discuss with the user, explain which plugin might be more appropriate
- If misaligned → recommend a different plugin or suggest creating a new one

#### Step 4: Choose the Skill's Form

Load @references/skill-authoring-rules.md while designing the skill; reuse it during Build
unless the rules change.

| Need | Fitting form | Include |
| ---- | ------------ | ------- |
| A bounded transformation or judgment | Concise rules | Inputs, decision constraints, output, meaningful failure cases |
| Distinct operations needing different guidance | Router | Selection conditions and point-of-use references |
| Ordered actions with state or side effects | Stateful workflow | Transitions, validation, approvals, failure/resume behavior, output contracts |

Use numbered steps only where order matters. Do not invent phases, a thinking framework,
references, templates, or a trailing warning list to satisfy a scoring rubric. Preserve
real permission boundaries, HALTs, R1/logging/artifact contracts, and retry limits.

#### Step 5: Plan References and Templates

Create a reference only for information that changes a decision or operation and can be
skipped on another real execution path. For each, state the evidence gap that triggers a
read and when not to read it; reuse current evidence instead of reading it again.
Delete generic explanations rather than relocating them to make the entry look smaller.

Create a template only when a consumer needs a stable output shape or an example resolves
an otherwise ambiguous format. List its variable fields using the template's syntax.

Load @references/self-containment-rules.md to verify all planned files will be local to the skill directory.

---

### Phase 2: Present (Interactive HTML Review)

#### Step 6: Generate HTML Plan

Create an interactive HTML plan file at `/tmp/makato-skill-plan-<skill-name>.html`.

Use @references/plan-template.html as the structural template. Fill in the following sections:

1. **Goal Alignment** (first section, prominent):

   - Parent plugin name and goal statement
   - How this skill serves the plugin's goal
   - Where this skill fits in the plugin's existing skill workflow
2. **Skill Identity**:

   - Name, description (with trigger words embedded), version
   - Complete frontmatter preview
3. **Rules, Routing, or Workflow**:

   - Chosen form and why it fits the task
   - The complete rules or routing conditions; ordered transitions only where needed
   - Required approvals, state, failure behavior, and output contracts
4. **Reference Files Planned** (or explicitly none):

   - Filename, purpose, evidence-based load trigger, and paths that skip it
5. **Template Files Planned** (if any):

   - Filename, purpose, placeholder fields
6. **File Tree**:

   - Visual directory structure of what will be created
7. **Routing Registration** (both paths):

   - Whether the skill is **technical/routable** (register) or **interactive/meta**
     (skip) — state the verdict and the one-minute-test reasoning
   - If registering: (a) which `config/skill-bundles.yml` bundle gains the skill and
     whether it targets domain source or a narrowly scoped authoring operation — plus
     its glob/`contains`/`task_contains` predicates; and (b) which `task-skill-map.json`
     archetype key(s) gain the `<plugin>:<skill-name>` entry
   - If skipping: say so explicitly for BOTH paths, so the reviewer knows it was a
     decision
8. **Validation Checks**:

   - List of scripts that will run (including `validate-skill-bundles.sh`)
   - What each checks for

Each section includes a comment textarea for the user to annotate.
A "Copy Feedback" button at the bottom aggregates all non-empty comments into structured text.

#### Step 7: Open and Collect Feedback

Automatically open the HTML file in the browser:

- macOS: `open /tmp/makato-skill-plan-<skill-name>.html`
- Linux: `xdg-open /tmp/makato-skill-plan-<skill-name>.html`

**Headless / CI fallback:** If the `open`/`xdg-open` command exits non-zero or the
environment variable `CI` is set, skip the browser launch and instead print the plan
as a structured Markdown summary to stdout:

```markdown
## Skill Plan: <skill-name>
### Goal Alignment
<...>
### Rules, Routing, or Workflow
<chosen form and its rules, routes, or ordered transitions>
### Files to be created
- SKILL.md
- references/<file>.md (purpose)
...
### Routing Registration
<interactive/meta — skipped | domain bundle + archetype keys>
```

Inform the user:

> "Browser launch unavailable (headless environment). Plan summary printed above. Reply
> with any change requests or say 'approved' to proceed to build."

#### Step 8: Iterate on Feedback

When the user pastes feedback:

1. Parse the structured comments (section → feedback mapping)
2. Address each piece of feedback
3. Regenerate the HTML plan with changes
4. Re-open in browser
5. Repeat until the user says they approve (e.g., "looks good", "approved", "build it")

---

### Phase 3: Build

Only proceed after explicit user approval.

#### Step 9: Create SKILL.md

Load @references/frontmatter-spec.md for field requirements. Reuse the authoring rules
read during Plan; reopen only if they changed or a requirement is still unclear.

Write the approved skill with:

- Valid YAML frontmatter (`name`, description with activation scope, `version`)
- Clear inputs, scope boundaries, and completion/output contract
- The fitting rules, router, or stateful workflow selected in Step 4
- Reference reads triggered by missing evidence at the point of use, not by a quota
- Risk controls where they apply, with the consequence they prevent

Declare `allowed-tools` only for tools the skill needs and with appropriate permissions;
do not broaden grants to improve a score. Use `AskUserQuestion` for known choices and
approval gates; keep discovery interviews and open-ended context free-form.
Neither numbered steps nor an explicit NEVER list is required for quality.

Place at: `plugins/<plugin>/skills/<skill-name>/SKILL.md`

#### Step 10: Create Reference Files

For each planned reference:

- Write the file to `plugins/<plugin>/skills/<skill-name>/references/<filename>.md`
- Keep the content self-contained and focused on the evidence gap named in the plan
- Do not split files solely to meet a line-count target

#### Step 11: Create Template Files (if any)

For each planned template:

- Write the file to `plugins/<plugin>/skills/<skill-name>/templates/<filename>`
- Use `<placeholder-name>` syntax for variable parts

#### Step 12: Register the Skill on Both Routing Paths (technical skills only)

A technical skill reaches a coder agent through **two independent routing paths**,
and a skill must be registered on **both** or it is only surfaced in narrow cases:

- **Glob bundle** (`plugins/<plugin>/config/skill-bundles.yml`) — its only consumer
  is `inject-skills`, which prepends the skill into a **programmatically-dispatched
  sub-agent's** system prompt when that agent touches files matching a glob (or a
  task matches `task_contains`). Fires for work that **touches existing files**.
- **Task-archetype map** (`plugins/makato-plan/config/task-skill-map.json`) — read
  by `decompose`, which emits `recommended_skills[]` per sub-task when the sub-task
  title matches an archetype key. Fires for **green-field** work where the domain
  files do not exist yet.

Only a **technical / routable** skill belongs on either path. An **interactive /
meta** skill (one a human invokes directly) must NOT be registered on either —
injecting it into a headless agent is pure noise.

**Decision gate — apply the one-minute test BEFORE loading references:**

1. **Could a headless coder agent, already mid-task, act on this skill's content
   with no human present?** If NO → the skill is interactive/meta. **Skip
   registration on both paths** (do not create or modify `skill-bundles.yml` or
   `task-skill-map.json`); note in the Step 16 summary that the skill was
   intentionally not registered, and why.

   **Do NOT load @references/skill-bundles-rules.md or
   @references/routing-registration.md** when the skill is interactive/meta.
   Loading them anyway burns context budget on irrelevant schema details and — more
   dangerously — raises the risk that Claude hallucinates a registration entry that
   must not exist, which the pre-commit gate will then block at commit time.
2. **Can you write a glob or `task_contains` predicate that fires only when this
   skill's domain is actually in play?** If NO → do not register (a skill that
   would only match a wide `**/*`-style glob with no precision filter is rejected
   by the pre-commit gate anyway).

Register **only if both answers are YES.**

**MANDATORY — only if registering:** Load @references/skill-bundles-rules.md for
the bundle schema, naming convention, and the wide-glob precision-filter gate.
Load @references/routing-registration.md for the two-path model, the
domain-vs-authoring distinction, and the task-map schema. Quick signals:

- **Technical (register):** dispatched/invoked by another skill or agent; documents
  library/framework/SDK construction patterns; fixes/verifies/optimizes a concrete
  artifact; runs in AUTONOMOUS-MODE / headless-safe; value scales with a file-type
  match. Examples: `langgraph-*`, `manage-postgres`, `build-fix-types`, `build-verify`.
- **Interactive (skip):** first step is an interview/question; presents for approval
  or waits for human sign-off; is an entry-point/orchestrator/phase coordinator;
  produces a planning artifact for human review; manages GitHub issues/PRs/boards as
  its primary action. Examples: `brainstorming`, `stress-test-artifact`, `makato-skill-creator`,
  `sync-from-upstream`, `to-issues`, `loop`.

**If the skill is technical, perform BOTH registrations (12a glob + 12b task-map):**

##### Step 12a: Glob bundle — route on the files the skill's domain actually lives in

Route to the files where the skill supplies needed domain knowledge. Editing a
plugin's `SKILL.md` is not a request to inject every skill in that plugin.

1. **Choose the real target** (see @references/routing-registration.md):
   - Skill acts on **user-authored source files** (library/framework/SDK pattern,
     file-format handler, lint/type/security fixer) → add or extend a **domain bundle**
     matching those files, with precision predicates where needed.
   - Skill supplies useful guidance for **authoring a specific plugin artifact** →
     an authoring bundle is optional. Target that operation narrowly and select only
     skills useful there; do not seed a per-plugin list of all technical skills.
   - Do not add a blanket `<prefix>-skills` bundle just because the plugin exists.

2. **Check for an existing registry** at `plugins/<plugin>/config/skill-bundles.yml`.

3. **If a matching domain bundle already exists** (e.g. `langgraph`, `database-orm`,
   `fastapi`) — append `<skill-name>` to its `skills:` list. Do not create a
   near-duplicate bundle.

4. **If no matching bundle exists** — add one. For a domain bundle, write a glob over
   the user-code files plus a `contains:` (and, recommended, `task_contains:` that
   mirrors the Step 12b archetype triggers). An optional authoring bundle must target
   a concrete operation, not every skill document in the plugin.

5. **If the file does NOT exist** — create it from @templates/skill-bundles.yml,
   substituting `<plugin>`, `<prefix>`, and seeding the appropriate bundle. (Do not
   blanket-seed interactive skills; apply the same decision gate to each existing
   skill you add.)

6. **Never add a `default` bundle** — `makato-build` owns the single suite-wide
   `default`. A per-plugin registry contains only that plugin's non-default bundles.

7. **Bundle names are globally unique** across the merged registry — a collision
   raises HALT-006. Always prefix any bundle you add with the plugin's short name
   (`<prefix>` = plugin name without `makato-`).

##### Step 12b: Task-archetype map — route on green-field task titles

Register the same technical skill in `plugins/makato-plan/config/task-skill-map.json`
so `decompose` recommends it for from-scratch tasks (where no domain files exist yet
for the Step 12a glob to match).

1. Open `plugins/makato-plan/config/task-skill-map.json`. Its schema is
   `{ "<archetype>": ["<plugin>:<skill-id>", ...] }`.
2. Add `<plugin>:<skill-name>` (fully-qualified — a bare id will not resolve) to
   every existing archetype key whose work would call for the skill.
3. If no existing archetype fits, add a new verb-first archetype key
   (e.g. `"implement-<domain>-<thing>"`) mapping to the skill.
4. Prefer extending existing keys over inventing near-duplicates. Never trim the
   file — it requires ≥ 200 entries and you are only adding.

#### Step 13: Update Parent Plugin Files

1. Add entry to `plugins/<plugin>/CHANGELOG.md`:

   ```markdown
   ### Added
   - `<skill-name>` skill (<one-line description>)
   ```
2. Update the skills table in `plugins/<plugin>/README.md` if one exists.

**Do NOT modify `plugin.json`** — skills are auto-loaded from the directory structure.

#### Step 14: Validate

Run validation scripts:
```bash
./scripts/check-skill-frontmatter.sh plugins/<plugin>/skills/<skill-name>
./scripts/check-self-contained.sh plugins/<plugin>/skills/<skill-name>
./scripts/check-naming.sh
```

Then validate the bundle registry you touched in Step 12a (the pre-commit gate that
also runs at commit time):
```bash
./plugins/makato-langgraph/pre-commit/validate-skill-bundles.sh plugins/<plugin>/config/skill-bundles.yml
```

If you edited `task-skill-map.json` in Step 12b, verify it still parses and that the
new entry uses the fully-qualified `<plugin>:<skill-id>` form:
```bash
python3 -c "import json; d=json.load(open('plugins/makato-plan/config/task-skill-map.json')); assert any('<plugin>:<skill-name>' in v for v in d.values() if isinstance(v,list)), 'skill not found in any archetype'; print('task-skill-map OK:', len(d)-1, 'archetypes')"
```

If any check fails:

1. Report the specific error
2. Fix the issue
3. Re-run the failing check
4. Repeat until all pass

#### Step 15: Persist Skill Plan

Copy the final approved HTML plan into the new skill's references:

```bash
cp /tmp/makato-skill-plan-<skill-name>.html plugins/<plugin>/skills/<skill-name>/references/skill-plan.html
```

This preserves the design rationale, workflow decisions, and feedback iterations for future reference when modifying the skill.

This is an archival design record, not a mandatory runtime read. In the generated skill,
name its load trigger: consult `references/skill-plan.html` only when changing the approved
design or resolving its provenance; skip it for ordinary execution.

**Post-build validation checklist item — MANDATORY:**

After build, confirm `references/skill-plan.html` exists in the new skill directory:

```bash
test -f plugins/<plugin>/skills/<skill-name>/references/skill-plan.html \
  && echo "skill-plan.html: OK" \
  || echo "ERROR: skill-plan.html missing — Step 15 copy did not complete"
```

If the file is absent, re-run the `cp` command above before proceeding to Step 16. This is a deliberate divergence from upstream (see `sync-from-upstream/references/deliberate-divergences.md` — makato preserves the skill plan artifact; upstream omits it).

---

## Anti-patterns

These are the non-obvious failure modes practitioners discover by breaking things. Each
NEVER has an explicit WHY — the consequence that justifies the rule.

**NEVER register an interactive/meta skill on either routing path**
because `inject-skills` prepends it into every headless coder agent that touches the
matching files. The agent then reads a Phase-1 interview script mid-task and either
stalls waiting for human input or silently ignores the skill and wastes a context token
budget that is already the scarce resource in autonomous loops.

**NEVER add a `default` bundle to `skill-bundles.yml`**
because `makato-build` owns the single suite-wide `default` bundle, and the
`validate-skill-bundles.sh` pre-commit gate rejects duplicate `default` entries as a
hard error — the commit fails and the fix requires manually editing the registry.

**NEVER create a wide-glob bundle without a `contains:` or `task_contains:` precision filter**
because `inject-skills` matches every file touched in the task against the glob. A glob
like `**/*.py` with no precision predicate fires on all Python work in the repo, flooding
unrelated agents with an irrelevant skill. The pre-commit gate rejects it, so the skill
will never be reachable until the glob is narrowed.

**NEVER use a bare (unqualified) skill id in `task-skill-map.json`**
(e.g. `"langgraph-fundamentals"` instead of `"makato-langgraph:langgraph-fundamentals"`)
because the resolver `decompose` uses does a prefix-qualified lookup. An unqualified id
silently fails to resolve — the skill is never recommended, with no error surfaced.

**NEVER ask choice questions with freeform prose**
(e.g. "Ask the user which plugin to use") because the answer arrives as an arbitrary
string the skill then has to fuzzy-match against directory names. Use `AskUserQuestion`
with a filesystem-enumerated options list so the answer is always a validated plugin
name — avoiding a mismatch that would only surface when a non-existent directory is read
in a later step.

---

#### Step 16: Summary

Present to the user:

1. **Files created** — full list with paths (including `references/skill-plan.html`)
2. **Parent files updated** — CHANGELOG, README, and (for a technical skill) both
   routing registrations: `config/skill-bundles.yml` (which bundle — domain or
   self-dev — gained the skill) and `plugins/makato-plan/config/task-skill-map.json`
   (which archetype keys gained the skill). For an interactive/meta skill, state
   explicitly that registration on both paths was intentionally skipped and why.
3. **Validation result** — all checks passed (including `validate-skill-bundles.sh`
   and the `task-skill-map.json` parse check when those registries were touched)
4. **Test command**: `claude --plugin-dir ./plugins/<plugin-name>`
5. **PR title suggestion**: `feat(<plugin-name>): add <skill-name> skill`
