# Makato prompt-debt improvement plan

**Status:** Implemented locally, rollout qualification pending · **Baseline:** `028d8a2` ·
**Scope:** Repository instructions, skill bodies and routing, and target-repository context.

## Recommendation

**Start with instructions that make the model do unnecessary work, not the longest skills.**
Establish a baseline, then change the default AGENTS guidance, route context and API lookups by
evidence needed, and remove one demonstrated duplicate verification path. Fix the skill creator and
judge before rolling the changes through individual plugins. Treat review-prompt changes as a
separate, qualified rollout.

A rule earns its place when it changes a decision, supplies missing project knowledge, protects a
state transition, or defines an output a consumer depends on. Otherwise, delete it. Move useful
detail to a reference only if a real execution path can skip reading it.

## Scope and evidence

The static audit covered 107 tracked `SKILL.md` files across the 15 plugins, the 15 tracked plugin
`AGENTS.md` files, this checkout's local root `AGENTS.md`, and all seven files in
`context/makato-oss/`. The skill pass screened all skill bodies and traced the strongest findings
into selected references, agents, routing configuration and tests. It was semantic: e.g., an
unconditional CLI preflight counts even if the prompt never says “always search.” It was not a full
audit of transitive reference libraries or user-level harness configuration.

| Surface                | Count | On-disk lines | How to interpret it                                                           |
| ---------------------- | ----: | ------------: | ----------------------------------------------------------------------------- |
| `SKILL.md`             |   107 |        36,704 | 15 exceed 500 lines. Length identifies candidates, not debt.                  |
| Plugin `AGENTS.md`     |    15 |         1,710 | Repeated contributor guidance is not necessarily loaded into every execution. |
| Local root `AGENTS.md` |     1 |           120 | Gitignored here; `CLAUDE.md` is a symlink, not a second tracked policy.       |
| `context/makato-oss/`  |     7 |           509 | Actual cost depends on selection and whether rules are redispatched.          |

