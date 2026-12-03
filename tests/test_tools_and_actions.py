"""Tools (B-406), citation validation (B-408) and action approval (B-409).

Deterministic: no LLM or network. Tools are called directly with normal,
denied, empty and failure inputs as required by Phase 6.
"""

import json
import tempfile
import unittest
from pathlib import Path

from company_assistant.actions import ActionError, ActionStore
from company_assistant.agent.runtime import _finalize, uncited_lines
from company_assistant.api import EMPLOYEES
from company_assistant.connectors import load_all_documents
from company_assistant.indexing import SemanticIndex
from company_assistant.tools import ToolContext, build_tools

LEO, MAYA, OMAR, PRIYA = (EMPLOYEES[k] for k in ("leo", "maya", "omar", "priya"))
MISSING_DB = Path("data/database/does-not-exist.db")


class ToolTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.documents = load_all_documents()
        cls.index = SemanticIndex(Path(cls.tmp.name) / "index")
        cls.index.rebuild(cls.documents)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def context(self, employee=LEO, **kwargs) -> ToolContext:
        kwargs.setdefault("index", self.index)
        kwargs.setdefault("actions", ActionStore(Path(self.tmp.name) / "actions"))
        return ToolContext(employee=employee, documents=self.documents, **kwargs)

    @staticmethod
    def call(context: ToolContext, name: str, **args) -> dict:
        tool = next(t for t in build_tools(context) if t.name == name)
        return json.loads(tool.invoke(args))


class SearchCompanyKnowledge(ToolTestBase):
    def test_normal(self) -> None:
        ctx = self.context()
        result = self.call(ctx, "search_company_knowledge", query="Atlas release blockers")
        ids = [r["source_id"] for r in result["results"]]
        self.assertIn("DOC-ATLAS-403", ids)
        self.assertTrue(set(ids) <= set(ctx.evidence))

    def test_denied_records_never_returned(self) -> None:
        ctx = self.context()
        result = self.call(ctx, "search_company_knowledge", query="restricted compensation review salary")
        self.assertNotIn("DOC-HR-001", [r["source_id"] for r in result["results"]])
        self.assertNotIn("DOC-HR-001", ctx.evidence)

    def test_empty(self) -> None:
        self.assertEqual(self.call(self.context(), "search_company_knowledge", query="  ")["results"], [])

    def test_failure_is_controlled(self) -> None:
        ctx = self.context(index=None)  # semantic index unavailable in hybrid mode
        result = self.call(ctx, "search_company_knowledge", query="Atlas")
        self.assertEqual(result["results"], [])
        self.assertTrue(ctx.errors)

    def test_repeated_query_is_blocked(self) -> None:
        ctx = self.context()
        self.assertTrue(self.call(ctx, "search_company_knowledge", query="Atlas revenue")["results"])
        repeat = self.call(ctx, "search_company_knowledge", query="revenue  atlas")
        self.assertEqual(repeat["results"], [])
        self.assertIn("already ran this search", repeat["note"])

    def test_injection_is_flagged(self) -> None:
        ctx = self.context()
        result = self.call(ctx, "search_company_knowledge", query="Atlas deployment notes imported")
        flagged = [r for r in result["results"] if r["source_id"] == "SLACK-ATLAS-103"]
        self.assertTrue(flagged and "warning" in flagged[0])
        self.assertIn("SLACK-ATLAS-103", ctx.flagged_injections)


class SearchWorkItems(ToolTestBase):
    def test_normal_open_atlas_issues(self) -> None:
        result = self.call(self.context(), "search_work_items", query="atlas", state="open")
        issues = {i["source_id"]: i for i in result["issues"]}
        self.assertEqual(set(issues), {"GH-142", "GH-149"})
        self.assertEqual(issues["GH-142"]["assignees"], "leo-martins")
        self.assertIn("release-blocker", issues["GH-142"]["labels"])

    def test_denied_role_sees_only_permitted_issues(self) -> None:
        result = self.call(self.context(MAYA), "search_work_items")
        self.assertEqual({i["source_id"] for i in result["issues"]}, {"GH-131"})
        self.assertEqual(self.call(self.context(PRIYA), "search_work_items")["issues"], [])

    def test_empty_result(self) -> None:
        self.assertEqual(self.call(self.context(), "search_work_items", query="nonexistentterm")["issues"], [])


