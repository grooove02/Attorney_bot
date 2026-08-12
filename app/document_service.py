from __future__ import annotations

from io import BytesIO
from pypdf import PdfReader


def extract_pdf(data: bytes) -> list[tuple[int | None, str]]:
    reader = PdfReader(BytesIO(data))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append((page_number, text))
    return pages


def extract_text(data: bytes) -> list[tuple[int | None, str]]:
    return [(None, data.decode("utf-8", errors="ignore"))]


def chunk_pages(
    pages: list[tuple[int | None, str]],
    chunk_size: int = 1400,
    overlap: int = 180,
) -> list[tuple[int | None, int, str]]:
    result = []
    index = 0

    for page, text in pages:
        words = text.split()
        start = 0

        while start < len(words):
            end = min(len(words), start + chunk_size)
            chunk = " ".join(words[start:end]).strip()
            if chunk:
                result.append((page, index, chunk))
                index += 1

            if end >= len(words):
                break
            start = max(0, end - overlap)

    return result
