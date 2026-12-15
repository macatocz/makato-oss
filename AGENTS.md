# Makato contributor instructions

Makato is a suite of independently distributed plugins. For changes under
`plugins/<name>/`, read that plugin's `AGENTS.md` for its boundaries and contracts.
For changes to orchestration or shared contracts, read the applicable
[harness rules](context/makato-oss/harness/golden-rules.md).

## Working in this repo

- Fix the requested behavior and directly affected callers. Report unrelated
  findings separately. Use the smallest relevant check that proves the change;
  broader gates remain with the workflow that owns them.
- Delegate only substantial independent work. Refresh evidence when its source
  changed, the result was incomplete, or freshness matters to the decision.
- Resolve installed paths through the owning plugin's runtime root. Do not
  cross plugin boundaries with relative paths. Preserve approval and HALT
  checks, sole-writer constraints, and machine-readable contracts.
- Verify new, changed or uncertain version-sensitive APIs against evidence for
  the target version. Reuse matching local source, types or versioned
  documentation; look up the API when evidence is missing.
- Python targets 3.15; use the checked-in Ruff configuration. For a targeted
  test, run `uv run pytest <paths>`. Follow the
  [contributor setup and release guidance](README.md#contributing) when
  preparing changes for publication.
