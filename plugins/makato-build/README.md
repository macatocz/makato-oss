# makato-build

**Goal.** Take a decomposed, vertically-sliced story shaped by makato-plan and produce a merged pull
request — tested, reviewed, and ready to ship — within a single session.

**How.** A sequential skill pipeline anchored at `build-start` walks through refinement,
implementation (TDD or goal-driven), simplification, review, gate verification, sensor repair,
commit, push, PR creation, and comment resolution. Stories arrive planned but unrefined;
`build-refine` bridges that gap into a plan small enough for autonomous, single-session execution.
Sub-agents handle specialised read-only tasks (gate discovery, context loading, adversarial review)
while the `coder` agent — the only agent with elevated write permissions — executes each TDD task.

**Why.** Planned stories become shippable features without manual orchestration overhead.
makato-build closes the loop from ideation to merged code.

## What Belongs Here

- Skills that refine planned stories into implementation plans
- Skills that implement code via TDD or goal-driven approaches
- Skills that review, simplify, and verify implementations
- Skills that commit, push, and create pull requests from implementations
- Skills that address PR review feedback

## What Does NOT Belong Here

- Hotfixes, small defects, or ad-hoc code changes (no dedicated plugin yet)
- Shaping work — PRDs, architecture, prototypes, decomposition (that is makato-plan)
- Plugin/skill scaffolding (that is makato-contribute)
- CI/CD pipeline configuration or deployment automation
- Project management or issue tracker state machine transitions

## Workflow

```text
  GitHub Issue / spec slug
          │
          ▼
  ┌───────────────┐   validates git, spec, mode
  │  build-start  │ ──────────────────────────────────────────────┐
  └───────────────┘                                               │
                                                                  ▼
                                                       ┌───────────────────┐
                                                       │   build-refine    │
                                                       └─────────┬─────────┘
                                                                 │ plan.md
                                                                 ▼
                                                    ┌────────────────────────┐
                                                    │  build-grill-with-docs │ (optional)
                                                    └────────────┬───────────┘
                                                                 │ enriched glossary + ADRs
                                                   ┌─────────────┘
                                                   │
                               ┌───────────────────┴───────────────────┐
                               │                                       │
                               ▼                                       ▼
               ┌────────────────────────┐             ┌────────────────────────┐
               │  build-implement-tdd   │             │  build-implement-goal  │
               │    (TDD mode tasks)    │             │   (goal mode tasks)    │
               └────────────┬───────────┘             └────────────┬───────────┘
                            └─────────────────┬─────────────────────┘
                                              │ working code + tests
                                              ▼
                                   ┌────────────────────┐
                                   │   build-simplify   │
                                   └──────────┬─────────┘
                                              │ simplified working tree
                                              ▼
                                    ┌─────────────────┐
                                    │   build-review  │
                                    └────────┬────────┘
                                             │ CRITICAL + MAJOR repaired and re-reviewed
                                             ▼
                                    ┌─────────────────┐   Gate 0: build-sensors +
                                    │   build-verify  │◄─ sensor-fixer +
                                    └────────┬────────┘   build-resolve-finding
                                             │ gates PASS (integration + coverage owned
                                             │ by CI when the repo's CI runs them)
                                            ▼
                                 ┌──────────────────────┐
                                 │  build-push-to-git   │
                                 └──────────┬───────────┘
                                            │ branch pushed
                                            ▼
                                 ┌──────────────────────┐
                                 │   build-create-pr    │
                                 └──────────┬───────────┘
                                            │ autonomous: build-fix-ci → current-head green
                                            ▼
                          ┌─────────────────────────────────┐
                          │  build-address-pr-comments      │
                          └─────────────────────────────────┘
                                            │ fixes pushed, comments replied
                                            ▼
                                        merged PR
```

| Phase                                      | Input                                                           | Output                                                                                                                                                                         |
| ------------------------------------------ | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| build-start                                | Work item key or local design.md                                | Validated session state; hands off to build-refine                                                                                                                             |
| build-refine                               | GitHub Issue + spec folder (prd.md, design.md, decisions.md)    | plan.md with tasks, file targets, test strategy                                                                                                                                |
| build-grill-with-docs (optional)           | plan.md + spec folder + codebase                                | Enriched glossary.md; ADRs for hard-to-reverse decisions. `--autonomous`: decides what it can, asks the rest in ONE issue comment and parks the card in Blocked until answered |
| build-implement-tdd / build-implement-goal | plan.md with tasks                                              | Working code + tests; build.jsonl entries                                                                                                                                      |
| build-simplify                             | Branch diff vs main + plan.md                                   | Simplified working tree                                                                                                                                                        |
| build-review                               | Current working-tree diff from integration merge-base + plan.md | CRITICAL/MAJOR repaired by coder and re-reviewed in both modes; SUGGESTION/NITPICK report                                                                                      |
| build-verify                               | Working tree + gate commands                                    | PASS/FAIL per gate; coverage report                                                                                                                                            |
| build-sensors                              | staged/all/changed/branch files                                 | Clean pre-commit run; residual findings carried over                                                                                                                           |
| build-push-to-git                          | Verified working tree + plan.md                                 | Feature branch on remote; commits map to plan tasks                                                                                                                            |
| build-create-pr                            | Pushed branch + spec artifacts                                  | PR URL; autonomous calls also wait for current-head CI or return a blocker                                                                                                     |
| build-fix-ci                               | Existing PR + isolated worktree + plan                          | All actionable CI failures repaired, reviewed, verified and pushed; current-head green or explicit blocker                                                                     |
| build-address-pr-comments                  | PR with unresolved review comments                              | Fixes committed; reply comments posted; carry-over issues logged                                                                                                               |

