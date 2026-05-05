# Mandi/Garo Climate Knowledge Extraction Pipeline

Extracts climate-related Indigenous knowledge entries from plain-text or PDF source documents about the Mandi/Garo community in Bangladesh.

## Requirements

- Python 3.9+
- pypdf>=4.0 (PDF text extraction)
- pytest (for tests only)

```bash
pip install -r requirements.txt
```

## Usage

Run on a `.txt` file:

```bash
python run.py data/sample_clean_input.txt
```

Run on a `.pdf` file:

```bash
python run.py data/input/document.pdf --output-dir output/pdf/
```

Optional — specify a different output directory:

```bash
python run.py data/sample_noisy_academic_input.txt --output-dir results/
```

## PDF input

Place PDF files in `data/input/` (or any path you pass to the CLI).

- Text is extracted page-by-page using pypdf.
- Page numbers are preserved and attached to each chunk and accepted entry (`source.page`).
- If a page contains no extractable text, a warning is recorded in `ingestion_warnings.json` and the page is skipped.
- Scanned or image-only PDFs are not supported. Text cannot be extracted from image pages; those pages are recorded as warnings.
- If a PDF cannot be opened at all, a single warning is recorded and the file is skipped without crashing.

`.txt` files continue to work as before. Source page is recorded as `"page not available"` for text files.

## Sample Inputs

The sample input files are used to test different parts of the pipeline.

- `sample_clean_input.txt` is only for smoke testing. It uses clear, easy examples to confirm the pipeline can run end-to-end.
- `sample_noisy_academic_input.txt` is used to test whether the pipeline can reject irrelevant academic content such as methodology, literature review material, generic Bangladesh climate statistics, and content about other communities.
- `sample_edge_cases_input.txt` is used to test difficult cases such as vague Mandi/Garo background facts, plant taxonomy without decision value, missing source details, and low-confidence entries.

The clean sample should not be treated as proof that the pipeline works on real academic papers. Real source documents are expected to be noisy, indirect, and inconsistent.

A useful pipeline should not only extract valid entries. It should also reject weak, vague, unrelated, or non-Mandi/Garo-specific content and record clear rejection reasons in `rejected_chunks.json`.

## Output files

All outputs are written to `output/` (or the directory you specify):

| File | Contents |
|------|----------|
| `accepted_entries.json` | Validated knowledge entries |
| `rejected_chunks.json` | Chunks that failed prefilter or validation |
| `validation_errors.json` | Schema errors for any invalid entries |
| `duplicate_candidates.json` | Entry pairs with Jaccard similarity ≥ 0.7 |
| `extraction_report.md` | Human-readable summary |
| `ingestion_warnings.json` | Warnings for empty pages, unreadable PDFs, or unsupported file types |

## Running tests

```bash
pytest
```

## Architecture

```
run.py                              CLI entry point (.txt and .pdf accepted)
src/
  ingestion.py                      Load .txt or .pdf files into chunks with page metadata
  chunker.py                        Split text on double newlines
  prefilter.py                      Rule-based filter (community + domain keywords)
  extractor.py                      Mock LLM — assigns structured fields via heuristics
  validator.py                      Schema validation against allowed types/categories
  duplicate.py                      Jaccard similarity duplicate detection
  pipeline.py                       Orchestrates all stages, writes output files
data/
  input/                            Place PDF files here
  sample_clean_input.txt            Smoke-test input (clean, clear examples)
  sample_noisy_academic_input.txt   Realistic noisy academic text
  sample_edge_cases_input.txt       Difficult and borderline cases
```

## Mock LLM mode

`extractor.py` simulates LLM extraction using keyword heuristics. It assigns `knowledge_type`, `category`, `confidence_level`, and the observe-and-respond fields without calling an external API. Replace `extract_entry()` with a real LLM call in a later LLM-integration iteration after PDF ingestion is working.

## Rejected chunk schema

```json
{
  "status": "rejected",
  "reason": "Methodology-only content",
  "failed_checks": ["methodology_only"],
  "chunk_id": "chunk_0003",
  "source_document": "document.txt"
}
```

Failed check labels: `not_mandi_specific`, `not_climate_related`, `methodology_only`, `literature_review_only`, `other_community`, `political_without_climate_knowledge`, `too_vague`, `no_practical_decision_value`.

## Accepted entry schema

```json
{
  "id": "MK-CL-001",
  "raw_text": "...",
  "standardized_statement": "...",
  "location": "not documented in source",
  "knowledge_type": "Traditional environmental observations",
  "category": "Soil Assessment",
  "context_of_use": "...",
  "action_taken": ["Apply knowledge to farming decision"],
  "exceptions": ["May vary by location or year"],
  "confidence_level": "High — consistent with traditional practice reported across generations",
  "cultural_notes": "Cultural transmission not documented in source.",
  "source": {
    "citation": "document.txt",
    "page": "page not available",
    "location": "not documented in source"
  },
  "keywords": ["soil", "farming", "season", "observation"]
}
```

### Allowed knowledge types

- Traditional environmental observations
- Seasonal forecasting practices
- Agricultural adaptation strategies
- Local indicators of climate variability

### Allowed categories

- Rain Prediction, Soil Assessment, Crop Timing, Flood Response
- Drought Response, Plant Use, Seasonal Observation, Farming Adaptation
