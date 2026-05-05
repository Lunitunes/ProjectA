"""Split plain-text and PDF-extracted text into paragraph-level chunks."""

import re

MIN_CHUNK_LEN = 30
MAX_CHUNK_LEN = 1200
_HEADING_MAX_LEN = 100


def normalize_pdf_text(text: str) -> str:
    """
    Normalize PDF-extracted text:
    - Preserve explicit paragraph breaks (2+ newlines).
    - Treat single newline after sentence-ending punctuation + capital start as a paragraph break.
    - Collapse all remaining single newlines to spaces.
    """
    # Preserve explicit double-newline paragraph breaks
    text = re.sub(r'\n{2,}', '\x00', text)
    # Single newline between sentence end and capital start → paragraph break
    text = re.sub(r'(?<=[.!?])\n(?=[A-Z])', '\x00', text)
    # Collapse remaining single newlines to spaces
    text = text.replace('\n', ' ')
    # Restore paragraph breaks
    text = text.replace('\x00', '\n\n')
    # Clean up excess spaces
    text = re.sub(r' {2,}', ' ', text)
    return text


def _is_heading(text: str) -> bool:
    """Heuristic: single-line, at most _HEADING_MAX_LEN chars, no sentence-ending punctuation."""
    if '\n' in text:
        return False
    if len(text) > _HEADING_MAX_LEN:
        return False
    return not text.rstrip().endswith(('.', '!', '?', ':', ';', ','))


def _split_long_chunk(text: str) -> list[str]:
    """Split text longer than MAX_CHUNK_LEN into smaller parts at sentence boundaries."""
    if len(text) <= MAX_CHUNK_LEN:
        return [text]

    # Split at sentence boundaries: sentence-ending punctuation + whitespace + capital letter
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)

    parts: list[str] = []
    current = ""
    for sent in sentences:
        candidate = (current + " " + sent).strip() if current else sent
        if current and len(candidate) > MAX_CHUNK_LEN:
            parts.append(current.strip())
            current = sent
        else:
            current = candidate
    if current:
        parts.append(current.strip())

    return [p for p in parts if len(p) >= MIN_CHUNK_LEN]


def chunk_text(text: str, pdf_mode: bool = False) -> list[dict]:
    """
    Split on double newlines. Return dicts with chunk_index, text, char_count, chunk_type.
    Chunks shorter than MIN_CHUNK_LEN are discarded.
    Chunks longer than MAX_CHUNK_LEN are split at sentence boundaries.
    If pdf_mode=True, single newlines are normalised before splitting.
    """
    if pdf_mode:
        text = normalize_pdf_text(text)
    raw_paragraphs = text.split("\n\n")
    chunks = []
    for i, para in enumerate(raw_paragraphs):
        stripped = para.strip()
        if len(stripped) < MIN_CHUNK_LEN:
            continue
        for sub_text in _split_long_chunk(stripped):
            chunks.append({
                "chunk_index": i,
                "text": sub_text,
                "char_count": len(sub_text),
                "chunk_type": "heading" if _is_heading(sub_text) else "paragraph",
            })
    return chunks
