# Iteration 5 Task

Add performance tracking and benchmarking to the existing extraction pipeline.

Do not rebuild the project from scratch.

Do not add:
- real LLM API calls
- chatbot functionality
- embeddings
- database storage
- frontend
- fine-tuning
- OCR
- new extraction schema
- detailed future iteration plans

Keep token use controlled. Read only the files needed for this task.

Do not read `.claude/docs/extraction-criteria.md` unless validation logic cannot be completed from `.claude/CLAUDE.md`.

Do not read previous iteration task files unless explicitly needed.

---

## Context

Iterations 1–4.1 created the extraction pipeline, corrected the schema, added noisy and edge-case tests, added PDF ingestion, improved chunking, added `chunks_debug.json`, improved rejection traceability, and cleaned repeated PDF headers/footers.

Iteration 5 should only add performance tracking and benchmarking.

The goal is to measure runtime and resource usage so future local LLM, remote LLM, and hybrid extraction modes can be compared against the current mock/rule-based pipeline.

---

## Main Goal

Add a lightweight performance tracking system that records:

- total runtime
- stage-level runtime
- CPU usage
- memory usage
- input file counts
- chunk counts
- accepted entry counts
- rejected chunk counts
- validation error counts
- ingestion warning counts

The performance tracker should produce a machine-readable output file.

---

## Required Output

Add a new output file:

performance_report.json

The report should include fields like:

{
  "run_id": "",
  "input_path": "",
  "output_path": "",
  "total_runtime_seconds": 0,
  "peak_memory_mb": 0,
  "average_cpu_percent": 0,
  "input_files": 0,
  "pdf_files": 0,
  "txt_files": 0,
  "chunks_created": 0,
  "accepted_entries": 0,
  "rejected_chunks": 0,
  "validation_errors": 0,
  "ingestion_warnings": 0,
  "stage_timings": {
    "ingestion_seconds": 0,
    "chunking_seconds": 0,
    "prefilter_seconds": 0,
    "extraction_seconds": 0,
    "validation_seconds": 0,
    "deduplication_seconds": 0,
    "reporting_seconds": 0
  }
}

Exact implementation can vary, but the report must be clear, consistent, and valid JSON.

---

## Stage Timing

Track the runtime of each major pipeline stage:

1. ingestion
2. chunking
3. prefiltering
4. extraction
5. validation
6. deduplication
7. reporting/output writing

Do not change the core behaviour of these stages.

The tracker should wrap the existing stages where practical rather than rewriting the pipeline.

If the current code structure combines some stages, record the closest meaningful timing split and document this briefly in the README.

---

## CPU and Memory Tracking

Use a lightweight dependency such as:

psutil

Track:

- peak memory usage in MB
- average CPU percentage during the run if practical

If average CPU is difficult to calculate cleanly, record sampled CPU values and calculate an average.

Do not over-engineer continuous profiling.

Do not add heavyweight profiling tools.

Do not add GPU tracking in this iteration.

---

## CLI Behaviour

The pipeline should still run the same way as before.

Prefer performance reporting enabled by default if it does not complicate the current CLI.

If useful, add an optional flag such as:

--performance

Do not break existing CLI usage.

Do not require users to pass a new flag just to get the normal output files.

---

## README Updates

Update the README to explain:

- what `performance_report.json` is
- what metrics are recorded
- where the file is written
- why performance tracking matters
- that performance tracking will help compare future local, remote, and hybrid LLM extraction modes
- that token and cost tracking are not included yet because real LLM calls are not part of this iteration

Do not add a detailed future roadmap.

Keep limitations brief and neutral.

---

## Tests Required

Add or update tests proving that:

- `performance_report.json` is created
- the report is valid JSON
- required top-level fields exist
- `stage_timings` exists
- stage timing values are numeric
- count fields match pipeline outputs where practical
- performance tracking does not break existing `.txt` input behaviour
- performance tracking does not break existing `.pdf` input behaviour
- existing output files are still produced

Do not rely on external files or internet access for tests.

Use mocked CPU/memory readings if needed to keep tests stable.

---

## Output Files

The pipeline should still produce:

- `accepted_entries.json`
- `rejected_chunks.json`
- `validation_errors.json`
- `duplicate_candidates.json`
- `extraction_report.md`
- `ingestion_warnings.json`
- `chunks_debug.json`

Add:

- `performance_report.json`

---

## Scope Boundaries

Do not change the accepted entry schema.

Do not change extraction criteria.

Do not replace the mock extractor with a real LLM.

Do not add token tracking yet unless the project already has token values available.

Do not add cost estimation yet.

Do not add GPU tracking yet.

Do not add OCR.

Do not add embeddings.

Do not add database storage.

Do not add chatbot functionality.

Do not add frontend functionality.

Do not write detailed plans for future iterations.

---

## After Editing

After making changes:

1. Run the tests.
2. Run the pipeline on sample `.txt` input.
3. If a sample PDF exists, run the pipeline on it too.
4. Summarise only:
   - files changed
   - performance tracking added
   - test result
   - remaining limitations

Keep the summary brief.

Do not add features outside this iteration.