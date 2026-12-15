---
name: temporal-development
description: >-
  Develop, debug, and manage Temporal applications across Python, TypeScript,
  Java, and Rust. Use when the user is building workflows, activities, or
  workers with a Temporal SDK, debugging issues like non-determinism errors,
  stuck workflows, or activity retries, using Temporal CLI, Temporal Server, or
  Temporal Cloud, or working with durable execution concepts like signals,
  queries, heartbeats, versioning, continue-as-new, child workflows, or saga
  patterns. Also use when the user mentions "run a Temporal workflow from the
  CLI", "start a dev server", "run temporal server start-dev", "temporal
  workflow start", "temporal workflow execute", "temporal workflow signal",
  "temporal workflow query", "temporal workflow update".
version: 0.8.1
metadata:
  Authors: makato-temporal
  last_updated: 2026-12-15
argument-hint: "<task description, e.g. 'debug Python workflow non-determinism' or 'build TypeScript saga with compensation'>"
---

# Skill: temporal-development

## JSONL Audit Logging

Append the following JSONL entry to `specs/<KEY>/build.jsonl` when this skill is invoked:

```json
{"ts":"<ISO-8601-ms>","skill":"temporal-development","story":"<KEY>","step":"session-start","status":"start","data":{"task":"<argument-hint value>"}}
```

`<KEY>` is the current specs folder key; `<argument-hint value>` is the requested task.

---

## Temporal Durable-Execution Mindset

Before generating or reviewing any workflow code, apply **replay-first thinking**: mentally execute every line of workflow code *twice* — once on first run, once on replay after a Worker restart. Any value that differs between those two executions is a latent non-determinism bug that will surface only in production, never in local unit tests. This is the non-obvious cognitive model that separates Temporal-proficient code from code that merely passes tests.

