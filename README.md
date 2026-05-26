# LLM-Based Climate Knowledge Preservation and AI Chatbot

This repository scaffolds a semi-automated pipeline for preserving and
operationalising Mandi/Garo Indigenous climate-related knowledge from research
PDFs.

The current project stage is not a full chatbot or final extraction system. It
is a clean, modular GitHub structure with placeholder modules for input coverage
checking, PDF text extraction, filtering, validation, review routing, and run
reporting.

## Why Semi-Automated?

This project involves Indigenous climate knowledge. The system must support
human review rather than replace it. Weak, generic, incorrectly grounded, or
unrelated records should not be automatically accepted. Knowledge from other
communities, such as Fisherfolk knowledge, must not be mixed into the Mandi/Garo
dataset unless it is explicitly marked as non-target comparison/context data.

## Manual Dataset

Place the real reviewed manual dataset at:

```text
data/manual_dataset/combined_dataset.json
```

The scaffold currently contains an empty JSON array so the pipeline can run.

## Pipeline Stages

1. Check source coverage against `data/source_manifest.yaml`.
2. Extract text from PDFs in `data/raw_pdfs/`.
3. Clean extracted text and detect likely corrupted text.
4. Apply section and rule-based filters.
5. Run placeholder embedding relevance screening.
6. Optionally run LLM-assisted extraction later.
7. Validate records against the final JSON schema.
8. Check duplicate IDs and source metadata.
9. Route records to valid, flagged, and rejected outputs.
10. Export human review CSV and run reports.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Example Commands

CLI scaffold:

```bash
python -m pipeline.pipeline_runner --input data/raw_pdfs --manual-dataset data/manual_dataset/combined_dataset.json --run-name test_run --dry-run
```

The command currently imports the runner stub and exits without processing data.
Implementation can be added module by module.

Future run without LLM calls:

```bash
python -m pipeline.pipeline_runner --input data/raw_pdfs --manual-dataset data/manual_dataset/combined_dataset.json --run-name test_run --no-llm
```

Run tests:

```bash
pytest
```

Docker:

```bash
docker compose run --rm pipeline
docker compose run --rm tests
```

## Output Folder Structure

The planned run folder layout is:

```text
runs/test_run/
  extracted_text/
  chunks/
  filtered/
  embedded_screening/
  llm_candidates/
  valid/
  flagged/
  rejected/
  logs/
  reports/
```

The output router is currently a stub. Later, it can be implemented to write:

- `valid/valid_records.json`
- `flagged/flagged_records.json`
- `rejected/rejected_records.json`
- `flagged/human_review_sheet.csv`

## Final JSON Schema

```json
{
  "id": "",
  "raw_text": "",
  "semantic_facts": [],
  "location": "",
  "knowledge_type": "",
  "category": "",
  "exceptions": "",
  "confidence_level": "",
  "confidence_note": "",
  "source": {
    "citation": "",
    "page": ""
  },
  "keywords": []
}
```
