#!/usr/bin/env python3
"""Derive a change-workflow decision from one acquired snapshot; never fetch or mutate."""

import json
import sys


def detect_phase(snapshot: dict) -> dict:
    phases = {"analyze": "incomplete", "design": "blocked", "execute": "blocked", "resolve-review": "blocked"}
    result = {"phases": phases, "next_phase": None, "terminal": False, "outcome": None, "pending_feedback_ids": []}
    for phase in ("analyze", "design"):
        size = snapshot[f"{phase}_bytes"]
        if type(size) is not int or size < 0:
            raise ValueError(f"{phase}_bytes must be a nonnegative integer")
        if size <= 100:
            phases[phase] = "incomplete"
            result["next_phase"] = phase
            return result
        phases[phase] = "complete"

    phases["execute"] = "unknown"
    if snapshot.get("remote_complete") is not True:
        result["reason"] = "Linked-PR evidence is incomplete"
        return result
    pr = snapshot["pr"]
    if pr is None:
        phases["execute"] = "incomplete"
        result["next_phase"] = "execute"
        return result
    if not isinstance(pr, dict) or not pr.get("url") or not pr.get("head_sha"):
        raise ValueError("A linked PR requires its verified URL and head SHA")
    state = pr["state"]
    if state not in ("OPEN", "CLOSED", "MERGED"):
        raise ValueError("Unknown PR state")
    unresolved = pr["unresolved_threads"]
    if type(unresolved) is not int or unresolved < 0:
        raise ValueError("unresolved_threads must be a nonnegative integer")
    result.update(pr_url=pr["url"], pr_state=state, head_sha=pr["head_sha"], unresolved_threads=unresolved)
    phases["execute"] = "complete"
    if state == "MERGED":
        phases["resolve-review"] = "merged"
        result.update(terminal=True, outcome="merged")
        return result
    if state == "CLOSED":
        phases["resolve-review"] = "closed-unmerged"
        result["reason"] = "PR closed without merging; a human decision is required"
        return result

    phases["resolve-review"] = "unknown"
    if pr.get("feedback_complete") is not True:
        result["reason"] = "Review feedback evidence is incomplete"
        return result
    feedback = pr["feedback"]
    if not isinstance(feedback, list):
        raise ValueError("feedback must be a complete list")
    if len(feedback) < unresolved:
        raise ValueError("Unresolved threads are missing from the feedback inventory")
    seen = set()
    for item in feedback:
        identity = item["id"]
        if not isinstance(identity, str) or not identity or identity in seen:
            raise ValueError("Feedback IDs must be unique nonempty strings")
        seen.add(identity)
        disposition = item["disposition"]
        if disposition not in ("unaddressed", "addressed", "informational"):
            raise ValueError("Unknown feedback disposition")
        if disposition != "unaddressed" and not item.get("evidence"):
            raise ValueError("A feedback disposition requires a source citation")
        if disposition == "unaddressed":
            result["pending_feedback_ids"].append(identity)
    if result["pending_feedback_ids"]:
        phases["resolve-review"] = "needs-response"
        result["next_phase"] = "resolve-review"
    else:
        phases["resolve-review"] = "addressed" if feedback else "not-needed"
        result.update(terminal=True, outcome="review_handoff")
    return result


def main() -> int:
    try:
        snapshot = json.load(sys.stdin)
        if not isinstance(snapshot, dict):
            raise ValueError("Snapshot must be an object")
        result = detect_phase(snapshot)
    except (KeyError, TypeError, ValueError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
