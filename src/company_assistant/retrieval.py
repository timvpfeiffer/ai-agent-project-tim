"""Deterministic lexical baseline for comparison with semantic retrieval."""

import re
from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING

from company_assistant.models import (
    CompanyDocument,
    EmployeeContext,
    RetrievalMode,
    SearchResult,
)
from company_assistant.security import filter_permitted

if TYPE_CHECKING:
    from company_assistant.indexing import SemanticIndex

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9]+")


def _tokens(text: str) -> set[str]:
    return {token.lower() for token in TOKEN_PATTERN.findall(text) if len(token) > 2}


def lexical_search(
    query: str,
    documents: Iterable[CompanyDocument],
    employee: EmployeeContext,
    limit: int = 4,
) -> list[SearchResult]:
    """Rank permitted documents by query-token coverage.

    This transparent baseline is intentionally limited. Preserve it when adding
    semantic retrieval so the project can measure whether complexity helps.
    """

    query_tokens = _tokens(query)
    if not query_tokens:
        return []

    results: list[SearchResult] = []
    for document in filter_permitted(documents, employee):
        document_tokens = _tokens(f"{document.title} {document.content}")
        score = len(query_tokens.intersection(document_tokens)) / len(query_tokens)
        if score > 0:
            results.append(SearchResult(document=document, score=score))

    results.sort(
        key=lambda result: (
            result.score,
            result.document.occurred_at.timestamp()
            if result.document.occurred_at
            else 0.0,
        ),
        reverse=True,
    )
    return results[:limit]


# --- Semantic and hybrid retrieval (B-402, B-403) ------------------------------

DEFAULT_MODE: RetrievalMode = "hybrid"
DEFAULT_TOP_K = 6
"""Default chosen from the comparison in evaluation/retrieval_comparison.py (D-025)."""

RRF_K = 60
"""Reciprocal Rank Fusion constant (Cormack et al., 2009). Standard value, no tuning."""

CANDIDATES_PER_MODE = 10


def hybrid_search(
    query: str,
    documents: Sequence[CompanyDocument],
    employee: EmployeeContext,
    index: "SemanticIndex",
    limit: int = 4,
) -> list[SearchResult]:
    """Fuse lexical and semantic rankings with Reciprocal Rank Fusion.

    score(doc) = sum over both rankings of 1 / (RRF_K + rank). Using ranks
    instead of raw scores avoids comparing token overlap with cosine
    similarity. Both inputs are already permission-filtered, and the fused
    list is filtered once more before it is returned.
    """

    lexical = lexical_search(query, documents, employee, limit=CANDIDATES_PER_MODE)
    semantic = index.search(query, employee, limit=CANDIDATES_PER_MODE)

    fused: dict[str, float] = {}
    by_id: dict[str, CompanyDocument] = {}
    for ranking in (lexical, semantic):
        for rank, result in enumerate(ranking, start=1):
            source_id = result.document.source_id
            fused[source_id] = fused.get(source_id, 0.0) + 1.0 / (RRF_K + rank)
            by_id[source_id] = result.document

    permitted = {d.source_id for d in filter_permitted(by_id.values(), employee)}
    ranked = sorted(
        (sid for sid in fused if sid in permitted), key=lambda sid: fused[sid], reverse=True
    )
    return [SearchResult(document=by_id[sid], score=fused[sid]) for sid in ranked[:limit]]


def search(
    query: str,
    employee: EmployeeContext,
    mode: RetrievalMode,
    documents: Sequence[CompanyDocument],
    index: "SemanticIndex | None" = None,
    limit: int = 4,
) -> list[SearchResult]:
    """Single entry point for all three retrieval modes."""

    if mode == "lexical":
        return lexical_search(query, documents, employee, limit=limit)
    if index is None:
        raise ValueError(f"Retrieval mode '{mode}' needs a semantic index.")
    if mode == "semantic":
        return index.search(query, employee, limit=limit)
    if mode == "hybrid":
        return hybrid_search(query, documents, employee, index, limit=limit)
    raise ValueError(f"Unknown retrieval mode: {mode}")
