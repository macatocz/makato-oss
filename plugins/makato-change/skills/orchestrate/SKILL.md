---
name: orchestrate
description: >-
  Entry-point coordinator for the makato-change workflow (analyze → design →
  execute → resolve-review). Use when starting or resuming a change request,
  unsure which phase is next, or wanting guided end-to-end autonomous or
  interactive coordination. Keywords: orchestrate change request, resume CR
  workflow, which phase next, coordinate change workflow, guided change,
  autonomous change dispatch.
version: "1.7.0"
argument-hint: "[ISSUE-KEY] [--autonomous]"
allowed-tools: Bash, Skill
metadata:
  Authors: makato-change team
  last_updated: "2026-10-17"
---
# orchestrate

Entry-point coordinator for the complete change request workflow. Coordinates four phases — analyze, design, execute, resolve-review — tracking state in `specs/<ISSUE_KEY>/` artifacts and the project board, and optionally operating headless in autonomous mode.

## OMP skill dispatch boundary

This boundary applies only when the resolved `MAKATO_HARNESS_MODE` is `omp`.
For `claude` and other non-OMP harnesses, keep the native invocations below unchanged.

For headless/autonomous OMP runs, keep downstream phase skills in separate
processes through `python3 "$MAKATO_SKILL_RUNNER"`; resolve the launcher from
`$MAKATO_BUILD_ROOT/scripts/run-skill.py` when needed. Forward the complete
context (repo/worktree roots, issue key/number, selected phase, and state/spec
paths), wait for the final result, and preserve the current autonomous activation
and result checks. Do not turn `MAKATO_HEADLESS=1` into an autonomous trigger.
This rule does not replace ordinary helper-agent dispatch or reference reads.

In a human-driven OMP interactive run, execute `orchestrate` inline but do not
launch the selected phase through `run-skill.py` or a same-session `Skill(...)`
call. Persist the selected phase and required context in `change-state-<N>.json`
and finish with an explicit clean-context `/skill:<phase> <ISSUE_KEY>` command.
If `WORKTREE_PATH` is not persisted or cannot be recovered, name the exact value
the user must pass. The new session has no parent-conversation state. Claude and
other non-OMP harnesses keep their native skill invocations.


## When to Use

- Starting a new change request implementation
- Resuming work on an existing change request
- Unsure which phase to run next
- Want a guided workflow instead of invoking individual phase skills

**Do NOT use this skill if:**

- You already know exactly which phase skill to invoke (use that skill directly)
- You're working on something other than a change request (use makato-plan for new features; for bugs, route through makato-plan if shaping is needed or makato-build if the fix is well-scoped)

## Orchestrator Mindset

This skill coordinates phases; it does not implement them. Derive the current phase from one
fresh `PHASE_SNAPSHOT` using `scripts/detect_phase.py` and the acquisition contract in
`references/phase-detection.md`. Use that result for the status display, recommendation, phase
boundary, and terminal decision. State-file phase labels and board status are recovery hints,
not proof that an artifact or PR exists.

**Completion means a review-feedback handoff, not shipment.** An open PR with no outstanding
response work may finish this coordinator's current round even while reviewer-owned threads
await re-review. Preserve `outcome:"review_handoff"` versus an observed `outcome:"merged"` in
the result and audit. Never merge, close review threads, or claim approval/green CI to reach done.

**Key non-obvious decisions:**

- Board promotion to "In Progress" happens **before** phase dispatch, not after. Racing the autonomous loop is the failure mode — a second dispatch of the same issue after the first is already In Progress is catastrophic.
- On resume, recover `WORKTREE_PATH` from state first; skip Step 0.5 initialization entirely. Reinitializing drops the worktree link and turns the subsequent `--new-branch` into a hard-fail.
- `resolve-review` is NEVER dispatched in autonomous mode — see Anti-Patterns for why.

## Autonomous mode

> **MANDATORY — Load `@references/autonomous-mode.md` at Step 0.5, ONLY when `--autonomous` is present or any other activation trigger fires.**
> **Do NOT Load** when running interactively (no activation trigger) — it is irrelevant and wastes context.

