#!/usr/bin/env python3
"""rag.py — Retrieval-Augmented Generation context builder."""

from __future__ import annotations

from typing import List
from .vector import VectorStore


class RAGPipeline:
    def __init__(self, store: VectorStore | None = None):
        self.store = store or VectorStore()

    def ingest(self, doc_id: str, text: str) -> None:
        self.store.add(doc_id, text)

    def retrieve_context(self, query: str, top_k: int = 3) -> List[str]:
        return [str(hit["text"]) for hit in self.store.search(query, top_k=top_k)]

    def build_prompt(self, query: str, top_k: int = 3) -> str:
        chunks = self.retrieve_context(query, top_k=top_k)
        if not chunks:
            return query
        joined = "\n---\n".join(chunks)
        return f"Context:\n{joined}\n\nQuestion: {query}"
