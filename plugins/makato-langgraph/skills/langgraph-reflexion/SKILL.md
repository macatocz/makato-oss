---
name: langgraph-reflexion
description: >-
  INVOKE when building iterative self-improvement agents with human feedback
  and persistent lessons in LangGraph. Covers the reflexion loop
  (act-tools-feedback-reflect-finalize), unique_lessons_reducer deduplication
  semantics, thread_id isolation for lesson scope, Postgres-backed lesson
  persistence, lesson pruning strategy, convergence detection heuristics, and
  testing the loop with InMemorySaver and scripted feedback stubs.
  Keywords: reflexion, self-improving agent, lessons, iterative feedback,
  lesson reducer, attempt cap, convergence, human-in-the-loop loop,
  unique_lessons_reducer, lesson pruning, InMemorySaver test. Python-only.
version: "1.3.1"
metadata:
  Authors: makato-langgraph contributors
  last_updated: "2026-12-15"
argument-hint: "[task description] [--max-attempts N] [--thread-id ID]"
---
<overview>
Reflexion is an iterative improvement pattern where an agent acts, receives human feedback, reflects to create reusable lessons, and retries guided by those lessons. Lessons persist across runs via a checkpointer, enabling domain-specific competence bootstrapping.
</overview>

**MANDATORY: Load `langgraph-persistence`** before setting up any checkpointer for this skill. It covers PostgresSaver connection setup, InMemorySaver testing patterns, and the `.setup()` DDL call lifecycle.

**Do NOT Load** `langgraph-persistence` if you only need to run the reflexion graph with no persistence (lessons lost at process exit, acceptable for one-off debugging).

---

## When to Use

<reflexion-design>

| Use Reflexion When                                | Use Simpler Patterns When   |
| ------------------------------------------------- | --------------------------- |
| Tasks require iterative quality improvement       | One-shot answers suffice    |
| Human feedback should guide future agent behavior | No human-in-the-loop needed |
| Domain-specific competence needs bootstrapping    | General-purpose tasks       |
| Lessons from past runs should persist             | Stateless execution is fine |

</reflexion-design>

---

## Expert Decision Guide

### Tuning max_attempts

`max_attempts` is the only hard ceiling on token spend. Choose it based on expected feedback quality, not optimism:

| Task Complexity      | Typical Feedback Quality  | Recommended max_attempts |
| -------------------- | ------------------------- | ------------------------ |
| Well-defined, narrow | Precise, actionable       | 2–3                      |
| Open-ended, creative | Subjective, iterative     | 4–6                      |
| Adversarial / QA     | Always picky              | 3 (with escalation path) |

Never use `max_attempts > 6` without a convergence check (see below) — past that threshold, repeated lessons stop improving quality and just grow the context window.

### Lesson Pruning Strategy

The `unique_lessons_reducer` deduplicates by exact stripped text, but semantic duplicates ("Always cite sources." / "Cite sources when uncertain.") survive deduplication and accumulate silently. Lessons degrade in two ways:

1. **Quantity dilution**: past ~15–20 lessons, act() system prompt grows long enough to push task instructions out of the model's effective attention window.
2. **Contradiction accumulation**: older lessons from different task contexts conflict with newer ones; the model averages them, reducing quality.

Prune what `act()` sees, not stored state: the runnable example supplies the most recent 10 lessons to the LLM while retaining the complete reducer-backed history. Consider pruning once more than 15 lessons accumulate; the helper lives with the implementation in `references/graph-boilerplate.md`.

### Convergence Detection

Reflexion can get stuck in cycles where feedback is repetitive but approval never arrives. Detect this in `route_after_reflect`:

```python
def route_after_reflect(state):
    attempt = int(state.get("attempt", 0))
    if attempt >= max_attempts:
        return "finalize"
    # Convergence check: if last 2 feedback notes are identical, the human
    # is not providing actionable signal — force finalize to avoid waste
    history = state.get("history", [])
    if len(history) >= 2:
        last_two_notes = [h.get("notes", "") for h in history[-2:]]
        if last_two_notes[0] and last_two_notes[0] == last_two_notes[1]:
            return "finalize"  # Stuck: identical feedback twice → stop
    return "act"
```

### thread_id Scope: When to Isolate vs Share

thread_id determines which lessons the agent inherits. Getting scope wrong is the most common production bug:

