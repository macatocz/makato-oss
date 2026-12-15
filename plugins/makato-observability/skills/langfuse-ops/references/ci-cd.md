# CI/CD Reference

Reference action: [langfuse/experiment-action](https://github.com/langfuse/experiment-action)
Full guide: https://langfuse.com/docs/evaluation/experiments/experiments-ci-cd

For public CI/CD advice or a local workflow review, stop before private dataset inspection, `gh` authentication, secret operations, or workflow execution. Confirm the repository/environment and obtain authorization before implementing a gate or changing secrets. Before reading a Langfuse dataset, cross the instance-access guard in SKILL.md.

## Setup Checklist

- [ ] Confirm the local repository is a GitHub repo. If not, `langfuse/experiment-action`
      does not apply — follow the guide's
      [other CI/CD systems](https://langfuse.com/docs/evaluation/experiments/experiments-ci-cd#other-cicd-systems)
      section instead.
- [ ] Use `AskUserQuestion` to collect evaluator and threshold choices before writing any code:

  > **"Which evaluators and regression thresholds do you need for this experiment gate?"**
  >
  > 1. LLM-as-a-judge evaluator (model-graded scoring)
  > 2. Deterministic / rule-based evaluator (regex, exact-match, JSON schema)
  > 3. Human scorer (dataset items already have `expected_output` ground-truth)
  > 4. Multiple evaluators — I will list them
  > 5. Not sure yet — show me what my dataset currently has

  After the choice, separately ask:

  > **"What regression threshold should gate the workflow? (e.g. mean score ≥ 0.8, or no more than 5% regressions)"**

- [ ] **For an authorized gate implementation, confirm dataset shape via the pinned CLI before writing dataset-dependent code:**

  ```bash
  npx langfuse-cli api datasets list
  npx langfuse-cli api dataset-items list --dataset-name <name> --limit 5
  ```

  Inspect `input`, `expected_output`, and metadata fields so the task
  function extracts them correctly.

- [ ] Only when authorized to configure secrets, confirm the target repository/environment, check `gh` authentication, then check/set its secrets without printing their values:

  ```bash
  gh secret list --repo <owner>/<repo>
  gh secret set LANGFUSE_PUBLIC_KEY  --repo <owner>/<repo>
  gh secret set LANGFUSE_SECRET_KEY  --repo <owner>/<repo>
  gh secret set LANGFUSE_HOST        --repo <owner>/<repo>
  # Also set any LLM provider keys the evaluator task needs
  ```

- [ ] Ask how the workflow should be triggered (PR, push, schedule,
      `workflow_dispatch`).
- [ ] If the evaluator uses a third-party dependency, add the install step to the
      workflow before the experiment action.
- [ ] Propose that the user verify the check by actually triggering the workflow
      (e.g. open a test PR).

## Common Issues

| Issue | Fix |
|-------|-----|
| `gh` missing or unauthenticated | `gh auth status` → `gh auth login` before using `gh secret` |
| Local env vars not set | Set `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST` locally before running `langfuse-cli`; never ask the user to paste secret values into chat |
| Wrong action inputs | Confirm `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `langfuse_base_url` (= `LANGFUSE_HOST` value), and provider keys are present in the repo/environment and passed to the action step |
| Forked PR cannot access secrets | GitHub blocks secret access on forked PRs. Document the limitation and use a trusted trigger (internal PR, trusted-branch `push`, or `workflow_dispatch`) |
| No default branch yet | Create an initial empty commit on the intended default branch before trying a PR-triggered workflow |
| Script fails reading dataset fields | Re-inspect dataset items with the CLI; extract fields from object-shaped `input`/`expected_output` explicitly |
