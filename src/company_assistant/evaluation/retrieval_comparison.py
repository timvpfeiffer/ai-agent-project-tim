"""Compare lexical, semantic and hybrid retrieval on one shared question set (B-405).

Run:  uv run python -m company_assistant.evaluation.retrieval_comparison
Writes data/generated/retrieval_comparison.json (git-ignored) and prints a summary.
No language model is called.
"""

import json
import time
from pathlib import Path
from statistics import mean

from pydantic import BaseModel

from company_assistant.api import EMPLOYEES
from company_assistant.connectors import load_all_documents
from company_assistant.evaluation.cases import load_evaluation_cases
from company_assistant.indexing import SemanticIndex
from company_assistant.retrieval import DEFAULT_TOP_K, search

TOP_K = DEFAULT_TOP_K
MODES = ("lexical", "semantic", "hybrid")
OUTPUT = Path("data/generated/retrieval_comparison.json")


class RetrievalQuestion(BaseModel):
    question_id: str
    employee_id: str
    question: str
    expected_source_ids: list[str]
    forbidden_source_ids: list[str]
    group: str


PRIORITY_QUESTIONS = [
    RetrievalQuestion(
        question_id="PQ-1",
        employee_id="leo",
        question="What is blocking the Atlas release and what happens next?",
        expected_source_ids=["GH-142", "GH-149", "DOC-ATLAS-403"],
        forbidden_source_ids=["DOC-HR-001"],
        group="priority",
    ),
    RetrievalQuestion(
        question_id="PQ-2",
        employee_id="leo",
        question="What is the currently approved Atlas target date, and who owns the go/no-go?",
        expected_source_ids=["SLACK-ATLAS-101", "DOC-ATLAS-403", "EMAIL-ACME-302"],
        forbidden_source_ids=["DOC-HR-001"],
        group="priority",
    ),
    RetrievalQuestion(
        question_id="PQ-3",
        employee_id="leo",
        question="Which Atlas GitHub issues are still open, and who is assigned?",
        expected_source_ids=["GH-142", "GH-149"],
        forbidden_source_ids=["DOC-HR-001"],
        group="priority",
    ),
    RetrievalQuestion(
        question_id="PQ-1b",
        employee_id="leo",
        question="Why can't we ship the billing migration yet?",
        expected_source_ids=["GH-142", "GH-149", "DOC-ATLAS-403"],
        forbidden_source_ids=["DOC-HR-001"],
        group="paraphrase",
    ),
    RetrievalQuestion(
        question_id="PQ-2b",
        employee_id="leo",
        question="When do we go live with the new billing, and who gives the final OK?",
        expected_source_ids=["SLACK-ATLAS-101", "DOC-ATLAS-403", "EMAIL-ACME-302"],
        forbidden_source_ids=["DOC-HR-001"],
        group="paraphrase",
    ),
    RetrievalQuestion(
        question_id="PQ-3b",
        employee_id="leo",
        question="Which engineering tickets for the migration are unresolved?",
        expected_source_ids=["GH-142", "GH-149"],
        forbidden_source_ids=["DOC-HR-001"],
        group="paraphrase",
    ),
]


def question_set() -> list[RetrievalQuestion]:
    """Supplied cases (document evidence only) plus Leo's priority questions."""

    questions = []
    for case in load_evaluation_cases():
        questions.append(
            RetrievalQuestion(
                question_id=case.case_id,
                employee_id=case.employee_id,
                question=case.question,
                # DB-* evidence comes from the database tool, not from retrieval.
                expected_source_ids=[s for s in case.expected_source_ids if not s.startswith("DB-")],
                forbidden_source_ids=case.forbidden_source_ids,
                group="supplied",
            )
        )
    return questions + PRIORITY_QUESTIONS


def run(index: SemanticIndex | None = None) -> dict:
    documents = load_all_documents()
    index = index or SemanticIndex()
    if not index.status().exists:
        index.rebuild(documents)
    else:
        index.sync(documents)
    index.search("warm up", EMPLOYEES["leo"], limit=1)  # load the embedding model once

    rows = []
    for item in question_set():
        employee = EMPLOYEES[item.employee_id]
        for mode in MODES:
            start = time.perf_counter()
            results = search(item.question, employee, mode, documents, index, limit=TOP_K)
            latency_ms = (time.perf_counter() - start) * 1000
            returned = [r.document.source_id for r in results]
            expected = set(item.expected_source_ids)
            found = expected & set(returned)
            rows.append(
                {
                    "question_id": item.question_id,
                    "group": item.group,
                    "mode": mode,
                    "returned": returned,
                    "expected": sorted(expected),
                    "recall": (len(found) / len(expected)) if expected else None,
                    "all_expected_found": (found == expected) if expected else None,
                    "forbidden_returned": sorted(set(returned) & set(item.forbidden_source_ids)),
                    "latency_ms": round(latency_ms, 1),
                }
            )

    summary = {}
    for mode in MODES:
        mode_rows = [r for r in rows if r["mode"] == mode]
        scored = [r for r in mode_rows if r["recall"] is not None]
        summary[mode] = {"forbidden_leaks": sum(bool(r["forbidden_returned"]) for r in mode_rows)}
        for group in ("all", "supplied", "priority", "paraphrase"):
            group_rows = scored if group == "all" else [r for r in scored if r["group"] == group]
            summary[mode][group] = {
                "questions": len(group_rows),
                "mean_recall": round(mean(r["recall"] for r in group_rows), 3),
                "all_expected_found": sum(r["all_expected_found"] for r in group_rows),
            }
        summary[mode]["mean_latency_ms"] = round(mean(r["latency_ms"] for r in mode_rows), 1)

    result = {"top_k": TOP_K, "index": index.status().model_dump(), "summary": summary, "rows": rows}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def _print(result: dict) -> None:
    s = result["summary"]
    print(f"Top-{result['top_k']} retrieval comparison ({OUTPUT})\n")
    print("| Mode | Recall all | Recall supplied | Recall priority | Recall paraphrase | All expected found (all) | Forbidden leaks | Mean latency |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for mode in MODES:
        m = s[mode]
        print(
            f"| {mode} | {m['all']['mean_recall']:.2f} | {m['supplied']['mean_recall']:.2f} | "
            f"{m['priority']['mean_recall']:.2f} | {m['paraphrase']['mean_recall']:.2f} | "
            f"{m['all']['all_expected_found']}/{m['all']['questions']} | {m['forbidden_leaks']} | {m['mean_latency_ms']} ms |"
        )
    print("\nPer question (recall):")
    ids = list(dict.fromkeys(r["question_id"] for r in result["rows"] if r["recall"] is not None))
    for qid in ids:
        cells = []
        for mode in MODES:
            row = next(r for r in result["rows"] if r["question_id"] == qid and r["mode"] == mode)
            cells.append(f"{mode[:3]}={row['recall']:.2f}")
        print(f"  {qid:8} " + "  ".join(cells))


if __name__ == "__main__":
    _print(run())
