"""Run the Mandi/Garo climate knowledge extraction pipeline."""

import json
from datetime import datetime, timezone
from pathlib import Path

from .ingestion import ingest_file
from .prefilter import passes_prefilter
from .embedding_screen import (
    EmbeddingScreenConfig,
    build_summary as build_embedding_summary,
    relevance_passes,
    screen_chunks_for_pipeline,
)
from .extractor import extract_entry
from .validator import validate_entry
from .duplicate import find_duplicates
from .tracker import PerformanceTracker

_RAW_TEXT_LIMIT = 500
_STAGE_DIRS = {
    "ingestion": "01_ingestion",
    "prefilter": "02_structural_prefilter",
    "embedding": "03_embedding_screen",
    "extraction": "04_extraction",
    "validation": "05_validation",
    "deduplication": "06_deduplication",
    "reports": "07_reports",
}


def run_pipeline(
    input_path: str,
    output_dir: str = "output",
    embedding_filter: bool = False,
    embedding_config: EmbeddingScreenConfig | None = None,
) -> dict:
    """Run the pipeline on one source document and write output files."""
    input_document = Path(input_path)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    tracker = PerformanceTracker(str(input_path), str(output_path))

    tracker.start("ingestion")
    candidate_chunks, ingestion_warnings, source_document = ingest_file(input_document)
    tracker.stop("ingestion")
    chunk_debug_records = [_chunk_debug_record(chunk) for chunk in candidate_chunks]

    _write_json(
        output_path / "chunks_debug.json",
        chunk_debug_records,
    )

    accepted_entries: list[dict] = []
    rejected_chunks: list[dict] = []
    validation_errors: list[dict] = []
    extraction_candidates: list[dict] = []
    prefilter_accepted_chunks: list[dict] = []
    prefilter_rejected_chunks: list[dict] = []
    embedding_accepted_chunks: list[dict] = []
    embedding_rejected_chunks: list[dict] = []
    embedding_results: list[dict] = []
    embedding_summary: dict | None = None
    extracted_entries: list[dict] = []
    validation_rejected_chunks: list[dict] = []
    section_state: dict[str, str | None] = {}

    for chunk in candidate_chunks:
        tracker.start("prefilter")
        passes, failed_checks = passes_prefilter(chunk["text"], section_state)
        tracker.stop("prefilter")

        if not passes:
            rejection = _rejection_record(chunk, source_document, failed_checks)
            rejected_chunks.append(rejection)
            prefilter_rejected_chunks.append(rejection)
            continue

        extraction_candidates.append(chunk)
        prefilter_accepted_chunks.append(_chunk_debug_record(chunk))

    if embedding_filter:
        config = embedding_config or EmbeddingScreenConfig()
        if extraction_candidates:
            tracker.start("embedding_screening")
            embedding_results, embedding_summary = screen_chunks_for_pipeline(
                extraction_candidates,
                config,
            )
            tracker.stop("embedding_screening")
        else:
            embedding_summary = build_embedding_summary(
                [],
                config.top_k,
                config.min_relevance,
            )

        screened_candidates: list[dict] = []
        for chunk, result in zip(extraction_candidates, embedding_results):
            if relevance_passes(result["probable_relevance"], config.min_relevance):
                screened_candidates.append(chunk)
                embedding_accepted_chunks.append(_chunk_screen_record(chunk, result))
            else:
                rejection = _rejection_record(
                    chunk,
                    source_document,
                    ["low_embedding_relevance"],
                    details={
                        "embedding_screen": {
                            "best_score": result["best_score"],
                            "probable_relevance": result["probable_relevance"],
                            "suggested_action": result["suggested_action"],
                            "top_matches": result["top_matches"],
                        },
                    },
                )
                rejected_chunks.append(rejection)
                embedding_rejected_chunks.append(rejection)
        extraction_candidates = screened_candidates

    entry_counter = 1
    for chunk in extraction_candidates:
        tracker.start("extraction")
        entry = extract_entry(chunk, source_document, entry_counter)
        tracker.stop("extraction")
        extracted_entries.append(entry)

        tracker.start("validation")
        entry_errors = validate_entry(entry)
        tracker.stop("validation")

        if entry_errors:
            validation_errors.extend(entry_errors)
            rejection = _rejection_record(
                chunk, source_document, ["schema_validation_error"],
                reason=f"validation failed: {entry_errors[0]['error']}",
            )
            rejected_chunks.append(rejection)
            validation_rejected_chunks.append(rejection)
        else:
            accepted_entries.append(entry)
            entry_counter += 1

    tracker.start("deduplication")
    duplicate_candidates = find_duplicates(accepted_entries)
    tracker.stop("deduplication")

    tracker.start("reporting")
    _write_json(output_path / "accepted_entries.json", accepted_entries)
    _write_json(output_path / "rejected_chunks.json", rejected_chunks)
    _write_json(output_path / "validation_errors.json", validation_errors)
    _write_json(output_path / "duplicate_candidates.json", duplicate_candidates)
    _write_json(output_path / "ingestion_warnings.json", ingestion_warnings)
    if embedding_filter:
        _write_json(output_path / "embedding_screening_results.json", embedding_results)
        _write_json(output_path / "embedding_screening_summary.json", embedding_summary or {})
    report_text = _build_report(
        source_document,
        candidate_chunks,
        accepted_entries,
        rejected_chunks,
        validation_errors,
        duplicate_candidates,
        ingestion_warnings,
        embedding_summary,
    )
    (output_path / "extraction_report.md").write_text(report_text, encoding="utf-8")
    _write_stage_outputs(
        output_path,
        source_document=source_document,
        chunk_debug_records=chunk_debug_records,
        ingestion_warnings=ingestion_warnings,
        prefilter_accepted_chunks=prefilter_accepted_chunks,
        prefilter_rejected_chunks=prefilter_rejected_chunks,
        embedding_filter=embedding_filter,
        embedding_results=embedding_results,
        embedding_summary=embedding_summary,
        embedding_accepted_chunks=embedding_accepted_chunks,
        embedding_rejected_chunks=embedding_rejected_chunks,
        extracted_entries=extracted_entries,
        accepted_entries=accepted_entries,
        validation_errors=validation_errors,
        validation_rejected_chunks=validation_rejected_chunks,
        duplicate_candidates=duplicate_candidates,
        rejected_chunks=rejected_chunks,
        report_text=report_text,
    )
    tracker.stop("reporting")

    input_suffix = input_document.suffix.lower()
    performance_report = tracker.to_dict(
        input_files=1,
        pdf_files=1 if input_suffix == ".pdf" else 0,
        txt_files=1 if input_suffix == ".txt" else 0,
        chunks_created=len(candidate_chunks),
        accepted_entries=len(accepted_entries),
        rejected_chunks=len(rejected_chunks),
        validation_errors=len(validation_errors),
        ingestion_warnings=len(ingestion_warnings),
    )
    performance_report["embedding_filter_enabled"] = embedding_filter
    performance_report["embedding_screened_chunks"] = len(embedding_results)
    performance_report["embedding_rejected_chunks"] = (embedding_summary or {}).get(
        "rejected_before_extraction",
        0,
    )
    _write_json(output_path / "performance_report.json", performance_report)
    _write_json(
        _stage_dir(output_path, "reports") / "performance_report.json",
        performance_report,
    )

    return {
        "total_chunks":        len(candidate_chunks),
        "accepted":            len(accepted_entries),
        "rejected":            len(rejected_chunks),
        "validation_errors":   len(validation_errors),
        "duplicates":          len(duplicate_candidates),
        "ingestion_warnings":  len(ingestion_warnings),
        "embedding_screened":   len(embedding_results),
        "embedding_rejected":   (embedding_summary or {}).get(
            "rejected_before_extraction",
            0,
        ),
    }


