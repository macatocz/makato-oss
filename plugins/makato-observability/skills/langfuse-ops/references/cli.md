# Langfuse CLI Reference

Documentation: https://langfuse.com/docs/api-and-data-platform/features/cli

## Tool selection

Load for actual CLI/data access, not public docs. Use the consumer's installed/locked CLI version. `npx`/`bunx` examples below assume that pinned local package is already available; do not let either download an unpinned latest release. Installation or upgrade requires authorization and a selected version.

```bash
# Use the existing pinned project installation
npx langfuse-cli api <resource> <action>
bunx langfuse-cli api <resource> <action>

# Or use an already installed, version-checked executable
langfuse api <resource> <action>
```

## Discovery

```bash
# List all resources and auth info
langfuse api __schema

# List actions for a resource
langfuse api <resource> --help

# Show args/options for a specific action
langfuse api <resource> <action> --help

# Preview the curl command without executing
langfuse api <resource> <action> --curl
```

## Credentials

Before an instance request, follow `credentials.md` to confirm the Cloud/self-hosted/e2e-local host and project, verify the three required environment variables, and check authentication without printing secrets. Do not hard-code a remote host or choose a Cloud region for the operator.

Only read-only list/get/schema/help operations are authorized by default. Previewing a mutation does not authorize executing it. Do not print a `--curl` preview containing credentials or private payloads.

## Tips

- Use `--json` for machine-readable output; `--curl` to preview without executing.
- All list commands support filtering — check `<resource> <action> --help` for options.
- **Prefer modern endpoints over legacy v1:**
  - `observations` over `legacy-observations-v1s`
  - `scores` over `legacy-score-v1s`
  - `metrics` over `legacy-metrics-v1s`
  The modern endpoints have better performance and cursor-based pagination; v1
  endpoints are deprecated.
- **`traces list` can time out** on large projects. Use `observations list`
  instead (add `--trace-id` when traversing from a known trace). See the
  [Observations API docs](https://langfuse.com/docs/api-and-data-platform/features/observations-api)
  for the v1 → v2 field mapping.
- **Pagination:** legacy v1 endpoints use `--limit` + `--page`; modern endpoints
  (`observations`, `metrics`, `scores`) use cursor-based pagination — pass
  `--limit`, then thread `meta.cursor` from the response into the next
  request's `--cursor`.
