from src.chunker import chunk_text, MIN_CHUNK_LEN


def test_splits_on_double_newline():
    text = (
        "The Mandi community observes rainfall patterns through bird behaviour.\n\n"
        "Garo farmers assess soil moisture before the planting season begins."
    )
    chunks = chunk_text(text)
    assert len(chunks) == 2


def test_skips_chunks_below_min_length():
    short = "Too short."
    assert len(short) < MIN_CHUNK_LEN
    long_para = "Mandi elders pass down knowledge about soil and seasonal rain patterns each year."
    text = f"{short}\n\n{long_para}"
    chunks = chunk_text(text)
    assert len(chunks) == 1
    assert "Mandi" in chunks[0]["text"]


def test_preserves_original_chunk_index():
    text = (
        "First paragraph is long enough to be included in the output results.\n\n"
        "OK\n\n"
        "Third paragraph is also long enough to be included in the output."
    )
    chunks = chunk_text(text)
    indices = [c["chunk_index"] for c in chunks]
    assert 0 in indices
    assert 2 in indices
    assert 1 not in indices


def test_strips_whitespace_from_text():
    text = "  Mandi farmers observe soil before each planting season.  \n\n  Garo families store seed.  "
    chunks = chunk_text(text)
    for c in chunks:
        assert c["text"] == c["text"].strip()


def test_empty_input_returns_empty():
    assert chunk_text("") == []


def test_single_paragraph():
    text = "Mandi farmers read soil colour and earthworm presence before selecting a field for jhum."
    chunks = chunk_text(text)
    assert len(chunks) == 1
    assert chunks[0]["chunk_index"] == 0
