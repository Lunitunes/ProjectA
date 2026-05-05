"""Split plain-text and PDF-extracted text into paragraph-level chunks."""

import re

MIN_CHUNK_LEN = 30
_HEADING_MAX_LEN = 100


def normalize_pdf_text(text: str) -> str:
    """Collapse single newlines to spaces while preserving paragraph breaks (2+ newlines)."""
    text = re.sub(r'\n{2,}', '\x00', text)
    text = text.replace('\n', ' ')
    text = text.replace('\x00', '\n\n')
    text = re.sub(r' {2,}', ' ', text)
    return text


def _is_heading(text: str) -> bool:
    """Heuristic: single-line, at most _HEADING_MAX_LEN chars, no sentence-ending punctuation."""
    if '\n' in text:
        return False
    if len(text) > _HEADING_MAX_LEN:
        return False
    return not text.rstrip().endswith(('.', '!', '?', ':', ';', ','))


def chunk_text(text: str, pdf_mode: bool = False) -> list[dict]:
    """
    Split on double newlines. Return dicts with chunk_index, text, char_count, chunk_type.
    Chunks shorter than MIN_CHUNK_LEN characters are discarded.
    If pdf_mode=True, single newlines within paragraphs are collapsed to spaces first.
    """
    if pdf_mode:
        text = normalize_pdf_text(text)
    raw_paragraphs = text.split("\n\n")
    chunks = []
    for i, para in enumerate(raw_paragraphs):
        stripped = para.strip()
        if len(stripped) < MIN_CHUNK_LEN:
            continue
        chunks.append({
            "chunk_index": i,
            "text": stripped,
            "char_count": len(stripped),
            "chunk_type": "heading" if _is_heading(stripped) else "paragraph",
        })
    return chunks
