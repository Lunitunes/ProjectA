# Iteration 2 Task

Fix the existing extraction pipeline so it matches the required project schema and is tested against more realistic academic-style input.

Do not rebuild the project from scratch.

Do not add:
- chatbot functionality
- embeddings
- database storage
- frontend
- PDF parsing
- fine-tuning
- real LLM API calls

Keep token use controlled. Read only the files needed for this task.

Do not read `.claude/docs/extraction-criteria.md` unless validation logic cannot be completed from `.claude/CLAUDE.md`.

---

## Context

Iteration 1 created the basic pipeline structure.

Iteration 2 is a correction and realism pass.

The goal is to make the pipeline:

1. match the required accepted-entry schema
2. reject weak or irrelevant academic content more reliably
3. test against noisy and edge-case inputs
4. document sample inputs honestly in the README

---

## Required Accepted Entry Schema

Accepted entries must use this exact structure:

{
  "id": "MK-CL-001",
  "raw_text": "",
  "standardized_statement": "",
  "location": "",
  "knowledge_type": "",
  "category": "",
  "context_of_use": "",
  "action_taken": [],
  "exceptions": [],
  "confidence_level": "",
  "cultural_notes": "",
  "source": {
    "citation": "",
    "page": "",
    "location": ""
  },
  "keywords": []
}

---

## Schema Fixes Required

Update the existing pipeline so that:

1. IDs are sequential:
   - `MK-CL-001`
   - `MK-CL-002`
   - `MK-CL-003`

2. Rename incorrect fields:
   - `raw_chunk` → `raw_text`
   - `content` → `standardized_statement`
   - `confidence` → `confidence_level`

3. Remove unsupported fields:
   - remove `tacit_knowledge` from accepted entries

4. Add missing required fields:
   - `location`
   - `cultural_notes`
   - `source`
   - `keywords`

5. `confidence_level` must use this format:
   - `High — reason`
   - `Medium — reason`
   - `Low — reason`

6. `source` must include:
   - `citation`
   - `page`
   - `location`

7. `keywords` must contain 4–6 lowercase terms.

8. `action_taken` and `exceptions` should be arrays when applicable.

9. If the observe-and-respond rule is not applicable, use:
   - `"context_of_use": "not_applicable"`
   - `"action_taken": "not_applicable"`
   - `"exceptions": "not_applicable"`

10. Do not use `null`.

11. Do not leave blank strings.

12. Do not invent source details. Use fallback values instead:
   - `"not documented in source"`
   - `"page not available"`
   - `"Cultural transmission not documented in source."`

---

## Realistic Sample Inputs

The current sample input is too clean. It should not be treated as proof that the pipeline works on real academic sources.

Create or update these sample files:

### 1. `data/sample_clean_input.txt`

Purpose:
- simple smoke test
- clear valid examples
- confirms the pipeline runs end-to-end

This file can stay relatively clean.

### 2. `data/sample_noisy_academic_input.txt`

Purpose:
- test realistic academic noise

Include examples of:
- introduction-style text
- methodology paragraphs
- literature review wording
- generic Bangladesh climate statistics
- political or land-rights discussion without climate knowledge
- content about other communities such as Chakma, Hajong, or fisherfolk
- only a few valid Mandi/Garo climate knowledge paragraphs mixed in

The pipeline should reject most of this file.

### 3. `data/sample_edge_cases_input.txt`

Purpose:
- test difficult judgement cases

Include examples of:
- vague Mandi/Garo background facts
- plant taxonomy with no decision value
- cultural or religious content unrelated to climate/agriculture
- climate-related content not specific to Mandi/Garo
- Mandi/Garo knowledge with missing page/location details
- one or two valid but low-confidence entries

---

## Rejection Behaviour

Improve rejected chunk reporting.

Rejected chunks should use this structure:

{
  "status": "rejected",
  "reason": "",
  "failed_checks": [],
  "chunk_id": "",
  "source_document": ""
}

Use clear failed check labels such as:

[
  "not_mandi_specific",
  "not_climate_related",
  "methodology_only",
  "literature_review_only",
  "generic_bangladesh_content",
  "other_community",
  "political_without_climate_knowledge",
  "too_vague",
  "no_practical_decision_value"
]

The pipeline should not silently discard uncertain chunks.

---

## Tests Required

Update or add tests proving the pipeline can:

- accept valid Mandi/Garo climate/agriculture knowledge
- reject methodology-only content
- reject literature-review-only content
- reject other-community content
- reject generic Bangladesh content
- reject vague background facts
- reject plant taxonomy without decision value
- reject political or land-rights content without climate knowledge
- handle missing source details using fallback values
- produce valid accepted entries matching the required schema
- produce rejected chunks with clear rejection reasons

---

## README Updates

Update the README so it documents the corrected schema.

Also add a section called:

## Sample Inputs

Place this section after the input data section and before the output files section.

Add this wording or something equivalent:

The sample input files are used to test different parts of the pipeline.

- `sample_clean_input.txt` is only for smoke testing. It uses clear, easy examples to confirm the pipeline can run end-to-end.
- `sample_noisy_academic_input.txt` is used to test whether the pipeline can reject irrelevant academic content such as methodology, literature review material, generic Bangladesh climate statistics, and content about other communities.
- `sample_edge_cases_input.txt` is used to test difficult cases such as vague Mandi/Garo background facts, plant taxonomy without decision value, missing source details, and low-confidence entries.

The clean sample should not be treated as proof that the pipeline works on real academic papers. Real source documents are expected to be noisy, indirect, and inconsistent.

A useful pipeline should not only extract valid entries. It should also reject weak, vague, unrelated, or non-Mandi/Garo-specific content and record clear rejection reasons in `rejected_chunks.json`.

---

## Output Files

The pipeline must still produce:

- `accepted_entries.json`
- `rejected_chunks.json`
- `validation_errors.json`
- `duplicate_candidates.json`
- `extraction_report.md`

---

## After Editing

After making changes:

1. Run the tests.
2. Run the pipeline on the sample inputs if practical.
3. Summarise:
   - files changed
   - schema fixes made
   - noisy and edge cases added
   - test result
   - remaining limitations

Do not add features outside this iteration.