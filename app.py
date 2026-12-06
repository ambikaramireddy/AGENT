"""AgentX - simple, beginner-friendly Streamlit interface.  Run:  streamlit run app.py"""
import io
import threading
import time
import uuid
from urllib.parse import urlparse

import requests
import streamlit as st

from config import BACKEND_URL, MAX_QUERY_CHARS, MAX_UPLOAD_MB

st.set_page_config(page_title="AgentX - Your AI Helper", page_icon="🤖", layout="centered")

st.markdown(
    """
    <style>
      #MainMenu, footer {visibility: hidden;}
      .block-container {padding-top: 2rem; max-width: 880px;}
      .hero h1 {margin-bottom: 0;}
      .hero p {opacity: .75; font-size: 1.05rem; margin-top: .25rem;}
      .tag {display:inline-block; padding:2px 10px; border-radius:999px; font-size:.78rem;
            background: rgba(120,120,255,.15); margin-bottom:6px;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Friendly names for what the assistant did (users never see technical tool names)
TOOLS = {
    "pdf_rag": ("📄", "Answered from your documents"),
    "summarizer": ("📝", "Summary"),
    "calculator": ("🧮", "Calculator"),
    "web_search": ("🌐", "Searched the web"),
    "general": ("💬", "General answer"),
}

SAMPLE_CHAT = """Summarize this conversation with the decisions and action items.

Asha: We need to pick a vendor for the website redesign.
Ravi: Vendor A costs 4 lakh and takes 6 weeks. Vendor B costs 3 lakh and takes 10 weeks.
Asha: Our launch is in 8 weeks, so B is too slow.
Ravi: Agreed, let's go with Vendor A and try to negotiate the price.
Asha: I'll email Vendor A today. Ravi, please prepare the content by next Friday.
Ravi: Will do. Should we also budget for SEO?
Asha: Yes, but let's decide that after the launch."""

CARDS = [
    ("📄", "Ask your documents", "Upload a PDF, then ask questions about it.",
     "What is the difference between overfitting and underfitting?"),
    ("📝", "Summarize a chat", "Get key points, decisions and to-dos.", SAMPLE_CHAT),
    ("🧮", "Do the math", "Percentages, averages, discounts, equations.",
     "What is 15% of 2,400?"),
    ("🌐", "Search the web", "Get recent news with links to sources.",
     "What are the latest developments in Agentic AI?"),
]

if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_keys" not in st.session_state:
    st.session_state.uploaded_keys = set()

SID = st.session_state.session_id


@st.cache_resource
def start_backend() -> str:
    """Run the backend inside this app (needed on Hugging Face Spaces)."""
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


def read_any_file(f) -> str:
    """Extract text from PDF, Word (.docx) or any text-like file. Returns '' if unreadable."""
    name, data = f.name.lower(), f.getvalue()
    if name.endswith(".pdf"):
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        with fitz.open(stream=data, filetype="pdf") as doc:
            return "\n".join(p.get_text() for p in doc)
    if name.endswith(".docx"):
        import docx

        d = docx.Document(io.BytesIO(data))
        return "\n".join(p.text for p in d.paragraphs)
    text = data.decode("utf-8", errors="replace")
    if text.count("\ufffd") > 0.05 * max(len(text), 1):  # looks like a binary file
        return ""
    return text


def summary_request(text: str) -> str:
    limit = MAX_QUERY_CHARS - 500
    if len(text) > limit:
        st.warning("The text is very long, so only the first part will be summarized.")
        text = text[:limit]
    return "Summarize this conversation. Include decisions and action items.\n\n" + text


def show_sources(sources: list[dict]):
    if not sources:
        return
    with st.expander(f"📚 Where this came from ({len(sources)})"):
        for s in sources:
            if s.get("url"):
                st.markdown(f"**{s['ref']}.** [{s.get('title') or s['url']}]({s['url']})")
            else:
                st.markdown(f"**{s['ref']}.** {s['document']} - page {s['page']}")
                st.caption(s.get("snippet", ""))


def show_assistant(m: dict):
    icon, label = TOOLS.get(m.get("route"), ("💬", "Answer"))
    st.markdown(f"<span class='tag'>{icon} {label}</span>", unsafe_allow_html=True)
    st.markdown(m.get("answer", ""))
    show_sources(m.get("sources", []))


def show_user(text: str):
    if len(text) > 600:
        st.markdown(text[:600] + "\n\n*… (long text shortened here)*")
    else:
        st.markdown(text)


def send(query: str):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        show_user(query)
    with st.chat_message("assistant"):
        with st.spinner("Working on it..."):
            try:
                r = api("POST", "/chat", json={"query": query, "session_id": SID})
                r.raise_for_status()
                data = r.json()
            except Exception as exc:
                data = {
                    "answer": "Sorry, I couldn't get an answer right now. Please wait a few seconds "
                              "and try again. If it keeps happening, tell the app owner.\n\n"
                              f"<details><summary>Technical details</summary>{exc}</details>",
                    "route": "general", "sources": [],
                }
        show_assistant(data)
    st.session_state.messages.append({"role": "assistant", **data})


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown("## 🤖 AgentX")
    st.caption("Your AI helper for documents, chats, math and the web.")

    st.markdown("### 1️⃣ Add your documents")
    files = st.file_uploader(f"PDF files, up to {MAX_UPLOAD_MB} MB each", type=["pdf"],
                             accept_multiple_files=True, label_visibility="collapsed")
    for f in files or []:
        key = f"{f.name}-{f.size}"
        if key in st.session_state.uploaded_keys:
            continue
        with st.spinner(f"Reading {f.name}..."):
            try:
                r = api("POST", "/upload", files={"file": (f.name, f.getvalue(), "application/pdf")},
                        data={"session_id": SID})
                if r.ok:
                    res = r.json()
                    st.toast(f"{f.name} is ready" if res["status"] != "duplicate"
                             else f"{f.name} was already added", icon="✅")
                    st.session_state.uploaded_keys.add(key)
                else:
                    st.error(f"{f.name}: {r.json().get('detail', 'Could not read this file.')}")
            except Exception:
                st.error(f"{f.name}: upload failed. Please try again.")

    try:
        r = api("GET", "/documents", params={"session_id": SID}, timeout=120)
        r.raise_for_status()
        docs = r.json()["documents"]
        mine = [d for d in docs if d["source_type"] == "uploaded"]
        builtin = [d for d in docs if d["source_type"] == "preloaded"]
        if mine:
            st.markdown("**Your documents**")
            for d in mine:
                st.markdown(f"📎 {d['name']}")
        elif not builtin:
            st.caption("No documents yet.")
        if builtin:
            with st.expander(f"📚 Built-in documents ({len(builtin)})"):
                for d in builtin:
                    st.markdown(f"• {d['name']}")
    except Exception:
        st.caption("Getting documents ready... refresh in a moment.")

    st.markdown("### 2️⃣ Summarize a conversation")
    st.caption("Upload any file (PDF, Word, text...) or paste text below.")
    sfile = st.file_uploader("Any file", key="sumfile", label_visibility="collapsed")
    if sfile and st.button("📝 Summarize this file", use_container_width=True):
        try:
            content = read_any_file(sfile)
        except Exception:
            content = ""
        if len(content.strip()) < 40:
            st.warning("I couldn't read any text in that file. Try a PDF, Word or text file.")
        else:
            st.session_state.pending = summary_request(content)

    pasted = st.text_area("Or paste text here", height=140, key="paste_text",
                          placeholder="Paste a long conversation or any text...")
    if st.button("📝 Summarize pasted text", use_container_width=True):
        if len(pasted.strip()) < 40:
            st.warning("Please paste a longer text first.")
        else:
            st.session_state.pending = summary_request(pasted)

    st.divider()
    if st.button("🗑️ Start over", use_container_width=True):
        try:
            api("DELETE", f"/session/{SID}", timeout=10)
        except Exception:
            pass
        st.session_state.clear()
        st.rerun()

    try:
        h = api("GET", "/health", timeout=5).json()
        problems = []
        if not h.get("groq_configured"):
            problems.append("The AI key is missing, so answers won't work.")
        if not h.get("tavily_configured"):
            problems.append("The web-search key is missing, so web search is off.")
        if problems:
            with st.expander("⚙️ Setup needed"):
                for p in problems:
                    st.warning(p + " Ask the app owner to add it.")
    except Exception:
        st.error("The assistant is starting up or offline. Please refresh in a moment.")

# ------------------------------------------------------------------ main page
prompt = st.chat_input("Type your question here...  e.g. What is 15% of 2,400?")
query = prompt or st.session_state.pop("pending", None)

st.markdown(
    "<div class='hero'><h1>🤖 AgentX</h1>"
    "<p>Ask anything in plain English. I'll pick the right tool for you.</p></div>",
    unsafe_allow_html=True,
)

if not st.session_state.messages and not query:
    st.markdown("#### What would you like to do?")
    cols = st.columns(2)
    for i, (icon, title, desc, example) in enumerate(CARDS):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{icon} {title}**")
                st.caption(desc)
                if st.button("Try an example", key=f"card{i}", use_container_width=True):
                    st.session_state.pending = example
                    st.rerun()
    st.info("💡 Tip: ask one thing at a time for the best answers. "
            "To use your own PDF, add it in the left panel first.")

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        if m["role"] == "user":
            show_user(m["content"])
        else:
            show_assistant(m)

if query:
    send(query)
