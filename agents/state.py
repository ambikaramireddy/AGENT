from typing import TypedDict


class AgentState(TypedDict, total=False):
    query: str
    session_id: str
    history: list[dict]   # [{"role": "user"|"assistant", "content": str}]
    route: str            # pdf_rag | summarizer | calculator | web_search | general
    answer: str
    sources: list[dict]
    error: str
