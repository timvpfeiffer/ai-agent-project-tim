"""FastAPI contract tests (B-410, B-411). No LLM call: /ask is tested in baseline mode."""

import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from company_assistant import api
from company_assistant.actions import ActionStore

LEO = api.EMPLOYEES["leo"]


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self._saved = (api.ACTIONS_DIR, api.FEEDBACK_FILE)
        api.ACTIONS_DIR = Path(self.tmp.name) / "actions"
        api.FEEDBACK_FILE = Path(self.tmp.name) / "feedback.jsonl"
        self.client = TestClient(api.app)

    def tearDown(self) -> None:
        api.ACTIONS_DIR, api.FEEDBACK_FILE = self._saved
        self.tmp.cleanup()

    def test_health_does_not_need_a_model(self) -> None:
        self.assertEqual(self.client.get("/health").json()["status"], "ok")

    def test_ask_baseline_mode(self) -> None:
        response = self.client.post(
            "/ask", json={"question": "What is blocking the Atlas release?", "employee_id": "leo", "mode": "baseline"}
        )
        body = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["mode"], "baseline")
        self.assertTrue(body["answer_id"].startswith("ANS-"))
        self.assertNotIn("DOC-HR-001", [c["source_id"] for c in body["citations"]])

    def test_unknown_employee_is_rejected(self) -> None:
        response = self.client.post("/ask", json={"question": "x", "employee_id": "mallory", "mode": "baseline"})
        self.assertEqual(response.status_code, 403)

    def test_open_source_rechecks_permissions(self) -> None:
        self.assertEqual(self.client.get("/sources/GH-142", params={"employee_id": "leo"}).status_code, 200)
        self.assertEqual(self.client.get("/sources/DOC-HR-001", params={"employee_id": "leo"}).status_code, 404)
        self.assertEqual(self.client.get("/sources/DOC-HR-001", params={"employee_id": "priya"}).status_code, 200)

    def test_approval_flow_is_separate_and_identity_checked(self) -> None:
        store = ActionStore(api.ACTIONS_DIR)
        proposal = store.propose("create_github_issue", {"title": "Validate fix", "body": "b", "labels": ""}, LEO)

        pending = self.client.get("/actions/pending", params={"employee_id": "leo"}).json()
        self.assertEqual([p["proposal_id"] for p in pending], [proposal.proposal_id])

        wrong = self.client.post(f"/actions/{proposal.proposal_id}/approve", json={"employee_id": "maya"})
        self.assertEqual(wrong.status_code, 409)
        self.assertFalse(store.outbox_path.exists())

        edited = self.client.post(
            f"/actions/{proposal.proposal_id}/edit",
            json={"employee_id": "leo", "payload": {"title": "Edited", "body": "b", "labels": "atlas"}},
        )
        self.assertEqual(edited.json()["status"], "pending_approval")

        approved = self.client.post(f"/actions/{proposal.proposal_id}/approve", json={"employee_id": "leo"})
        self.assertEqual(approved.json()["status"], "executed")
        self.assertIn("Edited", store.outbox_path.read_text())

        again = self.client.post(f"/actions/{proposal.proposal_id}/approve", json={"employee_id": "leo"})
        self.assertEqual(again.status_code, 409)

    def test_reject_via_api(self) -> None:
        proposal = ActionStore(api.ACTIONS_DIR).propose("create_github_issue", {"title": "t", "body": "", "labels": ""}, LEO)
        response = self.client.post(f"/actions/{proposal.proposal_id}/reject", json={"employee_id": "leo"})
        self.assertEqual(response.json()["status"], "rejected")

    def test_feedback_stores_only_minimal_fields(self) -> None:
        response = self.client.post(
            "/feedback",
            json={"answer_id": "ANS-0123456789", "rating": "not_useful", "reason": "stale", "mode": "agent", "retrieval_mode": "hybrid"},
        )
        self.assertEqual(response.status_code, 200)
        stored = api.FEEDBACK_FILE.read_text()
        self.assertEqual(
            set(response.json()), {"answer_id", "rating", "reason", "mode", "retrieval_mode", "recorded_at"}
        )
        self.assertNotIn("question", stored)

    def test_feedback_rejects_bad_input(self) -> None:
        response = self.client.post(
            "/feedback", json={"answer_id": "free text", "rating": "great", "mode": "agent", "retrieval_mode": "hybrid"}
        )
        self.assertEqual(response.status_code, 422)

    def test_index_status(self) -> None:
        self.assertIn("exists", self.client.get("/index/status").json())


if __name__ == "__main__":
    unittest.main()
