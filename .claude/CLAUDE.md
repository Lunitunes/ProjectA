# CLAUDE.md

This project builds a data extraction pipeline for Mandi/Garo climate-related Indigenous knowledge.

Always follow the extraction rules in `.claude/docs/extraction-criteria.md`, but do not re-read that file unless:
- the task explicitly asks you to update extraction rules
- validation logic depends on the full criteria
- you are unsure about an extraction rule



For normal coding tasks, use the summarized rules below.

## Current Project Shape

- `run.py` is the main extraction CLI and guided runner.
- Core extraction code lives in `src/`.
- `scripts/screen_chunks_by_embedding.py` is the non-interactive embedding screening workflow.
- `scripts/interactive_screen.py` is the guided embedding screening workflow.
- `data/combined_fixed_dataset.json` is the canonical grounding dataset for screening.
- `data/indexes/` contains generated FAISS cache files and should not be treated as source truth.
- `output/` contains generated run artifacts and should not be committed.
- The extractor is still mock/rule-based unless the current task explicitly asks for real LLM integration.

## Token Control

Do not read generated output files, real PDFs, previous task files, or large data files unless the current task explicitly requires them.

Before opening additional files beyond the current task and this file, briefly state which files are needed.

Never scan the full repository automatically.

## Summary Rules

Accept entries only if they are:
- specifically about the Mandi/Garo community in Bangladesh
- related to climate, environment, seasons, land, crops, plants, or agricultural adaptation
- observational or experiential
- useful for real decisions about farming, land, plants, weather, seasons, or environmental change

## Tacit Knowledge Priority

Tacit knowledge is preferred but not mandatory.

Prioritise lived experience, repeated observation, seasonal practice, farming activity, community transmission, and direct environmental interaction.

Do not infer tacit knowledge unless the source supports it.

When uncertain, reject the entry or mark confidence as Low.

## Allowed Knowledge Types

- Traditional environmental observations
- Seasonal forecasting practices
- Agricultural adaptation strategies
- Local indicators of climate variability

## Allowed Categories

- Rain Prediction
- Soil Assessment
- Crop Timing
- Flood Response
- Drought Response
- Plant Use
- Seasonal Observation
- Farming Adaptation

## Reject

Reject:
- other communities
- generic Bangladesh content
- methodology-only content
- literature-review-only content
- academic frameworks
- political/land-rights content without climate knowledge
- generic statistics
- unrelated cultural or religious practices
- vague background facts with no practical decision value

## Traceability Rules

Every accepted entry must preserve source traceability.

Every rejected chunk must also preserve enough evidence for review.

Rejected chunks should include:
- rejection status
- reason
- failed checks
- chunk id
- source document
- page if available
- raw text or raw text preview

Do not silently discard uncertain chunks.

Do not hide the text that caused a rejection unless it is genuinely empty or unreadable.

## Chunking Rules

Chunking should preserve context without creating oversized chunks.

For PDF-derived text:
- preserve page numbers
- avoid tiny useless fragments where practical
- avoid treating standalone headings as meaningful knowledge chunks
- avoid merging unrelated sections where practical
- record enough metadata to debug chunk quality

Chunking does not need to be perfect, but it must be inspectable.

## Scope Boundary

Do not build chatbot, embeddings, database, frontend, real LLM integration, OCR, or fine-tuning unless the current task explicitly asks for it.

Focus on the current iteration only.

Do not add detailed future iteration plans unless explicitly asked.