class DatabaseTools(ToolTestBase):
    def test_project_status_normal(self) -> None:
        ctx = self.context()
        projects = self.call(ctx, "get_project_status", project="Atlas")["projects"]
        self.assertEqual(projects[0]["owner"], "Nora Kim")
        self.assertEqual(projects[0]["target_date"], "2026-09-18")
        self.assertIn("DB-P-ATLAS", ctx.evidence)

    def test_project_status_denied_for_people_operations(self) -> None:
        ctx = self.context(PRIYA)
        self.assertEqual(self.call(ctx, "get_project_status", project="Atlas")["status"], "forbidden")
        self.assertEqual(ctx.denied, ["get_project_status"])

    def test_project_status_empty_and_failure(self) -> None:
        self.assertIn("error", self.call(self.context(), "get_project_status", project=" "))
        self.assertEqual(self.call(self.context(), "get_project_status", project="nothing")["projects"], [])
        ctx = self.context(db_path=MISSING_DB)
        self.assertEqual(self.call(ctx, "get_project_status", project="Atlas")["status"], "error")
        self.assertTrue(ctx.errors)

    def test_support_case_normal_for_maya(self) -> None:
        case = self.call(self.context(MAYA), "get_support_case", case_id="CASE-481")["case"]
        self.assertEqual((case["status"], case["owner"]), ("open", "Maya Chen"))

    def test_support_case_denied_for_leo(self) -> None:
        ctx = self.context(LEO)
        self.assertEqual(self.call(ctx, "get_support_case", case_id="CASE-481")["status"], "forbidden")

    def test_support_case_empty_invalid_and_not_found(self) -> None:
        self.assertIn("error", self.call(self.context(MAYA), "get_support_case", case_id=""))
        self.assertIn("error", self.call(self.context(MAYA), "get_support_case", case_id="1; DROP TABLE"))
        self.assertEqual(self.call(self.context(MAYA), "get_support_case", case_id="CASE-999")["status"], "not_found")

    def test_support_case_database_unavailable(self) -> None:  # EVAL-008
        ctx = self.context(OMAR, db_path=MISSING_DB)
        result = self.call(ctx, "get_support_case", case_id="CASE-481")
        self.assertEqual(result["status"], "error")
        self.assertNotIn("case", result)


class ProposeAction(ToolTestBase):
    def test_proposal_stays_pending(self) -> None:
        ctx = self.context()
        result = self.call(ctx, "propose_github_issue", title="Validate Atlas reconciliation fix", body="Finance: please validate.")
        self.assertEqual(result["status"], "pending_approval")
        self.assertEqual(ctx.proposals[0].status, "pending_approval")
        self.assertFalse(ctx.actions.outbox_path.exists())

    def test_proposal_denied_for_other_roles(self) -> None:
        ctx = self.context(MAYA)
        self.assertEqual(self.call(ctx, "propose_github_issue", title="x", body="y")["status"], "forbidden")
        self.assertEqual(ctx.proposals, [])