## Skills

| Skill                                                                  | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Input                                                                                                                                                                                | Output                                                                                                                                                                                                                                                             | Version |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------- |
| [build-start](skills/build-start/SKILL.md)                             | Entry point for a full build session — validates git state, validates spec prerequisites, captures implementation mode (TDD vs goal), creates or resumes an isolated interactive worktree, initializes the build log, and kicks off build-refine. (interactive)                                                                                                                                                                                                                                                                                                                                                                                         | Work item key (GitHub Issue number or spec slug); optional: local design.md created via interview when no ticket exists; `MAKATO_BUILD_ROOT` for suite-owned helpers.                | Validated session state — clean git, spec folder confirmed, implementation mode recorded, isolated worktree handed to build-refine.                                                                                                                                | 1.10.0  |
| [build-refine](skills/build-refine/SKILL.md)                           | Bridge a planned work item to tasks, files, tests and AC mapping; declare reviewRisk and compatible atomicGroup boundaries for interim reviews.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | GitHub Issue or stories.json and spec context; optional autonomous/worktree inputs                                                                                                   | Isolated worktree and plan with task dependencies, review boundaries and acceptance mapping                                                                                                                                                                        | 1.16.0  |
| [build-grill-with-docs](skills/build-grill-with-docs/SKILL.md)         | Align implementation plan terminology to the codebase domain model — probes codebase for canonical names, adversarial alignment interview, enriches glossary.md with _Code_: annotations, routes ADRs via three-criteria test and target-repository ADR path lookup. (interactive)                                                                                                                                                                                                                                                                                                                                                                      | plan.md from specs/\<key\>-\*/; optional prd.md, design.md, decisions.md, glossary.md from spec folder; `MAKATO_BUILD_ROOT` and optional `MAKATO_ORCHESTRATE_ROOT`.                  | Enriched specs/\<key\>-\*/glossary.md with _Code_: annotations for codebase conflicts; ADRs created for hard-to-reverse decisions in the target repository.                                                                                                        | 1.8.0   |
| [build-implement-tdd](skills/build-implement-tdd/SKILL.md)             | Execute a refined plan with task-scoped TDD — RED/GREEN only. RED writes/extends task tests and runs only this coder's added/changed test files (plus `TRACER_TEST_NAME` when set) with one targeted command from `GATE_COMMANDS`, preserving the runner prefix, to confirm the intended failure. GREEN adds minimum production code and reruns that same command; all targeted tests must pass. No INTEGRATE, full-suite VERIFY, coverage, or repo-wide lint. Tracer bullet uses the targeted tracer test. (autonomous)                                                                                                                                | plan.md with tdd-mode tasks in specs/\<key\>-\*/; optional --autonomous flag and WORKTREE_PATH.                                                                                      | Working code with targeted task tests passing; build-review owns independent review and bounded repair checks, while build-verify owns whole-change gates (integration and coverage CI-owned when the repo's CI runs them); JSONL entries appended to build.jsonl. | 1.17.0  |
| [build-implement-goal](skills/build-implement-goal/SKILL.md)           | Execute goal-mode tasks from a refined plan — BUILD → VERIFY RUNTIME → TEST → targeted VERIFY (task tests plus existing tests exercising changed files, against the reused branch baseline; no suite or coverage run). For UI, config, or migration work where implementation must exist before tests can be written. (autonomous)                                                                                                                                                                                                                                                                                                                      | plan.md with goal-mode tasks in specs/\<key\>-\*/; optional --autonomous flag and WORKTREE_PATH.                                                                                     | Working code with tests written after runtime verification; JSONL entries appended to build.jsonl.                                                                                                                                                                 | 1.10.0  |
| [build-simplify](skills/build-simplify/SKILL.md)                       | Review implemented code for complexity that does not serve the acceptance criteria — premature abstractions, unnecessary wrappers, dead code, over-indirection. Interactive by default; auto-approves SIMPLIFY findings under --autonomous. Runs no tests when nothing was applied; otherwise only tests exercising the touched files. (interactive)                                                                                                                                                                                                                                                                                                    | Current branch diff vs main; plan.md for acceptance criteria reference; optional --autonomous flag and WORKTREE_PATH.                                                                | Simplified code in working tree; SIMPLIFY findings applied or ESCALATE findings surfaced via R1.                                                                                                                                                                   | 1.5.0   |
| [build-review](skills/build-review/SKILL.md)                           | Adversarial review with lossless invariant history, independent blocker confirmation, bounded local repairs/redesign, durable recovery and fingerprinted delta evidence. Blockers need an AC, constraint or reproduction; new MAJORs outside repairs carry over to follow-up issues; clean full-rank/all-AC/no-change certification remains mandatory; checkpoint reviews are nonfinal and Deep sampling needs matching qualification.                                                                                                                                                                                                                  | Current tracked/untracked working tree, plan, WORKTREE_PATH; optional completed-task checkpoint IDs                                                                                  | Zero unresolved blockers and durable per-AC transport, or explicit blocked/cap failure; no commits                                                                                                                                                                 | 1.11.0  |
| [build-verify](skills/build-verify/SKILL.md)                           | Whole-change gate pipeline: sensors at CI scope → build/lint from Gate 0 hook results → unit (collecting coverage) → integration (local, or CI-owned when CI runs it) → coverage report without re-running tests; a locally enforced threshold miss adds edge-case tests for the lowest-covered files. Pytest gates run in parallel (pytest-xdist) and repair re-checks triage incrementally (pytest-testmon) via `shared/pytest_accel.py`. Does not fix code-level failures itself; bounded coder verify-repair loop with delta diff review, `MAKATO_MAX_REPAIR_ROUNDS` default 3; exhaustion → HALT-002; structural escalation → refine. (autonomous) | Current working tree; optional --autonomous flag, WORKTREE_PATH, `MAKATO_BUILD_ROOT`, gate commands, and recorded implementation baseline.                                           | Gate results and coverage report; repair rounds and unresolved findings logged in build.jsonl.                                                                                                                                                                     | 1.17.0  |
| [build-sensors](skills/build-sensors/SKILL.md)                         | Run pre-commit sensors against staged/all/changed/branch files, parse findings, dispatch sensor-fixer agent within one shared repair budget (max_loops=5). Implements gate-0 of the build pipeline. (autonomous)                                                                                                                                                                                                                                                                                                                                                                                                                                        | scope (staged\|all\|changed-vs-main\|branch), spec_key for build.jsonl path; pre-commit config in target project.                                                                    | Clean pre-commit run; residual findings carried over to draft PR; JSONL audit entries.                                                                                                                                                                             | 1.3.0   |
| [build-resolve-finding](skills/build-resolve-finding/SKILL.md)         | Per-finding decision tree resolving a single sensor finding via 4 branches — autofix, tech-skill route (action skill or autofix-then-skill fallback), safe-automated action (redact/upgrade/suppress), or carry-over to draft PR. (autonomous)                                                                                                                                                                                                                                                                                                                                                                                                          | Single normalized sensor finding from sensor-fixer; finding-routes.json for routing; target file path.                                                                               | Structured outcome: branch taken, fix applied or carry-over recorded; JSONL entry appended.                                                                                                                                                                        | 1.1.0   |
| [build-fix-security](skills/build-fix-security/SKILL.md)               | Per-finding security repair engine dispatched by build-resolve-finding for bandit:\*, safety:\*, and pip-audit:\* findings. CWE-keyed 4-branch decision tree (autofix / refactor / suppress / carry-over). Never invoked directly by the user. (autonomous)                                                                                                                                                                                                                                                                                                                                                                                             | Single normalized bandit/safety/pip-audit finding plus `MAKATO_BUILD_ROOT`.                                                                                                          | In-place code edit or suppression comment or carry-over record; structured outcome returned to caller.                                                                                                                                                             | 1.1.0   |
| [build-fix-types](skills/build-fix-types/SKILL.md)                     | Per-finding type-error repair dispatched by build-resolve-finding for pyright:\* or mypy:\* findings — 6-branch decision tree (narrow / annotate / TypeVar/Generic / Protocol / cast / type:ignore-with-justification). Never invoked directly by the user. (autonomous)                                                                                                                                                                                                                                                                                                                                                                                | Single normalized pyright/mypy finding plus `MAKATO_BUILD_ROOT`.                                                                                                                     | In-place type annotation or guard edit; structured outcome returned to caller.                                                                                                                                                                                     | 1.2.0   |
| [build-push-to-git](skills/build-push-to-git/SKILL.md)                 | Create atomic conventional commits from the plan's task structure and push the feature branch to remote. One commit per logical task, individually bisectable. Confirms push before affecting remote. (interactive)                                                                                                                                                                                                                                                                                                                                                                                                                                     | Verified working tree; plan.md for task-to-commit mapping; optional --autonomous flag and WORKTREE_PATH.                                                                             | Feature branch pushed to remote; commit history maps to plan tasks.                                                                                                                                                                                                | 1.6.0   |
| [build-create-pr](skills/build-create-pr/SKILL.md)                     | Generate a pull request from the pushed feature branch. Drafts PR description from spec artifacts — acceptance criteria map to How to Test, design decisions surface in the description. Renders a machine-readable `## AC Verification` block from build.jsonl so the post-merge agent can mark verified AC checkboxes. Presents draft for approval before opening. (interactive)                                                                                                                                                                                                                                                                      | Pushed feature branch; spec artifacts (prd.md, decisions.md, stories.json); build.jsonl `ac-verification` entry; optional work-item-key, --autonomous flag, and `MAKATO_BUILD_ROOT`. | GitHub PR URL opened with spec-derived description, `makato:ac-verdicts` block, and issue links.                                                                                                                                                                   | 1.11.0  |
| [build-address-pr-comments](skills/build-address-pr-comments/SKILL.md) | Classify and resolve all PR comments — human reviewer feedback and automated bot findings. Four-tier classification (MUST-FIX/SHOULD-FIX/CONSIDER/OUT-OF-SCOPE). Structural feedback escalates to refine. Headless-safe under --autonomous. (interactive)                                                                                                                                                                                                                                                                                                                                                                                               | PR with unresolved review comments; optional work-item-key, --autonomous flag, and WORKTREE_PATH.                                                                                    | Fixes committed and pushed; reply comments posted via gh CLI; OUT-OF-SCOPE items logged as carry-over issues.                                                                                                                                                      | 1.8.0   |
| [definition-of-done](skills/definition-of-done/SKILL.md)               | Canonical, versioned, machine-checkable Definition of Done — 13 automated items enforced by build-verify/build-sensors/build-push-to-git/coder agent; 6 manual items asserted by the PO-agent. Single source of truth referenced across the pipeline.                                                                                                                                                                                                                                                                                                                                                                                                   | `MAKATO_BUILD_ROOT` context for suite-owned helper references; consumed by coder task/repair checks and build-verify gate mapping, plus PO-agent task-completion logic.              | Authoritative DoD checklist (19 items total) returned as structured reference.                                                                                                                                                                                     | 2.7.0   |
| [inject-context](skills/inject-context/SKILL.md)                       | Resolve a list of changed file paths against config/context-bundles.yml and return a deterministic, deduplicated, ordered list of rule-file paths for knowledge-scout to pre-read. Glob-specificity-first ordering; raises HALT-006 when default bundle is absent. (autonomous)                                                                                                                                                                                                                                                                                                                                                                         | List of predicted changed file paths from the current task; config/context-bundles.yml registry.                                                                                     | Ordered list of rule-file paths for knowledge-scout to pre-read; no-match warning surfaced when applicable.                                                                                                                                                        | 1.0.0   |
| [inject-skills](skills/inject-skills/SKILL.md)                         | Resolve a list of changed file paths against the cross-plugin merged skill-bundles.yml registry and return an ordered, deduplicated list of recommended skills. Glob-specificity ordering (D9), OR-substring content hints (D19), target-repo installed-skill subset filter (D10), graceful missing-skill skip (D18); raises HALT-006 when no plugin ships a default bundle. (autonomous)                                                                                                                                                                                                                                                               | List of predicted changed file paths from the current task; every plugin's config/skill-bundles.yml registry; target repo path.                                                      | Ordered list of recommended skill identifiers for the dispatching agent; no-match and missing-skills warnings surfaced when applicable.                                                                                                                            | 1.0.0   |
| [build-fix-ci](skills/build-fix-ci/SKILL.md)                           | Shared autonomous CI repair loop; SHA-bound inspection, all-job diagnostics, TDD/goal/sensor routing, coverage-threshold raise from CI's combined data, review/verify before repair push, resumable private checkpoint.                                                                                                                                                                                                                                                                                                                                                                                                                                 | PR number, repo, worktree, plugin roots, work-item key and spec context                                                                                                              | R1 with current head, CI status, repair rounds and unresolved checks                                                                                                                                                                                               | 1.2.0   |

