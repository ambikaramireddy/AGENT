"""Tool 4: web research with Tavily + LLM synthesis and source URLs."""
from config import TAVILY_API_KEY
from services.llm_service import ask
from utils.prompts import WEB_SYSTEM

MAX_RESULTS = 5


def run(query: str, session_id: str | None = None, history: list[dict] | None = None) -> dict:
    if not TAVILY_API_KEY:
        return {"answer": "Web research is unavailable: `TAVILY_API_KEY` is not set in `.env`.",
                "sources": []}

    from tavily import TavilyClient

    try:
        client = TavilyClient(api_key=TAVILY_API_KEY)
        resp = client.search(query=query[:400], max_results=MAX_RESULTS, search_depth="advanced")
    except Exception as exc:
        return {"answer": f"The web search failed: {exc}", "sources": []}

    results = resp.get("results", [])
    if not results:
        return {"answer": "The web search returned no results for that query.", "sources": []}

    context = "\n\n".join(
        f"[{i}] {r.get('title', 'Untitled')} ({r.get('url')})\n{(r.get('content') or '')[:1500]}"
        for i, r in enumerate(results, start=1)
    )
    answer = ask(WEB_SYSTEM, f"Web results:\n{context}\n\nRequest: {query}", temperature=0.2)
    sources = [{"ref": i, "title": r.get("title"), "url": r.get("url")}
               for i, r in enumerate(results, start=1)]
    return {"answer": answer, "sources": sources}
