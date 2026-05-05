"""
Orchestrates the full extraction pipeline:
  txt/pdf input → ingest → prefilter → mock-LLM extract → validate → duplicate detect → write outputs
"""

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
    """
    Run the pipeline on a .txt or .pdf file. Writes all output files into output_dir.
    Returns a summary dict.
    """
    src = Path(input_path)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    tracker = PerformanceTracker(str(input_path), str(out))

    tracker.start("ingestion")
    chunks, ingestion_warnings, source_name = ingest_file(src)
    tracker.stop("ingestion")
    # Note: chunking is performed inside ingest_file; chunking_seconds is recorded as 0.

    _write_json(out / "chunks_debug.json", [_debug_record(c) for c in chunks])

    accepted: list[dict] = []
    rejected: list[dict] = []
    validation_errors: list[dict] = []
    entry_counter = 1

    for chunk in chunks:
        tracker.start("prefilter")
        passes, failed_checks = passes_prefilter(chunk["text"])
        tracker.stop("prefilter")

        if not passes:
            rejected.append(_rejected_chunk(chunk, source_name, failed_checks))
            continue

        tracker.start("extraction")
        entry = extract_entry(chunk, source_name, entry_counter)
        tracker.stop("extraction")

        tracker.start("validation")
        errors = validate_entry(entry)
        tracker.stop("validation")

        if errors:
            validation_errors.extend(errors)
            rejected.append(_rejected_chunk(
                chunk, source_name, ["schema_validation_error"],
                reason=f"validation failed: {errors[0]['error']}",
            ))
        else:
            accepted.append(entry)
            entry_counter += 1

    tracker.start("deduplication")
    duplicates = find_duplicates(accepted)
    tracker.stop("deduplication")

    tracker.start("reporting")
    _write_json(out / "accepted_entries.json",     accepted)
    _write_json(out / "rejected_chunks.json",      rejected)
    _write_json(out / "validation_errors.json",    validation_errors)
    _write_json(out / "duplicate_candidates.json", duplicates)
    _write_json(out / "ingestion_warnings.json",   ingestion_warnings)
    (out / "extraction_report.md").write_text(
        _build_report(source_name, chunks, accepted, rejected, validation_errors, duplicates, ingestion_warnings),
        encoding="utf-8",
    )
    tracker.stop("reporting")

    suffix = src.suffix.lower()
    perf = tracker.to_dict(
        input_files=1,
        pdf_files=1 if suffix == ".pdf" else 0,
        txt_files=1 if suffix == ".txt" else 0,
        chunks_created=len(chunks),
        accepted_entries=len(accepted),
        rejected_chunks=len(rejected),
        validation_errors=len(validation_errors),
        ingestion_warnings=len(ingestion_warnings),
    )
    _write_json(out / "performance_report.json", perf)

    return {
        "total_chunks":        len(chunks),
        "accepted":            len(accepted),
        "rejected":            len(rejected),
        "validation_errors":   len(validation_errors),
        "duplicates":          len(duplicates),
        "ingestion_warnings":  len(ingestion_warnings),
    }


def _debug_record(chunk: dict) -> dict:
    return {
        "chunk_id":        chunk.get("chunk_id", f"chunk_{chunk['chunk_index']:04d}"),
        "source_document": chunk.get("source_document", ""),
        "page":            chunk.get("page", "page not available"),
        "file_type":       chunk.get("file_type", "unknown"),
        "chunk_type":      chunk.get("chunk_type", "paragraph"),
        "raw_text":        chunk["text"],
        "char_count":      chunk.get("char_count", len(chunk["text"])),
    }


def _rejected_chunk(
    chunk: dict,
    source_name: str,
    failed_checks: list[str],
    reason: str = "",
) -> dict:
    derived_reason = reason or _reason_from_checks(failed_checks)
    text = chunk.get("text", "")

    rec: dict = {
        "status":          "rejected",
        "reason":          derived_reason,
        "failed_checks":   failed_checks,
        "chunk_id":        chunk.get("chunk_id", f"chunk_{chunk['chunk_index']:04d}"),
        "source_document": source_name,
        "page":            chunk.get("page", "page not available"),
        "file_type":       chunk.get("file_type", "unknown"),
    }

    if len(text) <= _RAW_TEXT_LIMIT:
        rec["raw_text"] = text
    else:
        rec["raw_text_preview"] = text[:_RAW_TEXT_LIMIT]
        rec["raw_text_truncated"] = True

    return rec


def _reason_from_checks(checks: list[str]) -> str:
    labels = {
        "not_mandi_specific":                   "No Mandi/Garo community reference",
        "not_climate_related":                  "No climate or agriculture domain keyword",
        "methodology_only":                     "Methodology-only content",
        "literature_review_only":               "Literature review content",
        "other_community":                      "Content about another community",
        "political_without_climate_knowledge":  "Political or land-rights content without climate knowledge",
        "generic_bangladesh_content":           "Generic Bangladesh content",
        "too_vague":                            "Too vague to stand alone",
        "no_practical_decision_value":          "No practical decision value",
        "unrelated_cultural_practice":          "Unrelated cultural or religious practice",
        "empty_or_unreadable_text":             "Empty or unreadable text",
        "schema_validation_error":              "Schema validation error",
    }
    return "; ".join(labels.get(c, c) for c in checks)


def _write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _build_report(
    source: str,
    chunks: list,
    accepted: list,
    rejected: list,
    errors: list,
    duplicates: list,
    ingestion_warnings: list | None = None,
) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Extraction Report",
        "",
        f"**Source:** {source}  ",
        f"**Date:** {now}",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "|--------|-------|",
        f"| Total chunks processed | {len(chunks)} |",
        f"| Accepted entries | {len(accepted)} |",
        f"| Rejected chunks | {len(rejected)} |",
        f"| Validation errors | {len(errors)} |",
        f"| Duplicate candidate pairs | {len(duplicates)} |",
        "",
        "## Accepted Entries",
        "",
    ]

    if accepted:
        for e in accepted:
            preview = e["standardized_statement"][:100].replace("\n", " ")
            conf_short = e["confidence_level"].split(" — ")[0]
            lines.append(
                f"- **{e['id']}** | {e['category']} | {conf_short}  \n"
                f"  > {preview}..."
            )
    else:
        lines.append("_No entries accepted._")

    lines += ["", "## Rejection Reasons", ""]

    check_counts: dict[str, int] = {}
    for r in rejected:
        for check in r.get("failed_checks", []):
            check_counts[check] = check_counts.get(check, 0) + 1
    for check, count in sorted(check_counts.items(), key=lambda x: -x[1]):
        lines.append(f"- `{check}`: {count} chunk(s)")

    if duplicates:
        lines += ["", "## Duplicate Candidates", ""]
        for d in duplicates:
            lines.append(
                f"- {d['entry_id_a']} ↔ {d['entry_id_b']} "
                f"(similarity: {d['similarity_score']})"
            )

    if ingestion_warnings:
        lines += ["", "## Ingestion Warnings", ""]
        for w in ingestion_warnings:
            page_label = f"page {w['page']}" if w["page"] not in ("not available", "not applicable") else w["page"]
            lines.append(f"- `{w['source_document']}` ({page_label}): {w['warning']}")

    return "\n".join(lines) + "\n"
