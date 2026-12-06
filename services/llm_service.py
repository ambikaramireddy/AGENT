"""Thin wrapper around the Groq chat model."""
import json
import re
from functools import lru_cache

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, GROQ_MODEL


class LLMUnavailable(RuntimeError):
    pass


@lru_cache(maxsize=4)
def get_llm(temperature: float = 0.0) -> ChatGroq:
    if not GROQ_API_KEY:
        raise LLMUnavailable("GROQ_API_KEY is not set. Add it to your .env file.")
    return ChatGroq(model=GROQ_MODEL, temperature=temperature, api_key=GROQ_API_KEY)


def ask(system: str, user: str, temperature: float = 0.2) -> str:
    """Single system+user call, returns plain text."""
    llm = get_llm(temperature)
    resp = llm.invoke([SystemMessage(content=system), HumanMessage(content=user)])
    return (resp.content or "").strip()


def ask_json(system: str, user: str) -> dict:
    """Ask for JSON and parse it defensively."""
    raw = ask(system, user, temperature=0.0)
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
    if not match:
        raise ValueError(f"LLM did not return JSON: {raw[:200]}")
    return json.loads(match.group(0))
