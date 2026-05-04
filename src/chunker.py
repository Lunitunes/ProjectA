"""Split a plain-text document into paragraph-level chunks."""

MIN_CHUNK_LEN = 30


def chunk_text(text: str) -> list[dict]:
    """
    Split on double newlines. Return dicts with original index and stripped text.
    Chunks shorter than MIN_CHUNK_LEN characters are discarded.
    """
    raw_paragraphs = text.split("\n\n")
    chunks = []
    for i, para in enumerate(raw_paragraphs):
        stripped = para.strip()
        if len(stripped) >= MIN_CHUNK_LEN:
            chunks.append({"chunk_index": i, "text": stripped})
    return chunks
