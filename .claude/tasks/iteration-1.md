# Iteration 1 Task

Build the first working version of the extraction pipeline.

Do not re-read `docs/extraction-criteria.md` unless needed. Use the summary rules in `CLAUDE.md`.

Required outputs:
- accepted_entries.json
- rejected_chunks.json
- validation_errors.json
- duplicate_candidates.json
- extraction_report.md

Required features:
- txt input support
- paragraph chunking
- rule-based prefilter
- mock LLM mode
- schema validation
- duplicate detection report
- README
- basic tests