The second non-obvious frame: **activity boundaries are the serialization fence**. I/O, external calls, non-deterministic operations, and heavy computation belong in Activities — not because it is "cleaner" but because the Event History records activity outputs, not inputs. Crossing the fence wrong (I/O inside the workflow, business logic inside the worker's main loop) breaks replay-ability in ways that corrupt the persisted history and cannot be repaired by redeployment alone.

---

## Entry Decision Tree

Choose **SDK/code**, **CLI/server operation**, or **mixed** before prerequisites.
SDK-only work never preflights CLI/connectivity; CLI-only work skips SDK setup
guides. Mixed work enters each boundary only when needed.

Paths in the table are relative to `references/`. Load only matching rows, at
point of use; mandatory code checks remain mandatory. For Sagibeast, start with
its runtime alignment.

| Task type | References to load |
|-----------|-------------------|
| Write/review workflow or activity code | MANDATORY: `core/determinism.md` + `{language}/determinism.md`; after generation check `core/gotchas.md` + `{language}/gotchas.md` |
| Debug stuck/failed/non-deterministic workflows | `core/troubleshooting.md` + `core/error-reference.md` |
| Change a running workflow's code | MANDATORY: `core/versioning.md` + `{language}/versioning.md` |
| Signals, queries, updates, saga, child workflows, compensation | `core/patterns.md` + `{language}/patterns.md` |
| Write/review workflow tests | MANDATORY: `{language}/testing.md`; use Temporal's test environment, not ordinary scheduling mocks |
| CLI workflow interaction | `core/cli-workflow-commands.md` |
| Interactive signal/query/update testing | `core/interactive-workflows.md` |
| Dev server, workers, developer cycle | `core/dev-management.md` |
| Multi-tenant, tiered, or shared Worker workloads | Proactively recommend fairness; load `core/priority-fairness.md` |
| Sagibeast (CMAI) code | MANDATORY FIRST: `core/sagibeast-runtime.md`; Python `temporalio` only |
| AI/LLM workloads | `core/ai-patterns.md`; additionally `python/ai-patterns.md` for Python |

**Unsupported language:** use `AskUserQuestion` to offer Python/TypeScript/Java/Rust or general Temporal docs. Do not invent unsupported SDK code from training memory.

**Rust is Public Preview:** all `{language}/*` references resolve to the single `references/rust/rust.md`, not nonexistent per-topic files. Load it first for Rust and disclose uncovered topics/version uncertainty.

Otherwise `{language}` means `python`, `typescript`, or `java`.

---

## Anti-patterns

**NEVER call `datetime.now()`, `random.*`, `uuid4()`, or perform any I/O inside a `@workflow.defn` / `@WorkflowMethod` / workflow class.**
WHY: Workflow code executes twice — once on first run, and again on every replay after a Worker restart or failure. A non-deterministic call produces a different value on replay than during first execution, yielding a Command that does not match the stored Event. The result is a `NonDeterministicError` that permanently blocks the workflow run. The SDK cannot self-repair this; the only resolution is patching the workflow definition or terminating the affected runs. Use Temporal's replay-safe equivalents: `workflow.now()`, `workflow.random()`, `workflow.uuid4()`.

**NEVER modify workflow state inside a query handler or update validator.**
WHY: Queries and update validators execute outside the workflow event-loop serialization. Mutations made there are invisible to the workflow's state machine during replay — the state diverges silently, producing inconsistent results that are difficult to reproduce and impossible to audit from the event history. Use Updates (not Queries) when a state change plus a return value are both needed.

**NEVER deploy the Temporal dev server in production, even with `--db-filename`.**
WHY: `--db-filename` only persists the SQLite backing store across restarts; it does not add replication, auth, TLS, or reliability. The dev server is a single-process binary with no production-grade guarantees. Running it in production means all workflow history is destroyed on host failure. Use self-hosted Temporal or Temporal Cloud for production.

**NEVER call an external service from an Activity without an idempotency key.**
WHY: Temporal retries Activities on failure by default (unlimited attempts). If the external call succeeds but the Activity fails before returning the result, Temporal retries the Activity — re-executing the external call with no idempotency guard causes double charges, duplicate emails, duplicate records. Use workflow ID + activity ID + attempt, or a domain-scoped key (e.g. order ID), as the idempotency token.

**NEVER use `temporal workflow update` as a bare command.**
WHY: `update` is a command group, not a leaf command; running it alone exits with an error. Use the correct subcommand: `update execute` (start and await completion), `update start --wait-for-stage accepted` (fire and await acceptance; `completed` is not a valid `--wait-for-stage` value — only `accepted` is), `update result` (poll a running update), or `update describe` (inspect status).

**NEVER add workflow logic branches that were not present when a workflow run started — without using the Patching API.**
WHY: Adding a new `if` / `elif` / `when` branch, removing an existing one, or changing the *order* of commands in a workflow reorders the Command sequence the SDK emits during replay. Even a branch that the current run never takes can corrupt the replay by shifting the positions of subsequent Commands in the Event History. The Patching API (`workflow.patched()` in Python, `patched()` in TypeScript, `Workflow.getVersion()` in Java) inserts a marker event that lets old and new code paths coexist during the drain window.

---

## SDK/code prerequisites

Identify the target language and installed/locked SDK version from the consumer repository. Keep that pin unless an upgrade is requested; verify new, changed, or uncertain APIs against matching source, types, or versioned docs. Do not query or install latest just to match these references.

Load a getting-started guide only when bootstrapping a new application/worker, adding a new SDK, or resolving a setup gap. Existing-code review uses the relevant topic references directly; it does not need CLI installation or a getting-started walkthrough.

For setup, use `references/python/python.md`, `references/typescript/typescript.md`, `references/java/java.md`, or the consolidated `references/rust/rust.md`, according to the selected language.

---

## CLI/server operation prerequisites

Before an actual CLI invocation, check that `temporal` is on PATH and read its installed version and the relevant command's `--help`. If absent, load `references/core/install_cli.md`; installation or upgrade needs authorization and a selected version, respecting any project pin rather than implicitly choosing latest. Reading or explaining CLI documentation alone does not require installing the binary.

Before connecting, confirm the dev/self-hosted/Cloud target, address, namespace, and required TLS/authentication configuration. Do not use an implicit localhost/default namespace when the target is unresolved, print credentials, or infer permission to mutate from a read-only request. Start/execute/signal/update/reset/terminate, dev-server startup, worker startup, and installs are side effects: perform only the requested/authorized operation on the selected target. Keep the dev server out of production.

---

### On-Demand References (load only when the user asks)

- `references/{language}/observability.md` — metrics, tracing, logging.
- `references/{language}/advanced-features.md` — advanced SDK features.
- `references/integrations.md` — requested third-party framework; follow its matching language link.
- `references/{language}/data-handling.md` — serialization, converters, codecs, payload encryption.
- `references/{language}/error-handling.md` — propagation, retries, exception mapping.
- `references/{language}/determinism-protection.md` — lint/static replay checks.
- `references/python/sync-vs-async.md` — Python activity/worker executor selection.
- `references/python/workflow-streams.md` — Python Update-based streaming.
- `references/core/standalone-activities.md` + `references/{language}/standalone-activities.md` — standalone Activities (Public Preview).

Once all scenario-specific references have been loaded, append the following JSONL entry to `specs/<KEY>/build.jsonl`:

```json
{"ts":"<ISO-8601-ms>","skill":"temporal-development","story":"<KEY>","step":"references-loaded","status":"ok","data":{"refs":["<path of each reference file actually loaded>"]}}
```

Include only files actually read in `data.refs`.

---

## Feedback

For incorrect/missing guidance, draft a GitHub issue describing the problem and ask
the user to file it against makato. Never file it autonomously.

---

## Skill Completion

After delivering the final response for this skill session, append the following JSONL entry to `specs/<KEY>/build.jsonl`:

```json
{"ts":"<ISO-8601-ms>","skill":"temporal-development","story":"<KEY>","step":"session-end","status":"done"}
```
