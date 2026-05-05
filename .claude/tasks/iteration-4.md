# Iteration 4 Task

Refine chunking and rejection traceability in the existing extraction pipeline.

Do not rebuild the project from scratch.

Do not add:
- performance tracking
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

---

## Context

Iterations 1–3 created the extraction pipeline, corrected the accepted-entry schema, added noisy and edge-case testing, and added PDF ingestion.

After testing PDF input, two issues need to be fixed before performance tracking or real LLM extraction:

1. PDF-derived chunking is not reliable or inspectable enough.
2. Rejected chunks do not preserve enough raw text evidence, making rejection decisions misleading or difficult to verify.

Iteration 4 should improve chunk quality, chunk metadata, and rejection auditability.

---

## Main Goal

Make the pipeline easier to inspect and verify by improving:

- PDF/text chunking quality
- chunk metadata
- rejected chunk evidence
- debug output for chunks

The core extraction behaviour should remain the same:

input document
→ extracted text with metadata
→ improved paragraph chunks
→ prefilter
→ mock extraction
→ validation
→ output reports

Do not change the accepted JSON schema.

---

## Required Chunking Improvements

Improve chunking so that chunks are more useful for extraction and review.

For PDF-derived text, chunking should:

1. Preserve page numbers.
2. Preserve source document filename.
3. Preserve file type.
4. Prefer paragraph-level chunks.
5. Avoid creating tiny useless fragments where practical.
6. Avoid treating standalone headings as valid knowledge chunks where practical.
7. Avoid merging unrelated sections where practical.
8. Handle messy line breaks from PDFs better.
9. Keep enough context for filtering and extraction.
10. Record chunk length or character count.

Do not over-engineer chunking.

The goal is better, inspectable chunks, not perfect academic PDF reconstruction.

---

## Chunk Metadata

Each chunk should include metadata such as:

{
  "chunk_id": "source-document.pdf:p3:c004",
  "source_document": "source-document.pdf",
  "page": "3",
  "file_type": "pdf",
  "chunk_type": "paragraph",
  "raw_text": "",
  "char_count": 0
}

Exact implementation can vary, but every chunk should be traceable to its source.

For `.txt` files, page should remain:

page not available

unless page information is already documented.

---

## Debug Chunk Output

Add a debug output file:

chunks_debug.json

This file should record the chunks generated before filtering/extraction.

Each debug chunk should include:

- chunk_id
- source_document
- page
- file_type
- chunk_type if available
- raw_text
- char_count

This file is for inspection and debugging. It helps identify whether errors come from:

- PDF text extraction
- chunking
- prefiltering
- mock extraction
- validation

---

## Rejected Chunk Traceability

Improve `rejected_chunks.json`.

Rejected chunks must include the raw rejected text or a raw text preview.

Each rejected chunk should use a structure like:

{
  "status": "rejected",
  "reason": "",
  "failed_checks": [],
  "chunk_id": "",
  "source_document": "",
  "page": "",
  "file_type": "",
  "raw_text": ""
}

If storing full raw text is too large, use:

{
  "raw_text_preview": "",
  "raw_text_truncated": true
}

But prefer storing the full raw text unless the chunk is very long.

Do not silently discard rejected chunks.

Do not produce rejection records that cannot be traced back to the source text.

---

## Rejection Reason Quality

Rejected chunks should have clear failed check labels where possible.

Examples:

[
  "not_mandi_specific",
  "not_climate_related",
  "methodology_only",
  "literature_review_only",
  "generic_bangladesh_content",
  "other_community",
  "political_without_climate_knowledge",
  "too_vague",
  "no_practical_decision_value",
  "empty_or_unreadable_text"
]

Do not invent overly complex labels.

Keep labels consistent and useful for review.

---

## Ingestion Warnings

Keep existing ingestion warning behaviour.

If a PDF page has no extractable text, the pipeline should record a warning.

If a PDF cannot be read, the pipeline should record a warning.

If unsupported file types are skipped, the pipeline should record a warning.

Do not add OCR in this iteration.

---

## Tests Required

Add or update tests proving that:

- `.txt` input still works
- `.pdf` input still works
- PDF page metadata is preserved on chunks
- chunk IDs are stable and traceable
- `chunks_debug.json` is created
- `chunks_debug.json` contains raw text and metadata
- `rejected_chunks.json` includes raw text or raw text preview
- `rejected_chunks.json` includes page and source metadata where available
- rejected methodology/literature/other-community chunks remain auditable
- existing accepted-entry schema validation still passes
- existing output files are still produced

Do not rely on external files or internet access for tests.

Use small generated or mocked PDF input if practical.

---

## README Updates

Update the README to explain:

- how chunking works at a high level
- that PDF chunks preserve page metadata where possible
- what `chunks_debug.json` is
- how `rejected_chunks.json` can be used to audit rejected content
- that chunking is imperfect but inspectable
- that scanned/image-only PDFs are still not supported

Do not add a detailed future roadmap.

Do not state that the next iteration must add performance tracking or real LLM extraction.

If limitations are mentioned, keep them brief and neutral.

---

## Output Files

The pipeline should still produce:

- `accepted_entries.json`
- `rejected_chunks.json`
- `validation_errors.json`
- `duplicate_candidates.json`
- `extraction_report.md`
- `ingestion_warnings.json`

Add:

- `chunks_debug.json`

---

## Scope Boundaries

Do not change the accepted entry schema.

Do not change the extraction criteria.

Do not replace the mock extractor with a real LLM.

Do not add performance tracking yet.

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
   - chunking changes made
   - rejection traceability changes made
   - test result
   - remaining limitations

Keep the summary brief.

Do not add features outside this iteration.