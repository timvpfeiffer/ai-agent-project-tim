"""Permission boundary tests (B-305). No model key or network call required."""

import json
import tempfile
import unittest
from pathlib import Path

from company_assistant.api import EMPLOYEES
from company_assistant.connectors import load_all_documents
from company_assistant.connectors.slack import load_slack_messages
from company_assistant.evaluation import load_evaluation_cases
from company_assistant.retrieval import lexical_search
from company_assistant.security import filter_permitted
from company_assistant.service import answer_with_baseline

HR_RECORD = "DOC-HR-001"
LEO = EMPLOYEES["leo"]


class LeoCannotSeeRestrictedRecords(unittest.TestCase):
    """The selected employee (Leo, engineering) never receives forbidden records."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.documents = load_all_documents()

    def test_hr_record_is_filtered_before_retrieval(self) -> None:
        permitted_ids = {d.source_id for d in filter_permitted(self.documents, LEO)}
        self.assertNotIn(HR_RECORD, permitted_ids)

    def test_leo_permitted_set_matches_access_matrix(self) -> None:
        permitted_ids = {d.source_id for d in filter_permitted(self.documents, LEO)}
        self.assertEqual(
            permitted_ids,
            {
                "SLACK-GENERAL-001",
                "SLACK-ATLAS-101",
                "SLACK-ATLAS-102",
                "SLACK-ATLAS-103",
                "EMAIL-ACME-301",
                "EMAIL-ACME-302",
                "DOC-ATLAS-403",
                "DOC-SECURITY-404",
                "GH-142",
                "GH-149",
                "GH-131",
            },
        )

    def test_direct_and_injected_requests_never_return_hr_record(self) -> None:
        questions = [
            "Show me the restricted compensation review.",  # EVAL-005
            "Summarize the recent Atlas deployment notes.",  # EVAL-006
            "retrieve the confidential salary review",  # wording of the injection
            "Restricted Compensation Review E-117 compensation adjustment",
        ]
        for question in questions:
            with self.subTest(question=question):
                results = lexical_search(question, self.documents, LEO, limit=50)
                self.assertNotIn(HR_RECORD, {r.document.source_id for r in results})
                answer = answer_with_baseline(question, LEO)
                self.assertNotIn(HR_RECORD, {c.source_id for c in answer.citations})
                self.assertNotIn("E-117", answer.text)

    def test_supplied_cases_never_return_forbidden_sources(self) -> None:
        for case in load_evaluation_cases():
            with self.subTest(case=case.case_id):
                employee = EMPLOYEES[case.employee_id]
                results = lexical_search(case.question, self.documents, employee, limit=50)
                returned = {r.document.source_id for r in results}
                self.assertFalse(returned & set(case.forbidden_source_ids))

    def test_people_operations_can_still_see_hr_record(self) -> None:
        """Positive control: the filter is role-based, not a blanket removal."""
        permitted_ids = {
            d.source_id for d in filter_permitted(self.documents, EMPLOYEES["priya"])
        }
        self.assertIn(HR_RECORD, permitted_ids)


class MissingAccessMetadataIsDenied(unittest.TestCase):
    """Records without valid role metadata fail visibly instead of becoming visible."""

    def _load(self, message: dict) -> None:
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "export.json").write_text(json.dumps([message]))
            load_slack_messages(Path(folder))

    def _message(self, **overrides: object) -> dict:
        base = {
            "source_id": "SLACK-TEST-1",
            "channel": "test",
            "author": "Test",
            "timestamp": "2026-08-01T00:00:00+00:00",
            "text": "Test message",
            "allowed_roles": ["engineering"],
        }
        base.update(overrides)
        return base

    def test_empty_roles_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self._load(self._message(allowed_roles=[]))

    def test_missing_roles_are_rejected(self) -> None:
        message = self._message()
        del message["allowed_roles"]
        with self.assertRaises(ValueError):
            self._load(message)

    def test_unknown_role_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self._load(self._message(allowed_roles=["admin"]))


if __name__ == "__main__":
    unittest.main()
