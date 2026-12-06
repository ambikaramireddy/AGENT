"""Central application configuration (loaded from .env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# ---- API keys / models ----
def _key(name: str) -> str:
    """Read an API key; treat template placeholders like 'your_..._here' as unset."""
    v = os.getenv(name, "").strip()
    return "" if v.lower().startswith("your_") else v


GROQ_API_KEY = _key("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
TAVILY_API_KEY = _key("TAVILY_API_KEY")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# ---- Paths ----
DATA_DIR = BASE_DIR / "data"
PRELOADED_DIR = DATA_DIR / "preloaded_pdfs"
UPLOAD_DIR = DATA_DIR / "uploaded_pdfs"
CHROMA_DIR = DATA_DIR / "chroma_db"
COLLECTION_NAME = "agentx_docs"

# ---- RAG settings ----
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
TOP_K = 5
MIN_CHUNK_CHARS = 30

# ---- Limits ----
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "15"))
MAX_PDF_PAGES = 300
MAX_QUERY_CHARS = 60_000          # long conversations are allowed
SUMMARY_DIRECT_CHARS = 12_000     # above this, summarizer uses map-reduce
MEMORY_TURNS = 6                  # chat turns remembered per session

# ---- Frontend ----
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def ensure_dirs() -> None:
    for d in (PRELOADED_DIR, UPLOAD_DIR, CHROMA_DIR):
        d.mkdir(parents=True, exist_ok=True)
