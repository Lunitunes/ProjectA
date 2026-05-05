"""Load .txt and .pdf input files into chunks with source metadata."""

from pathlib import Path

from .chunker import chunk_text

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None  # type: ignore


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

    for page_num, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""

        if not text.strip():
            warnings.append({
                "source_document": source_name,
                "page": str(page_num),
                "warning": "No extractable text found on page",
            })
            continue

        for local_i, c in enumerate(chunk_text(text, pdf_mode=True)):
            chunks.append({
                **c,
                "chunk_id": f"{source_name}:p{page_num}:c{local_i:04d}",
                "source_document": source_name,
                "page": str(page_num),
                "file_type": "pdf",
            })

    return chunks, warnings, source_name
