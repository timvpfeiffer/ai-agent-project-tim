"""Permission-aware semantic index on local Qdrant with lifecycle management.

Design (B-402, B-404):
- One chunk per normalized record. All supplied records are short (a few
  sentences), so splitting would only separate facts from their context.
- Stable point IDs are derived from ``source_id`` and chunk number, so they do
  not change when text, title or position changes.
- A manifest stores a content hash per source. ``sync`` upserts new or changed
  records and deletes points whose source disappeared. ``rebuild`` drops the
  collection and indexes everything again.
- Every point carries ``allowed_roles``; searches filter on the caller's role
  inside Qdrant and the results are checked again with ``filter_permitted``.
- The local Qdrant folder is opened only for the duration of one operation, so
  Streamlit and FastAPI processes can share it.
"""

import hashlib
import json
import time
import uuid
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel
from qdrant_client import QdrantClient, models

from company_assistant.embeddings import EMBEDDING_DIMENSION, EMBEDDING_MODEL, embed_query, embed_texts
from company_assistant.models import CompanyDocument, EmployeeContext, SearchResult
from company_assistant.security import filter_permitted

INDEX_DIR = Path("data/index")
COLLECTION = "company_knowledge"
_ID_NAMESPACE = uuid.UUID("6f1d2c1e-6a8b-4c55-9a59-2b7c0a8f4e11")


class SyncReport(BaseModel):
    added: list[str] = []
    updated: list[str] = []
    removed: list[str] = []
    unchanged: int = 0
    indexed_at: str
    total_sources: int


class IndexStatus(BaseModel):
    exists: bool
    last_indexed: str | None = None
    sources: int = 0
    model: str = EMBEDDING_MODEL


def point_id(source_id: str, chunk: int = 0) -> str:
    return str(uuid.uuid5(_ID_NAMESPACE, f"{source_id}#{chunk}"))


def _chunk_text(document: CompanyDocument) -> str:
    return f"{document.title}\n{document.content}"