This skill supports headless operation. See `references/autonomous-mode.md` for activation triggers, HALT codes, logging contract, and the R1 return envelope.

## Progress comment

Narrate every phase dispatch into a single live GitHub issue comment so anyone watching the issue can follow the run in plain English.

`${MAKATO_ORCHESTRATE_SHARED}/progress-comment.sh` is the only entry point. Three subcommands:

```bash
"${MAKATO_ORCHESTRATE_SHARED}/progress-comment.sh" start <KEY> <ISSUE_NUMBER> <REPO> \
  --skill <s> --agent <a> --input <i> --goal <g>
"${MAKATO_ORCHESTRATE_SHARED}/progress-comment.sh" done  <KEY> <ISSUE_NUMBER> <REPO> \
  --skill <s> --result <r> --summary <sum>
"${MAKATO_ORCHESTRATE_SHARED}/progress-comment.sh" note  <KEY> <ISSUE_NUMBER> <REPO> --text <t>
```

`ISSUE_NUMBER` is the numeric GitHub issue number. `REPO` is the `<owner>/<repo>` slug of the makato repo (not the target repo). Resolve both from `workflow-state-<N>.json` (Step 0.5) or from `gh issue view <ISSUE_KEY>`.

**Contract invariants:**

- **Best-effort, never fatal.** Any `gh` / state failure logs a WARN and exits 0. Never triggers a HALT, never blocks a dispatch.
- **Only when `MAKATO_ORCHESTRATE_SHARED` is set.** If the variable is unset, skip all progress-comment calls silently.
- **Opt-out.** `MAKATO_PROGRESS_COMMENT_DISABLE=1` makes every call a silent no-op.

**Per-phase narration rows:**

| Phase dispatch | `--skill` | `--agent` | `--goal` |
|---|---|---|---|
| Analyze | `change-analyze` | `requirements analyst` | analyse requirements and compare against current behaviour |
| Design | `change-design` | `technical designer` | design the technical approach for the change |
| Execute | `change-execute` | `coder` | implement the change, run verification, and open a PR |
| Resolve Review | `change-resolve-review` | `fix agent` | resolve the review comments on the pull request |

## Workflow

### Step 0.5: Autonomous initialization (only when --autonomous)

> **MANDATORY — Load `@references/autonomous-mode.md` now if not already loaded.**

**Only execute this step when autonomous mode is active (see `references/autonomous-mode.md` § *Activation triggers*).**

1. **Read ISSUE_KEY from CLI arg** — if the first argument is present, use it as `ISSUE_KEY`. If absent, HALT with R1 `status:"failure"` and `errors:["MISSING_INPUT: ISSUE_KEY required in autonomous mode"]`.

   Resolve the absolute `SPEC_FOLDER` beneath the selected `REPO_ROOT` before reading or
   creating state: prefer the unique `specs/<ISSUE_KEY>-*/` match, otherwise the exact
   `specs/<ISSUE_KEY>/` folder (create only when neither exists). Multiple prefix matches
   block selection. All `specs/<ISSUE_KEY>/` examples below mean this same resolved folder.

