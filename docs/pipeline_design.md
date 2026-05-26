# Pipeline Design

The final system is a hybrid pipeline. It combines cheap deterministic checks
with optional LLM assistance and human review.

The pipeline starts by checking which PDF sources are expected and which are
actually present. It then extracts page-level text from each PDF, cleans obvious
formatting noise, and flags text that appears corrupted or unusable.

Next, the system filters out sections that are usually about researcher process,
such as methodology, abstract, literature review, and references. Rule-based
filters score remaining text using positive Mandi/Garo climate signals and
negative researcher-process signals.

Embedding screening will later compare candidate text with the reviewed manual
Mandi/Garo dataset. This should help identify whether new candidates are
semantically close to already accepted examples. The scaffold currently provides
a placeholder so the interface is ready without requiring a model download.

LLM extraction is optional and disabled by default. When added, it should produce
structured candidate records only from grounded source text. It must not accept
weak or unrelated claims without review.

The final validation layer checks schema fields, field types, duplicate IDs,
source metadata, confidence, source page references, and keyword duplicates.
Records are routed into valid, flagged, and rejected groups. Flagged and rejected
records are exported to a CSV for human review before any final dataset update.
