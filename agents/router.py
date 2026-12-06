"""Intent detection: LLM classifier with a keyword fallback."""
import logging
import re

ROUTES = ("pdf_rag", "summarizer", "calculator", "web_search", "general")
log = logging.getLogger("agentx.router")


def keyword_route(query: str) -> str:
    q = query.lower()
    if len(query) > 800 and re.search(r"summar|key points|action items|decisions|tl;?dr", q):
        return "summarizer"
    if re.search(r"\bpdf\b|document|uploaded|according to (the|my)|in the (file|paper|report)", q):
        return "pdf_rag"
    if re.search(r"\d\s*[-+*/^%]\s*\d|calculate|percent|average|\bmean\b|solve|how much is", q):
        return "calculator"
    if re.search(r"latest|news|research|search (the )?(web|internet)|online|recent|current", q):
        return "web_search"
    if re.search(r"summar|action items|key points", q):
        return "summarizer"
    return "general"


def route_query(query: str, history: list[dict] | None = None) -> str:
    from services.llm_service import ask_json
    from utils.prompts import ROUTER_SYSTEM

    try:
        # A very long input is almost certainly pasted text; the router only needs the edges.
        snippet = query if len(query) < 3000 else query[:1500] + "\n...\n" + query[-1000:]
        data = ask_json(ROUTER_SYSTEM, snippet)
        route = str(data.get("route", "")).strip()
        if route in ROUTES:
            log.info("Routed to %s (%s)", route, data.get("reason"))
            return route
    except Exception as exc:
        log.warning("LLM routing failed (%s); using keyword fallback", exc)
    return keyword_route(query)
