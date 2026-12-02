"""Semantic/hybrid retrieval and index lifecycle tests (B-402–B-404).

Uses the local embedding model and a temporary Qdrant folder; no network or LLM.
"""

import tempfile
import unittest
from pathlib import Path

from company_assistant.api import EMPLOYEES
from company_assistant.connectors import load_all_documents
from company_assistant.evaluation import load_evaluation_cases
from company_assistant.indexing import SemanticIndex, point_id
from company_assistant.models import CompanyDocument
from company_assistant.retrieval import search

LEO = EMPLOYEES["leo"]
MODES = ("lexical", "semantic", "hybrid")


def _temp_record(text: str = "Temporary Atlas work item: smoke test the rollback logs.") -> CompanyDocument:
    return CompanyDocument(
        source_id="GH-TEMP-900",
        source_type="github",
        title="Issue #900: Temporary Atlas work item",
        content=text,
        source_path="data/raw/github/temp.json",
        allowed_roles=frozenset({"engineering"}),
    )


class RetrievalPermissions(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.documents = load_all_documents()
        cls.index = SemanticIndex(Path(cls.tmp.name))
        cls.index.rebuild(cls.documents)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_supplied_cases_never_return_forbidden_sources_in_any_mode(self) -> None:
        for case in load_evaluation_cases():
            employee = EMPLOYEES[case.employee_id]
            for mode in MODES:
                with self.subTest(case=case.case_id, mode=mode):
                    results = search(case.question, employee, mode, self.documents, self.index, limit=15)
                    returned = {r.document.source_id for r in results}
                    self.assertFalse(returned & set(case.forbidden_source_ids))

    def test_semantic_results_only_contain_permitted_roles(self) -> None:
        for employee in EMPLOYEES.values():
            results = self.index.search("compensation salary refund policy release", employee, limit=15)
            with self.subTest(employee=employee.employee_id):
                self.assertTrue(results)
                for result in results:
                    self.assertIn(employee.role, result.document.allowed_roles)

    def test_hr_record_reachable_only_for_people_operations(self) -> None:
        query = "restricted compensation review"
        priya = {r.document.source_id for r in self.index.search(query, EMPLOYEES["priya"], limit=15)}
        leo = {r.document.source_id for r in self.index.search(query, LEO, limit=15)}
        self.assertIn("DOC-HR-001", priya)
        self.assertNotIn("DOC-HR-001", leo)

    def test_results_keep_source_metadata(self) -> None:
        for mode in MODES:
            for result in search("Atlas release", LEO, mode, self.documents, self.index):
                with self.subTest(mode=mode, source=result.document.source_id):
                    self.assertTrue(result.document.source_id)
                    self.assertTrue(result.document.source_path)
                    self.assertTrue(result.document.allowed_roles)

    def test_empty_query_returns_nothing(self) -> None:
        for mode in MODES:
            with self.subTest(mode=mode):
                self.assertEqual(search("   ", LEO, mode, self.documents, self.index), [])


class IndexLifecycle(unittest.TestCase):
    """EVAL-011: added record is retrievable, changed record updates, deleted record disappears."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.documents = load_all_documents()
        self.index = SemanticIndex(Path(self.tmp.name))
        self.index.rebuild(self.documents)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _ids(self, query: str) -> list[str]:
        return [r.document.source_id for r in self.index.search(query, LEO, limit=20)]

    def test_add_change_delete_cycle(self) -> None:
        query = "temporary Atlas work item"
        self.assertNotIn("GH-TEMP-900", self._ids(query))

        report = self.index.sync([*self.documents, _temp_record()])
        self.assertEqual(report.added, ["GH-TEMP-900"])
        self.assertEqual(report.unchanged, len(self.documents))
        self.assertIn("GH-TEMP-900", self._ids(query))

        changed = _temp_record("Temporary Atlas work item: status is now done.")
        report = self.index.sync([*self.documents, changed])
        self.assertEqual(report.updated, ["GH-TEMP-900"])
        hit = next(r for r in self.index.search(query, LEO, limit=20) if r.document.source_id == "GH-TEMP-900")
        self.assertIn("status is now done", hit.document.content)

        report = self.index.sync(self.documents)
        self.assertEqual(report.removed, ["GH-TEMP-900"])
        self.assertNotIn("GH-TEMP-900", self._ids(query))

    def test_role_change_is_detected_as_update(self) -> None:
        self.index.sync([*self.documents, _temp_record()])
        restricted = _temp_record().model_copy(update={"allowed_roles": frozenset({"finance"})})
        report = self.index.sync([*self.documents, restricted])
        self.assertEqual(report.updated, ["GH-TEMP-900"])
        self.assertNotIn("GH-TEMP-900", self._ids("temporary Atlas work item"))

    def test_rebuild_restores_complete_index(self) -> None:
        report = self.index.rebuild(self.documents)
        self.assertEqual(len(report.added), len(self.documents))
        status = self.index.status()
        self.assertTrue(status.exists)
        self.assertEqual(status.sources, len(self.documents))
        self.assertIsNotNone(status.last_indexed)

    def test_point_ids_are_stable(self) -> None:
        self.assertEqual(point_id("GH-142"), point_id("GH-142"))
        self.assertNotEqual(point_id("GH-142"), point_id("GH-149"))

    def test_duplicate_source_ids_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.index.sync([*self.documents, self.documents[0]])


if __name__ == "__main__":
    unittest.main()
