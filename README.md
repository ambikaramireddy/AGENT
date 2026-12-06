---
title: AgentX
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.40.0
app_file: app.py
pinned: false
---

# AgentX – Agentic AI Multi-Tool Assistant

One chat interface, four tools, and a **LangGraph agent that decides which tool to use**:

| You ask | Tool |
|---|---|
| "Explain machine learning from my uploaded PDF." | 📄 PDF RAG (ChromaDB + Hugging Face embeddings + Groq) |
| "Summarize this lengthy conversation." | 📝 Summarizer (short / medium / detailed, decisions, action items) |
| "Calculate 18% of 25,000." | 🧮 Calculator (safe AST evaluator + SymPy for equations) |
| "Research the latest Agentic AI developments." | 🌐 Web Research (Tavily + cited sources) |
| "Hi, what can you do?" | 💬 General |

```
Streamlit (app.py) → FastAPI (main.py) → LangGraph (agents/graph.py)
        router ─┬─ pdf_rag ──┐
                ├─ summarizer┤
                ├─ calculator┼→ finalize → response (+ sources)
                ├─ web_search┤
                └─ general ──┘
```

## Quick start

```bash
cd AgentX
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# add your keys (free tiers): https://console.groq.com  and  https://tavily.com
cp .env.example .env   # local only; set GROQ_API_KEY and TAVILY_API_KEY inside it

# terminal 1 – backend (auto-indexes data/preloaded_pdfs/ on startup)
uvicorn main:app --reload --port 8000

# terminal 2 – frontend
streamlit run app.py
```

The first run downloads the embedding model (~90 MB) once.

## Sample data (works with any topic)

* `data/preloaded_pdfs/` – 2 PDFs indexed automatically (Machine Learning, Agentic AI & RAG).
* `sample_data/documents_to_upload/` – 5 PDFs on unrelated topics to try the **uploader**:
  leave policy, renewable energy, personal finance, nutrition, Python best practices.
* `sample_data/conversations/` – 2 `.txt` chats for the summarizer
  (use the sidebar "Summarize a text file" button, or paste the text in the chat).
* Want your own? Drop any PDF into `data/preloaded_pdfs/` (then restart or `POST /ingest/preloaded`),
  or upload it in the sidebar. Regenerate samples: `python scripts/generate_sample_data.py`.

### Try these

| Upload | Ask |
|---|---|
| `employee_leave_policy.pdf` | "How many days of paternity leave do I get?" |
| `personal_finance_basics.pdf` | "What is the 50/30/20 rule?" |
| `renewable_energy_brief.pdf` | "What are the main limitations of solar power?" |
| *(preloaded)* | "What is the difference between overfitting and underfitting?" |
| – | "Calculate 18% of 25,000" · "Solve 2x + 3 = 11" · "Average of 12, 18, 25, 40" |
| – | "Research the latest Agentic AI developments" |

## Engineering considerations implemented

* **Metadata**: every chunk carries `source`, `source_type` (preloaded/uploaded), `session_id`, `page`, `file_hash`.
* **Duplicate detection**: SHA-256 of the file; re-uploads are skipped.
* **Session isolation**: retrieval filter = preloaded docs OR this session's uploads.
* **Conversation memory**: last 6 turns per session (`services/agent_service.py`).
* **Error handling**: invalid/encrypted/scanned PDFs, API failures, unsupported maths; a failing tool never crashes the graph; the router falls back to keyword rules if the LLM is down.
* **Citations**: PDF answers cite `[n]` with file + page; web answers list URLs.
* **Safe maths**: no `eval`; AST whitelist, exponent/factorial caps, strict SymPy whitelist.
* **Limits**: upload size (`MAX_UPLOAD_MB`), page cap, query length; long summaries use map-reduce.

## API

`GET /health` · `POST /chat {query, session_id}` · `POST /upload` (multipart: file, session_id) ·
`GET /documents?session_id=` · `POST /ingest/preloaded` · `DELETE /session/{id}` – docs at `http://localhost:8000/docs`.

## Tests

```bash
pytest -q        # calculator safety, PDF loading/chunking, router fallback
```

## Layout

See the repository tree in the project brief – `agents/` (graph, router, state), `tools/` (4 tools),
`src/` (RAG pipeline), `services/` (LLM + agent service), `utils/prompts.py`, `data/`.

## Deploy on Hugging Face Spaces (no Docker)

1. Create a new Space -> SDK: **Streamlit**, hardware: CPU basic.
2. Upload every file in this folder (keep `app.py` at the root and include `data/preloaded_pdfs/`).
   **Do not upload `.env`.**
3. Space **Settings -> Variables and secrets**: add secrets `GROQ_API_KEY` and `TAVILY_API_KEY`.
4. The Space installs `requirements.txt` and runs `app.py`; the app starts the FastAPI backend
   itself in a background thread, so nothing else is needed.

Notes: Space storage is ephemeral, so uploads and the vector DB reset on restart; preloaded PDFs are
re-indexed automatically. Locally you can still run `uvicorn main:app` + `streamlit run app.py`
separately, or just `streamlit run app.py`.
