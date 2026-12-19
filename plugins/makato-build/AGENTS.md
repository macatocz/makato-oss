<!-- markdownlint-disable MD013 MD032 MD040 -->
# makato-build — Contributor Guide

## Hard Constraints

- **`coder` is the only `bypassPermissions` agent.** Never grant elevated permissions to any other agent without explicit documentation and code-review approval in this section.
- **`coder` is dispatched only by implementation skills or `build-review`'s blocking-finding repair.** `build-fix-ci` routes through those skills, never directly to coder.
- **`sensor-fixer` must never edit files outside the changed-files set** captured at dispatch time. File targets are validated by `build-refine` before plan approval.
- **`diff-reviewer` is the sole AC-verdict judge.** `build-review` and `build-create-pr` are transport-only — they copy verdicts, never re-evaluate them.
- **`build.jsonl` is the only `specs/` artefact committed to the repo.** Never log secrets, credentials, file paths outside the repo, or any content you would not paste into a public PR.
- **`PLAN_CONTEXT.Hard Constraints` always overrides advisory inputs.** `RECOMMENDED_SKILLS`, `SCOUT_SUMMARY`, and `TEST_ORACLE` are advisory and never override hard constraints.
- **No ad-hoc product changes.** New shaping goes to makato-plan; new change requests go to makato-change. Diagnosed existing-PR CI failures use build-fix-ci's scoped recovery contract.
- **Skill files must not use `../` paths outside their skill directory** (except `../shared/` within this plugin).
- **`build-implement-goal` does not participate in the `TEST_ORACLE` chain.** That chain is TDD-only; do not add oracle propagation to goal-mode flows.

## Role-based skill execution (OMP)

**OMP only:** this boundary applies when the resolved `MAKATO_HARNESS_MODE` is `omp`; Claude and other non-OMP harnesses keep their native invocation behavior. For a headless/autonomous OMP run whose selected skill's existing trigger is active (`AGENT_ID`, `AUTONOMOUS_MODE:true`/`task_id`, explicit `--autonomous`, or PO-agent dispatch), run follow-on workflow skills through `python3 "$MAKATO_SKILL_RUNNER" --repo-root "$REPO_ROOT" --cwd "${WORKTREE_PATH:-$REPO_ROOT}" --context-file "$CONTEXT_FILE" <plugin:skill> -- <args>`; preserve context, await the result, and propagate failure without inline fallback. `WORKTREE_PATH` alone is workspace metadata; `MAKATO_HEADLESS=1` is only a caller assertion, not an autonomy trigger, and its defensive guard halts if no existing trigger is active. `--print` children of valid headless/autonomous dispatches use the runner contract.

In human-driven OMP interactive mode (no autonomous trigger, `MAKATO_HEADLESS` unset, and not a `--print` child), run the selected skill inline; **do not launch follow-on skills through the runner or a same-session `Skill(...)` call**, including from a `--interactive` runner child. Persist next-step state/inputs and finish with `/handoff` or `/new` plus `/skill:<name>`; name any unpersisted input. Do not infer mode from `WORKTREE_PATH` or TTY. This contract covers workflow skills/retries, not references/helpers. Policy: `skill_execution` in workflow-schema.yml; OMP `modelRoles` select concrete models. Bare OMP slash skills do not switch models; see `docs/workflow-schema.md`.

## Goal

Transforms decomposed, vertically-sliced stories into tested, reviewed, merged code.

**How:** Sequential pipeline: build-start → build-refine → optional build-grill-with-docs → build-implement-tdd/goal → build-simplify → build-review → build-verify (Gate 0 runs build-sensors) → build-push-to-git → build-create-pr → autonomous build-fix-ci → build-address-pr-comments. Every later repair push re-enters the shared current-head CI gate.

**Why:** Closes the loop from ideation to merged code — planned stories become shippable features without manual orchestration overhead.

## Build Boundary

Stories entering this plugin are **planned but not refined**:
- They have clear functional descriptions and acceptance criteria (from makato-plan)
- They include architectural context and design decisions
- They do NOT yet have implementation plans, file targets, or testing approaches