### Autonomous CI recovery

Autonomous `build-create-pr` creates or reuses the branch's PR, then runs `build-fix-ci` without
another prompt. To resume an existing PR directly:

```text
/makato-build:build-fix-ci <work-item-key> --autonomous
```

Supply `PR_NUMBER`, `REPO`, `WORKTREE_PATH`, `REPO_ROOT` and `MAKATO_BUILD_ROOT` in the dispatch
context. The skill never merges. Source repairs pass review and verification, then update the same
PR. A new push invalidates prior CI approval. Metadata-only fixes do not create empty commits. The
configured OMP roles must be available under lowercase aliases (for example, `REVIEW` uses
`modelRoles.review`). Missing role configuration blocks dispatch; the coordinator does not choose
replacement models or edit OMP configuration.

`MAKATO_MAX_CI_FAILURE_CYCLES=0` (default) keeps repairing while progress is verified; set a
positive ceiling to cap repair rounds. No-progress, permissions, missing secrets, operator
cancellation and pending timeout are explicit blockers, not green results. `MAKATO_CI_WAIT_SECS=600`
and `MAKATO_CI_POLL_INTERVAL=60` control waits. Private checkpoint/logs live under the worktree's
git metadata. Manual PR creation still returns after opening the PR.

## Agents

| Agent           | Model                     | Permission                                                                             | Purpose                                                                                                                                                                                                                                                                                                 | Dispatched by                                   |
| --------------- | ------------------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------- |
| coder           | claude-sonnet-latest      | bypassPermissions                                                                      | Execute TDD tasks with targeted RED/GREEN tests; repair and verify findings in review-repair or verify-repair mode, including coverage-raise edge-case tests.                                                                                                                                           | build-implement-tdd, build-review, build-verify |
| diff-reviewer   | claude-sonnet-latest      | bypassPermissions (disallowedTools: Write, Edit, NotebookEdit — effectively read-only) | Adversarially review the branch diff against acceptance criteria — finds correctness bugs, edge cases, security issues, and contract violations. Returns CRITICAL / MAJOR / SUGGESTION / NITPICK findings plus a per-AC verified/gap verdict (`data.ac_verdicts[]`). Does not apply fixes.              | build-review, build-verify                      |
| gate-scout      | claude-haiku-latest       | bypassPermissions (disallowedTools: Write, Edit, Bash, NotebookEdit — read-only)       | Discover project build, lint, unit, integration, and split coverage collect/append/report commands plus CI ownership (integration lane, coverage gate, sensor scope).                                                                                                                                   | build-verify, build-review                      |
| knowledge-scout | claude-haiku-latest       | bypassPermissions (disallowedTools: Write, Edit, NotebookEdit — read-only)             | Discover project Hard Constraints and Standards from the specs knowledge graph via inject-context (Step 0) → locate SPECS_ROOT → read index → synthesize constraints.                                                                                                                                   | build-refine, build-grill-with-docs             |
| plan-analyst    | claude-haiku-latest       | bypassPermissions (disallowedTools: Write, Edit, Bash, NotebookEdit — read-only)       | Read a refined implementation plan and return a structured context object — task list, architectural layer classification, glossary constraints, tracer_required flag, and reusable codebase patterns.                                                                                                  | build-implement-tdd, build-implement-goal       |
| runtime-qa      | claude-haiku-4-5-20251001 | bypassPermissions: false                                                               | Exercise the built app via Playwright MCP and score against acceptance criteria. CRITICAL findings block build-push-to-git; MAJOR/ADVISORY are advisory. No-op when no runtime surface detected.                                                                                                        | build-runtime-qa skill / PO-agent               |
| sensor-fixer    | claude-sonnet-latest      | Edit/Write restricted to changed-files set captured at dispatch time                   | Outer loop reading parsed sensor findings, running batched deterministic-autofix Phase 0, then dispatching build-resolve-finding per residual finding within the remaining shared build-sensors repair budget. Tier-escalates sonnet→opus on second failure for the same finding (not yet wired, #287). | build-sensors                                   |

## Hooks

| Hook               | Trigger                                                                           | Purpose                                                                                                                                                                                                                                                            |
| ------------------ | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| pre-commit-sensors | PreToolUse on Bash(git commit\*) — blocks the tool call on non-zero exit          | Fast-lane gate: runs pre-commit on staged files before any git commit; blocks the commit and hands off to sensor-fixer on non-zero exit. Restricted to cheap deterministic checks (linters, formatters, secret-regex, filesystem hygiene) with a 30s hard timeout. |
| pre-push           | Stop event after Claude turn (advisory, not blocking)                             | After a git push is detected in the session, warns if the verify gate has not been run since the last implementation. Advisory — does not block the push but surfaces the gap.                                                                                     |
| post-implement     | Stop event after Claude turn — checks build.jsonl for completed implement session | After a successful build-implement-tdd or build-implement-goal session, automatically injects a message causing Claude to continue with /build-simplify without waiting for the user.                                                                              |

## Scripts

- `shared/build-log.sh` — Append a JSONL entry (or batch of entries via --batch stdin mode) to
  specs/\<key\>-\*/build.jsonl. Worktree-aware: derives REPO_ROOT from the common git directory so
  entries always land on the main checkout.
- `shared/default-branch.sh` — Resolve the remote-tracking ref of the repository's default branch
  (e.g. origin/main). Used by build-review and build-simplify to diff against the correct
  integration target, avoiding stale local branch issues.
- `shared/log-bypass.sh` — Append a canonical autonomous_bypass JSONL entry to build.jsonl when a
  skill takes an autonomous default instead of prompting the user.
- `shared/human_questions.py` — Batched human-questions helper for
  `build-grill-with-docs --autonomous`: `post` writes ONE issue comment with every open question
  (options + recommendation), moves the board card to Blocked and writes
  `awaiting-answers-<N>.json`; `status`/`wait` watch the card (moved back to Ready or In progress =
  answered); `collect` merges the replies per question (the recommended option fills the gaps);
  `resolve` retires the marker. Stdlib only, Python 3.9+.
- `shared/test_human_questions.py` — Unit + lifecycle tests for human_questions.py against a fake
  GitHub.
- `shared/inject_context.py` — Python implementation of the inject-context bundle resolver — given
  changed file paths and context-bundles.yml, returns ordered rule-file paths for knowledge-scout.
- `shared/test_inject_context.py` — Unit tests for inject_context.py.
- `shared/inject_skills.py` — Python implementation of the inject-skills bundle resolver —
  aggregates every plugin's skill-bundles.yml, applies glob-specificity ordering (D9), content-hint
  predicates (D19), and the installed-skill subset filter (D10), and returns ordered recommended
  skills for the dispatching agent.
- `shared/test_inject_skills.py` — Unit + integration tests for inject_skills.py.
- `shared/review_scope.py` — Review-scope helper for build-review/build-verify: `snapshot` captures
  the uncommitted working tree as a tree id (throw-away index, real index untouched), `delta` lists
  what a repair touched plus the changed files that test or reference it, `changed_lines()` gives
  the post-image hunks that decide carry-over, `materialize` checks a snapshot out into a detached
  worktree and `release` removes it. `decide` proposes scopes, while the persisted
  `review_loop.py gate` (driven by `review_loop.py step`) remains authoritative: a repair delta
  cannot certify the branch, a clean full-rank pass can, and later edits then need only a delta of
  what changed since it. `MAKATO_REVIEW_SCOPE=full` restores a full review on every pass.
- `shared/test_review_scope.py` — Tests for review_scope.py against real temporary git repositories.
- `shared/review_loop.py` — Lossless raw/constituent finding history and persisted deterministic
  gate, independent confirmations/dispositions, recurrence and bounded repair decisions. It demotes
  blockers without an AC/constraint/reproduction basis, carries new MAJORs outside repairs over,
  routes hotspots and recurrences to redesign, records one owner decision (`decide`), re-pins the
  base after upstream merges (`rebase`), pins the reviewer model, and writes a
  `<key>.review-status.md` resume file. `checkpoint-receipt` validates nonfinal task review;
  `lenses` keeps experimental sampling off without matching qualification. Corrupt/incompatible
  state never silently resets history.
- `shared/review_runtime.py` — Durable native-process launch, epoch/run-identity fencing,
  worktree-wide writer ownership, receipt validation, safe cancellation and recovery. Use `status`,
  `reconcile`/`resume`, `wait`, `accept`, and `recover-worktree`; exact commands and authorization
  rules are in `AUTONOMOUS-MODE.md` § Durable review runtime recovery.
- `shared/review-runtime-smoke-tests.sh` — Executes real launcher/worker recovery and nonfinal
  checkpoint-to-final-full flows with disposable controlled children, never an LLM substitute. A
  separate CI job runs this native smoke on Python 3.10; the repository's pytest harness uses Python
  3.15. Review helpers pin their Ruff target to 3.10 so formatting cannot introduce newer exception
  syntax into target-repository execution.
- `shared/test_review_loop.py` — Tests for review_loop.py against real temporary files and git
  repositories.
- `shared/review_eval.py` — Paired full-workflow measurement and release qualification; oracle data
  goes only to the independent assessor. Missing corpus, evidence or holdout fails closed.
- `shared/pytest_accel.py` — Makes gate-scout's pytest commands parallel (pytest-xdist) and, for
  repair triage, incremental (pytest-testmon). `detect`, `install`, `rewrite` and `reset`; `rewrite`
  returns the accelerated command plus the `serial_command` to fall back to. A Coverage.py
  `coverage run … -m pytest` is translated to `python -m pytest -n N --cov` (pytest-cov), which
  writes the same `.coverage` data; options without a pytest-cov counterpart,
  `parallel`/`concurrency` in the coverage config, compound shell commands and `--pdb` keep the
  command as it is. Controlled by `MAKATO_PYTEST_ACCEL=off`, `MAKATO_PYTEST_WORKERS` and
  `MAKATO_PYTEST_XDIST_INTEGRATION=1`.
- `shared/test_pytest_accel.py` — Tests for pytest_accel.py rewrite rules and state handling.
- `shared/parse-sarif.py` — Normalise diagnostic output from various linters/checkers (including
  SARIF format) into a unified Finding stream for sensor-fixer. Emits the canonical Finding shape
  documented in `shared/finding-schema.md`.
- `shared/finding-schema.md` — Single source of truth for the normalised Finding shape flowing
  through the sensor loop (build-sensors → sensor-fixer → build-resolve-finding → fixers). Linked
  from all four loop artefacts.
- `shared/finding-schema-smoke-test.sh` — Contract test guarding the Finding schema: asserts
  parse-sarif.py's emitted keys equal the documented canonical set, the loop docs carry no forbidden
  field names (rule_id/fixable/Finding-level file), and the reference doc is linked from every
  artefact. Wired into validate.yml (#230).
- `shared/autonomous-propagation-smoke-tests.sh` — Smoke tests verifying that --autonomous flag
  propagates correctly across cross-skill dispatches.
- `shared/build-log-batch-smoke-tests.sh` — Smoke tests for build-log.sh --batch mode.
- `shared/default-branch-smoke-tests.sh` — Smoke tests for default-branch.sh resolution logic.
- `shared/halt-codes-smoke-tests.sh` — Smoke tests verifying HALT code emission from build skills.
- `shared/log-bypass-smoke-tests.sh` — Smoke tests for log-bypass.sh.
- `shared/pr-comments-smoke-tests.sh` — Smoke tests for PR comment classification and reply logic in
  build-address-pr-comments.
- `shared/worktree-path-propagation-smoke-tests.sh` — Smoke tests verifying WORKTREE_PATH is
  propagated and used correctly across autonomous skill dispatch.

## Qualify review optimizations before enabling them

Use `shared/review_eval.py` with an adjudicated corpus, pinned model/settings and independent
reviewer/assessor commands. Set `EVAL_TIMEOUT_SECS` to the authorized **whole-workflow** limit, not
a scanner or waiting-cell deadline:

```bash
REVIEW_CONFIGURATION_JSON="$(python3 "$MAKATO_BUILD_ROOT/shared/review_eval.py" configuration \
  --model "$EXACT_MODEL_VERSION" --settings "$REVIEW_SETTINGS_JSON" \
  --source-root "$MAKATO_BUILD_ROOT" --orchestrate-root "$MAKATO_ORCHESTRATE_ROOT")"
REVIEW_CONFIG_FINGERPRINT="$(printf '%s' "$REVIEW_CONFIGURATION_JSON" | jq -er '.fingerprint')"
python3 "$MAKATO_BUILD_ROOT/shared/review_eval.py" validate --manifest "$EVAL_MANIFEST"
python3 "$MAKATO_BUILD_ROOT/shared/review_eval.py" run \
  --manifest "$EVAL_MANIFEST" --baseline "$BASELINE_ARGV_JSON" \
  --candidate "$CANDIDATE_ARGV_JSON" --assessor "$ASSESSOR_ARGV_JSON" \
  --model "$EXACT_MODEL_VERSION" --settings "$REVIEW_SETTINGS_JSON" \
  --source-root "$MAKATO_BUILD_ROOT" --orchestrate-root "$MAKATO_ORCHESTRATE_ROOT" \
  --baseline-source-root "$BASELINE_BUILD_ROOT" \
  --repetitions 3 --timeout "$EVAL_TIMEOUT_SECS" \
  > "$PAIRED_RUNS_JSON"
python3 "$MAKATO_BUILD_ROOT/shared/review_eval.py" qualify \
  --manifest "$EVAL_MANIFEST" --runs "$PAIRED_RUNS_JSON" --recoveries "$RECOVERY_EVIDENCE_JSON" \
  --model "$EXACT_MODEL_VERSION" --settings "$REVIEW_SETTINGS_JSON" \
  --source-root "$MAKATO_BUILD_ROOT" --orchestrate-root "$MAKATO_ORCHESTRATE_ROOT" \
  > "$QUALIFICATION_JSON"
python3 "$MAKATO_BUILD_ROOT/shared/review_eval.py" verify \
  --qualification "$QUALIFICATION_JSON" --configuration-fingerprint "$REVIEW_CONFIG_FINGERPRINT" \
  --model "$EXACT_MODEL_VERSION" --settings "$REVIEW_SETTINGS_JSON" \
  --source-root "$MAKATO_BUILD_ROOT" --orchestrate-root "$MAKATO_ORCHESTRATE_ROOT"
```

Check every command's exit status. Failed qualification exits 1; invalid/missing evidence exits 2.
Keep the three raw artifact files with the report. `verify` and Deep lens routing rehash their
paths/content, rederive the active model/settings/source inventory, rerun qualification, and compare
the entire report. Editing a report's booleans cannot enable sampling. The canonical inventory in
`review_scope.REVIEW_CONTRACT_PATHS` includes reviewer/coder/return contracts, review
instructions/references, workflow and verification policy, evaluator, gate, scope/runtime helpers,
launcher and the active build/orchestrate operational closure. Obtain the exact namespaced list
with `review_loop.py contract-paths`; do not maintain a second inventory. Configuration v2 hashes
source kind, mode and bytes, not installation paths or inodes. Missing or stale inputs invalidate
qualification. Live ledger v3 and runtime v2 separately freeze both physical root identities;
changing installations requires owner-authorized recovery preserving consumed repair budgets.

`BASELINE_BUILD_ROOT` is an immutable export of the pinned **pre-change build plugin**, not the
candidate checkout or a consumer snapshot. Its full source/prompt inventory is hashed (excluding Git
metadata and generated Python/lint caches). Internal file/directory symlinks are pinned by their
literal target and the inventoried target bytes; external, broken or cyclic links are rejected. Keep
that export and the executable adapters available: qualification and later verification rehash them.
An identical review implementation copied into a different directory is not a baseline.

The manifest uses `schema: review-eval-v2` and `cases[]`. Each case requires a unique `id`,
`split: development|holdout`, `provenance`, `adjudicated_by`, `review_input`, `known_clean`,
`findings[]: {id,severity,oracle}`, and `snapshot: {path,files:{relative_path:sha256}}`. Inventory
the entire isolated snapshot, including untracked context. Any `.git` file/directory at any depth is
rejected; linked-worktree pointers and repository history leak experiment data. Require development
cases, clean holdout, and both CRITICAL and MAJOR blocker holdout coverage. Incident summaries alone
are not a qualified corpus.

Commands are distinct JSON argv arrays, run without a shell in fresh disposable copies per variant
and repetition. Use absolute adapter/input file paths. Interpreter adapters require the absolute
script as their first argument (for example `["python3","/abs/adapter.py","baseline"]`, not `-m`).
Resolved executables and script/file arguments are hashed; changing an adapter invalidates its
measurement even when argv is unchanged. Scanner stdin contains review input and configuration
identity, never oracles. Load the variant's actual `workflow_source_root` and return its
`workflow_source_fingerprint`, separately from the experiment-wide candidate
`configuration_fingerprint`. Return `workflow_complete:true`, total workflow `tokens`, measured
`model`, structured `review`, separate `repair_output`, `workflow_history` and `workflow_stats`.
History starts at `initial-review` and ends at a passed `final-full`; only the last final-full may
pass, and passed reviews have no remaining finding or invariant IDs. Every non-passing review
requires a repair and matching re-review before retrying; failed final-full passes, repairs and
recertification remain in history. Every review event carries unique `finding_ids[]` and stable
`invariant_ids[]`. Re-review/final-full events also carry the current `repair_round`,
`recurrences_after_repair[]` and `repair_regressions[]` as invariant IDs. Stats derive
rounds-to-pass and distinct per-round invariant recurrences/regressions from history. The recurrence
list must contain every previously seen invariant raised again after repair, not an optional subset.
Repair output must agree with the recorded rounds. Requested model aliases alone are not measured
model identity.

The independent assessor receives the oracle, scanner result and an untouched pre-repair snapshot,
not the scanner-mutated tree. Return `tokens`, `adjudicator`, concrete `evidence`, `detected_ids`,
`harmful_false_positives`, `unresolved:false`, `workflow_evidence_verified:true`,
`constituents_complete:true`, `ac_transport_complete:true`, `citations_complete:true`, and
`infrastructure_safe:true`. It must independently validate the whole workflow, including repairs.
Assessment seconds/tokens are recorded separately from measured review-workflow cost.

Recovery evidence binds the same configuration and `incidents[]` with measured `seconds`,
`single_writer`, `durable_result` and concrete `evidence`. Qualification requires every known
candidate blocker detected, no increased harmful clean-case false positives, complete transport,
safe infrastructure, recovery within 300 seconds, and lower median workflow seconds **and** tokens.
Sampling additionally requires marginal confirmed detections beyond baseline. Three paired
repetitions expose variability, not statistical non-inferiority or a reliable p95. Absent real
post-merge evidence, reverts/incidents remain `not_observed`/null, never invented zeroes.

`configuration_fingerprint` binds model/settings/released policy across cases; live
`input_fingerprint` binds branch bytes, merge base and exact source/context/contracts. Keep sampling
OFF until verified qualification, then run a limited pilot before changing defaults. Deterministic
tests and controlled process smoke do not measure LLM recall or the historical 15–20 hour target.

## Shared Resources

- `shared/finding-routes.json` — Sensor finding → action routing table (version 1.1). Maps
  `tool:rule` (see `shared/finding-schema.md`) to action (autofix/skill/autofix-then-skill), cmd,
  and fallback_skill. Consumed by sensor-fixer Phase 0 and build-resolve-finding.
- `shared/baseline-guide.md` — Reference guide for the branch test baseline: run once per branch
  base, recorded with its failing test IDs, and reused by later implementation passes. Distinguishes
  pre-existing failures from session-introduced ones. Recorded or reused by build-implement-tdd and
  build-implement-goal; consumed by build-verify as `BASELINE_FAILURES`.
- `shared/coverage-raise-guide.md` — Coverage-raise procedure for a threshold miss on data that
  covers every lane: rank files lowest coverage first, select up to 5 per round to close the gap,
  write test-only edge-case tests, re-measure. Used by build-verify Gate 5 (coder) and build-fix-ci
  (build-implement-goal recovery task).
- `config/context-bundles.yml` — Bundle registry consumed by inject-context — maps file glob
  patterns to rule-file paths that knowledge-scout should pre-read.
- `agents/RETURN-CONTRACT.md` — R1 envelope spec shared by all build agents — defines the required
  JSON block shape (status, errors, tool_calls_used, data) that every sub-agent must emit as its
  final output.
- `AUTONOMOUS-MODE.md` — Authoritative reference for --autonomous flag propagation across build-\*
  skills — documents activation triggers, per-gate default-taking rules, WORKTREE_PATH
  workspace-isolation contract, and logging requirements.
- `halt-codes.md` — Registry of skill-level HALT codes (uppercase-underscore tokens like
  MISSING_INPUT, BASELINE_BROKEN, PUSH_REJECTED) emitted by build-\* skills in R1 envelopes.
  Distinct from orchestrate-level numeric HALT-NNN codes.

## Notable Governance Files

- `plugins/makato-build/AGENTS.md` — Contributor routing guide — Goal, Build Boundary, What
  Belongs/Does Not Belong, Design Principles, Security Model, Skill Authoring conventions, File
  Structure, Versioning, and PR Checklist.
- `plugins/makato-build/AUTONOMOUS-MODE.md` — Authoritative spec for autonomous mode operation —
  activation triggers, per-gate default-taking rules, WORKTREE_PATH workspace-isolation contract,
  and falsy-check pattern.
- `plugins/makato-build/halt-codes.md` — Skill-level HALT code registry for all build-\* skills —
  uppercase-underscore tokens, their recovery routes, and relationship to orchestrate-level HALT-NNN
  codes.
- `plugins/makato-build/agents/RETURN-CONTRACT.md` — R1 envelope schema spec shared by all agents —
  machine-parseable JSON contract for autonomous PO-agent integration.
- `plugins/makato-build/.claude-plugin/plugin.json` — Plugin manifest with name, description, and
  author (no version field — versioned via release-please + git tags).
- `plugins/makato-build/shared/finding-routes.json` — Routing table mapping sensor tool:rule_id
  pairs to autofix commands or skill routes — the dispatch table for the entire sensor repair
  pipeline.
- `plugins/makato-build/config/context-bundles.yml` — Bundle registry mapping file globs to
  rule-file paths consumed by inject-context to feed knowledge-scout.
- `plugins/makato-build/templates/pr-comment-replies.md` — Reply text templates used by
  build-address-pr-comments to render per-classification replies on resolved PR comments.

## Plugin Connections

| Direction     | Plugin             | What flows                                                                                                                                                                                                                                    |
| ------------- | ------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Consumes from | makato-plan        | stories.json, prd.md, design.md, decisions.md, prototype.html — read from specs/\<key\>-\*/ at session start by build-refine and build-start                                                                                                  |
| Dispatched by | makato-orchestrate | PO-agent dispatches build-refine → build-implement-tdd/build-implement-goal → build-verify → build-push-to-git → build-create-pr → build-address-pr-comments with --autonomous; receives R1 envelopes and HALT codes to drive recovery routes |
| Complements   | makato-orchestrate | Shares `"$MAKATO_BUILD_ROOT/shared/build-log.sh"` for JSONL audit entries; provides inject-context to makato-orchestrate scout agent per task                                                                                                 |

## Prerequisites / MCP Servers

No MCP servers required.

External prerequisites:

- `pre-commit` installed in target project (required by build-sensors and pre-commit-sensors hook)
- `gh` CLI installed for PR creation and comment resolution (build-create-pr,
  build-address-pr-comments)
- Python 3 for `shared/inject_context.py` and `shared/parse-sarif.py`
- Git remote (`origin`) accessible for build-push-to-git and build-create-pr
- `specs/<key>-*/` folder with makato-plan artifacts before build-start/build-refine can run

Runtime roots:

- `MAKATO_BUILD_ROOT` identifies the installed makato-build plugin and is used for every suite-owned
  helper, reference, and schema path. Skills resolve it from `CLAUDE_PLUGIN_ROOT`,
  `OMP_PLUGIN_ROOT`, or `PLUGIN_ROOT` when the caller does not provide it.
- `MAKATO_PLAN_ROOT` is optional. When present, build-create-pr uses it for `created-issues.json`
  schema validation; when absent, that advisory check is skipped rather than probing the consumer
  repository.
- `MAKATO_ORCHESTRATE_ROOT` is required for durable review and qualification. Manual/installed
  flows supply the exact active root explicitly; only the launcher can infer it from a verified
  Git/marketplace source layout. `MAKATO_ORCHESTRATE_SHARED`, when set, must match that root.
  Outside durable review it remains optional for best-effort workflow-state integration.

## Installation

```bash
claude --plugin-dir ./plugins/makato-build
```

## Version

```bash
claude plugin add makato-build --source https://github.com/zstary/makato/tree/main/plugins/makato-build

claude plugin marketplace add https://github.com/zstary/makato/tree/main/plugins/makato-build#stable
claude plugin install makato-build@makato-suite
```

Or interactively via /plugin marketplace add then /plugin install makato-build@makato-suite.
