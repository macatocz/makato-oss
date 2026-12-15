---
name: langfuse-ops
description: >-
  OPS companion to langfuse-instrument: interact with Langfuse data and
  documentation. Use for query langfuse traces, read traces, langfuse cli
  access, langfuse docs lookup, error analysis of LLM pipelines, judge
  calibration, experiment gate for CI/CD, sdk upgrade guidance, analyze
  traces, debug llm pipeline. NOT for wiring instrumentation (use
  langfuse-instrument) and NOT for enrichment-field setup (use
  langfuse-enrich).
version: "1.0.2"
metadata:
  authors: ["makato-observability"]
  last_updated: "2026-12-15"
allowed-tools:
  - "WebFetch(domain:langfuse.com)"
  - "Bash(curl *langfuse.com/*)"
  - "Bash(curl -s -u *)"
  - "Bash(npx langfuse-cli api __schema *)"
  - "Bash(npx langfuse-cli api * --help *)"
  - "Bash(npx langfuse-cli api * list *)"
  - "Bash(npx langfuse-cli api * get *)"
  - "Bash(bunx langfuse-cli api __schema *)"
  - "Bash(bunx langfuse-cli api * --help *)"
  - "Bash(bunx langfuse-cli api * list *)"
  - "Bash(bunx langfuse-cli api * get *)"
  - "Bash(gh secret *)"
  - "Bash(gh auth *)"
  - "Bash(gh api *)"
  - "Read"
  - "AskUserQuestion"
---

# langfuse-ops

Use `langfuse-instrument` for OTel wiring and `langfuse-enrich` for enrichment setup.
Infrastructure provisioning is out of scope.

## Core Principles

- Use the consumer's installed/locked SDK and matching source/types/docs for new, changed, or uncertain APIs; fetch missing evidence via `@references/docs-lookup.md`. Fetch explicit docs requests. Latest is not the default; agree on an upgrade target only when requested.
- Prefer installed/pinned `langfuse-cli` for object queries; use `curl` for gaps. No implicit tool installation or upgrade.
- Default to read-only. Annotation queues, scores, experiments, prompt publication, secrets, and workflow triggers require authorization for the selected target/operation. Drafting code or reading data does not authorize writes.

## Workflow

### Step 0 — Start audit

Emit a session-start audit entry before any other action:

```jsonl
{"ts":"<ISO8601>","skill":"langfuse-ops","step":"session","status":"start","data":{"triggered_by":"<request-signal>"}}
```

### Step 1 — Detect use case autonomously

Use the first clear matching row; load only its primary task reference. If ambiguous, use `AskUserQuestion` with the seven task choices below. Load credentials additionally only for instance access.

| Signal words in the request | Reference to load |
|---|---|
| error, traceback, exception, 500, failed span, latency spike | `@references/error-analysis.md` |
| upgrade, sdk, version, bump, migrate, breaking change | `@references/sdk-upgrade.md` |
| ci, pipeline, github actions, pre-commit, gate, threshold | `@references/ci-cd.md` |
| docs, how does, what is, explain, reference, example | `@references/docs-lookup.md` |
| score, judge, calibrate, quality, eval, rating | `@references/judge-calibration.md` |
| cli, query, traces, list, get, read, dataset, session | `@references/cli.md` |
| feedback, wrong guidance, skill bug, incorrect step | `@references/skill-feedback.md` |

### Step 2 — Select access boundary before execution

- **Public docs / local review:** no credentials, credential-store reads, `credentials.md`, CLI/auth/connectivity probes, or private-data inspection.
- **Instance access:** before private queries, trace/dataset inspection, runtime verification, or mutations, load `@references/credentials.md`. Confirm Cloud/self-hosted/e2e-local host and project; require `LANGFUSE_HOST`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` and authenticated connectivity without exposing keys. Missing credentials halt that operation, not public guidance. Never choose a fallback host/region.
- GitHub submissions/secret changes use their own target/auth checks only when authorized; they need Langfuse auth only if accessing Langfuse.

Cross the instance guard only when needed, including a public task that later needs private data.

### Step 3 — Execute routed reference workflow

Follow the selected reference within that boundary. Reuse auth only for the unchanged host/project/credentials; recheck after relevant changes or authentication failure.

After the routed-reference workflow completes, emit one JSONL audit entry for the operation executed:

```jsonl
{"ts":"<ISO8601>","skill":"langfuse-ops","step":"route","status":"ok","data":{"reference":"<loaded-reference-filename>"}}
```

Then emit a session-end entry:

```jsonl
{"ts":"<ISO8601>","skill":"langfuse-ops","step":"session","status":"ok","data":{"reference":"<loaded-reference-filename>","completed":true}}
```
