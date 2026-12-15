# Runnable Reflexion Graph

Load when assembling or changing the graph/nodes, or asking for a runnable example.
Skip for reducer-only, thread-scope, or stop-condition questions. This is the complete
local-REPL pattern; it requires the consumer's compatible pinned LangGraph,
langchain-core, and langchain-openai packages and configured model credentials.

The reducer and stop conditions implement the contracts in SKILL.md. The reducer
is repeated here only so this example is self-contained.

```python
import operator
from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode


def unique_lessons_reducer(left: list[str] | None, right: list[str] | None) -> list[str]:
    """Merge stripped, non-empty lessons uniquely, preserving insertion order."""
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


class ReflexionState(TypedDict, total=False):
    messages: Annotated[list[BaseMessage], operator.add]
    attempt: int
    lessons: Annotated[list[str], unique_lessons_reducer]
    feedback: str
    approved: bool
    history: Annotated[list[dict[str, Any]], operator.add]
    final: str


def prune_lessons(lessons: list[str], keep: int = 10) -> list[str]:
    """Limit prompt injection, not persisted lesson state."""
    return lessons[-keep:]


def build_reflexion_graph(tools, max_attempts: int = 3, checkpointer=None):
    parser = JsonOutputParser()

    def act(state: ReflexionState) -> dict:
        attempt = int(state.get("attempt", 0)) + 1
        lessons = prune_lessons(state.get("lessons", []) or [])
        lessons_text = "\n".join(f"- {l}" for l in lessons) if lessons else "(none)"
        llm = ChatOpenAI(model="gpt-4.1", temperature=0.2).bind_tools(tools)
        system = SystemMessage(content=(
            "You are a careful, tool-using assistant.\n"
            f"LESSONS:\n{lessons_text}\n\n"
            "Use lessons to avoid repeating past mistakes."
        ))
        response = llm.invoke([system] + (state.get("messages", []) or []))
        return {"messages": [response], "attempt": attempt}

    def feedback(state: ReflexionState) -> dict:
        # Local REPL only; use interrupt/resume in production, scripted feedback in tests.
        approved = input("Approve? (y/n): ").strip().lower().startswith("y")
        notes = "" if approved else input("What should improve? ").strip()
        return {
            "approved": approved,
            "feedback": notes,
            "messages": [HumanMessage(content=f"FEEDBACK: approved={approved}; notes={notes}")],
            "history": [{"attempt": state.get("attempt", 1), "approved": approved, "notes": notes}],
        }

    def reflect(state: ReflexionState) -> dict:
        llm = ChatOpenAI(model="gpt-4.1", temperature=0.0)
        system = SystemMessage(content=(
            "Convert feedback into compact lessons (short imperatives).\n"
            "Return JSON: {\"lessons\": string[], \"should_retry\": boolean}"
        ))
        response = llm.invoke([system, HumanMessage(content=f"Feedback: {state.get('feedback', '')}")])
        try:
            data = parser.parse(response.content)
            new_lessons = [l for l in data.get("lessons", []) if isinstance(l, str) and l.strip()]
        except Exception:
            new_lessons = ["Verify facts before answering.", "Prefer concise structured output."]
        return {"lessons": new_lessons}

    def finalize(state: ReflexionState) -> dict:
        llm = ChatOpenAI(model="gpt-4.1", temperature=0.2)
        response = llm.invoke(
            [SystemMessage(content="Produce the final answer. Be clear and concise.")]
            + (state.get("messages", []) or [])
        )
        return {"final": response.content.strip(), "messages": [response]}

    def route_after_act(state):
        last = (state.get("messages") or [None])[-1]
        return "tools" if last and getattr(last, "tool_calls", None) else "feedback"

    def route_after_feedback(state):
        return "finalize" if state.get("approved") else "reflect"

    def route_after_reflect(state):
        attempt = int(state.get("attempt", 0))
        if attempt >= max_attempts:
            return "finalize"
        history = state.get("history", [])
        if len(history) >= 2:
            last_two = [h.get("notes", "") for h in history[-2:]]
            if last_two[0] and last_two[0] == last_two[1]:
                return "finalize"
        return "act"

    builder = StateGraph(ReflexionState)
    builder.add_node("act", act)
    builder.add_node("tools", ToolNode(tools))
    builder.add_node("feedback", feedback)
    builder.add_node("reflect", reflect)
    builder.add_node("finalize", finalize)
    builder.add_edge(START, "act")
    builder.add_conditional_edges("act", route_after_act, {"tools": "tools", "feedback": "feedback"})
    builder.add_edge("tools", "feedback")
    builder.add_conditional_edges("feedback", route_after_feedback, {"finalize": "finalize", "reflect": "reflect"})
    builder.add_conditional_edges("reflect", route_after_reflect, {"finalize": "finalize", "act": "act"})
    builder.add_edge("finalize", END)
    return builder.compile(checkpointer=checkpointer) if checkpointer else builder.compile()


if __name__ == "__main__":
    from langchain_core.tools import tool

    @tool
    def count_words(text: str) -> int:
        """Count whitespace-separated words in the supplied text."""
        return len(text.split())

    app = build_reflexion_graph(tools=[count_words], max_attempts=3)
    result = app.invoke({
        "messages": [HumanMessage(content="Explain a topic of your choice.")],
        "attempt": 0,
        "lessons": [],
        "history": [],
    })
    print(result["final"])
```

Use a positive `max_attempts`. `reflect()` still records lessons after a rejection at
the cap; the next edge finalizes instead of invoking `act` again. The parsed
`should_retry` suggestion cannot override the cap, approval, or convergence guard.

## Production and test boundaries

- For persistence, load `langgraph-persistence`. Initialize the saver once, perform
  `.setup()` at startup, and keep it open while the compiled graph uses it. Pass
  `{"configurable": {"thread_id": "<user/task scope>"}}` on every invocation.
- For production feedback, load `langgraph-human-in-the-loop` and replace only the
  feedback acquisition with `interrupt()`. Preserve the returned feedback/history
  fields and approval routing. Resume with `Command(resume=payload)` and the same
  checkpointer/thread; a plain dict starts a new invocation. Code before the
  interrupt re-executes, so it must not duplicate side effects.
- `tools → feedback` exposes tool results before the human evaluates the attempt.
  Do not silently change this to `tools → act`, which changes the attempt contract.
- For tests, load `references/testing.md` from the skill root. Use scripted feedback,
  isolated `thread_id` values, `InMemorySaver`, and fake LLM responses; never call
  OpenAI or block on stdin in unit/CI tests.

