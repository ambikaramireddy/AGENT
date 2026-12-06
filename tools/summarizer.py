"""Tool 2: long-conversation summarization (map-reduce for very long input)."""
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import SUMMARY_DIRECT_CHARS
from services.llm_service import ask
from utils.prompts import SUMMARY_MAP_SYSTEM, SUMMARY_REDUCE_PREFIX, SUMMARY_SYSTEM


def run(query: str, session_id: str | None = None, history: list[dict] | None = None) -> dict:
    text = query.strip()
    if len(text) < 40:
        return {
            "answer": "Please paste the conversation or text you want summarized "
                      "(or load a .txt file from the sidebar).",
            "sources": [],
        }

    if len(text) <= SUMMARY_DIRECT_CHARS:
        return {"answer": ask(SUMMARY_SYSTEM, text, temperature=0.2), "sources": []}

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=8000, chunk_overlap=300, separators=["\n\n", "\n", ". ", " ", ""]
    )
    parts = splitter.split_text(text)
    partials = [
        f"### Part {i}/{len(parts)}\n" + ask(SUMMARY_MAP_SYSTEM, part, temperature=0.1)
        for i, part in enumerate(parts, start=1)
    ]
    merged = SUMMARY_REDUCE_PREFIX + "\n\n".join(partials)
    return {"answer": ask(SUMMARY_SYSTEM, merged, temperature=0.2), "sources": []}
