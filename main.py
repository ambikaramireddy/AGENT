"""FastAPI backend.  Run:  uvicorn main:app --reload --port 8000"""
import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from config import GROQ_API_KEY, MAX_QUERY_CHARS, MAX_UPLOAD_MB, TAVILY_API_KEY, ensure_dirs

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("agentx.api")

preload_status = {"state": "pending", "results": []}


def _preload_worker():
    preload_status["state"] = "running"
    try:
        from src.ingestion import ingest_preloaded
        preload_status["results"] = ingest_preloaded()
        preload_status["state"] = "done"
    except Exception as exc:
        log.exception("Preload failed")
        preload_status.update(state="error", error=str(exc))


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_dirs()
    threading.Thread(target=_preload_worker, daemon=True).start()  # don't block startup
    yield


app = FastAPI(title="AgentX API", version="1.0.0", lifespan=lifespan)


class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=MAX_QUERY_CHARS)
    session_id: str = Field(min_length=1, max_length=100)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "groq_configured": bool(GROQ_API_KEY),
        "tavily_configured": bool(TAVILY_API_KEY),
        "preload": preload_status["state"],
    }


@app.post("/chat")
def chat(req: ChatRequest):
    from services.agent_service import chat as run_chat
    try:
        return run_chat(req.query, req.session_id)
    except Exception as exc:
        log.exception("Chat failed")
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/upload")
def upload(file: UploadFile = File(...), session_id: str = Form(...)):
    from src.ingestion import ingest_upload
    from src.pdf_loader import PDFLoadError

    data = file.file.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)  # read at most limit+1 bytes
    try:
        return ingest_upload(data, file.filename or "upload.pdf", session_id)
    except PDFLoadError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        log.exception("Upload failed")
        raise HTTPException(status_code=500, detail=f"Could not process the file: {exc}")


@app.get("/documents")
def documents(session_id: str | None = None):
    from src.vector_store import list_documents
    return {"documents": list_documents(session_id)}


@app.post("/ingest/preloaded")
def reingest():
    from src.ingestion import ingest_preloaded
    return {"results": ingest_preloaded()}


@app.delete("/session/{session_id}")
def clear_session(session_id: str):
    from services.agent_service import clear_history
    from src.vector_store import delete_session
    clear_history(session_id)
    delete_session(session_id)
    return {"status": "cleared"}
