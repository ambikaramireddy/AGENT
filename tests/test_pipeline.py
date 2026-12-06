from pathlib import Path

import pytest

from agents.router import keyword_route
from src.chunking import chunk_pages
from src.pdf_loader import PDFLoadError, load_pdf_pages

ROOT = Path(__file__).resolve().parent.parent


def test_pdf_loading_and_chunking():
    pdf = ROOT / "data" / "preloaded_pdfs" / "machine_learning_fundamentals.pdf"
    pages = load_pdf_pages(pdf)
    assert len(pages) >= 2 and pages[0]["total_pages"] == len(pages)
    chunks = chunk_pages(pages, {"source": pdf.name})
    assert chunks and all(c.metadata["page"] >= 1 for c in chunks)
    assert max(len(c.page_content) for c in chunks) <= 1000


def test_invalid_pdf(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(b"not a pdf")
    with pytest.raises(PDFLoadError):
        load_pdf_pages(bad)


@pytest.mark.parametrize("q,route", [
    ("Explain machine learning from my uploaded PDF.", "pdf_rag"),
    ("Calculate 18% of 25,000.", "calculator"),
    ("Research the latest Agentic AI developments.", "web_search"),
    ("hello there", "general"),
])
def test_keyword_fallback_router(q, route):
    assert keyword_route(q) == route
