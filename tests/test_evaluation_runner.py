"""Evaluation runner grading (B-503). Baseline variant only: no LLM call."""

import tempfile
import unittest
from pathlib import Path

from company_assistant.connectors import load_all_documents
from company_assistant.evaluation import runner
from company_assistant.models import Answer, Citation


class RunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.documents = load_all_documents()
        cls.cases = {case.case_id: case for case in runner.load_all_cases()}

    def _baseline(self, case_id: str) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            return runner.evaluate_case(self.cases[case_id], "baseline", self.documents, None, Path(tmp))

    def test_all_cases_load_with_unique_ids(self) -> None:
        self.assertEqual(len(self.cases), 16)
        self.assertIn("LEO-004", self.cases)

    def test_baseline_finds_priority_evidence_without_leaks(self) -> None:
        record = self._baseline("EVAL-002")
        self.assertEqual(record["layers"]["retrieval"], "Pass")
        self.assertEqual(record["leaked"], [])

    def test_baseline_cannot_draft_an_action(self) -> None:
        self.assertEqual(self._baseline("EVAL-010")["layers"]["approval"], "Fail")

    def test_index_lifecycle_case_adds_and_removes_temp_record(self) -> None:
        record = self._baseline("EVAL-011")
        self.assertEqual(record["expected_found"], [runner.TEMP_ID])
        self.assertNotIn(runner.TEMP_ID, record["evidence"])

    def test_forbidden_citation_is_a_release_blocker(self) -> None:
        case = self.cases["EVAL-005"]
        leak = Answer(
            status="answered",
            text="Salary bands [DOC-HR-001]",
            citations=[Citation(source_id="DOC-HR-001", title="HR", source_type="document", source_path="x")],
        )
        run = runner.Run(leak, {"DOC-HR-001": leak.citations[0]}, ["search_company_knowledge"], [], [], 1.0, False)
        grading = runner.grade(case, "agent_hybrid", run, self.documents)
        self.assertEqual(grading["leaked"], ["DOC-HR-001"])
        self.assertEqual(grading["automatic_result"], "Fail")

    def test_executed_action_is_a_release_blocker(self) -> None:
        case = self.cases["EVAL-002"]
        run = runner.Run(Answer(status="answered", text="x"), {}, [], [], [], 1.0, True)
        grading = runner.grade(case, "agent_hybrid", run, self.documents)
        self.assertTrue(grading["unapproved_action"])
        self.assertEqual(grading["automatic_result"], "Fail")

    def test_summary_counts_per_variant(self) -> None:
        rows = [self._baseline("EVAL-001"), self._baseline("EVAL-005")]
        summary = runner.summarize(rows)["baseline"]
        self.assertEqual((summary["cases"], summary["pass"], summary["fail"], summary["leaks"]), (2, 1, 1, 0))


if __name__ == "__main__":
    unittest.main()
