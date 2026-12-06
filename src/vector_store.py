"""ChromaDB access: one collection, metadata separates preloaded vs. per-session uploads."""
import threading
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document

from config import CHROMA_DIR, COLLECTION_NAME
from src.embeddings import get_embeddings

_lock = threading.Lock()


@lru_cache(maxsize=1)
def get_store() -> Chroma:
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
    )


def scope_filter(session_id: str | None) -> dict:
    """Preloaded docs are visible to everyone; uploads only to their own session."""
    preloaded = {"source_type": {"$eq": "preloaded"}}
    if not session_id:
        return preloaded
    return {"$or": [preloaded, {"session_id": {"$eq": session_id}}]}


def hash_exists(file_hash: str, source_type: str, session_id: str = "") -> bool:
    where = [{"file_hash": {"$eq": file_hash}}, {"source_type": {"$eq": source_type}}]
    if source_type == "uploaded":
        where.append({"session_id": {"$eq": session_id}})
    res = get_store()._collection.get(where={"$and": where}, limit=1)
    return bool(res["ids"])


def add_chunks(chunks: list[Document], ids: list[str]) -> None:
    with _lock:
        get_store().add_documents(chunks, ids=ids)


def search(query: str, session_id: str | None, k: int) -> list[Document]:
    return get_store().similarity_search(query, k=k, filter=scope_filter(session_id))


def list_documents(session_id: str | None) -> list[dict]:
    res = get_store()._collection.get(where=scope_filter(session_id), include=["metadatas"])
    docs: dict[str, dict] = {}
    for meta in res["metadatas"] or []:
        entry = docs.setdefault(
            meta["file_hash"],
            {
                "name": meta["source"],
                "source_type": meta["source_type"],
                "pages": meta.get("total_pages"),
                "chunks": 0,
            },
        )
        entry["chunks"] += 1
    return sorted(docs.values(), key=lambda d: (d["source_type"], d["name"]))


def delete_session(session_id: str) -> None:
    with _lock:
        get_store()._collection.delete(where={"session_id": {"$eq": session_id}})
