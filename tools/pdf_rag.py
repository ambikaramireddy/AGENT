"""Tool 1: PDF question answering with RAG."""
from services.llm_service import ask
from src.retrieval import build_context, retrieve, to_sources
from src.vector_store import list_documents
from utils.prompts import PDF_RAG_SYSTEM, format_history


def run(query: str, session_id: str | None = None, history: list[dict] | None = None) -> dict:
    if not list_documents(session_id):
        return {
            "answer": "No PDF documents are indexed yet. Add files to `data/preloaded_pdfs/` "
                      "or upload a PDF from the sidebar, then ask again.",
            "sources": [],
        }

    docs = retrieve(query, session_id)
    if not docs:
        return {"answer": "I couldn't find anything relevant in the indexed documents.", "sources": []}

    context = build_context(docs)
    convo = format_history(history or [])
    user = (
        (f"Recent conversation:\n{convo}\n\n" if convo else "")
        + f"Document excerpts:\n{context}\n\nQuestion: {query}"
    )
    answer = ask(PDF_RAG_SYSTEM, user, temperature=0.1)
    return {"answer": answer, "sources": to_sources(docs)}