**Lightweight lane (`spec_tier:plan-only`).** Small features may enter with only `plan.md`.
`build-refine` Step 3 fresh-reads `seed-manifest.json`; `plan-only` uses the legacy `local-` branch,
bypasses the missing-`design.md` guard, and reads `plan.md`'s `## Acceptance criteria`.
Missing/empty criteria HALT with `MISSING_ACCEPTANCE`, never a synthetic AC-1.
Without `stories.json`, `build-create-pr` uses the same criteria for How-to-Test (D11).
An absent `spec_tier` preserves legacy behavior byte-for-byte. Test: `shared/plan-only-tier-smoke-tests.sh`.

The /refine step bridges that gap — producing a plan small enough to execute autonomously in one session.

## What Belongs Here

- Skills that refine planned stories into implementation plans
- Skills that implement code via TDD or goal-driven approaches
- Skills that review, simplify, and verify implementations
- Skills that commit, push, and create pull requests from implementations
- Skills that address PR review feedback

## What Does NOT Belong Here

- Hotfixes, small defects, or ad-hoc code changes (out of scope — no dedicated plugin yet)
- Shaping work (PRDs, architecture, prototypes, decomposition — that's makato-plan)
- Plugin/skill scaffolding (that's makato-contribute)
- New CI/CD pipeline configuration or deployment automation (diagnosed existing-PR CI configuration failures are repaired through build-fix-ci)
- Project management or issue tracker state machine transitions

## Decision Test

"Does this skill help transform a planned, decomposed story into merged production code?"
- Yes → it belongs here
- No → it belongs elsewhere

## Design Principles

1. **Single-session execution.** AI agents complete a full story in one session. No /resume skill — /build-refine produces a plan small enough to execute end-to-end.
2. **Fail-forward with re-plan.** Quality gates loop differently: /build-review loops on itself (fix → re-review until clean). /build-simplify and /build-verify escalate structural failures back to /build-refine — re-plan rather than accumulate fixes on broken foundations.
3. **Two implementation modes.** TDD for logic-heavy work (task-scoped RED → GREEN). Goal-driven for UI/config (BUILD → VERIFY RUNTIME → TEST → targeted VERIFY). Both run targeted tests only; build-verify owns whole-change gates and leaves integration tests and the coverage threshold to CI when the repo's CI runs them. Choose per story, not per plugin.
4. **Structured logging at every step.** Every skill appends JSONL to `specs/<story-key>-<slug>/build.jsonl`. Required fields: `ts`, `skill`, `story`, `step`, `status` (`start`|`ok`|`warn`|`error`). Optional: `task`, `data`, `error`. Log at minimum: session start, each major step start/end, every error.

## Security Model

The `coder` agent runs with `permissionMode: bypassPermissions`. This is the only agent in this plugin with elevated permissions — it is required so the TDD loop can execute autonomously without blocking on permission prompts for every file write or test run.

**Safeguards:**
- `coder` is dispatched only by `build-implement-tdd`, never invoked directly by the user
- File targets it writes to are relative paths validated by `build-refine` before plan approval
- All other agents (`diff-reviewer`, `gate-scout`, `knowledge-scout`, `plan-analyst`) use read-only permission modes
- `sensor-fixer` is dispatched only by the `build-sensors` skill after pre-commit returns non-zero; it reads parsed sensor findings and routes each one through `build-resolve-finding` (which in turn calls the deterministic autofix pre-pass or per-tech repair skills like `build-fix-types` / `build-fix-security`). It has Edit/Write permissions for repair but never edits files outside the changed-files set captured at dispatch time.

**Contributor rule:** Do not add `bypassPermissions` to any other agent. If a new agent requires elevated permissions, document the reason in this section and in README.md before shipping.

## Skill Authoring

- Self-contained: all references/templates inside the skill directory
- No `../` paths outside skill dir (except `../shared/` within this plugin)
- References loaded at point of use, not front-loaded
- Frontmatter required: name, description, version
  - Every skill MUST append JSONL log entries to `specs/<story-key>-<slug>/build.jsonl` via the resolved plugin-root helper — minimum: session start, each major step, session end. Exception: after a successful review certificate, `build-review` MUST use `review_loop.py publish-audit --state PATH --worktree PATH --review-base REF` for canonical final AC/session rows or checkpoint session-only publication, never raw `build-log.sh` appends. The ledger derives rows and independently verifiable source/delivery receipts; this is not a generic logging or fingerprint exemption. See the Logging section in README.md for the schema.
  - Log every agent decision that deviates from the happy path using `status: "decision"` or `status: "warn"` — classification choices (fixable vs structural), escalations, gate retries, workarounds, and baseline-gate user choices. A future session reading `build.jsonl` must be able to reconstruct what went wrong and why.
  - Resolve the installed plugin root before invoking helpers. Use the runner-provided
    `CLAUDE_PLUGIN_ROOT`, `OMP_PLUGIN_ROOT`, or `PLUGIN_ROOT` (or the explicit
    `MAKATO_BUILD_ROOT` context field) and invoke
    `<MAKATO_BUILD_ROOT>/shared/build-log.sh`; never assume the consumer repository's
    CWD is the plugin root. The source-checkout fallback is
    `REPO_ROOT/plugins/makato-build`.
  - **`build.jsonl` is the only file under `specs/` that ships in-repo** (#99). The repo-root `.gitignore` excludes `specs/**/*` but re-includes `specs/**/build.jsonl` so the audit trail of every skill run is reviewable from a fresh checkout. Plan, stories, project-sync, fixtures, and every other artefact under `specs/<key>/` stay local. Treat `build.jsonl` as a committed evidence file: do not log secrets, credentials, file paths outside the repo, or any content you would not paste into a public PR.
  - Certificate-bound `build-review` publication preserves that tracked audit/versioning policy.
    Its reviewed `input_fingerprint` stays immutable; `delivery_fingerprint` is the complete live
    hash after `publish-audit`. Acceptance independently verifies the source certificate and exact
    canonical audit transition. Any other post-publication operational write must remain outside
    every protected manifest input, including normally ignored logs explicitly supplied as context.

## File Structure

```text
makato-build/
├── .claude-plugin/plugin.json
├── agents/    coder, diff-reviewer, gate-scout, knowledge-scout, plan-analyst, runtime-qa, sensor-fixer
│              runtime-qa: autonomous Playwright MCP QA agent — exercises built app against ACs, scores CRITICAL/MAJOR/ADVISORY findings, blocks push on CRITICAL
│              (+ RETURN-CONTRACT.md — R1 envelope spec shared by all build agents)
├── hooks/     pre-commit / testing hooks
├── skills/    build-start, build-refine, build-grill-with-docs, build-implement-{tdd,goal},
│              build-simplify, build-verify, build-sensors, build-resolve-finding,
│              build-fix-{types,security,ci}, build-push-to-git, build-create-pr,
│              build-address-pr-comments, definition-of-done, inject-context
├── shared/    build-log.sh (suite-wide JSONL helper), runtime-context.sh,
│              spec_folder.py, context-bundles.yml, finding-routes.json,
│              inject_context.py (+ tests), parse-sarif.py, smoke-test scripts
├── CLAUDE.md, AGENTS.md, AUTONOMOUS-MODE.md, CHANGELOG.md, README.md
```

`coder` runs at `bypassPermissions`. See each skill's SKILL.md for its step contract.

## Skill Routing — recommended_skills[] propagation chain (agent-skill-routing #146)

> **Documentation-skill obligations (suite-wide):** new, changed, or uncertain version-sensitive
> API behavior needs evidence for the selected repository's pinned dependency version. Reuse
> supplied citations, source/types, or versioned official docs; use `makato-doc:context7` when a
> relevant fact is missing or documentation is explicitly requested. Imports, unchanged known
> idioms, and pure doc edits do not trigger external lookups. Coordinators forward available
> dependency/version, symbol/behavior, and source citations as optional `API_EVIDENCE` in existing
> dispatch context and carry result citations to reviewers. Refresh only after a relevant input
> changes; disclose unavailable tools or unresolved API facts, never claim a lookup occurred.
> Evidence never overrides `PLAN_CONTEXT.Hard Constraints` or `PLAN_CONTEXT.Standards`.
> `.md`/README work uses `markdown` / `crafting-effective-readmes` / `writing-clearly-and-concisely`.

`build-refine`, `build-implement-tdd`, `build-implement-goal`, `sensor-fixer`, and `coder`
implement the downstream half of the agent-skill-routing chain. `build-refine` copies a
sub-task's `recommended_skills` from `stories.json` (decompose v1.2.0+) verbatim into the plan
task; the implement skills forward it as `RECOMMENDED_SKILLS` in the coder/​sensor-fixer dispatch
bundle. The coder invokes each listed skill sequentially before RED/BUILD as advisory context
(weight = `SCOUT_SUMMARY`; never overrides Hard Constraints; missing skill → warn+skip, never
HALT). **Omit the field entirely when absent — never write an empty array.**

**Skill-passport writer + advisory gate (F3 / #147):** `coder` and `sensor-fixer` append one node
per dispatch to `specs/<key>-*/skill-passport.json` through `shared/skill_passport.py write`,
which skips agents that opt out (`should_emit_f4_log` in `shared/skill_routing.py`).
`build-verify` Step 9 compares `skills_invoked_transitively` against `skills_expected` (from the
final diff via `skill-bundles.yml`) and emits one advisory `build.jsonl` warning per missing skill.
**Advisory only — never fails the build (NFR-R2).** Absent/malformed passport → note + proceed.

## TEST_ORACLE propagation chain (acceptanceTestCases → coder RED)

A second optional chain, structurally parallel to `recommended_skills[]`, gives makato-plan's
`acceptanceTestCases[]` a downstream consumer. The two acceptance fields play distinct roles:
`successScenarios[]` (PO-authored) = **what to build** (build-refine numbers them AC-1, AC-2… and
drives decomposition); `acceptanceTestCases[]` (QA-refined) = **how to verify** = the `TEST_ORACLE`.

Chain: **build-refine** copies a non-empty `acceptanceTestCases[]` verbatim into a
`## Acceptance Test Oracle` section of `plan.md` (each `(maps to AC-N)`; no new AC numbers) →
**plan-analyst** returns that section verbatim (sole reader of `plan.md`) → **build-implement-tdd**
forwards it as `TEST_ORACLE` in the coder bundle → **coder** filters by the task's `**Satisfies:**`
AC links and implements matching scenarios as RED tests (coverage floor, not ceiling).

**Contract:** optional end-to-end (absent → byte-for-byte prior behaviour); advisory (never
overrides Hard Constraints); **TDD-only** — `build-implement-goal` is excluded (goal-mode writes
tests after build).

## ac_verdicts propagation chain (diff-reviewer → PR body → issue checkboxes)

A third optional chain carries a per-AC **verified/gap verdict** from adversarial review to the
post-merge point where the linked Issue's AC checkboxes flip `[x]` — so a checked box means
*"reviewer confirmed code + test coverage"*, not merely *"PR merged"*. Its consumer lives in the
sibling `makato-orchestrate` plugin (`documentation-agent`).

Chain: **diff-reviewer** (v1.1.0+) emits one `{ac_id, ac_text, verified, evidence, reason}` per AC
(`verified:true` needs BOTH code AND a test) in R1 `data.ac_verdicts[]` → **build-review** copies it
into a `step:"ac-verification"` `build.jsonl` entry (the only durable local record) →
**build-create-pr** renders it into a `## AC Verification` PR-body block behind a `makato:ac-verdicts`
marker (sole transport to the GHA runner) → **documentation-agent** post-merge flips matched verified
boxes `- [ ]` → `- [x]`.

**Contract:** optional end-to-end; transport-only downstream (diff-reviewer is sole judge,
documentation-agent sole checkbox writer); forward-only (never unchecks; unverified ACs stay `- [ ]`).

## PR Checklist

- [ ] Serves the plugin goal: transforms planned stories into merged code
- [ ] Skills are self-contained
- [ ] No resume/orchestration logic — single-session execution only
- [ ] Skill emits JSONL log entries (session start, each step, session end)
- [ ] README Workflow section updated (new/changed skills must document their step, input, output)
