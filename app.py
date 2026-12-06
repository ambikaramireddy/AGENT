"""Streamlit frontend.  Run:  streamlit run app.py"""
import threading
import time
import uuid
from urllib.parse import urlparse

import requests
import streamlit as st

from config import BACKEND_URL, MAX_UPLOAD_MB

st.set_page_config(page_title="AgentX", page_icon="🤖", layout="wide")

TOOL_LABELS = {
    "pdf_rag": "📄 PDF RAG",
    "summarizer": "📝 Summarizer",
    "calculator": "🧮 Calculator",
    "web_search": "🌐 Web Research",
    "general": "💬 General",
}

if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_keys" not in st.session_state:
    st.session_state.uploaded_keys = set()

SID = st.session_state.session_id


@st.cache_resource
def start_backend() -> str:
    """Run the FastAPI backend inside this process (needed on Hugging Face Spaces,
    which only launches app.py). Does nothing if a backend is already reachable
    or BACKEND_URL points to a remote host."""
    url = urlparse(BACKEND_URL)
    if url.hostname not in ("localhost", "127.0.0.1"):
        return "remote"
    try:
        requests.get(f"{BACKEND_URL}/health", timeout=2)
        return "external"
    except Exception:
        pass

    import uvicorn
    from main import app as fastapi_app

    server = uvicorn.Server(uvicorn.Config(fastapi_app, host="127.0.0.1", port=url.port or 8000,
                                           log_level="info"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(60):
        try:
            requests.get(f"{BACKEND_URL}/health", timeout=1)
            return "embedded"
        except Exception:
            time.sleep(0.5)
    return "failed"


start_backend()


def api(method: str, path: str, **kwargs):
    return requests.request(method, f"{BACKEND_URL}{path}", timeout=kwargs.pop("timeout", 180), **kwargs)


def render_sources(sources: list[dict]):
    if not sources:
        return
    with st.expander(f"Sources ({len(sources)})"):
        for s in sources:
            if s.get("url"):
                st.markdown(f"**[{s['ref']}]** [{s.get('title') or s['url']}]({s['url']})")
            else:
                st.markdown(f"**[{s['ref']}]** `{s['document']}` · page {s['page']} · _{s['origin']}_")
                st.caption(s.get("snippet", ""))


def send(query: str):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query if len(query) < 1500 else query[:1500] + "\n\n_… (long text truncated in view)_")
    with st.chat_message("assistant"):
        with st.spinner("AgentX is thinking..."):
            try:
                r = api("POST", "/chat", json={"query": query, "session_id": SID})
                r.raise_for_status()
                data = r.json()
            except Exception as exc:
                data = {"answer": f"⚠️ Could not reach the backend: {exc}", "route": "general", "sources": []}
        st.caption(f"Tool used: {TOOL_LABELS.get(data['route'], data['route'])}")
        st.markdown(data["answer"])
        render_sources(data.get("sources", []))
    st.session_state.messages.append({"role": "assistant", **data})


# ---------------- sidebar ----------------
with st.sidebar:
    st.title("🤖 AgentX")
    try:
        h = api("GET", "/health", timeout=5).json()
        st.success("Backend online")
        if not h["groq_configured"]:
            st.warning("GROQ_API_KEY missing")
        if not h["tavily_configured"]:
            st.info("TAVILY_API_KEY missing (web research disabled)")
    except Exception:
        st.error(f"Backend offline at {BACKEND_URL}\n\nStart it: `uvicorn main:app --port 8000`")

    st.subheader("Upload PDFs")
    files = st.file_uploader(f"Max {MAX_UPLOAD_MB} MB each", type=["pdf"], accept_multiple_files=True)
    for f in files or []:
        key = f"{f.name}-{f.size}"
        if key in st.session_state.uploaded_keys:
            continue
        with st.spinner(f"Indexing {f.name}..."):
            try:
                r = api("POST", "/upload", files={"file": (f.name, f.getvalue(), "application/pdf")},
                        data={"session_id": SID})
                if r.ok:
                    res = r.json()
                    if res["status"] == "duplicate":
                        st.info(f"{f.name}: already indexed")
                    else:
                        st.success(f"{f.name}: {res['pages']} pages, {res['chunks']} chunks")
                    st.session_state.uploaded_keys.add(key)
                else:
                    st.error(f"{f.name}: {r.json().get('detail', r.text)}")
            except Exception as exc:
                st.error(f"{f.name}: {exc}")

    st.subheader("Indexed documents")
    try:
        docs = api("GET", "/documents", params={"session_id": SID}, timeout=10).json()["documents"]
        if not docs:
            st.caption("None yet.")
        for d in docs:
            icon = "📚" if d["source_type"] == "preloaded" else "📎"
            st.markdown(f"{icon} {d['name']}  \n<small>{d['pages']} pages · {d['chunks']} chunks</small>",
                        unsafe_allow_html=True)
    except Exception:
        st.caption("Unavailable.")

    st.subheader("Summarize a text file")
    txt = st.file_uploader("Conversation / transcript (.txt)", type=["txt"], key="txt")
    if txt and st.button("Summarize this file"):
        st.session_state.pending = "Summarize this conversation. Include decisions and action items.\n\n" + \
            txt.getvalue().decode("utf-8", errors="ignore")

    if st.button("🗑️ New chat (clear my uploads)"):
        try:
            api("DELETE", f"/session/{SID}", timeout=10)
        except Exception:
            pass
        st.session_state.clear()
        st.rerun()

# ---------------- main chat ----------------
st.header("AgentX – Agentic AI Multi-Tool Assistant")
st.caption("Ask about your PDFs · summarize conversations · calculate · research the web. "
           "The agent picks the right tool automatically.")

if not st.session_state.messages:
    st.markdown(
        "**Try:**\n- *Explain machine learning from my uploaded PDF.*\n- *Calculate 18% of 25,000.*\n"
        "- *Research the latest Agentic AI developments.*\n- Paste a long chat and say *summarize this*."
    )

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        if m["role"] == "assistant":
            st.caption(f"Tool used: {TOOL_LABELS.get(m.get('route'), m.get('route'))}")
        st.markdown(m["content"] if m["role"] == "user" and len(m["content"]) < 1500
                    else (m.get("answer") or m.get("content", "")[:1500]))
        if m["role"] == "assistant":
            render_sources(m.get("sources", []))

pending = st.session_state.pop("pending", None)
prompt = st.chat_input("Ask AgentX anything...") or pending
if prompt:
    send(prompt)
