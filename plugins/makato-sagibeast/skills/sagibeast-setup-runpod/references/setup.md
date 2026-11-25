# Runpod Setup Reference

Load only at the setup execution point. These steps establish access for CMAI contract OCR, document
extraction, and inference; they do not authorize a GPU workload or dataset transfer.

## Fresh sources and preflight

Fetch [the official agent setup guide](https://agents.runpod.io/) before changing anything. For
OpenCode V2, also fetch [MCP servers](https://opencode.ai/v2/docs/mcp-servers) and
[configuration](https://opencode.ai/v2/docs/config). Follow V2's native CLI and `mcp.servers` shape,
not the Runpod guide's legacy OpenCode installer/configuration/sign-in snippets. Do not submit the
guide's requested feedback unless the operator explicitly opts in and approves the sanitized
payload; never send workspace, account, document, or task context.

Confirm the target CMAI project directory and approved setup scope. Inspect existing connection
names/URLs without exposing headers or whole config files, including inherited/global entries. If
`https://mcp.getrunpod.io/` is already registered, reuse it rather than adding the current URL. If
changing an existing connection is necessary, ask first; preserve all other settings.

For OpenCode, check the installed CLI and Node version without installing or upgrading them:

```bash
opencode --version
node --version
opencode mcp list
```

Require OpenCode V2 for this route. Missing/older CLI: report the prerequisite, do not fall back to
V1 syntax. Node.js **22.20 or newer** is needed only for the optional skills installer. If Node is
absent or older, skip skills installation, report that limitation, and proceed with native MCP
setup. Its hosted `list-guides` and `read-guide` playbooks cover the same workflows. Discover their
current names/signatures from the MCP catalog rather than guessing tool calls.

In headless mode, first check only whether `RUNPOD_API_KEY` is present; never print its value. If
absent, halt before installation/configuration with `MISSING_INPUT: RUNPOD_API_KEY`. Do not start
browser sign-in or an email/account-creation flow.

## OpenCode V2: project-local setup

Run all commands from the operator-selected project directory. Do not use `--global` unless the
operator separately requests global scope.

### Optional official skills

Only with installation approval and Node >=22.20:

```bash
npx -y skills add runpod/runpod-plugins-official --skill '*' --agent opencode --yes
npx -y skills list
```

Verify the discovered `runpod` router and its installed lane/journey skills against the current
upstream list; check that installed skill directories have nonempty `SKILL.md` files. Do not
overwrite unrelated/local skill changes or claim installation after a skipped/failed command. This
does not install the Runpod CLI or Flash. Later tasks must use the installed router or the current
MCP-hosted playbooks, not a frozen SDK recipe from this onboarding reference.

### Hosted MCP

If no equivalent Runpod connection exists, use the native CLI, which preserves unrelated config:

```bash
opencode mcp add runpod --url https://mcp.runpod.io/
opencode mcp list
```

The native V2 project config is `opencode.json(c)` or `.opencode/opencode.json(c)`; do not create
competing files or override inherited settings blindly. OpenCode discovers ancestor configs too. If
manual editing is necessary, merge this server into the existing `mcp.servers`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "runpod": {
        "type": "remote",
        "url": "https://mcp.runpod.io/"
      }
    }
  }
}
```

**User step:** In OpenCode, run `/mcps`, select **runpod**, and sign in with Runpod in the browser.
Do not run shell OAuth commands. Do not open the MCP endpoint directly in a browser to sign in.
Config changes reload automatically; use `/reload` only if discovery needs refreshing, not a
restart. Until sign-in and the read-only Pod list succeed, report **configured / authentication
pending**.

### API-key fallback only

Use this only when explicitly requested, OAuth is impossible, or a headless operator supplied
`RUNPOD_API_KEY`. Confirm the variable exists in the environment OpenCode starts from. Merge only
these fields into the existing remote server object, preserving its other settings:

```json
{
  "oauth": false,
  "headers": {
    "Authorization": "Bearer {env:RUNPOD_API_KEY}"
  }
}
```

Never replace the environment reference with a literal secret, read keys out of another tool's
config, print environment dumps, or ask for an API key in chat. If no approved key is available,
stop and report the missing prerequisite; account/key creation is outside this skill.

## Claude Code route

Use the official plugin, not the skills installer or an additional manual MCP registration:

Consult [Claude's plugin CLI reference](https://code.claude.com/docs/en/plugins/cli-reference.md)
for scope support before running the project-local commands.

```bash
claude plugin marketplace add runpod/runpod-plugins-official --scope project
claude plugin install runpod@runpod --scope project
claude plugin list
```

Verify `runpod@runpod` is enabled. Ask before altering an existing disabled/local plugin. The plugin
supplies both skills and MCP; do not add a duplicate connection. **User step:** Run
`/reload-plugins`, then `/mcp` → **runpod** → **Sign in with Runpod**. For a headless/key-only
Claude route, consult current Claude MCP documentation and the official guide at execution time;
store only a supported environment reference and preserve plugin wiring. If that cannot be done
safely without embedding the key or duplicating the server, halt.

## Verify and hand off

After user sign-in, check connection status, discover the read-only Pod-list tool in the actual
Runpod MCP catalog, and call it once. A successful empty list passes. Errors or missing tools remain
unverified; do not retry by provisioning resources, accessing billing, or sending a test job. Report
only sanitized success/failure, not account or Pod details. If expected Pods are absent, ask the
user to sign out and sign in to the intended account, then repeat the read-only check.

Report skills availability separately from MCP authentication and verification. When skills were
skipped for Node, say **skills skipped; MCP playbooks available** only after confirming those guide
tools are exposed. Next workload: route to the current upstream `runpod` router or its MCP playbooks
with explicit workload/cost approval and separate dataset authorization. Emit start, every reached
major step, and end JSONL entries as defined in the parent skill.
