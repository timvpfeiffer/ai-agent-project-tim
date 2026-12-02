"""Interface-independent baseline assistant service."""

import time
from collections.abc import Sequence
from pathlib import Path
from textwrap import shorten

from company_assistant.agent import run_agent
from company_assistant.connectors import load_all_documents
from company_assistant.database import DATABASE_PATH
from company_assistant.indexing import SemanticIndex
from company_assistant.models import (
    Answer,
    AnswerMode,
    Citation,
    CompanyDocument,
    EmployeeContext,
    RetrievalMode,
)
from company_assistant.retrieval import DEFAULT_MODE, lexical_search
from company_assistant.security import filter_permitted
from company_assistant.tools import ToolContext


def _excerpt(content: str, width: int = 240) -> str:
    """Create a compact readable preview without cutting a word in half."""

    normalized = " ".join(content.split())
    return shorten(normalized, width=width, placeholder="...")


def answer_with_baseline(
    question: str,
    employee: EmployeeContext,
    data_root: Path = Path("data/raw"),
) -> Answer:
    """Return extractive evidence from the deterministic starter retriever.

    Participants replace or extend this baseline with semantic retrieval and a
    tool-using agent. Keeping it runnable provides a comparison point.
    """

    documents = load_all_documents(data_root)
    results = lexical_search(question, documents, employee)
    if not results:
        return Answer(
            status="insufficient_evidence",
            text="I could not find permitted evidence for this question.",
            trace=["Loaded local exports", "Applied role filter", "Ran lexical search"],
        )

    evidence_lines = [
        f"- {result.document.title}: {_excerpt(result.document.content)}"
        for result in results
    ]
    citations = [
        Citation(
            source_id=result.document.source_id,
            title=result.document.title,
            source_type=result.document.source_type,
            source_path=result.document.source_path,
            occurred_at=result.document.occurred_at,
        )
        for result in results
    ]
    return Answer(
        status="evidence_found",
        text="Baseline evidence found:\n" + "\n".join(evidence_lines),
        citations=citations,
        trace=[
            "Loaded local exports",
            f"Applied role filter for {employee.role}",
            f"Returned {len(results)} lexical results",
            "No language model or agent was used",
        ],
    )


# --- Source resolution (B-408) ----------------------------------------------


def open_source(
    source_id: str, employee: EmployeeContext, data_root: Path = Path("data/raw")
) -> CompanyDocument | None:
    """Return a cited document only if the employee may see it right now.

    Permissions are checked again at resolution time, so a citation shown
    earlier cannot be used to open a record the employee is not allowed to see.
    Database citations (DB-*) are not documents and return None.
    """

    for document in filter_permitted(load_all_documents(data_root), employee):
        if document.source_id == source_id:
            return document
    return None


# --- Connected assistant (agent) --------------------------------------------


def get_index(documents: list | None = None) -> SemanticIndex:
    """Return the local semantic index, synchronized with the current exports."""

    index = SemanticIndex()
    index.sync(documents if documents is not None else load_all_documents())
    return index


def answer_question(
    question: str,
    employee: EmployeeContext,
    mode: AnswerMode = "agent",
    retrieval_mode: RetrievalMode = DEFAULT_MODE,
    history: Sequence[dict] = (),
    data_root: Path = Path("data/raw"),
    db_path: Path = DATABASE_PATH,
) -> Answer:
    """Single entry point for Streamlit, FastAPI and the evaluation runner."""

    start = time.perf_counter()
    if mode == "baseline":
        answer = answer_with_baseline(question, employee, data_root)
    else:
        documents = load_all_documents(data_root)
        index = get_index(documents) if retrieval_mode != "lexical" else None
        context = ToolContext(
            employee=employee,
            documents=documents,
            index=index,
            retrieval_mode=retrieval_mode,
            db_path=db_path,
        )
        answer = run_agent(question, context, history=history)
    answer.latency_ms = round((time.perf_counter() - start) * 1000, 1)
    return answer
