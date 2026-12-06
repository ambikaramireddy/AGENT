"""Semantic retrieval + context formatting."""
from langchain_core.documents import Document

from config import TOP_K
from src import vector_store


def retrieve(query: str, session_id: str | None = None, k: int = TOP_K) -> list[Document]:
    return vector_store.search(query, session_id, k)


def build_context(docs: list[Document]) -> str:
    parts = []
    for i, d in enumerate(docs, start=1):
        m = d.metadata
        parts.append(f"[{i}] ({m.get('source')}, page {m.get('page')})\n{d.page_content}")
    return "\n\n".join(parts)


def to_sources(docs: list[Document]) -> list[dict]:
    seen, out = set(), []
    for i, d in enumerate(docs, start=1):
        m = d.metadata
        key = (m.get("source"), m.get("page"))
        if key in seen:
            continue
        seen.add(key)
        out.append(
            {
                "ref": i,
                "document": m.get("source"),
                "page": m.get("page"),
                "origin": m.get("source_type"),
                "snippet": d.page_content[:220].replace("\n", " ") + "...",
            }
        )
    return out
