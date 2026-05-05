"""Tests for pipeline output files produced by run_pipeline."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.pipeline import run_pipeline


def _write_txt(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


# Text that passes prefilter (Mandi/Garo + climate keyword)
_PASSING = (
    "Mandi farmers observe rainfall patterns each season to decide when to sow crops.\n\n"
    "Garo elders predict flooding by watching river levels and plant behaviour every year."
)

# Text with no community keyword — all chunks will be rejected
_GENERIC = (
    "Climate change affects agricultural production across many regions of the world.\n\n"
    "Statistical analysis of rainfall data shows declining trends over the past decade."
)

# Text with methodology patterns
_METHODOLOGY = (
    "The questionnaire was distributed to 120 Mandi farmers to assess rainfall knowledge.\n\n"
    "Statistical analysis using SPSS confirmed p-value significance for crop yield data."
)


# ---------------------------------------------------------------------------
# chunks_debug.json
# ---------------------------------------------------------------------------

def test_chunks_debug_json_is_created(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _PASSING)
    run_pipeline(str(f), str(tmp_path / "out"))
    assert (tmp_path / "out" / "chunks_debug.json").exists()


def test_chunks_debug_json_has_required_fields(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _PASSING)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "chunks_debug.json").read_text(encoding="utf-8"))
    assert len(records) >= 1
    for r in records:
        assert "chunk_id" in r
        assert "source_document" in r
        assert "page" in r
        assert "file_type" in r
        assert "raw_text" in r
        assert "char_count" in r


def test_chunks_debug_json_raw_text_matches_chunk_text(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _PASSING)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "chunks_debug.json").read_text(encoding="utf-8"))
    for r in records:
        assert len(r["raw_text"]) == r["char_count"]


def test_pdf_chunks_debug_has_page_metadata(tmp_path):
    pdf = tmp_path / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4")
    mock_page = MagicMock()
    mock_page.extract_text.return_value = (
        "Mandi farmers observe seasonal flooding and move crops to higher land each year."
    )
    reader = MagicMock()
    reader.pages = [mock_page]
    with patch("src.ingestion.PdfReader", return_value=reader):
        run_pipeline(str(pdf), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "chunks_debug.json").read_text(encoding="utf-8"))
    assert len(records) >= 1
    assert records[0]["page"] == "1"
    assert records[0]["file_type"] == "pdf"


# ---------------------------------------------------------------------------
# rejected_chunks.json traceability
# ---------------------------------------------------------------------------

def test_rejected_chunks_have_raw_text(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _GENERIC)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    assert len(records) >= 1
    for r in records:
        assert "raw_text" in r or "raw_text_preview" in r


def test_rejected_chunks_have_page_and_source(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _GENERIC)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    assert len(records) >= 1
    for r in records:
        assert "page" in r
        assert "source_document" in r


def test_rejected_chunks_have_file_type(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _GENERIC)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    assert len(records) >= 1
    for r in records:
        assert "file_type" in r


def test_rejected_methodology_chunk_is_auditable(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _METHODOLOGY)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    methodology_rejected = [r for r in records if "methodology_only" in r.get("failed_checks", [])]
    assert len(methodology_rejected) >= 1
    r = methodology_rejected[0]
    assert "raw_text" in r or "raw_text_preview" in r
    assert r["source_document"] == "input.txt"


def test_rejected_chunk_raw_text_is_not_empty(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _GENERIC)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    for r in records:
        text = r.get("raw_text") or r.get("raw_text_preview", "")
        assert len(text) > 0


# ---------------------------------------------------------------------------
# Output file completeness
# ---------------------------------------------------------------------------

def test_all_output_files_are_produced(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _PASSING)
    run_pipeline(str(f), str(tmp_path / "out"))
    out = tmp_path / "out"
    for name in [
        "accepted_entries.json",
        "rejected_chunks.json",
        "validation_errors.json",
        "duplicate_candidates.json",
        "extraction_report.md",
        "ingestion_warnings.json",
        "chunks_debug.json",
    ]:
        assert (out / name).exists(), f"Missing output file: {name}"


def test_schema_validation_still_passes_after_iteration4(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _PASSING)
    run_pipeline(str(f), str(tmp_path / "out"))
    errors = json.loads((tmp_path / "out" / "validation_errors.json").read_text(encoding="utf-8"))
    assert errors == []


# ---------------------------------------------------------------------------
# PDF pipeline still works
# ---------------------------------------------------------------------------

def test_pdf_rejected_chunks_have_page_metadata(tmp_path):
    pdf = tmp_path / "doc.pdf"
    pdf.write_bytes(b"%PDF-1.4")
    mock_page = MagicMock()
    mock_page.extract_text.return_value = (
        "Statistical analysis of rainfall using SPSS regression methods confirmed significance."
    )
    reader = MagicMock()
    reader.pages = [mock_page]
    with patch("src.ingestion.PdfReader", return_value=reader):
        run_pipeline(str(pdf), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    assert len(records) >= 1
    r = records[0]
    assert r["page"] == "1"
    assert r["file_type"] == "pdf"
    assert "raw_text" in r or "raw_text_preview" in r