| Scenario                             | thread_id Strategy                         | Why                                                    |
| ------------------------------------ | ------------------------------------------ | ------------------------------------------------------ |
| Single user, single task session     | `f"user-{user_id}-session-{session_id}"`   | Lessons stay within one task's feedback loop           |
| Same user, different task types      | New thread_id per task type                | Code-review lessons corrupt writing-assist behavior    |
| Multi-tenant (different users)       | Always include user_id in thread_id        | Lessons bleed across users if thread is shared         |
| Cross-session learning (desired)     | Store (not checkpointer) for lesson replay | Checkpointer thread replay is order-sensitive; Store is not |

---

## Reflexion Loop

<reflexion-loop-diagram>

```text
START -> act -> (has tool calls?) -> tools -> feedback -> (approved?) -> finalize -> END
                      |                                       |
                      +-> feedback -> reflect -> (retry?) -> act
                                                    |
                                                    +-> finalize -> END
```

Nodes:

1. **act** — LLM with tools, guided by accumulated lessons
2. **tools** — Execute tool calls (ToolNode)
3. **feedback** — Human approves or provides improvement notes
4. **reflect** — Convert feedback into compact, reusable lessons
5. **finalize** — Synthesize final answer from conversation and lessons

</reflexion-loop-diagram>

---

## State Contract

`messages` and `history` append with `operator.add`; `lessons` merges with `unique_lessons_reducer` below. `attempt` counts completed `act` invocations; each `act` increments it once. `feedback`, `approved`, and `final` hold the latest scalar values. The full `ReflexionState` schema lives with the runnable implementation in `references/graph-boilerplate.md`.

---

## Unique Lessons Reducer

<ex-unique-lessons-reducer>
<python>
Custom reducer that deduplicates lessons while preserving insertion order.
```python
def unique_lessons_reducer(left: list[str] | None, right: list[str] | None) -> list[str]:
    """Merge lessons uniquely, preserving order.

    - Keeps existing lessons from `left` in their original order
    - Appends only new lessons from `right` not already present
    - Compares by stripped text to avoid whitespace duplicates
    - Does NOT deduplicate semantic variants ("Cite sources." vs "Always cite sources.")
      — caller must prune_lessons() before injecting into act() system prompt
    """
    left_list = left or []
    right_list = right or []
    seen = set()
    result: list[str] = []
    for lesson in left_list + right_list:
        key = (lesson or "").strip()
        if key and key not in seen:
            seen.add(key)
            result.append(key)
    return result
```

</python>
</ex-unique-lessons-reducer>

---

## Graph Construction

Load [references/graph-boilerplate.md](references/graph-boilerplate.md) when assembling the graph, implementing/changing its nodes, or asking for a runnable example. It contains the state schema, node bodies, and wiring as one complete pattern. Skip it for reducer-only, thread-scope, or stop-condition questions.

Keep the routing contract: `act → tools → feedback` when tool calls exist, otherwise `act → feedback`; approval goes directly to `finalize`, rejection goes through `reflect`. After reflection, finalize when `attempt >= max_attempts` or the two most recent feedback notes are identical and non-empty; otherwise retry `act`. The attempt cap remains independent of convergence and any LLM-proposed `should_retry` value. Finalizing because of a cap/convergence is not human approval.

The reference's `input()` feedback is local-REPL-only. For production feedback, load `langgraph-human-in-the-loop`: `interrupt()` requires a checkpointer and `thread_id`; resume with `Command(resume=payload)` on the same thread, not a fresh input dict or `Command(update=...)`. The interrupted node restarts from its beginning, so pre-interrupt side effects must be idempotent.

---

## Persistent Lessons with PostgreSQL

**MANDATORY: Load `langgraph-persistence`** before wiring a PostgresSaver — it covers `.setup()` DDL lifecycle, connection pooling, and AsyncPostgresSaver for async graphs.

Compile the graph with the saver, call `.setup()` once at startup (not per request), and keep that saver alive for the graph's lifetime. Supply a task/user-scoped `thread_id` on each invocation. Reusing the same thread merges existing lessons; passing `lessons=[]` does not clear a reducer-backed list. Use a new thread for unrelated work; do not restart an interrupted run with initial state.

---

## Testing

