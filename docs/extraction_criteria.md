# Extraction Criteria

## Accept

Accept records only when they contain a clear Mandi/Garo Indigenous
climate-related knowledge claim grounded in the source text. The record should
include the actual sentence or paragraph, a specific source page, useful
keywords, and confidence notes.

Good candidates may describe traditional farming practices, climate adaptation,
plant use, forest or land management, environmental observations, rainfall
patterns, drought responses, or cultural practices related to climate and place.

## Flag

Flag records when they might be useful but need human judgment. Common reasons:

- Raw text is very short.
- The location is broad or unclear.
- `semantic_facts` is empty or too close to the raw text.
- Confidence is Low.
- Source page is missing.
- Keywords contain duplicates.
- The claim may be culturally sensitive or uncertain.

## Reject

Reject records when they do not contain community knowledge or cannot be
grounded safely. Common reasons:

- Raw text is only a title, heading, author name, or citation.
- The record repeats a paper title instead of extracting a knowledge claim.
- The text is methodology, literature review, references, or researcher process.
- The text is generic climate commentary with no Mandi/Garo grounding.
- The record is about another community and is not explicitly marked as
  comparison/context data.

## Weak Record Examples

- `Climate Change and Indigenous Communities`
- `Questionnaire data were collected from 120 respondents.`
- `The author discusses adaptation in Bangladesh.`
- `Drought is a global environmental problem.`

These examples should be flagged or rejected because they do not preserve a
specific grounded knowledge claim.