def content_hash(document: CompanyDocument) -> str:
    """Hash everything that changes retrieval or access, not just the text."""

    fingerprint = json.dumps(
        {
            "title": document.title,
            "content": document.content,
            "roles": sorted(document.allowed_roles),
            "confidentiality": document.confidentiality,
            "metadata": document.metadata,
            "occurred_at": document.occurred_at.isoformat() if document.occurred_at else None,
        },
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(fingerprint.encode()).hexdigest()


def _payload(document: CompanyDocument) -> dict:
    return {
        "source_id": document.source_id,
        "source_type": document.source_type,
        "title": document.title,
        "content": document.content,
        "source_path": document.source_path,
        "allowed_roles": sorted(document.allowed_roles),
        "confidentiality": document.confidentiality,
        "author": document.author,
        "occurred_at": document.occurred_at.isoformat() if document.occurred_at else None,
        "metadata": document.metadata,
        "chunk_index": 0,
        "content_hash": content_hash(document),
    }


def _document_from_payload(payload: dict) -> CompanyDocument:
    return CompanyDocument(
        source_id=payload["source_id"],
        source_type=payload["source_type"],
        title=payload["title"],
        content=payload["content"],
        source_path=payload["source_path"],
        allowed_roles=frozenset(payload["allowed_roles"]),
        confidentiality=payload["confidentiality"],
        author=payload.get("author"),
        occurred_at=payload.get("occurred_at"),
        metadata=payload.get("metadata") or {},
    )


class SemanticIndex:
    """Local Qdrant collection plus a JSON manifest for synchronization."""

    def __init__(self, path: Path = INDEX_DIR) -> None:
        self.path = path
        self.qdrant_path = path / "qdrant"
        self.manifest_path = path / "manifest.json"

    # -- storage helpers -------------------------------------------------
    @contextmanager
    def _client(self) -> Iterator[QdrantClient]:
        self.qdrant_path.mkdir(parents=True, exist_ok=True)
        last_error: Exception | None = None
        for _ in range(20):  # another process may hold the folder briefly
            try:
                client = QdrantClient(path=str(self.qdrant_path))
                break
            except (RuntimeError, BlockingIOError) as error:
                last_error = error
                time.sleep(0.25)
        else:
            raise RuntimeError("Semantic index is busy; try again.") from last_error
        try:
            yield client
        finally:
            client.close()

    def _load_manifest(self) -> dict:
        if not self.manifest_path.exists():
            return {"sources": {}, "last_indexed": None, "model": EMBEDDING_MODEL}
        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def _save_manifest(self, manifest: dict) -> None:
        self.path.mkdir(parents=True, exist_ok=True)
        self.manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    @staticmethod
    def _ensure_collection(client: QdrantClient) -> None:
        if not client.collection_exists(COLLECTION):
            client.create_collection(
                COLLECTION,
                vectors_config=models.VectorParams(
                    size=EMBEDDING_DIMENSION, distance=models.Distance.COSINE
                ),
            )

    # -- lifecycle -------------------------------------------------------
    def sync(self, documents: Sequence[CompanyDocument]) -> SyncReport:
        """Upsert new or changed records and delete records that disappeared."""

        manifest = self._load_manifest()
        if manifest.get("model") != EMBEDDING_MODEL:
            return self.rebuild(documents)

        known: dict = manifest["sources"]
        current = {document.source_id: document for document in documents}
        if len(current) != len(documents):
            raise ValueError("Duplicate source_id in documents; refusing to index.")

        changed = [
            document
            for source_id, document in current.items()
            if known.get(source_id, {}).get("hash") != content_hash(document)
        ]
        removed = sorted(set(known) - set(current))

        with self._client() as client:
            self._ensure_collection(client)
            if changed:
                vectors = embed_texts([_chunk_text(document) for document in changed])
                client.upsert(
                    COLLECTION,
                    points=[
                        models.PointStruct(
                            id=point_id(document.source_id),
                            vector=vector,
                            payload=_payload(document),
                        )
                        for document, vector in zip(changed, vectors, strict=True)
                    ],
                )
            if removed:
                client.delete(
                    COLLECTION,
                    points_selector=models.PointIdsList(
                        points=[pid for sid in removed for pid in known[sid]["point_ids"]]
                    ),
                )

        indexed_at = datetime.now(UTC).isoformat(timespec="seconds")
        report = SyncReport(
            added=sorted(d.source_id for d in changed if d.source_id not in known),
            updated=sorted(d.source_id for d in changed if d.source_id in known),
            removed=removed,
            unchanged=len(current) - len(changed),
            indexed_at=indexed_at,
            total_sources=len(current),
        )
        for document in changed:
            known[document.source_id] = {
                "hash": content_hash(document),
                "point_ids": [point_id(document.source_id)],
                "source_path": document.source_path,
            }
        for source_id in removed:
            known.pop(source_id)
        manifest.update(sources=known, last_indexed=indexed_at, model=EMBEDDING_MODEL)
        self._save_manifest(manifest)
        return report

    def rebuild(self, documents: Sequence[CompanyDocument]) -> SyncReport:
        """Drop the collection and manifest, then index everything again."""

        with self._client() as client:
            if client.collection_exists(COLLECTION):
                client.delete_collection(COLLECTION)
        if self.manifest_path.exists():
            self.manifest_path.unlink()
        return self.sync(documents)

    def status(self) -> IndexStatus:
        manifest = self._load_manifest()
        if not manifest["sources"]:
            return IndexStatus(exists=False)
        return IndexStatus(
            exists=True,
            last_indexed=manifest["last_indexed"],
            sources=len(manifest["sources"]),
            model=manifest.get("model", EMBEDDING_MODEL),
        )

    # -- retrieval -------------------------------------------------------
    def search(
        self, query: str, employee: EmployeeContext, limit: int = 4
    ) -> list[SearchResult]:
        """Semantic search restricted to the employee's role before scoring."""

        if not query.strip():
            return []
        vector = embed_query(query)
        role_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="allowed_roles", match=models.MatchAny(any=[employee.role])
                )
            ]
        )
        with self._client() as client:
            if not client.collection_exists(COLLECTION):
                raise RuntimeError("Semantic index has not been built yet.")
            hits = client.query_points(
                COLLECTION,
                query=vector,
                query_filter=role_filter,
                limit=limit,
                with_payload=True,
            ).points

        documents = [_document_from_payload(hit.payload) for hit in hits]
        permitted = {d.source_id for d in filter_permitted(documents, employee)}
        return [
            SearchResult(document=document, score=float(hit.score))
            for document, hit in zip(documents, hits, strict=True)
            if document.source_id in permitted
        ]