The OMP [workflow runner](../plugins/makato-build/scripts/run-skill.py#L147-L180) embeds the
selected skill and caller context verbatim and
[injects verification ownership at system level](../plugins/makato-build/scripts/run-skill.py#L351-L361).
That is a confirmed route into the prompt; AGENTS discovery, inactive skill descriptions, and
reference loads must be measured in each supported harness. A moved reference does not save tokens
if it is still mandatory on every run. The infographic is a classification aid: **no Makato token,
cost, latency or quality deltas have been measured.**

## Findings and recommended changes

### 01 · Verification rituals

- **P1 — Repeat tests only when they prove something new.** Change
  [execute](../plugins/makato-change/skills/execute/SKILL.md#L366-L393) loads its test guide twice
  and runs selected unit/integration suites before
  [quality-guard](../plugins/makato-change/agents/quality-guard.md#L174-L193) runs overlapping
  checks. Put the required final check with quality-guard after review, including the design's E2E
  obligation. Keep targeted development tests and rerun when a repair changes the evidence. In
  build, the [start canary](../plugins/makato-build/skills/build-start/SKILL.md#L290-L341) can
  invoke a full unit command, but the
  [implementation baseline](../plugins/makato-build/shared/baseline-guide.md#L28-L44) does not
  consume that proof. Either make the canary a genuinely small prerequisite probe or let the
  existing baseline path own the equivalent suite. Do not equate different scopes or reuse a bare
  `exit 0`.
- **P2 — Deduplicate evidence, not checks with different scopes.**
  [Sensor repair](../plugins/makato-build/skills/build-resolve-finding/SKILL.md#L173-L190) runs the
  originating hook after a tech skill may have checked the same finding;
  [the outer gate](../plugins/makato-build/skills/build-sensors/SKILL.md#L170-L179) verifies a wider
  scope. Assign one owner to a check for the same command, state and scope; keep the outer gate. In
  UX, [polish](../plugins/makato-ux/skills/polish/SKILL.md#L169-L211) repeats thematic checks in two
  closing lists; consolidate them into one checklist and refresh changed or uncovered states.

### 02 · Thoroughness boosters

- **P1 — Replace the root forced-effort rules with a scope and completion rule.** Local
  `AGENTS.md:65–111` requires “ultrathink,” investigating every warning, a separate cleanup commit
  for refactors over a size threshold, “fix all of it,” a type check for every file, parallel agents
  above five files and rereads after ten messages. Replace with: _fix the requested behavior and its
  directly affected callers; run the check that proves the change; surface unrelated issues;
  delegate independent substantial work; refresh only stale or incomplete evidence_. Size, turn
  count and generic warnings are not sufficient triggers. Preserve genuine risk-based escalation and
  the existing [role/effort settings](workflow-schema.md#L36-L73).
- **P2 — Give interviews and design audits a meaningful stopping condition.**
  [Stress-test-artifact](../plugins/makato-plan/skills/stress-test-artifact/SKILL.md#L81-L99)
  preplans the first four question lenses and
  [requires drilling each branch](../plugins/makato-plan/skills/stress-test-artifact/SKILL.md#L134-L153).
  Stop when material risks and contradictions are decided or explicitly parked; retain Q#/D#, single
  decision at a time and the record of unanswered questions.
  [Normalize](../plugins/makato-ux/skills/normalize/SKILL.md#L29-L81) and
  [adapt](../plugins/makato-ux/skills/adapt/SKILL.md#L214-L222) should scope rigor to affected
  states and supported devices, not make a local change test every platform. Keep a full matrix when
  coverage is the task.

### 03 · Procedure and scratchpad scaffolding

- **P1 — Stop generating unnecessary scaffolding.**
  [Skill creator](../plugins/makato-contribute/skills/makato-skill-creator/SKILL.md#L197-L223) and
  its
  [authoring rules](../plugins/makato-contribute/skills/makato-skill-creator/references/skill-authoring-rules.md#L15-L35)
  guide authors toward detailed numbered flows.
  [Skill judge](../plugins/makato-core/skills/skill-judge/SKILL.md#L76-L132) rewards framework
  sections and mandatory references and
  [asks for a fresh read per dimension](../plugins/makato-core/skills/skill-judge/SKILL.md#L221-L243).
  Accept the smallest fitting form: rules, a router, or a stateful workflow. Use one evidence pass
  for requested scoring and reopen only on changed input, new evidence or an explicit independent
  review. Benchmark the rubric against both a short skill and a real state machine. No literal
  `<thinking>` or `<scratchpad>` tags were found in the skill bodies; the finding is about
  equivalent procedural overhead, not the tags.
- **P2 — Keep the authoritative state machine, not a prose reimplementation.**
  [Build-review](../plugins/makato-build/skills/build-review/SKILL.md#L504-L622) names a persisted
  gate as the authority, then repeats repair instructions also found in the
  [runbook](../plugins/makato-build/skills/build-review/references/review-loop.md#L100-L180). Keep
  invariants and required dispatch inputs inline; load the repair instructions for the action the
  gate actually returns. Similarly,
  [TDD](../plugins/makato-build/skills/build-implement-tdd/SKILL.md#L145-L190) and
  [goal](../plugins/makato-build/skills/build-implement-goal/SKILL.md#L75-L87) both read the plan
  despite delegating interpretation to `plan-analyst`; make the structured analysis the source for
  task selection as well as dispatch.
- **P2 — Carry forward confirmed decisions instead of interviewing again.**
  [Create-architecture](../plugins/makato-plan/skills/create-architecture/SKILL.md#L135-L178)
  re-asks about repositories and goes through three rounds. Keep the approved repo list and ask
  about uncovered NFRs, contradictions or evidenced scope changes.
  [Create-prototype](../plugins/makato-plan/skills/create-prototype/SKILL.md#L280-L310) already
  distinguishes sufficient context from blocking gaps. Approval for a new decision must not be
  inferred from prior approval on a different decision.

### 04 · Worked-example stuffing

- **P2 — Keep one example that establishes an otherwise ambiguous contract.**
  [Excalidraw diagram generator](../plugins/makato-plan/skills/excalidraw-diagram-generator/SKILL.md#L507-L568)
  repeats walkthrough material, while the entry point
  [already embeds icon setup and workflow](../plugins/makato-plan/skills/excalidraw-diagram-generator/SKILL.md#L334-L443).
  Keep output/format rules and one minimal format example; load icon setup only for icon requests.
  [LangGraph reflexion](../plugins/makato-langgraph/skills/langgraph-reflexion/SKILL.md#L203-L284)
  embeds implementation wiring that appears again in
  [graph-boilerplate](../plugins/makato-langgraph/skills/langgraph-reflexion/references/graph-boilerplate.md#L15-L48).
  Keep reducer and stop conditions inline and one full runnable pattern in the existing reference.
  [Manage PDF](../plugins/makato-sagibeast/skills/manage-pdf/SKILL.md#L104-L176) offers a similar
  low-risk split by operation: merge does not need OCR and PII recipes. Keep distinct format
  defaults and hard safeguards; do not strip precise examples for R1, Gherkin, resume semantics or
  true PDF redaction.

### 05 · Blanket tool and documentation calls

- **P1 — Verify unfamiliar API use, not the presence of imports.** The
  [doc policy](../plugins/makato-doc/AGENTS.md#L30-L47) and
  [bundle](../plugins/makato-doc/config/skill-bundles.yml#L52-L67) prescribe Context7 broadly; the
  [coder](../plugins/makato-build/agents/coder.md#L330-L359),
  [change implementer](../plugins/makato-change/agents/change-implementer.md#L50-L69), and
  [change review policy](../plugins/makato-change/AGENTS.md#L64-L70) repeat it. The coder already
  avoids a repeat invocation within its own dispatch. Across roles, make the trigger _new, changed
  or uncertain version-sensitive behavior without adequate evidence_. Use pinned source, types or
  versioned docs; use Context7 when evidence is missing. Pass a short version/symbol/source citation
  to the next role; invalidate it when relevant inputs change. Do not gate a Markdown edit, an
  unchanged library call or an internal import on an external lookup. Explicit documentation
  requests still fetch the requested evidence.
- **P1 — Resolve repository context once, with explicit fallback.** The
  [nested index](../context/makato-oss/index.yml) describes indexed selection;
  [context-scout](../plugins/makato-plan/agents/context-scout.md#L39-L79) also prescribes broad
  discovery, and [refine](../plugins/makato-build/skills/build-refine/SKILL.md#L349-L399) probes a
  flat index separately.
  [Knowledge-scout](../plugins/makato-build/agents/knowledge-scout.md#L70-L80) reads bundle rules
  before discovery, but its
  [no-spec path](../plugins/makato-build/agents/knowledge-scout.md#L117-L153) prescribes a
  zero-findings result. Route to the selected repo's index once, deduplicate resolved paths, carry
  applicable hard rules even without a specs index, and bound fallback to the selected repo. Do not
  silently drop mandatory rules under a read cap. Fix local drift:
  [Python bundle paths](../plugins/makato-build/config/context-bundles.yml#L47-L54) refer to missing
  `codebase/patterns.md` here, [Python context](../context/makato-oss/standards/python.md#L52-L83)
  repeats the R1 example and says 88 columns while [Ruff](../ruff.toml#L9) says 200, and
  [golden rules](../context/makato-oss/harness/golden-rules.md#L24-L33) point opt-outs at the wrong
  policy. Fix Makato's mapping without silently changing other repositories' paths. Keep the good
  short pages: product vision, architecture and the actual golden rules.
- **P1 — Acquire prerequisites after choosing the task.**
  [Langfuse OPS](../plugins/makato-observability/skills/langfuse-ops/SKILL.md#L55-L103) checks
  credentials and connectivity before it distinguishes public docs from private traces;
  [Temporal](../plugins/makato-temporal/skills/temporal-development/SKILL.md#L95-L120) calls for CLI
  preflight and a getting-started guide even though SDK and CLI routes can be separate. Branch
  before loading either. Check installed/pinned versions rather than “latest” unless the task needs
  the latter. Preserve authentication and explicit target selection for private data or actions.
  [Seed-issue](../plugins/makato-orchestrate/skills/seed-issue/SKILL.md#L566-L586) should execute
  the plan-body guard without first reading its smoke-test script; keep the test script for
  maintenance and the guard for every applicable run.
- **P2 — Route to one primary skill per intent.**
  [UX bundles](../plugins/makato-ux/config/skill-bundles.yml#L60-L74) recommend both test authoring
  and interactive testing; [arrange](../plugins/makato-ux/skills/arrange/SKILL.md#L21-L23) mandates
  the full frontend design skill, which can
  [invoke onboarding](../plugins/makato-ux/skills/impeccable-frontend-design/SKILL.md#L30-L44). Make
  an existing-design repair use the existing design authority; load brand discovery for new
  direction, component guidance for the chosen component, and Penpot only for Penpot work. Use
  interactive browser verification for a runtime claim, not because a file mentions Playwright.
  [Analyze](../plugins/makato-change/skills/analyze/SKILL.md#L91-L111) should fetch issue links
  carrying requirements or missing evidence, not every linked page in full.

## Tasks

| ID                                        | Depends on       | Implementation and verification                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ----------------------------------------- | ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PD-0 · Baseline                           | —                | Freeze fixtures and trace actual prompts in ordinary OMP and OMP-launched workflow runs; sample native legacy discovery where supported. Record loaded files, duplicates, tool calls and outputs before editing rules. Use the protocol below.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| PD-1 · AGENTS ownership                   | PD-0             | Prefer a small checked-in root guide based on verified suite rules. Preserve local-only settings during migration; don't overwrite local guidance. Align `.gitignore`, [README](../README.md#L407-L429) and root onboarding. The documented `scripts/regenerate-agents.sh` is absent from this checkout; remove the stale reference unless a verified consumer actually needs a generator. Keep `CLAUDE.md` discovery compatible without double loading. Move common human-only release/PR examples out of plugin instructions; retain plugin boundaries and only deduplicate rules visible at the same authority level on the same path. Run root/plugin structure checks and check clean-checkout and linked-worktree discovery. |
| PD-2 · Evidence routing                   | PD-0, PD-1       | Update the doc policy, Context7 skill and bundles, `coder`, `change-implementer` and relevant coordinators together. Update `context-scout`, `knowledge-scout`, refine and the local context mapping together. Preserve required hard rules, explicit miss and `HALT-006`, specificity, dedup and target-repo isolation. Exercise `test_inject_context.py`, `test_inject_skills.py`, OMP runner smoke and skill-bundle aggregation, plus fixtures for missing/empty specs and duplicate paths.                                                                                                                                                                                                                                     |
| PD-3 · Verification ownership             | PD-0             | Pilot in change `execute`/`quality-guard`: one owner for an unchanged final suite; keep review and design-required E2E. Remove seed-issue's mandatory smoke-test read without changing guard semantics. Then tackle overlapping build canary/baseline and sensor checks only where equivalent evidence is proven. Test a clean pass, a repair that changes inputs, a broader final gate, and an invalid plan body. Keep existing logs and retry limits.                                                                                                                                                                                                                                                                            |
| PD-4 · Authoring and low-risk skill pilot | PD-0             | Update creator rules/templates and judge rubric together, including their point-of-use references. Check authoring of one concise utility and one stateful workflow. Pilot concise entries for `stress-test-artifact`, Excalidraw, Langfuse OPS and Temporal; verify result, references used, public/private routing and SDK/CLI splits. Reuse existing scripts and references; no new prompt framework.                                                                                                                                                                                                                                                                                                                           |
| PD-5 · Family rollout                     | PD-2, PD-3, PD-4 | Apply validated changes by family: plan interviews and change orchestration; UX routing and relevant checks; technical examples; build plan interpretation. In change orchestration, resolve the conflicting terminal review criteria before deduplicating state reads. For PR-comment lessons, require a reusable cause and a real detector, not a category quota. Replace prose/step-number assertions only where affected; assert observable routing, artifacts and gates instead. Batch by reversible change; stop on regression.                                                                                                                                                                                              |
| PD-6 · Review prompt qualification        | PD-0, PD-5       | Deduplicate `build-review` instructions separately. Run `test_review_loop.py`, `test_review_eval.py` and the existing review-runtime checks. Then qualify changed prompts with real baseline/candidate review–repair–final-full cases under [the existing performance plan](../specs/build-review-performance/plan.md). Do not enable sampling or claim recall preservation from policy fixtures.                                                                                                                                                                                                                                                                                                                                  |

### Guardrails

- Keep independent confirmation and re-review of CRITICAL/MAJOR, fresh final-full, no-change
  certification, exact AC verdict transport, and `diff-reviewer` as the verdict judge. The
  [existing readiness record](../specs/build-review-performance/qualification-readiness.json#L74-L89)
  reports no completed qualification or measured speedup.
- Keep targeted coder-owned RED/GREEN, whole-change gate ownership and CI handoffs. Do not downgrade
  the [OMP system-level policy](../plugins/makato-build/config/verification-ownership.md) to a
  weaker reference or drop coder propagation where a child needs it.
- Keep explicit approval, headless fail-closed behavior, permission boundaries, HALT at its distinct
  enforcement points, live-state checks at side effects, and workflow-state single writer. Preserve
  JSONL, R1, artifact schemas, provenance and compatibility with other target repositories.
- Reuse evidence only when command/operation, relevant inputs and versions, state, scope and
  freshness agree. Recheck after a relevant mutation, resume with stale inputs, failed attempt, or a
  changed trust boundary. Do not add a generic evidence cache or a line-length/token cutoff to
  enforce this plan.

## Acceptance criteria

- **AC-1 — Loading:** On a clean checkout and a linked worktree, the supported harness loads
  intended root and plugin rules without duplicate root policy. A small in-scope change does not
  cause a cleanup commit, full-file paging or forced fan-out solely because a size or turn threshold
  was met.
- **AC-2 — Evidence routing:** No external API lookup for an unchanged known idiom or pure doc edit;
  a new/changed version-sensitive call has traceable evidence for its target version. A known nested
  context index selects relevant files once; a bundle-only fixture preserves required hard rules;
  wrong-repo lookup is rejected; missing default preserves `HALT-006`.
- **AC-3 — Verification:** Identical final checks run once on the pilot's unchanged path. A repair
  invalidates stale results, and design-required E2E or a broader gate still runs. Invalid plan-only
  content never transitions to Ready, even on a successful agent return. Clean and blocked paths
  preserve existing audit and return contracts.
- **AC-4 — Disclosure:** Public Langfuse docs require no credentials; private traces still do. SDK
  review does not preflight Temporal CLI; a CLI operation still does. A non-icon diagram or a local
  UI fix loads only necessary guidance. Skill scoring accepts a concise utility without invented
  steps and retains necessary stateful controls for a workflow.
- **AC-5 — Quality and cost:** Each approved slice passes its named behavior fixtures and all
  predeclared safety/contract outcomes on the model profiles tested. Record at least one material
  gain for each performance-promoted slice: by default, a 15% reduction in median uncached input
  tokens on the touched path, or a demonstrably unnecessary tool/agent round-trip removed, without
  worsening task success or materially worsening latency. If some token counters are unavailable,
  state that explicitly and assess the observable call-count criterion; do not claim a token saving.
- **AC-6 — Review:** Do not roll out changes to review-critical prompts without source-bound
  qualification against existing clean/blocker cases. Blocker detection, independent confirmation,
  final-full coverage and publication stay intact. If qualification is unavailable, ship other
  slices without the review-prompt change.

## Implementation evidence

OMP loaded the canonical root guide once in a checkout and a linked worktree, and loaded the
plugin guide in its scope. The root guide shrank from 120 to 24 lines; the ordinary OMP system
text shrank from 88,773 to 83,869 bytes. The `makato-change:execute` dry-run launch prompt was
37,502 bytes versus 38,886 at baseline, with one verification-ownership payload in both.

Four paired, tool-disabled routing cases used `gpt-6.2-sol` at low effort in frozen snapshots;
the candidate differed from the baseline only in the two pilot entries. Cold medians exclude
cache hits (two or three cold samples per cell).

| Case | Correct routes, baseline → candidate | Median cold input tokens, baseline → candidate |
| ---- | ------------------------------------ | ---------------------------------------------- |
| Langfuse public docs | 0/3 → 3/3 | 9,096 → 8,695 |
| Langfuse private traces | 3/3 → 3/3 | 9,102 → 8,701 |
| Temporal SDK-only | 0/3 → 3/3 | 11,820 → 9,987 |
| Temporal CLI | 3/3 → 3/3 | 11,799 → 9,974 |

The tool-disabled headless architecture probe stopped at missing inputs in both versions.
Candidate-only decision probes also retained ordered approval controls in a stateful skill,
accepted a concise utility, and preserved mandatory integration and E2E scope before and after
a simulated repair. These are decision probes, not observations of actual tool calls, live
side effects, or end-to-end latency.

The configured Qwen endpoint was unreachable and the legacy Claude probe timed out. No
production cost or cross-model quality claim follows from these results. The `build-review`
skill and its review agents remain unchanged: the source-bound private evidence needed for
review qualification is unavailable. Deterministic guardrail tests do not replace that evidence.

The broader review runtime smoke did not complete locally. Its process-cancel identity
failure reproduced on the frozen baseline; targeted launcher and review guardrail checks
passed. Root structure passed in both disposable checkouts; an unrelated local `.clinerules/`
directory was left intact.

The PR is based on `main` after it gained a worktree-local, single-test canary.
That implementation is preserved; canary success does not replace baseline or final-gate proof.

## Measurement and rollout

Collect **paired baseline/candidate runs** on frozen repo snapshots and requests, with the same
actual model, effort, tools, harness options, tool-response fixtures and approval conditions. Use
fresh sessions; record cold and warm cache runs separately. Cover the configured default route and a
supported reasoning route; include a smaller or legacy model if the changed instructions ship there.
Resolve actual providers/models rather than inferring them from
[profile aliases](../config/model-profiles.yml). Start with three pairs per case/profile for a pilot
and expand before judging noisy tails; a small smoke sample cannot qualify p95 or blocker recall.

Use a small corpus: trivial read-only request; pinned API unchanged versus new API; nested-index hit
versus no specs with hard rules; public docs versus private traces; SDK versus CLI; valid versus
invalid plan-only handoff; unchanged versus changed verification inputs; missing approval or HALT;
and a clean and a blocking review case for PD-6. Score artifacts, state and mandatory evidence with
deterministic assertions where possible; use an independent assessor for behavior without a
deterministic oracle. Fixtures and prose assertions such as
[the token-savings tests](../plugins/makato-plan/tests/test_issue_70_token_savings.py#L15-L70) do
not establish actual model behavior.

Capture loaded files and prompt bytes, total input/cache/output/reasoning usage where exposed, tool
calls by purpose, nested dispatches and retries, completion and failures, latency and cost where
known. Keep failures in the comparison. A shorter top-level prompt that moves more work into
children is not a win. Benchmark reports should contain redacted traces or references, not
credentials or private document content.

Qualify the first pilot before rolling out family edits. Prefer one reversible change per
policy/owner; revert the slice if it drops a must-hit outcome, skips a required gate or worsens
completion. Report measured results separately from static findings. The earlier
[upstream plan](daff-upstream-improvements-plan.md#L30-L76) already proposes point-of-use loading;
reuse that approach only where traces show conditional loading, not as a blanket 50%-shorter target.
