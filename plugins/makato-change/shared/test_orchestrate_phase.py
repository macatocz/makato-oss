"""Offline routing fixtures; these do not qualify LLM snapshot acquisition or prompt behavior."""

import copy
import json
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/orchestrate/scripts/detect_phase.py"
detect_phase = runpy.run_path(str(SCRIPT))["detect_phase"]


def open_pr(**changes):
    pr = {
        "url": "https://github.com/example/project/pull/42",
        "state": "OPEN",
        "head_sha": "a" * 40,
        "unresolved_threads": 0,
        "feedback_complete": True,
        "feedback": [],
    }
    pr.update(changes)
    return {"analyze_bytes": 140, "design_bytes": 220, "remote_complete": True, "pr": pr}


class PhaseDetectionTests(unittest.TestCase):
    def test_artifacts_override_stale_done_state(self):
        snapshot = open_pr()
        snapshot.update(analyze_bytes=0, change_state={"current_phase": "done", "phases_complete": ["analyze", "design", "execute"]})
        result = detect_phase(snapshot)
        self.assertEqual(result["next_phase"], "analyze")
        self.assertFalse(result["terminal"])

    def test_threshold_and_design_prerequisite(self):
        for analysis_size, design_size, phase in [(100, 220, "analyze"), (101, 100, "design")]:
            with self.subTest(phase=phase):
                result = detect_phase({"analyze_bytes": analysis_size, "design_bytes": design_size})
                self.assertEqual(result["next_phase"], phase)
                self.assertFalse(result["terminal"])

    def test_remote_failure_is_not_absent_pr(self):
        snapshot = {"analyze_bytes": 140, "design_bytes": 220, "remote_complete": False, "pr": None}
        self.assertIsNone(detect_phase(snapshot)["next_phase"])
        snapshot["remote_complete"] = True
        self.assertEqual(detect_phase(snapshot)["next_phase"], "execute")

    def test_incomplete_feedback_cannot_finish_round(self):
        result = detect_phase(open_pr(feedback_complete=False))
        self.assertFalse(result["terminal"])
        self.assertEqual(result["phases"]["resolve-review"], "unknown")

    def test_addressed_thread_is_handoff_not_merged(self):
        snapshot = open_pr(unresolved_threads=1, feedback=[{"id": "thread-1", "disposition": "addressed", "evidence": "Pushed fix at current head; reply URL"}])
        original = copy.deepcopy(snapshot)
        result = detect_phase(snapshot)
        self.assertTrue(result["terminal"])
        self.assertEqual(result["outcome"], "review_handoff")
        self.assertEqual(result["pr_state"], "OPEN")
        self.assertEqual(result["unresolved_threads"], 1)
        self.assertEqual(snapshot, original)

    def test_new_feedback_invalidates_previous_handoff(self):
        snapshot = open_pr()
        self.assertEqual(detect_phase(snapshot)["outcome"], "review_handoff")
        snapshot["pr"].update(head_sha="b" * 40, feedback=[{"id": "review-2", "disposition": "unaddressed"}])
        result = detect_phase(snapshot)
        self.assertFalse(result["terminal"])
        self.assertEqual(result["next_phase"], "resolve-review")
        self.assertEqual(result["pending_feedback_ids"], ["review-2"])
        self.assertEqual(result["head_sha"], "b" * 40)

    def test_external_merge_is_distinct_from_feedback_resolution(self):
        result = detect_phase(open_pr(state="MERGED", unresolved_threads=2, feedback_complete=False))
        self.assertTrue(result["terminal"])
        self.assertEqual(result["outcome"], "merged")
        self.assertEqual(result["phases"]["resolve-review"], "merged")
        self.assertEqual(result["unresolved_threads"], 2)

    def test_closed_unmerged_never_finishes(self):
        result = detect_phase(open_pr(state="CLOSED"))
        self.assertFalse(result["terminal"])
        self.assertIsNone(result["next_phase"])
        self.assertIn("human decision", result["reason"])

    def test_incomplete_thread_inventory_and_unproven_disposition_rejected(self):
        invalid = [
            open_pr(unresolved_threads=1),
            open_pr(feedback=[{"id": "thread-1", "disposition": "addressed"}]),
            open_pr(feedback=[{"id": "review-1", "disposition": "informational"}]),
            open_pr(feedback=[{"id": "review-1", "disposition": "unaddressed"}] * 2),
        ]
        for snapshot in invalid:
            with self.subTest(snapshot=snapshot), self.assertRaises(ValueError):
                detect_phase(snapshot)

    def test_cli_malformed_snapshot_has_no_success_output(self):
        run = subprocess.run([sys.executable, str(SCRIPT)], input='{"analyze_bytes": -1}', text=True, capture_output=True, check=False)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, "")
        self.assertIn("error", json.loads(run.stderr))

    def test_cli_transports_pending_feedback(self):
        snapshot = open_pr(feedback=[{"id": "inline-1", "disposition": "unaddressed"}])
        run = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(snapshot), text=True, capture_output=True, check=True)
        result = json.loads(run.stdout)
        self.assertEqual(result["pending_feedback_ids"], ["inline-1"])
        self.assertEqual(result["next_phase"], "resolve-review")
        self.assertFalse(result["terminal"])


if __name__ == "__main__":
    unittest.main()
