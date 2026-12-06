"""PDF reading with PyMuPDF."""
import hashlib
from pathlib import Path

try:
    import pymupdf as fitz  # PyMuPDF (current import name)
except ImportError:  # older wheels
    import fitz

from config import MAX_PDF_PAGES


class PDFLoadError(Exception):
    """Raised for invalid, encrypted, empty or oversized PDFs."""


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_pdf_pages(path: Path) -> list[dict]:
    """Return [{'page': 1, 'text': '...'}, ...] for pages that contain text."""
    try:
        doc = fitz.open(str(path))
    except Exception as exc:
        raise PDFLoadError(f"'{path.name}' is not a valid PDF ({exc}).") from exc

    with doc:
        if doc.needs_pass:
            raise PDFLoadError(f"'{path.name}' is password protected.")
        if doc.page_count > MAX_PDF_PAGES:
            raise PDFLoadError(
                f"'{path.name}' has {doc.page_count} pages (limit is {MAX_PDF_PAGES})."
            )
        pages = []
        for i, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append({"page": i, "text": text})
        total = doc.page_count

    if not pages:
        raise PDFLoadError(
            f"'{path.name}' has no extractable text (it may be a scanned image PDF)."
        )
    for p in pages:
        p["total_pages"] = total
    return pages