def _chunk_debug_record(chunk: dict) -> dict:
    return {
        "chunk_id":        chunk.get("chunk_id", f"chunk_{chunk['chunk_index']:04d}"),
        "source_document": chunk.get("source_document", ""),
        "page":            chunk.get("page", "page not available"),
        "file_type":       chunk.get("file_type", "unknown"),
        "chunk_type":      chunk.get("chunk_type", "paragraph"),
        "raw_text":        chunk["text"],
        "char_count":      chunk.get("char_count", len(chunk["text"])),
    }


def _chunk_screen_record(chunk: dict, screen_result: dict) -> dict:
    record = _chunk_debug_record(chunk)
    record["embedding_screen"] = {
        "best_score": screen_result["best_score"],
        "probable_relevance": screen_result["probable_relevance"],
        "suggested_action": screen_result["suggested_action"],
        "top_matches": screen_result["top_matches"],
    }
    return record


def _stage_dir(output_path: Path, stage: str) -> Path:
    path = output_path / _STAGE_DIRS[stage]
    path.mkdir(parents=True, exist_ok=True)
    return path


def _write_stage_outputs(
    output_path: Path,
    *,
    source_document: str,
    chunk_debug_records: list[dict],
    ingestion_warnings: list[dict],
    prefilter_accepted_chunks: list[dict],
    prefilter_rejected_chunks: list[dict],
    embedding_filter: bool,
    embedding_results: list[dict],
    embedding_summary: dict | None,
    embedding_accepted_chunks: list[dict],
    embedding_rejected_chunks: list[dict],
    extracted_entries: list[dict],
    accepted_entries: list[dict],
    validation_errors: list[dict],
    validation_rejected_chunks: list[dict],
    duplicate_candidates: list[dict],
    rejected_chunks: list[dict],
    report_text: str,
) -> None:
    ingestion_dir = _stage_dir(output_path, "ingestion")
    _write_json(ingestion_dir / "chunks_debug.json", chunk_debug_records)
    _write_json(ingestion_dir / "ingestion_warnings.json", ingestion_warnings)
    _write_json(ingestion_dir / "stage_summary.json", {
        "stage": "ingestion",
        "source_document": source_document,
        "chunks_created": len(chunk_debug_records),
        "ingestion_warnings": len(ingestion_warnings),
    })

    prefilter_dir = _stage_dir(output_path, "prefilter")
    _write_json(prefilter_dir / "accepted_chunks.json", prefilter_accepted_chunks)
    _write_json(prefilter_dir / "rejected_chunks.json", prefilter_rejected_chunks)
    _write_json(prefilter_dir / "stage_summary.json", {
        "stage": "structural_prefilter",
        "input_chunks": len(chunk_debug_records),
        "accepted_chunks": len(prefilter_accepted_chunks),
        "rejected_chunks": len(prefilter_rejected_chunks),
    })

    embedding_dir = _stage_dir(output_path, "embedding")
    if embedding_filter:
        _write_json(embedding_dir / "input_chunks.json", prefilter_accepted_chunks)
        _write_json(embedding_dir / "accepted_chunks.json", embedding_accepted_chunks)
        _write_json(embedding_dir / "rejected_chunks.json", embedding_rejected_chunks)
        _write_json(embedding_dir / "embedding_screening_results.json", embedding_results)
        _write_json(embedding_dir / "embedding_screening_summary.json", embedding_summary or {})
        _write_json(embedding_dir / "stage_summary.json", {
            "stage": "embedding_screen",
            "enabled": True,
            "input_chunks": len(prefilter_accepted_chunks),
            "accepted_chunks": len(embedding_accepted_chunks),
            "rejected_chunks": len(embedding_rejected_chunks),
        })
        extraction_input_chunks = embedding_accepted_chunks
    else:
        _write_json(embedding_dir / "input_chunks.json", prefilter_accepted_chunks)
        _write_json(embedding_dir / "accepted_chunks.json", prefilter_accepted_chunks)
        _write_json(embedding_dir / "rejected_chunks.json", [])
        _write_json(embedding_dir / "stage_summary.json", {
            "stage": "embedding_screen",
            "enabled": False,
            "input_chunks": len(prefilter_accepted_chunks),
            "accepted_chunks": len(prefilter_accepted_chunks),
            "rejected_chunks": 0,
        })
        extraction_input_chunks = prefilter_accepted_chunks

    extraction_dir = _stage_dir(output_path, "extraction")
    _write_json(extraction_dir / "input_chunks.json", extraction_input_chunks)
    _write_json(extraction_dir / "extracted_entries.json", extracted_entries)
    _write_json(extraction_dir / "stage_summary.json", {
        "stage": "extraction",
        "input_chunks": len(extraction_input_chunks),
        "extracted_entries": len(extracted_entries),
    })

    validation_dir = _stage_dir(output_path, "validation")
    _write_json(validation_dir / "accepted_entries.json", accepted_entries)
    _write_json(validation_dir / "rejected_chunks.json", validation_rejected_chunks)
    _write_json(validation_dir / "validation_errors.json", validation_errors)
    _write_json(validation_dir / "stage_summary.json", {
        "stage": "validation",
        "input_entries": len(extracted_entries),
        "accepted_entries": len(accepted_entries),
        "rejected_chunks": len(validation_rejected_chunks),
        "validation_errors": len(validation_errors),
    })

    deduplication_dir = _stage_dir(output_path, "deduplication")
    _write_json(deduplication_dir / "input_entries.json", accepted_entries)
    _write_json(deduplication_dir / "duplicate_candidates.json", duplicate_candidates)
    _write_json(deduplication_dir / "stage_summary.json", {
        "stage": "deduplication",
        "input_entries": len(accepted_entries),
        "duplicate_candidate_pairs": len(duplicate_candidates),
    })

    reports_dir = _stage_dir(output_path, "reports")
    _write_json(reports_dir / "final_accepted_entries.json", accepted_entries)
    _write_json(reports_dir / "final_rejected_chunks.json", rejected_chunks)
    _write_json(reports_dir / "stage_summary.json", {
        "stage": "reports",
        "accepted_entries": len(accepted_entries),
        "rejected_chunks": len(rejected_chunks),
        "duplicate_candidate_pairs": len(duplicate_candidates),
    })
    (reports_dir / "extraction_report.md").write_text(report_text, encoding="utf-8")


