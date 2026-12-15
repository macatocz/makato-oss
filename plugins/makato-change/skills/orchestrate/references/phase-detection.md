# Phase Detection

`scripts/detect_phase.py` is the phase decision owner. It accepts one JSON snapshot on stdin,
performs no network or filesystem operations, and emits `PHASE_RESULT` on stdout. A nonzero
exit blocks phase advancement; report its error instead of falling back to remembered state.

## Acquire one live snapshot

Resolve the unique spec folder under the selected `REPO_ROOT` once. Record:

- `analyze_bytes` and `design_bytes`: current sizes of `analysis.md` and `design.md`, or `0`
  for a confirmed absent file. A permission/stat error is unknown, not absence.
- `change_state` and `workflow_state`: one read of each existing state file, including the
  worktree/PR hints. Their phase labels do not establish artifact completion.
- An acquisition timestamp and the local source identities needed to detect subsequent changes.

If either artifact is ≤100 bytes, the earliest incomplete phase is the recommendation; no
remote lookup is needed yet. Otherwise obtain linked-PR evidence in this same acquisition:

1. Read the issue's linked PRs successfully. Use the saved PR URL only as a lookup hint;
   verify that it is the intended issue/repository/branch's PR. If the issue link lookup
   misses a just-created PR, check the known feature branch as `resolve-review` documents.
   Multiple plausible PRs require disambiguation, not an arbitrary first result.
2. Set `remote_complete:true` only after a successful, complete lookup. Set `pr:null` only
   for confirmed absence. An API error, missing permission, or incomplete response is
   `remote_complete:false`, never proof that Execute is incomplete or feedback absent.
3. For an existing PR collect `url`, `state` (`OPEN`, `CLOSED`, `MERGED`), and `head_sha`.
   An open PR's feedback needs **all three** sources used by `resolve-review`: submitted
   reviews, general PR comments, and inline review threads/replies, including reviewer-owned
   resolution state. `gh pr view --json reviews,comments` alone omits inline threads.
   Paginate all applicable sources; an incomplete page keeps `feedback_complete:false`.
4. Prefer one GraphQL acquisition for the linked PR state/head and feedback. If multiple
   responses/pages are required, ensure they refer to the same head and feedback revision.
   A head, review, comment, or resolution change during acquisition invalidates that remote
   snapshot; refresh the affected acquisition before deriving a result. Do not mix a new head
   with old feedback dispositions. A merged state needs no feedback-body fetch to establish
   that it merged; record `unresolved_threads` from the available thread state.

The reducer's PR input is:

```json
{
  "analyze_bytes": 140,
  "design_bytes": 220,
  "remote_complete": true,
  "pr": {
    "url": "https://github.com/owner/repo/pull/42",
    "state": "OPEN",
    "head_sha": "<verified current head SHA>",
    "unresolved_threads": 1,
    "feedback_complete": true,
    "feedback": [
      {
        "id": "<review/comment/thread ID>",
        "disposition": "addressed",
        "evidence": "<pushed-fix SHA and reply URL, or approved clarification/deferral reply>"
      }
    ]
  }
}
```

For each feedback item, retain its original ID and classify response work:

- `unaddressed`: an actionable question/objection lacks a verified fix and reply or an
  explicitly approved disposition. Ambiguous feedback stays unaddressed.
- `addressed`: a live reply and pushed commit evidence cover the concern at the current
  head, or the interactive human approved a clarification/deferral and its reply is present.
- `informational`: no response work is requested; cite the source establishing that.

Deduplicate representations of the same item, not independent concerns. Count reviewer-owned
unresolved threads separately as `unresolved_threads`, and include their feedback even when
already addressed. A successful phase return, a state-file flag, or an author saying "done"
without evidence is not a disposition. **Never resolve a thread on the reviewer's behalf.**

## Use the result

Use the reducer output for display, recommendation, the post-phase boundary, and terminal
decision without fetching the same unchanged evidence again. Earliest missing artifacts win
over state labels or later artifacts; do not delete conflicting artifacts automatically.

- No verified PR → Execute.
- Open PR with unaddressed feedback → Resolve Review; autonomous mode returns a partial
  human-review handoff, never dispatches that interactive skill.
- Open PR with no outstanding response work → terminal `outcome:"review_handoff"`.
  This means ready for review/re-review, **not approved, merged, shipped, or green CI**.
  Reviewer-owned threads may still be open.
- Observed merged PR → terminal `outcome:"merged"`, distinct from feedback handling.
- Closed-unmerged PR or unknown evidence → non-terminal; explain the missing human decision
  or evidence. Never convert either to done.

## Refresh boundaries

Acquire a new snapshot at entry/resume, after every producer dispatch (including failures),
and after a delayed human choice. Refresh before a side effect or terminal handoff whenever
external state may have changed; re-evaluate feedback dispositions against the new head and
new/edited feedback. State-file updates made by this coordinator only require refreshing
that local metadata, not repeating unaffected GitHub reads.

Loading this reference once does not make its evidence timeless. Conversely, Steps 3/4/6/7
must not each perform a fresh overlapping lookup on an unchanged decision cycle.
