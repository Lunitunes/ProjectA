# Iteration 3 Task

Add PDF ingestion to the existing extraction pipeline.

Do not rebuild the project from scratch.

Do not add:
- chatbot functionality
- embeddings
- database storage
- frontend
- fine-tuning
- real LLM API calls
- new extraction schema
- detailed future iteration plans

Keep token use controlled. Read only the files needed for this task.

Do not read `.claude/docs/extraction-criteria.md` unless validation logic cannot be completed from `.claude/CLAUDE.md`.

---

## Context

Iterations 1 and 2 created the basic extraction pipeline, corrected the accepted-entry schema, added noisy sample inputs, improved rejection reporting, and added validation tests.

Iteration 3 should only add PDF input support.

The core extraction behaviour should remain the same:

input document
→ extracted text with metadata
→ paragraph chunks
→ prefilter
→ mock extraction
→ validation
→ output reports

PDF ingestion is only an input layer. It must not change the accepted JSON schema.

---

## Main Goal

Allow the pipeline to read `.pdf` files from the input folder and pass their extracted page text into the existing chunking and extraction pipeline.

The pipeline must keep `.txt` input support working.

---

## Required PDF Behaviour

Add support for PDF files in `data/input/`.

For each PDF:

1. Extract text page-by-page.
2. Preserve page numbers where possible.
3. Preserve the source document filename.
4. Pass extracted page text into the existing chunking stage.
5. Attach source metadata to chunks:
   - source document
   - page number where possible
   - file type

If a PDF page has no extractable text, record a warning rather than crashing.

If a PDF cannot be read, record a warning rather than crashing.

---

## Page Metadata

Chunk metadata should include page information where available.

For PDF-derived chunks, source metadata should allow accepted entries to fill:

{
  "source": {
    "citation": "source filename or document title if available",
    "page": "3",
    "location": "not documented in source"
  }
}

If page number is unavailable, use:

page not available

Do not invent page numbers.

Do not invent citation details beyond the filename unless already available.

---

## Text Input Must Still Work

Existing `.txt` input support must continue to work.

For `.txt` files:

- page should remain `"page not available"` unless already documented
- source document filename should still be preserved
- existing tests should continue passing

---

## PDF Library

Use a simple, maintainable Python PDF extraction library.

Prefer one of:

- `pypdf`
- `pdfplumber`

Use whichever fits the current project best.

Update `requirements.txt` if needed.

Do not add heavyweight OCR.

Do not add image-based PDF OCR in this iteration.

If a PDF is scanned/image-only, record that text could not be extracted.

---

## Warning Report

Add or update a warning/report output for ingestion issues.

This can be one of:

- `ingestion_warnings.json`
- included section in `extraction_report.md`

Warnings should include:

{
  "source_document": "",
  "page": "",
  "warning": ""
}

Examples:

- `"No extractable text found on page"`
- `"PDF could not be opened"`
- `"Unsupported file type skipped"`

---

## Tests Required

Add or update tests proving that:

- `.txt` input still works
- `.pdf` input is recognised
- PDF page metadata is preserved
- unreadable or empty PDF pages do not crash the pipeline
- unsupported file types are skipped or reported cleanly
- accepted entries from PDF-derived chunks can include source page metadata
- existing schema validation still passes

Use a small generated test PDF if practical.

Do not rely on external files or internet access for tests.

---

## README Updates

Update the README to explain PDF input support.

Include:

- where to place PDF files
- how PDF text extraction works
- that page numbers are preserved where possible
- that scanned/image-only PDFs are not supported yet
- that `.txt` files are still supported
- where ingestion warnings appear

Do not add a detailed future roadmap.

Do not state that the next iteration must add real LLM extraction.

If limitations are mentioned, keep them brief and neutral.

---

## Output Files

The pipeline should still produce:

- `accepted_entries.json`
- `rejected_chunks.json`
- `validation_errors.json`
- `duplicate_candidates.json`
- `extraction_report.md`

It may also produce:

- `ingestion_warnings.json`

---

## Scope Boundaries

Do not change the accepted entry schema.

Do not change the extraction criteria.

Do not replace the mock extractor with a real LLM.

Do not add OCR.

Do not add embeddings.

Do not add a database.

Do not add chatbot functionality.

Do not add frontend functionality.

Do not write detailed plans for future iterations.

---

## After Editing

After making changes:

1. Run the tests.
2. Run the pipeline on sample `.txt` input.
3. If a sample test PDF exists, run the pipeline on that too.
4. Summarise only:
   - files changed
   - PDF ingestion changes made
   - test result
   - remaining limitations

Keep the summary brief.

Do not add features outside this iteration.