**MANDATORY: Load `references/testing.md`** when the user asks "how do I test", "write unit tests", "mock feedback", "InMemorySaver test", or "test without a database".

Key points:
- The `feedback()` node's `input()` call blocks in any test runner. Replace it with `make_scripted_feedback(responses)` from `references/testing.md`.
- Always use unique `thread_id` per test case even with InMemorySaver — shared thread_ids cause lesson state bleed between tests.
- Use `InMemorySaver` for all unit/CI tests. Reserve `PostgresSaver` for integration smoke tests only.
- `FakeListChatModel` from `langchain_core.language_models.fake` lets you test reflect() and act() without calling the OpenAI API.

Cover the distinct stop paths:

1. Immediate approval (1 attempt, lessons unchanged)
2. One rejection then approval (lessons accumulate, `reflect()` fires)
3. Identical non-empty feedback twice stops before `max_attempts`
4. Distinct repeated rejections reach exactly `max_attempts` and finalize without setting approval

---

## Anti-patterns

Each item includes the non-obvious failure mode that only experience reveals.

**NEVER reuse the same thread_id across unrelated task types.**
Why: `unique_lessons_reducer` accumulates lessons from every run on that thread. Code-review lessons ("Always flag missing type hints") bleed into writing-assist runs and vice versa. The corruption is silent — the agent applies off-topic lessons confidently, and the degradation only shows up as subtle quality drift across sessions, not as an obvious error.

**NEVER use `input()` in the feedback() node outside a local REPL session.**
Why: `input()` blocks the calling thread, making the graph incompatible with async event loops (FastAPI, asyncio), multi-user web servers, and test runners that timeout blocking calls. It also cannot be interrupted cleanly — a hung `input()` call holds the thread and prevents graceful shutdown. For production, replace with the `interrupt()`/`Command` pattern from `langgraph-human-in-the-loop`. For tests, use `make_scripted_feedback` from `references/testing.md`.

**NEVER store verbose multi-sentence lessons.**
Why: act()'s system prompt includes every lesson as a bullet. Lessons exceeding ~15 words dilute the signal-to-noise ratio in the system prompt. In practice, a lesson like "When the user asks about data analysis, make sure to verify all facts and provide comprehensive explanations with multiple examples..." takes up as much attention budget as three short imperatives. Use short imperatives: "Verify facts before answering."

**NEVER skip the max_attempts guard in route_after_reflect.**
Why: LangGraph's conditional edges have no built-in termination condition — the graph runs forever until a node returns an edge that leads to END. A human who never approves, or a feedback function that always returns `approved=False`, will loop indefinitely burning tokens with no visible signal until the process is killed or the API budget runs out.

**NEVER call `checkpointer.setup()` on every request in production.**
Why: `setup()` issues `CREATE TABLE IF NOT EXISTS` DDL. Even though it's idempotent, DDL takes a table lock in most Postgres configurations. At high request volume, concurrent `setup()` calls queue against that lock and add measurable latency. Call `setup()` once at application startup (or as a migration step), not inside the per-request execution path.

**NEVER let the `lessons` list grow unbounded across many runs on the same thread.**
Why: `unique_lessons_reducer` deduplicates exact-match text but not semantic variants. A thread that has accumulated 30+ lessons will inject a system prompt section longer than many tasks' instructions. Past ~20 lessons, newer more-specific lessons compete for attention against older general ones; the model averages conflicting signals instead of prioritizing recency. Prune before injecting into act() (see `prune_lessons` in Expert Decision Guide).

**NEVER parse reflect()'s JSON output without a fallback.**
Why: LLMs occasionally return markdown code fences, trailing commas, or prose explanations alongside the JSON. `JsonOutputParser` raises on all of these. Without a `try/except`, a single malformed reflect output crashes the entire reflexion run — including discarding all lessons learned in earlier attempts. The fallback ensures the loop continues with a generic lesson rather than failing completely.

---

<boundaries>
### What This Skill Does NOT Cover

- Use reflexion for simple one-shot tasks — it adds unnecessary complexity
- Async reflexion graphs — use `AsyncPostgresSaver` and `async def` nodes (see `langgraph-persistence`)
- Store-based cross-thread lesson sharing — `langgraph-persistence` covers the Store API
- Production feedback() node implementation — load `langgraph-human-in-the-loop` for the interrupt/resume pattern
</boundaries>
