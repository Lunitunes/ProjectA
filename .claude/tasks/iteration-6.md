> Historical task prompt. Current implemented behavior is documented in `docs/iteration-6.md`.

Iteration 6 — Embedding-Based Relevance Screening
Purpose

This iteration introduces a preliminary embedding-based relevance screening layer for the knowledge preservation pipeline.

The goal is to move beyond basic keyword checking and test whether incoming document chunks are semantically similar to the accepted combined dataset. This helps judge whether a paragraph or chunk from a new source is likely relevant before sending it forward for structured extraction.

This is not a chatbot implementation. It is an early retrieval and relevance validation step that supports the future RAG-based knowledge preservation system.

Current Pipeline Context

The project currently has:

A combined structured dataset of accepted Mandi/Garo climate-related knowledge records.
A schema containing fields such as:
id
raw_text
semantic_facts
location
knowledge_type
category
exceptions
confidence_level
confidence_note
source
keywords
Existing embedding/indexing code that can transform semantic facts into vector records.
A document extraction pipeline that produces paragraph-level or chunk-level text from source documents.

The next step is to connect these pieces so incoming chunks can be compared against the accepted dataset.

Key Concept

In this iteration, a query is not a user question.

A query means:

an incoming paragraph or chunk from the extraction pipeline.

Each incoming chunk is embedded and compared against the FAISS index built from the combined dataset.

Proposed Flow

Combined structured dataset
↓
Split semantic_facts into atomic embedding records
↓
Embed semantic fact records
↓
Build or load FAISS index
↓
Incoming paragraph/chunk from extraction pipeline
↓
Embed incoming chunk as query
↓
Compare against FAISS index
↓
Return top-k matching semantic facts
↓
Assign probable relevance label
↓
Send high-relevance chunks forward for extraction
↓
Flag lower-scoring chunks for manual review

Why This Iteration Matters

Keyword-based filtering is limited because it depends on exact words appearing in the text.

For example, a keyword system may miss relevant chunks if the source uses different wording such as:

water flow instead of flood control
crop timing instead of seasonal practice
seed storage instead of seed preservation
forest collection instead of foraging

Embedding-based screening is more useful because it compares meaning rather than exact words.

This allows the pipeline to identify chunks that are semantically close to accepted knowledge records, even when the wording is different.

Intended Use

The embedding screening layer should be used as a preliminary relevance filter.

It should answer:

Does this incoming chunk look semantically similar to knowledge already accepted into the combined dataset?

It should not make final decisions about cultural or factual validity.

Low-scoring chunks should not be automatically deleted, because they may contain new valid knowledge not yet represented in the existing dataset.

Expected Input

The input should be a JSON file containing chunks from the extraction pipeline.

Preferred format:

[
{
"chunk_id": "chunk_001",
"source_file": "example.pdf",
"page": "4",
"text": "Incoming paragraph text here..."
}
]

The script may also support a simpler list of strings:

[
"Incoming paragraph text here...",
"Another paragraph text here..."
]

Expected Output

The output should include the original chunk, top semantic matches from the combined dataset, similarity scores, and a relevance judgement.

Example:

[
{
"chunk_id": "chunk_001",
"source_file": "example.pdf",
"page": "4",
"chunk_text": "Garo women dry seeds in the sun before storing them in bamboo baskets.",
"top_matches": [
{
"rank": 1,
"embedding_id": "MK-MP-045__SF003",
"parent_id": "MK-MP-045",
"score": 0.82,
"category": "Farming Adaptation",
"knowledge_type": "Agricultural adaptation strategies",
"matched_fact": "Seeds were dried in the sun in the Bengali month of Kartik.",
"source": {
"citation": "Dey, S. (2004). Degrading Forest Environment and Local Garo Females in Modhupur Garh, Bangladesh.",
"page": "58-59"
}
}
],
"best_score": 0.82,
"probable_relevance": "high",
"suggested_action": "send_to_extraction"
}
]

Relevance Thresholds

Initial threshold logic:

Score Range	Relevance Label	Suggested Action
>= 0.70	High relevance	send_to_extraction
0.55 - 0.69	Possible relevance	manual_review
< 0.55	Low relevance	manual_review_or_reject

These thresholds are preliminary and should be tuned after testing with real chunks.

Important Limitation

This method compares new chunks against existing accepted records.

This means it may fail to detect genuinely new knowledge that is not already represented in the combined dataset.

Therefore, low-scoring chunks should be reviewed rather than automatically removed.

Summary Output

The script should also create a summary file.

Example:

{
"total_chunks": 20,
"high_relevance": 8,
"possible_relevance": 7,
"low_relevance": 5,
"model": "sentence-transformers/all-MiniLM-L6-v2",
"top_k": 5,
"thresholds": {
"high": 0.70,
"possible": 0.55
}
}

Success Criteria

This iteration is successful if:

Incoming chunks can be loaded from JSON.
Each chunk can be embedded using the same model as the dataset index.
The chunk can be searched against the FAISS index.
The top-k matching semantic facts are returned.
Match metadata is preserved.
Each chunk receives a probable relevance label.
Results are saved in a readable JSON output.
Low-scoring chunks are flagged for review rather than automatically deleted.
The script can be run from the command line.
Suggested Files

Possible files to add:

scripts/screen_chunks_by_embedding.py
data/sample_incoming_chunks.json
output/relevance_screening_results.json
output/relevance_screening_summary.json
docs/iteration-6.md

Use the existing folder structure if different.

Presentation Explanation

This iteration introduces an embedding-based relevance screening layer. Incoming chunks from the extraction pipeline are embedded and compared against the accepted combined dataset. Chunks with high semantic similarity are flagged as likely relevant and passed forward for structured extraction. Lower-scoring chunks are flagged for manual review rather than automatically deleted, because they may contain new knowledge not yet represented in the dataset.

This provides an early validation step for the future RAG system by checking whether new document chunks can be meaningfully compared against the existing knowledge base before chatbot response generation is added.

