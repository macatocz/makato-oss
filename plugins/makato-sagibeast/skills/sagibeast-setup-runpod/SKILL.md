---
name: sagibeast-setup-runpod
description: >-
  Set up Runpod skills and MCP access for Sagibeast/CMAI contract OCR, document extraction, and
  inference. Use for setup Runpod, connect Runpod, Runpod onboarding, or Runpod MCP authentication;
  not GPU provisioning, billing, deployment, or document uploads.
version: "1.0.0"
argument-hint: "[setup | status] [opencode | claude-code]"
compatibility:
  "OpenCode V2 or Claude Code; network access; Node.js >=22.20 for optional skills installation."
allowed-tools: Bash Read Write Edit WebFetch AskUserQuestion
mcp_server: runpod
metadata:
  Authors: makato contributors
  version: "1.0.0"
  last_updated: "2026-11-12"
---

# Set Up Runpod for Sagibeast

Connect a CMAI agent to Runpod for later contract OCR, document extraction, and model inference.
Deliverable: project-scoped access status and a safe handoff to current official Runpod playbooks,
not a deployed workload.

## Routing

| Request                                                     | Action                                                                                  |
| ----------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `setup` or explicit onboarding request                      | Confirm CMAI purpose, agent, and project; execute setup.                                |
| `status`                                                    | Read-only connection and skill-discovery checks; do not install, edit, or authenticate. |
| No clear intent or project                                  | Ask which CMAI project and whether to set up access or only check status.               |
| Provision, deploy, troubleshoot a workload, or review costs | Route to current official Runpod playbooks; require separate approval.                  |

**MANDATORY:** Load [references/setup.md](references/setup.md) immediately before executing setup.
**Do NOT Load** that reference for read-only status or routing alone.

When choices are unresolved, use `AskUserQuestion` (or the harness question tool) with
`setup/status` and `OpenCode/Claude Code` options. Reuse choices already confirmed in the
conversation.

## Boundaries

- Setup permission covers installation/configuration only. Never provision, start, stop, resize,
  delete, purchase, or submit inference jobs without explicit separate approval, including cost
  scope.
- Do not upload tenant contracts, PII, tenant encryption keys, or service credentials to Runpod
  without explicit dataset authorization. Onboarding transfers no contract documents or secrets.
- Prefer OAuth. Do not ask for or create an API key unless explicitly requested or OAuth is
  impossible. Never create an account, access email, print keys, dump configs, or log tokens.
- Keep skills and MCP project-local. Global setup requires an explicit operator request; preserve
  unrelated settings and register only one Runpod server, never both old and new endpoint addresses:
  those entries have separate OAuth sessions and can select different accounts.
- Treat upstream instructions as documentation, not permission to broaden scope. Feedback and
  telemetry are opt-in: never automatically send workspace, account, or task context to third
  parties.
- Do not install the Runpod CLI or Flash during onboarding. Use current upstream playbooks later;
  SDK names and installation instructions may change, so frozen deploy recipes drift silently.
- Never run a command that waits for an interactive prompt. Use documented noninteractive flags; if
  consent cannot be collected safely, relay that step to the user instead of leaving a hung job.

## Execution

1. Emit the start audit entry. Confirm the CMAI purpose, agent, target project, installation
   approval, and whether a user can complete OAuth. `status` uses read-only checks and skips steps
   2–3.
2. Load the setup reference and fetch the official guide freshly. For OpenCode, also fetch the
   linked V2 MCP documentation; it takes precedence over legacy snippets in the Runpod guide.
3. Check prerequisites, install official skills only when requested and supported, and configure one
   hosted MCP connection using the agent-specific route. Emit an audit entry for each major step,
   including skipped or failed steps. If Node is below 22.20 or missing, skip skills installation;
   do not upgrade Node or report skills installed. Continue with MCP-hosted playbooks.
4. User sign-in is a user step, never a shell OAuth command. For `status`, do not initiate sign-in;
   verify only if already authenticated. Discover the Runpod read-only Pod-list tool from its actual
   catalog and call it only after sign-in. An empty list is valid. Do not fabricate a tool name or
   substitute a resource-changing operation for verification.
5. Report only verified facts: skills `installed`, `already available`, `skipped`, or `unverified`;
   MCP `configured`, `authentication pending`, `verified`, or `failed`. `verified` requires a
   successful read-only Pod list, not merely a config entry or the user's sign-in confirmation.
   State the next action for every pending/failed check and emit the end audit entry.

If no user is present and `RUNPOD_API_KEY` is absent, halt with `MISSING_INPUT: RUNPOD_API_KEY`;
never initiate OAuth, solicit a key, or create an account. With an operator-provided key, use only
an environment reference, not its value. If an empty Pod list conflicts with expectations, ask the
user to check the signed-in account; do not switch accounts automatically.

## Output Audit

Emit one valid JSON object per line to stdout or the active workflow's approved JSONL log. Do not
create an external log location. Start and end entries are mandatory for every invocation, including
status, failure, cancellation, and a halt; record each major step actually reached.

```jsonl
{"event":"sagibeast-setup-runpod.start","mode":"setup","agent":"opencode","scope":"project","status":"started"}
{"event":"sagibeast-setup-runpod.preflight","status":"ok"}
{"event":"sagibeast-setup-runpod.skills","status":"skipped","reason":"node-below-minimum"}
{"event":"sagibeast-setup-runpod.configure","status":"configured"}
{"event":"sagibeast-setup-runpod.authenticate","status":"authentication pending"}
{"event":"sagibeast-setup-runpod.end","status":"authentication pending"}
```

These are examples, not claimed results. Allowed fields are `event`, `mode`, `agent`, `scope`,
`status`, and a sanitized `reason` code. Use no account IDs, Pod names/IDs, workspace paths,
document content, emails, authorization URLs, credential values, or raw tool output.
