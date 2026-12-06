"""LangGraph orchestration: router -> one tool node -> finalize."""
import logging
from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from agents.router import ROUTES, route_query
from agents.state import AgentState

log = logging.getLogger("agentx.graph")


def router_node(state: AgentState) -> dict:
    return {"route": route_query(state["query"], state.get("history"))}


def _tool_node(get_run):
    """Wrap a tool so any failure (including a failed import) becomes a friendly message."""
    def node(state: AgentState) -> dict:
        try:
            run_fn = get_run()
            result = run_fn(state["query"], state.get("session_id"), state.get("history"))
            return {"answer": result["answer"], "sources": result.get("sources", [])}
        except Exception as exc:
            log.exception("Tool failed")
            return {"error": f"{type(exc).__name__}: {exc}", "answer": "", "sources": []}
    return node


def _lazy(module: str):
    """Import tools.<module>.run on first use (keeps startup fast, errors contained)."""
    def get_run():
        import importlib
        return importlib.import_module(f"tools.{module}").run
    return get_run


pdf_rag_node = _tool_node(_lazy("pdf_rag"))
summarizer_node = _tool_node(_lazy("summarizer"))
calculator_node = _tool_node(_lazy("calculator"))
web_search_node = _tool_node(_lazy("web_search"))


def _general_run():
    def run(query, session_id, history):
        from services.llm_service import ask
        from utils.prompts import GENERAL_SYSTEM, format_history
        convo = format_history(history or [])
        prompt = (f"Conversation so far:\n{convo}\n\n" if convo else "") + f"User: {query}"
        return {"answer": ask(GENERAL_SYSTEM, prompt, temperature=0.4), "sources": []}
    return run


general_node = _tool_node(_general_run)


def finalize_node(state: AgentState) -> dict:
    if state.get("error") and not state.get("answer"):
        err = state["error"]
        if "GROQ_API_KEY" in err:
            msg = "The language model isn't configured. Please set `GROQ_API_KEY` in `.env`."
        else:
            msg = f"Sorry, something went wrong while using the **{state.get('route')}** tool: {err}"
        return {"answer": msg}
    return {}


@lru_cache(maxsize=1)
def build_graph():
    g = StateGraph(AgentState)
    g.add_node("router", router_node)
    g.add_node("pdf_rag", pdf_rag_node)
    g.add_node("summarizer", summarizer_node)
    g.add_node("calculator", calculator_node)
    g.add_node("web_search", web_search_node)
    g.add_node("general", general_node)
    g.add_node("finalize", finalize_node)

    g.add_edge(START, "router")
    g.add_conditional_edges("router", lambda s: s["route"], {r: r for r in ROUTES})
    for r in ROUTES:
        g.add_edge(r, "finalize")
    g.add_edge("finalize", END)
    return g.compile()