def _rejection_record(
    chunk: dict,
    source_document: str,
    failed_checks: list[str],
    reason: str = "",
    details: dict | None = None,
) -> dict:
    rejection_reason = reason or _reason_from_checks(failed_checks)
    chunk_text = chunk.get("text", "")

    record: dict = {
        "status":          "rejected",
        "reason":          rejection_reason,
        "failed_checks":   failed_checks,
        "chunk_id":        chunk.get("chunk_id", f"chunk_{chunk['chunk_index']:04d}"),
        "source_document": source_document,
        "page":            chunk.get("page", "page not available"),
        "file_type":       chunk.get("file_type", "unknown"),
    }

    if len(chunk_text) <= _RAW_TEXT_LIMIT:
        record["raw_text"] = chunk_text
    else:
        record["raw_text_preview"] = chunk_text[:_RAW_TEXT_LIMIT]
        record["raw_text_truncated"] = True

    if details:
        record.update(details)

    return record


def _reason_from_checks(checks: list[str]) -> str:
    rejection_labels = {
        "references_section":                    "References section / bibliographic material",
        "bibliography_section":                  "Bibliography section",
        "research_methodology_section":          "Research methodology section",
        "author_affiliation_or_metadata":        "Author affiliation or document metadata",
        "acknowledgements_section":              "Acknowledgements section",
        "low_embedding_relevance":               "Low transformer relevance to grounding dataset",
        "not_mandi_specific":                   "No Mandi/Garo community reference",
        "not_climate_related":                  "No climate or agriculture domain keyword",
        "methodology_only":                     "Methodology-only content",
        "literature_review_only":               "Literature review content",
        "other_community":                      "Content about another community",
        "political_without_climate_knowledge": (
            "Political or land-rights content without climate knowledge"
        ),
        "generic_bangladesh_content":           "Generic Bangladesh content",
        "too_vague":                            "Too vague to stand alone",
        "no_practical_decision_value":          "No practical decision value",
        "unrelated_cultural_practice":          "Unrelated cultural or religious practice",
        "empty_or_unreadable_text":             "Empty or unreadable text",
        "schema_validation_error":              "Schema validation error",
    }
    return "; ".join(rejection_labels.get(check, check) for check in checks)


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _build_report(
    source_document: str,
    candidate_chunks: list,
    accepted_entries: list,
    rejected_chunks: list,
    validation_errors: list,
    duplicate_candidates: list,
    ingestion_warnings: list | None = None,
    embedding_summary: dict | None = None,
) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Extraction Report",
        "",
        f"**Source:** {source_document}  ",
        f"**Date:** {now}",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "|--------|-------|",
        f"| Total chunks processed | {len(candidate_chunks)} |",
        f"| Accepted entries | {len(accepted_entries)} |",
        f"| Rejected chunks | {len(rejected_chunks)} |",
        f"| Validation errors | {len(validation_errors)} |",
        f"| Duplicate candidate pairs | {len(duplicate_candidates)} |",
    ]
    if embedding_summary:
        lines.extend([
            f"| Transformer-screened chunks | {embedding_summary['total_chunks']} |",
            f"| Transformer rejected before extraction | {embedding_summary['rejected_before_extraction']} |",
        ])
    lines.extend([
        "",
        "## Accepted Entries",
        "",
    ])

    if accepted_entries:
        for entry in accepted_entries:
            preview = entry["standardized_statement"][:100].replace("\n", " ")
            confidence_label = entry["confidence_level"].split(" — ")[0]
            lines.append(
                f"- **{entry['id']}** | {entry['category']} | {confidence_label}  \n"
                f"  > {preview}..."
            )
    else:
        lines.append("_No entries accepted._")

    lines += ["", "## Rejection Reasons", ""]

    check_counts: dict[str, int] = {}
    for rejected_chunk in rejected_chunks:
        for check in rejected_chunk.get("failed_checks", []):
            check_counts[check] = check_counts.get(check, 0) + 1
    for check, count in sorted(check_counts.items(), key=lambda x: -x[1]):
        lines.append(f"- `{check}`: {count} chunk(s)")

    if duplicate_candidates:
        lines += ["", "## Duplicate Candidates", ""]
        for duplicate in duplicate_candidates:
            lines.append(
                f"- {duplicate['entry_id_a']} ↔ {duplicate['entry_id_b']} "
                f"(similarity: {duplicate['similarity_score']})"
            )

    if ingestion_warnings:
        lines += ["", "## Ingestion Warnings", ""]
        for warning in ingestion_warnings:
            page = warning["page"]
            page_label = (
                f"page {page}"
                if page not in ("not available", "not applicable") else page
            )
            lines.append(
                f"- `{warning['source_document']}` ({page_label}): {warning['warning']}"
            )

    return "\n".join(lines) + "\n"
