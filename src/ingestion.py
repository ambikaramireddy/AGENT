"""PDF -> chunks -> embeddings -> ChromaDB, for preloaded and user-uploaded files."""
import logging
import re
import uuid
from pathlib import Path

from config import MAX_UPLOAD_MB, PRELOADED_DIR, UPLOAD_DIR, ensure_dirs
from src import vector_store
from src.chunking import chunk_pages
from src.pdf_loader import PDFLoadError, file_sha256, load_pdf_pages

log = logging.getLogger("agentx.ingestion")


def ingest_pdf(
    path: Path,
    source_type: str,
    session_id: str = "",
    display_name: str | None = None,
) -> dict:
    """Ingest one PDF. Returns {'file', 'status', 'chunks', 'pages'}.

    status is 'ingested' or 'duplicate'. Raises PDFLoadError for bad files.
    """
    assert source_type in ("preloaded", "uploaded")
    name = display_name or path.name
    file_hash = file_sha256(path)

    if vector_store.hash_exists(file_hash, source_type, session_id):
        return {"file": name, "status": "duplicate", "chunks": 0, "pages": 0}

    pages = load_pdf_pages(path)
    metadata = {
        "source": name,
        "source_type": source_type,
        "session_id": session_id if source_type == "uploaded" else "",
        "file_hash": file_hash,
        "total_pages": pages[0]["total_pages"],
    }
    chunks = chunk_pages(pages, metadata)
    if not chunks:
        raise PDFLoadError(f"'{name}' produced no usable text chunks.")

    ids = [f"{file_hash[:16]}-{session_id or 'global'}-{i}" for i in range(len(chunks))]
    vector_store.add_chunks(chunks, ids)
    log.info("Ingested %s (%d chunks)", name, len(chunks))
    return {"file": name, "status": "ingested", "chunks": len(chunks), "pages": metadata["total_pages"]}


def ingest_preloaded() -> list[dict]:
    """Ingest every PDF in data/preloaded_pdfs (skips duplicates)."""
    ensure_dirs()
    results = []
    for pdf in sorted(PRELOADED_DIR.glob("*.pdf")):
        try:
            results.append(ingest_pdf(pdf, "preloaded"))
        except Exception as exc:  # keep going on bad files
            log.warning("Skipping %s: %s", pdf.name, exc)
            results.append({"file": pdf.name, "status": "error", "error": str(exc)})
    return results


def _safe_filename(name: str) -> str:
    name = Path(name).name
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip() or "upload.pdf"
    return name


def ingest_upload(data: bytes, filename: str, session_id: str) -> dict:
    """Validate, store and ingest a user-uploaded PDF (private to the session)."""
    ensure_dirs()
    filename = _safe_filename(filename)
    if not filename.lower().endswith(".pdf"):
        raise PDFLoadError("Only .pdf files are supported.")
    if not data:
        raise PDFLoadError("The uploaded file is empty.")
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise PDFLoadError(f"File is larger than the {MAX_UPLOAD_MB} MB limit.")
    if not data.startswith(b"%PDF"):
        raise PDFLoadError(f"'{filename}' does not look like a PDF file.")

    session_dir = UPLOAD_DIR / _safe_filename(session_id)
    session_dir.mkdir(parents=True, exist_ok=True)
    target = session_dir / f"{uuid.uuid4().hex[:8]}_{filename}"
    target.write_bytes(data)
    try:
        return ingest_pdf(target, "uploaded", session_id, display_name=filename)
    except Exception:
        target.unlink(missing_ok=True)
        raise