2. **Detect fresh vs resume run.** Check `${SPEC_FOLDER}/change-state-<N>.json` for a non-null `worktree_path`. Never reinitialize an existing run merely because its folder uses the seeded prefix layout.

   **Resume branch** — `change-state-<N>.json` exists with a non-null `worktree_path`:

   a. Do **NOT** overwrite `workflow-state-<N>.json` or `change-state-<N>.json`.
   b. Do **NOT** reset `current_phase` — the file already records where the run was interrupted.
   c. Recover `WORKTREE_PATH` using the probe-then-create pattern (the canonical source is `po-agent.md` Step 2b — never mutate a local git branch directly, #170):

      ```bash
      BRANCH="feat/<KEY>-change"
      if git -C "<REPO_ROOT>" ls-remote --exit-code origin "$BRANCH" >/dev/null 2>&1; then
        # Branch exists on remote — idempotent create WITHOUT --new-branch
        # (worktree.sh re-attaches to a registered worktree, emitting
        # `worktree_resumed`; --new-branch would hard-fail here).
        WORKTREE_OUTPUT="$("${MAKATO_ORCHESTRATE_SHARED}/worktree.sh" create \
          <KEY> <N> <REPO_NAME> "$BRANCH")"
      else
        # Rare: prior run never pushed the branch. Fall back to --new-branch.
        WORKTREE_OUTPUT="$("${MAKATO_ORCHESTRATE_SHARED}/worktree.sh" create --new-branch \
          <KEY> <N> <REPO_NAME> "$BRANCH")"
      fi
      WORKTREE_PATH="$(tail -1 <<<"$WORKTREE_OUTPUT")"
      ```

      **worktree.sh failure handling:** if the script is not found (non-zero exit, "not found" in stderr), log `orchestrate: WARN — worktree.sh unavailable at ${MAKATO_ORCHESTRATE_SHARED}/worktree.sh; continuing without worktree isolation` and proceed using `WORKTREE_PATH=""`. Do NOT HALT — worktree isolation is an enhancement, not a correctness prerequisite.

   d. Patch `change-state-<N>.json:.worktree_path` only if the recovered path differs from the stored one.
   e. Log `orchestrate: resume detected — recovered WORKTREE_PATH=<path>` and continue at Step 2 for a fresh phase snapshot; never dispatch from the restored phase label alone.

   **Fresh branch** — `change-state-<N>.json` is absent or has `worktree_path:null`:

   a. **Write workflow-state stub** — create `${SPEC_FOLDER}/workflow-state-<N>.json` (where `<N>` is the resolved GitHub issue number):

      ```json
      {
        "schema": "workflow-state",
        "version": "1.0",
        "issue_key": "<ISSUE_KEY>",
        "issue_number": 123,
        "current_phase": "in_progress",
        "plugin": "makato-change",
        "started_at": "<ISO-8601-ms>",
        "updated_at": "<ISO-8601-ms>"
      }
      ```

   b. **Write change-state file** — create `${SPEC_FOLDER}/change-state-<N>.json` with the initial schema from `references/autonomous-mode.md`. Set `current_phase:"analyze"`, `started_at` and `updated_at` to now.

   c. **Init worktree** (if `MAKATO_ORCHESTRATE_SHARED` is set):

      ```bash
      "${MAKATO_ORCHESTRATE_SHARED}/worktree.sh" create --new-branch <KEY> <N> <REPO_NAME> feat/<KEY>-change
      ```

      Store the returned path (`tail -1` of the output) in `change-state-<N>.json:.worktree_path` and in `WORKTREE_PATH`. If `MAKATO_ORCHESTRATE_SHARED` is unset, or if the script fails, log a warning and continue without worktree isolation.

3. **Mark In Progress on project board** — immediately before any phase dispatch:

   Read `.claude/config.json` → `github_project` block. If the block or any of `fields.status.id`, `fields.status.options.in_progress`, `project_node_id`, `host`, `owner`, `number` are missing, log `orchestrate: WARN — no github_project config; board status not updated` and continue.

   Otherwise, resolve `ITEM_ID` and current status:

   ```bash
   ITEM_LINE="$(GH_HOST="$HOST" gh project item-list "$PROJECT_NUMBER" \
     --owner "$OWNER" --format json --limit 9999 \
     --jq ".items[] | select(.content.number == $ISSUE_NUMBER)" 2>/dev/null \
     | head -1)"
   ITEM_ID="$(jq -r '.id // empty' <<<"$ITEM_LINE")"
   CUR_STATUS="$(jq -r '.status // empty' <<<"$ITEM_LINE")"
   ```

   If `ITEM_ID` is empty: log a WARN and continue.
   If `CUR_STATUS` is already `"In progress"`: log `orchestrate: #$ISSUE_NUMBER is already In Progress — skipping` and continue.
   Otherwise:

   ```bash
   GH_HOST="$HOST" gh project item-edit \
     --id "$ITEM_ID" \
     --project-id "$PROJECT_NODE_ID" \
     --field-id "$STATUS_FIELD_ID" \
     --single-select-option-id "$IN_PROGRESS_OPTION_ID"
   ```

4. **Emit run-start note** (if `MAKATO_ORCHESTRATE_SHARED` is set):

   ```bash
   "${MAKATO_ORCHESTRATE_SHARED}/progress-comment.sh" note <KEY> <N> <REPO> \
     --text "Change request run started — working through analyze → design → execute."
   ```

### Step 1: Get GitHub Issues Key

**In interactive mode:** Ask the user: **"What is the GitHub Issues issue key for this change request?"** Use `AskUserQuestion` with a text input.

**In autonomous mode:** Use the CLI argument passed to this skill. HALT with `MISSING_INPUT` if no argument was provided (handled in Step 0.5).

Store: `ISSUE_KEY`

### Step 1.5: Mark In Progress on project board (interactive mode only)

**In autonomous mode:** already done in Step 0.5. Skip.

**In interactive mode:** mark the issue as In Progress now — before phase dispatch — so the autonomous loop cannot pick up the same issue concurrently.

Fetch `ISSUE_NUMBER` from `gh issue view "$ISSUE_KEY" --json number --jq '.number'` (or parse numeric part directly if key is a plain integer).

Read `.claude/config.json` → `github_project` block. If absent, log WARN and continue. Otherwise:

```bash
ITEM_ID="$(GH_HOST="$HOST" gh project item-list "$PROJECT_NUMBER" \
  --owner "$OWNER" --format json --limit 9999 \
  --jq ".items[] | select(.content.number == $ISSUE_NUMBER) | .id" 2>/dev/null \
  | head -1)"
```

If `ITEM_ID` is non-empty, call `gh project item-edit` with the In Progress option ID. Log success or WARN on failure; never HALT.

### Step 2: Detect Current Phase

Load `@references/phase-detection.md` on first detection; reuse the instructions unless they
change. **Refresh the evidence, not the reference, on every detection cycle.**

Reuse the absolute `SPEC_FOLDER` resolved at initialization. On interactive entry, resolve it
now using the same unique-prefix-then-exact rule; use it for all artifacts, state, and dispatch
context. Never select an arbitrary folder from ambiguous matches.

Resolve the current installed makato-change plugin root from the runner's plugin-root
variables or the loaded skill's known directory, never from the consumer CWD. Acquire one
live `PHASE_SNAPSHOT` as the reference specifies and run
`python3 "<installed-makato-change-root>/skills/orchestrate/scripts/detect_phase.py"` with that JSON on stdin.
Store the returned `PHASE_RESULT`; do not independently re-fetch/recalculate the phase in
Steps 3, 4, 6, or 7. A failed or incomplete lookup is unknown, never "no feedback".

### Step 3: Display Phase Status

Show the user a one-line progress summary using `✓` (complete), `●` (current/recommended), `○` (not started) symbols — one line per phase. No template is mandatory; convey the four phases and their states concisely.

### Step 4: Recommend Next Action and Offer Options

Use `PHASE_RESULT.next_phase` for the recommendation. A terminal result finishes the current
round with its exact `outcome`; an unknown or closed-unmerged PR requires a human decision.
In autonomous mode, a terminal result, `next_phase:"resolve-review"`, or no safely dispatchable
phase goes directly to Step 7's matching outcome; never prompt or dispatch the resolver.

**Interactive mode only:** offer options using `AskUserQuestion`:

1. **[RECOMMENDED] Continue to <next phase>** (if prerequisites met)
2. Re-run a completed phase (specify which)
3. Exit workflow

**Additional options** (show conditionally):

- Skip to execute (only if analyze + design complete, warn about skipping)
- Skip to resolve-review (only if PR exists in GitHub Issues, warn about skipping)

### Step 5: Hand off or invoke the selected phase

> **Load `@references/skill-invocation-guide.md` only for a real Skill-tool dispatch** (Claude mode). Do not load it for the OMP interactive handoff.

Based on user selection (or autonomous phase recommendation), resolve the phase skill name: Analyze → `analyze`; Design → `design`; Execute → `execute`; Resolve Review → `resolve-review`. `resolve-review` remains unavailable in autonomous mode.

Immediately before a phase dispatch, refresh Step 2 if a producer or external change may have
invalidated the snapshot (including time spent at a human prompt). Revalidate the selected
phase's prerequisites against that result; never overwrite a newly produced artifact by using
an old recommendation. Read the worktree path from the same snapshot's state:

```bash
STATE="${SPEC_FOLDER}/change-state-<N>.json"
WORKTREE_PATH="<worktree_path from PHASE_SNAPSHOT.change_state, or recovered entry context>"
```

**Human-driven OMP interactive:** do not call `Skill(...)` and do not run
`run-skill.py`, even with `--interactive`. Before stopping, update the existing
`change-state-<N>.json` with the selected phase and `updated_at` (do not mark the
phase complete):

```bash
PHASE_NAME="<selected-phase>" # analyze | design | execute | resolve-review
STATE_TMP="${STATE}.tmp"
jq --arg phase "$PHASE_NAME"   '.current_phase = $phase | .updated_at = (now | todate)'   "$STATE" > "$STATE_TMP" && mv "$STATE_TMP" "$STATE"
```

Do not post a phase-start note; the phase has not started. Finish with:

> Next (clean context): `/handoff` (or `/new`), then
> `/skill:<selected-phase> <ISSUE_KEY>`.

The new phase reads its inputs from `specs/<ISSUE_KEY>/` and the recorded change
state. Reuse the persisted `WORKTREE_PATH`; if the next OMP session is not
already in that worktree, pass `WORKTREE_PATH=<path from change-state-<N>.json>`
(and `REPO_ROOT=<target repo root>` only when it cannot be derived). Do not
continue into Step 6 in this session.

Before a real phase dispatch, narrate START into the live issue comment (best-effort):

```bash
"${MAKATO_ORCHESTRATE_SHARED}/progress-comment.sh" start <KEY> <ISSUE_NUMBER> <REPO> \
  --skill "<skill-name>" --agent "<agent>" \
  --input "<brief description of inputs available>" \
  --goal "<goal from per-phase narration table>"
```

**Headless/autonomous OMP:** preserve the existing phase workflow, activation,
`--autonomous` arguments, and result/artifact checks, but launch the selected
phase in a separate runner process. Write a complete context file including
`REPO_ROOT`, `WORKTREE_PATH`, `ISSUE_KEY`, `ISSUE_NUMBER`, `REPO`, the state/spec
paths, selected phase, and decision inputs; then run the matching
`makato-change:<phase>` with `--repo-root "$REPO_ROOT"`,
`--cwd "${WORKTREE_PATH:-$REPO_ROOT}"`, that context file, and the same
`<ISSUE_KEY> --autonomous` arguments as before. Wait for and validate its final
result. Do not inline-fallback on dispatch failure.

**Claude/non-OMP mode:** keep the existing bare-name `Skill(...)` invocation
and context preamble from `skill-invocation-guide.md`; append `--autonomous` to
the three autonomous invocations as before. Wait for the skill before continuing.

### Step 6: Post-Phase Check

After the invoked skill completes:

1. Validate its result, then acquire a new Step 2 snapshot. A producer always invalidates the
   previous snapshot, even if it returned success or reported no changes.
2. Verify the dispatched phase's boundary from this same `PHASE_RESULT`:
   Analyze/Design require their >100-byte artifact; Execute requires the linked PR to exist;
   Resolve Review requires no unaddressed actionable feedback. A fix reply tied to the pushed
   commit or an approved clarification/deferral can address feedback without closing its thread.
   Never write phase completion on a failed/malformed result or an unmet boundary.
   A failed, partial, or malformed dispatch remains non-success even if older artifacts
   exist; do not enter Step 7's terminal branch on that result.
3. Narrate DONE (best-effort) only with that observed boundary outcome:

   ```bash
   "${MAKATO_ORCHESTRATE_SHARED}/progress-comment.sh" done <KEY> <ISSUE_NUMBER> <REPO> \
     --skill "<skill-name>" \
     --result "<completed|failed>" \
     --summary "<observed artifact or feedback outcome>"
   ```

4. In autonomous mode, update only the verified phase in `change-state-<N>.json`, preserving
   existing entries and avoiding duplicates. Use `SPEC_FOLDER`, not a second folder lookup:

   ```bash
   PHASE_DONE="analyze"  # substitute the verified phase
   STATE="${SPEC_FOLDER}/change-state-<N>.json"
   jq --arg p "$PHASE_DONE" '.phases_complete = ((.phases_complete + [$p]) | unique) | .updated_at = (now | todate)' \
     "$STATE" > "${STATE}.tmp" && mv "${STATE}.tmp" "$STATE"
   ```

   After Execute, persist the PR URL already verified in `PHASE_SNAPSHOT`; do not repeat
   `gh pr list` to rediscover it. Refresh state metadata after these writes without re-fetching
   unchanged remote evidence.

If the phase did not complete: show current state and use `AskUserQuestion` to offer retry, different phase, or exit — never auto-retry.

### Step 7: Loop or Exit

Use the latest verified `PHASE_RESULT`, not another set of artifact/PR checks.
Refresh Step 2 before a terminal state write, worktree cleanup, or a handoff if an external
change could have occurred since acquisition; new feedback or a changed PR head invalidates
the prior feedback dispositions.

**Terminal `outcome:"review_handoff"`** means the artifacts and linked open PR are verified
and this round has no unaddressed feedback. Show the PR link and say "Ready for review/re-review";
reviewer approval, CI, merge, issue closure, and shipment remain outside this result.
**Terminal `outcome:"merged"`** records an actually merged PR, separately from review handling.

In autonomous mode on either terminal result:

1. Set both `change-state-<N>.json` and its loop-compat `workflow-state-<N>.json`
   `current_phase:"done"` and `updated_at`, retaining their existing schemas/other fields.
2. Log the exact `outcome`, PR state, head SHA, and reviewer-owned unresolved-thread count.
3. Run `${MAKATO_ORCHESTRATE_SHARED}/worktree.sh cleanup <KEY> <N>` only for an observed
   merged outcome. Keep an open-PR worktree for subsequent review rounds; do not clean it as
   if it had shipped. If the script is absent, log WARN and skip.
4. Return R1 `status:"success"` with `data.current_phase:"done"`, `data.outcome`,
   `data.pr_state`, `data.head_sha`, and the verified PR URL.

**Autonomous human-review handoff:** if unaddressed feedback remains, do not prompt or dispatch
`resolve-review`. Persist `current_phase:"resolve-review"` in both state files, keep the
worktree, log the outstanding feedback IDs, and return R1 `status:"partial"` with the PR URL
and `data.current_phase:"resolve-review"`. An unknown snapshot or closed-unmerged PR likewise
stays non-terminal and returns a partial explanation; do not manufacture a merged/done result.

**On HALT in autonomous mode:**

1. Emit a closing note (best-effort): `"Run halted with <HALT_CODE> — needs human review."`
2. Patch `change-state-<N>.json:.current_phase` to `"halted"` and set `halt_code`.
3. Patch `workflow-state-<N>.json:.current_phase` to `"halted"` and set `updated_at`.
4. Run `${MAKATO_ORCHESTRATE_SHARED}/worktree.sh retain <KEY> <N> <HALT_CODE>` if worktree was created (if script absent, log WARN and skip).
5. Return R1 `status:"failure"` envelope.

**If phases remain (interactive mode):** display Steps 3–4 from the latest result and offer
Continue, Re-run, or Exit. Refresh the snapshot after the user's choice before acting.
Never auto-retry a failed phase.

## Anti-Patterns

### NEVER use `--new-branch` when the remote branch already exists

**WHY:** `worktree.sh` hard-fails when `--new-branch` is passed for a branch already registered on the remote. The failure mode is silent enough that the session falls back to the ambient repo checkout — the skill then operates outside the isolated worktree, producing commits on the wrong branch without any HALT signal. The `ls-remote --exit-code` probe must always precede `create` to choose the correct flag.

### NEVER overwrite `change-state-<N>.json` or `workflow-state-<N>.json` on a resume run

**WHY:** The existing state file records which phases completed, the active worktree path, and the PR URL. Overwriting it resets `current_phase` to `"analyze"`, severs the link to the in-progress worktree branch, and turns the subsequent fresh `--new-branch` call into a hard-fail. Context-handoff resumes (#467) depend entirely on this file being immutable across re-dispatch.

### NEVER trigger a HALT from a progress-comment failure

**WHY:** `progress-comment.sh` is observability metadata only. A GitHub API rate-limit, transient network error, or unset `MAKATO_ORCHESTRATE_SHARED` does not invalidate any phase work. HALTing for a comment failure would stall the entire CR pipeline on infrastructure noise that has no bearing on correctness. Always log WARN and continue.

### NEVER invoke `resolve-review` in autonomous mode

**WHY:** Each PR review comment requires human judgment about whether the reviewer's concern is valid, architectural, deferrable, or out of scope. Autonomous resolution risks silently dismissing valid objections or accepting incorrect suggestions solely to unblock the pipeline. `resolve-review` is explicitly excluded from the autonomous scope in `references/autonomous-mode.md`.

### NEVER read state-file paths via CWD-relative strings in worktree contexts

**WHY:** The autonomous loop launches from repo root, but sub-shells and `cd` within phase scripts can drift CWD. A relative path like `specs/<KEY>/change-state-<N>.json` silently resolves to the wrong location after CWD drift. Anchor all state-file reads via `git rev-parse --show-toplevel` or via `REPO_ROOT` from the context bundle (see Step 5 pattern).

### NEVER prefix sibling skill invocations with `makato-change:`

**WHY:** The `Skill()` tool resolves sibling skills by bare name when called from within the same plugin. The `makato-change:` prefix adds a redundant namespace lookup that creates contradictory guidance for practitioners who also read `skill-invocation-guide.md` (which explicitly documents bare-name invocation). Use `Skill(skill="analyze")`, not `Skill(skill="makato-change:analyze")`.

### NEVER run `worktree.sh cleanup` on a HALT — always use `retain`

**WHY:** Cleanup removes the worktree and its branch from disk. On a HALT, the staged work, partial commits, and any diagnostic artifacts inside the worktree are the primary forensic record of what went wrong. Running cleanup destroys that record silently. Use `retain` with the HALT code so a human can inspect the worktree before deciding whether to preserve or discard it.

## Edge Cases

| Situation | Action |
|---|---|
| User wants to skip phases | Warn that skipped-phase artifacts won't exist; explain missing context; confirm explicitly before proceeding |
| Artifact exists but ≤ 100 bytes | Treat as incomplete; offer to re-run that phase; do not auto-delete |
| Multiple people on same change request | Refresh the snapshot at entry, after producers, and before acting on a delayed choice; no file lock — single-owner assumption |
| GitHub Issues type is not Story or Activity | Warn; offer to continue anyway; phase skills will validate and may block if truly incompatible |
| `MAKATO_ORCHESTRATE_SHARED` unset | Skip all progress-comment and worktree calls silently; workflow continues in degraded mode (no HALT) |
| Phase skill exits early without producing artifact | Show current state; use `AskUserQuestion` to offer retry, different phase, or exit — never auto-retry |
| `worktree.sh` not found or returns non-zero | Log WARN; continue without worktree isolation; set `WORKTREE_PATH=""`; never HALT |
| `specs/<N>-<slug>/` and `specs/<ISSUE_KEY>/` both match | Use the unique prefix-match folder consistently; log the resolution choice; ambiguous prefix matches block selection |
