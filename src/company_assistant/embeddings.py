"""Local text embeddings with one model on every platform.

Intel Macs have no PyTorch wheels for Python 3.13, so they use fastembed (ONNX
Runtime). Every other platform uses sentence-transformers. Both run the same
Hugging Face model, so vectors are comparable and no data leaves the machine.
"""

import platform
import sys
from functools import lru_cache
from typing import Protocol

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
"""Chosen over all-MiniLM-L6-v2 from the retrieval comparison (decision D-025)."""
EMBEDDING_DIMENSION = 384


class _Encoder(Protocol):
    def __call__(self, texts: list[str]) -> list[list[float]]: ...


def _is_intel_mac() -> bool:
    return sys.platform == "darwin" and platform.machine() == "x86_64"


@lru_cache(maxsize=1)
def _encoder() -> _Encoder:
    if _is_intel_mac():
        from fastembed import TextEmbedding

        model = TextEmbedding(EMBEDDING_MODEL)
        return lambda texts: [vector.tolist() for vector in model.embed(texts)]

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(EMBEDDING_MODEL)
    return lambda texts: model.encode(texts, normalize_embeddings=True).tolist()


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Return one normalized vector per text."""

    if not texts:
        return []
    return _encoder()(texts)


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