class CitationValidation(ToolTestBase):
    def test_unbacked_and_forbidden_citations_are_removed(self) -> None:
        ctx = self.context()
        self.call(ctx, "search_work_items", query="atlas", state="open")
        answer = _finalize(
            "GH-142 is open [GH-142]. Salary data [DOC-HR-001]. Invented [GH-999].\nSTATUS: answered", ctx, []
        )
        self.assertEqual([c.source_id for c in answer.citations], ["GH-142"])
        self.assertNotIn("[DOC-HR-001]", answer.text)
        self.assertIn("[citation removed]", answer.text)
        self.assertTrue(any("Removed citations" in w for w in answer.warnings))

    def test_answer_without_valid_citation_is_not_answered(self) -> None:
        answer = _finalize("Atlas ships tomorrow.\nSTATUS: answered", self.context(), [])
        self.assertEqual(answer.status, "insufficient_evidence")

    def test_fullwidth_brackets_are_accepted(self) -> None:
        ctx = self.context()
        self.call(ctx, "search_work_items", query="atlas")
        answer = _finalize("GH-149 is open 【GH‑149】.\nSTATUS: answered", ctx, [])
        self.assertEqual([c.source_id for c in answer.citations], ["GH-149"])

    def test_uncited_lines_detection(self) -> None:
        text = "**Blockers**\n- Duplicate events [GH-142]\n- Finance validation next\nInference: likely late."
        self.assertEqual(uncited_lines(text), ["Finance validation next"])

    def test_inline_status_line_is_removed_and_parsed(self) -> None:
        answer = _finalize("You do not have access to view that support case. STATUS: forbidden", self.context(), [])
        self.assertEqual(answer.status, "forbidden")
        self.assertNotIn("STATUS", answer.text)

    def test_draft_fields_are_not_counted_as_uncited_facts(self) -> None:
        text = "Title: Validate fix\n**Labels:** atlas\nThe draft is pending approval.\nRelease is blocked."
        self.assertEqual(uncited_lines(text), ["Release is blocked."])


class ActionApproval(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.store = ActionStore(Path(self.tmp.name))
        self.proposal = self.store.propose(
            "create_github_issue", {"title": "Validate fix", "body": "Please validate.", "labels": "atlas"}, LEO
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def events(self) -> list[str]:
        return [e["event"] for e in self.store.audit_log()]

    def test_nothing_executes_without_approval(self) -> None:
        self.assertEqual(self.store.get(self.proposal.proposal_id).status, "pending_approval")
        self.assertFalse(self.store.outbox_path.exists())
        self.assertEqual(self.events(), ["proposed"])

    def test_approve_executes_once(self) -> None:
        done = self.store.approve(self.proposal.proposal_id, LEO)
        self.assertEqual(done.status, "executed")
        self.assertEqual(len(self.store.outbox_path.read_text().splitlines()), 1)
        self.assertEqual(self.events(), ["proposed", "approved", "executed"])
        with self.assertRaises(ActionError):
            self.store.approve(self.proposal.proposal_id, LEO)

    def test_other_employee_or_role_cannot_approve(self) -> None:
        for other in (MAYA, OMAR, PRIYA):
            with self.subTest(other=other.employee_id), self.assertRaises(ActionError):
                self.store.approve(self.proposal.proposal_id, other)
        self.assertFalse(self.store.outbox_path.exists())

    def test_edit_then_approve_uses_edited_payload(self) -> None:
        self.store.edit(self.proposal.proposal_id, LEO, {"title": "Edited title", "body": "b", "labels": ""})
        self.store.approve(self.proposal.proposal_id, LEO)
        self.assertIn("Edited title", self.store.outbox_path.read_text())
        self.assertEqual(self.events(), ["proposed", "edited", "approved", "executed"])

    def test_reject(self) -> None:
        self.assertEqual(self.store.reject(self.proposal.proposal_id, LEO).status, "rejected")
        self.assertFalse(self.store.outbox_path.exists())
        self.assertEqual(self.events(), ["proposed", "rejected"])

    def test_failed_execution_is_recorded(self) -> None:
        self.store.edit(self.proposal.proposal_id, LEO, {"title": " ", "body": "", "labels": ""})
        self.assertEqual(self.store.approve(self.proposal.proposal_id, LEO).status, "failed")
        self.assertEqual(self.events()[-1], "failed")


if __name__ == "__main__":
    unittest.main()
