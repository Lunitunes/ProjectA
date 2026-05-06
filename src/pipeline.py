"""Run the Mandi/Garo climate knowledge extraction pipeline."""

import json
from datetime import datetime, timezone
from pathlib import Path

from .ingestion import ingest_file
from .prefilter import passes_prefilter
from .extractor import extract_entry
from .validator import validate_entry
from .duplicate import find_duplicates
from .tracker import PerformanceTracker

_RAW_TEXT_LIMIT = 500


def run_pipeline(input_path: str, output_dir: str = "output") -> dict:
    """Run the pipeline on one source document and write output files."""
    input_document = Path(input_path)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    tracker = PerformanceTracker(str(input_path), str(output_path))

    tracker.start("ingestion")
    candidate_chunks, ingestion_warnings, source_document = ingest_file(input_document)
    tracker.stop("ingestion")

    _write_json(
        output_path / "chunks_debug.json",
        [_chunk_debug_record(chunk) for chunk in candidate_chunks],
    )

    accepted_entries: list[dict] = []
    rejected_chunks: list[dict] = []
    validation_errors: list[dict] = []
    entry_counter = 1

    for chunk in candidate_chunks:
        tracker.start("prefilter")
        passes, failed_checks = passes_prefilter(chunk["text"])
        tracker.stop("prefilter")

        if not passes:
            rejected_chunks.append(_rejection_record(chunk, source_document, failed_checks))
            continue

        tracker.start("extraction")
        entry = extract_entry(chunk, source_document, entry_counter)
        tracker.stop("extraction")

        tracker.start("validation")
        entry_errors = validate_entry(entry)
        tracker.stop("validation")

        if entry_errors:
            validation_errors.extend(entry_errors)
            rejected_chunks.append(_rejection_record(
                chunk, source_document, ["schema_validation_error"],
                reason=f"validation failed: {entry_errors[0]['error']}",
            ))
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
    (output_path / "extraction_report.md").write_text(
        _build_report(
            source_document,
            candidate_chunks,
            accepted_entries,
            rejected_chunks,
            validation_errors,
            duplicate_candidates,
            ingestion_warnings,
        ),
        encoding="utf-8",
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
    _write_json(output_path / "performance_report.json", performance_report)

    return {
        "total_chunks":        len(candidate_chunks),
        "accepted":            len(accepted_entries),
        "rejected":            len(rejected_chunks),
        "validation_errors":   len(validation_errors),
        "duplicates":          len(duplicate_candidates),
        "ingestion_warnings":  len(ingestion_warnings),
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


def _rejection_record(
    chunk: dict,
    source_document: str,
    failed_checks: list[str],
    reason: str = "",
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

    return record


def _reason_from_checks(checks: list[str]) -> str:
    rejection_labels = {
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
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _build_report(
    source_document: str,
    candidate_chunks: list,
    accepted_entries: list,
    rejected_chunks: list,
    validation_errors: list,
    duplicate_candidates: list,
    ingestion_warnings: list | None = None,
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
        "",
        "## Accepted Entries",
        "",
    ]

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
