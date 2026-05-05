"""Load .txt and .pdf input files into chunks with source metadata."""

import re
from collections import Counter
from pathlib import Path

from .chunker import chunk_text

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None  # type: ignore

# Matches lines that contain only a page number, e.g. "3", "- 3 -", "– 12 –"
_PAGE_NUM_PATTERN = re.compile(r'^\s*[-–—]?\s*\d{1,4}\s*[-–—]?\s*$')


def _detect_repeated_lines(pages_text: list[str], min_pages: int = 2, max_line_len: int = 120) -> frozenset[str]:
    """
    Return lowercased stripped lines that appear on at least min_pages distinct pages.
    Used to detect repeated headers and footers across PDF pages.
    """
    counts: Counter = Counter()
    for text in pages_text:
        seen_this_page: set[str] = set()
        for raw_line in text.splitlines():
            key = raw_line.strip().lower()
            if key and key not in seen_this_page:
                counts[key] += 1
                seen_this_page.add(key)
    return frozenset(
        line for line, n in counts.items()
        if n >= min_pages and len(line) <= max_line_len
    )


def _clean_page_text(text: str, remove_lines: frozenset[str]) -> str:
    """Remove repeated header/footer lines and standalone page-number lines from a page."""
    cleaned = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            cleaned.append(line)
            continue
        if stripped.lower() in remove_lines:
            continue
        if _PAGE_NUM_PATTERN.match(stripped):
            continue
        cleaned.append(line)
    return '\n'.join(cleaned)


def ingest_file(path: Path) -> tuple[list[dict], list[dict], str]:
    """
    Returns (chunks, warnings, source_name).

    Each chunk: {chunk_id, chunk_index, text, char_count, chunk_type, source_document, page, file_type}
    Each warning: {source_document, page, warning}
    """
    source_name = path.name
    suffix = path.suffix.lower()

    if suffix == ".txt":
        return _ingest_txt(path, source_name)
    if suffix == ".pdf":
        return _ingest_pdf(path, source_name)

    return [], [{
        "source_document": source_name,
        "page": "not applicable",
        "warning": "Unsupported file type skipped",
    }], source_name


def _ingest_txt(path: Path, source_name: str) -> tuple[list[dict], list[dict], str]:
    text = path.read_text(encoding="utf-8")
    raw_chunks = chunk_text(text)
    chunks = [
        {
            **c,
            "chunk_id": f"{source_name}:pNA:c{i:04d}",
            "source_document": source_name,
            "page": "page not available",
            "file_type": "txt",
        }
        for i, c in enumerate(raw_chunks)
    ]
    return chunks, [], source_name


def _ingest_pdf(path: Path, source_name: str) -> tuple[list[dict], list[dict], str]:
    chunks: list[dict] = []
    warnings: list[dict] = []

    if PdfReader is None:
        warnings.append({
            "source_document": source_name,
            "page": "not available",
            "warning": "pypdf is not installed — PDF ingestion unavailable",
        })
        return chunks, warnings, source_name

    try:
        reader = PdfReader(str(path))
    except Exception:
        warnings.append({
            "source_document": source_name,
            "page": "not available",
            "warning": "PDF could not be opened",
        })
        return chunks, warnings, source_name

    # Collect all page texts before chunking so repeated lines can be detected
    page_texts: list[tuple[int, str]] = []
    for page_num, page in enumerate(reader.pages, start=1):
        try:
            raw = page.extract_text() or ""
        except Exception:
            raw = ""
        page_texts.append((page_num, raw))

    # Detect repeated header/footer lines that appear across multiple pages
    non_empty = [t for _, t in page_texts if t.strip()]
    repeated_lines = _detect_repeated_lines(non_empty) if len(non_empty) >= 2 else frozenset()

    for page_num, raw_text in page_texts:
        if not raw_text.strip():
            warnings.append({
                "source_document": source_name,
                "page": str(page_num),
                "warning": "No extractable text found on page",
            })
            continue

        cleaned = _clean_page_text(raw_text, repeated_lines)

        if not cleaned.strip():
            warnings.append({
                "source_document": source_name,
                "page": str(page_num),
                "warning": "No extractable text found on page after cleaning",
            })
            continue

        for local_i, c in enumerate(chunk_text(cleaned, pdf_mode=True)):
            chunks.append({
                **c,
                "chunk_id": f"{source_name}:p{page_num}:c{local_i:04d}",
                "source_document": source_name,
                "page": str(page_num),
                "file_type": "pdf",
            })

    return chunks, warnings, source_name
