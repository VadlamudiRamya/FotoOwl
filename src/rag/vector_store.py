"""
Local Chroma vector store with two collections:
  - style_guides       (whole-entry chunks, retrieved by storyboard writer)
  - remotion_snippets  (per-function chunks, retrieved by script generator
                         and compiler/fixer)

Uses Chroma's default local sentence-embedding function so no embedding
API key is required - keeps the RAG layer runnable offline / cheaply.
"""
from __future__ import annotations

import chromadb
from chromadb.utils import embedding_functions

from .seed_data import STYLE_GUIDES, REMOTION_SNIPPETS

_DB_PATH = ".chroma_db"


class RAGStore:
    def __init__(self, path: str = _DB_PATH):
        self.client = chromadb.PersistentClient(path=path)
        self.embed_fn = embedding_functions.DefaultEmbeddingFunction()
        self.style_collection = self.client.get_or_create_collection(
            "style_guides", embedding_function=self.embed_fn
        )
        self.snippet_collection = self.client.get_or_create_collection(
            "remotion_snippets", embedding_function=self.embed_fn
        )

    def seed(self) -> None:
        """Idempotent seed - skips if already populated."""
        if self.style_collection.count() == 0:
            self.style_collection.add(
                ids=[d["id"] for d in STYLE_GUIDES],
                documents=[d["text"] for d in STYLE_GUIDES],
                metadatas=[d["metadata"] for d in STYLE_GUIDES],
            )
        if self.snippet_collection.count() == 0:
            self.snippet_collection.add(
                ids=[d["id"] for d in REMOTION_SNIPPETS],
                documents=[d["text"] for d in REMOTION_SNIPPETS],
                metadatas=[d["metadata"] for d in REMOTION_SNIPPETS],
            )

    def query_style(self, query_text: str, n_results: int = 3) -> list[str]:
        res = self.style_collection.query(query_texts=[query_text], n_results=n_results)
        return res["documents"][0] if res["documents"] else []

    def query_snippets(self, query_text: str, n_results: int = 3) -> list[str]:
        res = self.snippet_collection.query(query_texts=[query_text], n_results=n_results)
        return res["documents"][0] if res["documents"] else []


_store: RAGStore | None = None


def get_store() -> RAGStore:
    global _store
    if _store is None:
        _store = RAGStore()
        _store.seed()
    return _store
