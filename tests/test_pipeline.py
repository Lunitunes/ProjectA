"""Tests for pipeline output files produced by run_pipeline."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.embedding_screen import EmbeddingScreenConfig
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
    "References BBS 1992. Bangladesh Census.\n\n"
    "Rashid H.E. 1991. Geography of Bangladesh. University Press Limited."
)

# Text with methodology patterns should pass the structural prefilter
_METHODOLOGY = (
    "Materials and Methods: The questionnaire was distributed to 120 Mandi farmers "
    "to assess rainfall knowledge.\n\n"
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


def test_methodology_chunks_are_not_prefilter_rejected(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _METHODOLOGY)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    assert records == []


def test_embedding_filter_rejects_low_relevance_before_extraction(tmp_path, monkeypatch):
    f = _write_txt(
        tmp_path / "input.txt",
        (
            "Mandi farmers observe rainfall patterns each season to decide when to sow crops.\n\n"
            "This unrelated paragraph discusses office furniture procurement."
        ),
    )

    def fake_screen_chunks_for_pipeline(chunks, config):
        assert len(chunks) == 2
        return [
            {
                "chunk_id": chunks[0]["chunk_id"],
                "best_score": 0.81,
                "probable_relevance": "high",
                "suggested_action": "send_to_extraction",
                "top_matches": [],
            },
            {
                "chunk_id": chunks[1]["chunk_id"],
                "best_score": 0.12,
                "probable_relevance": "low",
                "suggested_action": "manual_review_or_reject",
                "top_matches": [],
            },
        ], {
            "total_chunks": 2,
            "high_relevance": 1,
            "possible_relevance": 0,
            "low_relevance": 1,
            "passed_to_extraction": 1,
            "rejected_before_extraction": 1,
            "model": "test-model",
            "top_k": 5,
            "thresholds": {"high": 0.70, "possible": 0.55},
            "min_relevance_for_extraction": "possible",
        }

    monkeypatch.setattr(
        "src.pipeline.screen_chunks_for_pipeline",
        fake_screen_chunks_for_pipeline,
    )

    summary = run_pipeline(
        str(f),
        str(tmp_path / "out"),
        embedding_filter=True,
        embedding_config=EmbeddingScreenConfig(),
    )

    assert summary["accepted"] == 1
    assert summary["embedding_screened"] == 2
    assert summary["embedding_rejected"] == 1

    rejected = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    assert rejected[0]["failed_checks"] == ["low_embedding_relevance"]
    assert rejected[0]["reason"] == "Low transformer relevance to grounding dataset"
    assert rejected[0]["embedding_screen"]["best_score"] == 0.12

    screening_summary = json.loads(
        (tmp_path / "out" / "embedding_screening_summary.json").read_text(encoding="utf-8")
    )
    assert screening_summary["rejected_before_extraction"] == 1


def test_reference_continuation_uses_reference_reason(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _GENERIC)
    run_pipeline(str(f), str(tmp_path / "out"))
    records = json.loads((tmp_path / "out" / "rejected_chunks.json").read_text(encoding="utf-8"))
    assert len(records) == 2
    for record in records:
        assert record["failed_checks"] == ["references_section"]
        assert record["reason"] == "References section / bibliographic material"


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


def test_stage_debug_folders_are_produced(tmp_path):
    f = _write_txt(tmp_path / "input.txt", _PASSING)
    run_pipeline(str(f), str(tmp_path / "out"))
    out = tmp_path / "out"

    expected_stage_files = [
        "01_ingestion/chunks_debug.json",
        "01_ingestion/stage_summary.json",
        "02_structural_prefilter/accepted_chunks.json",
        "02_structural_prefilter/rejected_chunks.json",
        "03_embedding_screen/stage_summary.json",
        "04_extraction/extracted_entries.json",
        "05_validation/accepted_entries.json",
        "05_validation/validation_errors.json",
        "06_deduplication/duplicate_candidates.json",
        "07_reports/final_accepted_entries.json",
        "07_reports/final_rejected_chunks.json",
        "07_reports/extraction_report.md",
        "07_reports/performance_report.json",
    ]
    for name in expected_stage_files:
        assert (out / name).exists(), f"Missing stage output file: {name}"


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
        "References BBS 1992. Bangladesh Census."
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
