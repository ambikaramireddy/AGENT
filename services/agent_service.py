"""Runs the agent graph and keeps short per-session conversation memory."""
import threading
from collections import defaultdict, deque

from agents.graph import build_graph
from config import MEMORY_TURNS

_memory: dict[str, deque] = defaultdict(lambda: deque(maxlen=MEMORY_TURNS * 2))
_lock = threading.Lock()


def get_history(session_id: str) -> list[dict]:
    with _lock:
        return list(_memory[session_id])


def clear_history(session_id: str) -> None:
    with _lock:
        _memory.pop(session_id, None)


def chat(query: str, session_id: str) -> dict:
    history = get_history(session_id)
    result = build_graph().invoke({"query": query, "session_id": session_id, "history": history})
    answer = result.get("answer", "")
    with _lock:
        # Store a trimmed copy of long pasted text so memory stays small.
        _memory[session_id].append({"role": "user", "content": query[:1500]})
        _memory[session_id].append({"role": "assistant", "content": answer[:1500]})
    return {"answer": answer, "route": result.get("route", "general"),
            "sources": result.get("sources", [])}
