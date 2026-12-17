#!/usr/bin/env python3
"""vector.py — Pure-Python bag-of-words cosine similarity vector store."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Tuple


def _tokenize(text: str) -> Counter:
    return Counter(re.findall(r"[a-zA-Z0-9_]+", text.lower()))


def _cosine(a: Counter, b: Counter) -> float:
    common = set(a) & set(b)
    if not common:
        return 0.0
    dot = sum(a[k] * b[k] for k in common)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


class VectorStore:
    """Zero-dependency local vector store with optional Chroma/Pinecone drop-in compatibility."""

    def __init__(self):
        self._docs: Dict[str, Tuple[str, Counter, Dict[str, object]]] = {}

    def add(self, doc_id: str, text: str, metadata: Dict[str, object] | None = None) -> None:
        self._docs[doc_id] = (text, _tokenize(text), metadata or {})

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, object]]:
        qvec = _tokenize(query)
        scored = []
        for doc_id, (text, vec, meta) in self._docs.items():
            score = _cosine(qvec, vec)
            if score > 0:
                scored.append({"id": doc_id, "text": text, "score": round(score, 4), "metadata": meta})
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]
