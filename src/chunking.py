"""Split page text into overlapping chunks, keeping page metadata."""
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import CHUNK_OVERLAP, CHUNK_SIZE, MIN_CHUNK_CHARS


def chunk_pages(pages: list[dict], metadata: dict) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    docs: list[Document] = []
    for page in pages:
        for piece in splitter.split_text(page["text"]):
            if len(piece.strip()) < MIN_CHUNK_CHARS:
                continue
            docs.append(
                Document(
                    page_content=piece,
                    metadata={**metadata, "page": page["page"], "chunk": len(docs)},
                )
            )
    return docs
