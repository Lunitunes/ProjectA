"""
Iteration 6 — Embedding-Based Relevance Screening

This script is the preliminary semantic relevance filter for the knowledge pipeline.

How it works:
  1. Load the accepted combined dataset (structured knowledge records).
  2. Embed each dataset record using a sentence-transformer model.
  3. Build (or reload) a FAISS index from those embeddings.
  4. Load incoming chunks from the extraction pipeline.
  5. Embed each incoming chunk as a query.
  6. Search the FAISS index for the top-k most similar dataset records.
  7. Assign a relevance label based on the best similarity score.
  8. Write results and a summary to JSON files.

Note on similarity: vectors are L2-normalised before indexing. FAISS IndexFlatIP
then computes inner product, which equals cosine similarity on normalised vectors.
Scores range from -1 to 1; higher means more similar.

Usage:
  python scripts/screen_chunks_by_embedding.py \
    --chunks data/sample_incoming_chunks.json \
    --dataset data/combined_fixed_dataset.json \
    --index data/indexes/combined_fixed_dataset.faiss \
    --records data/indexes/combined_fixed_dataset_records.json \
    --top-k 5 \
    --out output/relevance_screening_results.json \
    --summary output/relevance_screening_summary.json
"""

import argparse
import json
import os
import sys

import numpy as np

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

THRESHOLDS = {
    "high": 0.70,
    "possible": 0.55,
}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_json(path, label):
    if not os.path.exists(path):
        sys.exit(f"Error: {label} file not found: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_dataset(path):
    data = load_json(path, "dataset")
    if not isinstance(data, list) or len(data) == 0:
        sys.exit(f"Error: dataset at {path} must be a non-empty JSON array.")
    return data


def load_chunks(path):
    """
    Load incoming chunks. Accepts two formats:
      - List of dicts with keys: chunk_id, source_file, page, text
      - List of plain strings (chunk_id and source_file are auto-assigned)
    """
    data = load_json(path, "chunks")
    if not isinstance(data, list) or len(data) == 0:
        sys.exit(f"Error: chunks file at {path} must be a non-empty JSON array.")

    normalised = []
    for i, item in enumerate(data):
        if isinstance(item, str):
            normalised.append({
                "chunk_id": f"chunk_{i + 1:03d}",
                "source_file": "unknown",
                "page": "unknown",
                "text": item,
            })
        elif isinstance(item, dict):
            normalised.append(item)
        else:
            print(f"Warning: skipping unexpected item at index {i} in chunks file.")
    return normalised


# ---------------------------------------------------------------------------
# Embedding records
# ---------------------------------------------------------------------------

def build_embedding_records(dataset):
    """
    Convert each dataset entry into flat embedding records — one per semantic fact.
    Each fact gets a unique embedding_id in the form {id}__SF{n:03d}.
    Falls back to raw_text for entries that have no semantic_facts.
    """
    records = []
    for entry in dataset:
        entry_id = entry.get("id", f"entry_{len(records)}")
        common = {
            "parent_id": entry_id,
            "category": entry.get("category", ""),
            "knowledge_type": entry.get("knowledge_type", ""),
            "source": entry.get("source", {}),
        }
        facts = entry.get("semantic_facts") or []
        if facts:
            for n, fact in enumerate(facts, start=1):
                text = fact.strip()
                if text:
                    records.append({
                        "embedding_id": f"{entry_id}__SF{n:03d}",
                        "text": text,
                        **common,
                    })
        else:
            text = entry.get("raw_text", "").strip()
            if text:
                records.append({
                    "embedding_id": entry_id,
                    "text": text,
                    **common,
                })
    return records


# ---------------------------------------------------------------------------
# FAISS index
# ---------------------------------------------------------------------------

def build_index(embeddings):
    """Build a FAISS flat inner-product index from normalised embeddings."""
    import faiss  # imported here so the error message is clear if not installed
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings.astype(np.float32))
    return index


def save_index(index, index_path, records, records_path):
    import faiss
    for path in [index_path, records_path]:
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
    faiss.write_index(index, index_path)
    with open(records_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"  Saved FAISS index to: {index_path}")
    print(f"  Saved embedding records to: {records_path}")


def load_index(index_path, records_path):
    import faiss
    index = faiss.read_index(index_path)
    records = load_json(records_path, "embedding records")
    return index, records


def get_or_build_index(records, model, index_path, records_path):
    """
    Load the FAISS index and records from disk if both files exist.
    Otherwise embed all records, build the index, and save to disk.
    """
    if os.path.exists(index_path) and os.path.exists(records_path):
        print(f"  Loading existing index from: {index_path}")
        index, saved_records = load_index(index_path, records_path)
        if index.ntotal == len(saved_records) == len(records):
            print(f"  Loaded {index.ntotal} vectors from existing index.")
            return index, saved_records
        print(
            "  Existing index is stale or inconsistent "
            f"(index={index.ntotal}, saved_records={len(saved_records)}, "
            f"dataset_records={len(records)}). Rebuilding..."
        )

    print(f"  Building new index from {len(records)} records...")
    texts = [r["text"] for r in records]
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
        batch_size=32,
    )
    index = build_index(embeddings)
    save_index(index, index_path, records, records_path)
    print(f"  Index built with {index.ntotal} vectors (dim={embeddings.shape[1]}).")
    return index, records


# ---------------------------------------------------------------------------
# Screening
# ---------------------------------------------------------------------------

def assign_relevance(score):
    if score >= THRESHOLDS["high"]:
        return "high", "send_to_extraction"
    elif score >= THRESHOLDS["possible"]:
        return "possible", "manual_review"
    else:
        return "low", "manual_review_or_reject"


def screen_chunks(chunks, model, index, records, top_k):
    texts = [c.get("text", "") for c in chunks]
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
        batch_size=32,
    )

    scores_matrix, indices_matrix = index.search(
        embeddings.astype(np.float32), top_k
    )

    results = []
    for i, chunk in enumerate(chunks):
        top_matches = []
        for rank, (score, idx) in enumerate(
            zip(scores_matrix[i], indices_matrix[i])
        ):
            if idx < 0:
                continue
            rec = records[idx]
            matched_text = rec["text"]
            top_matches.append({
                "rank": rank + 1,
                "embedding_id": rec["embedding_id"],
                "parent_id": rec["parent_id"],
                "score": round(float(score), 4),
                "category": rec["category"],
                "knowledge_type": rec["knowledge_type"],
                "matched_fact": (
                    matched_text[:250] + "..."
                    if len(matched_text) > 250
                    else matched_text
                ),
                "source": rec["source"],
            })

        best_score = top_matches[0]["score"] if top_matches else 0.0
        relevance, action = assign_relevance(best_score)

        results.append({
            "chunk_id": chunk.get("chunk_id", f"chunk_{i + 1:03d}"),
            "source_file": chunk.get("source_file", "unknown"),
            "page": chunk.get("page", "unknown"),
            "chunk_text": chunk.get("text", ""),
            "top_matches": top_matches,
            "best_score": best_score,
            "probable_relevance": relevance,
            "suggested_action": action,
        })

    return results


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def build_summary(results, top_k):
    counts = {"high": 0, "possible": 0, "low": 0}
    for r in results:
        counts[r["probable_relevance"]] += 1
    return {
        "total_chunks": len(results),
        "high_relevance": counts["high"],
        "possible_relevance": counts["possible"],
        "low_relevance": counts["low"],
        "model": MODEL_NAME,
        "top_k": top_k,
        "thresholds": THRESHOLDS,
    }


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def write_json(data, path, label):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"{label} written to: {path}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(
        description="Embedding-based relevance screening for incoming pipeline chunks."
    )
    parser.add_argument(
        "--chunks", required=True,
        help="Path to incoming chunks JSON file.",
    )
    parser.add_argument(
        "--dataset", required=True,
        help="Path to combined fixed dataset JSON file.",
    )
    parser.add_argument(
        "--index", default="data/indexes/combined_fixed_dataset.faiss",
        help="Path to FAISS index file (built if missing).",
    )
    parser.add_argument(
        "--records", default="data/indexes/combined_fixed_dataset_records.json",
        help="Path to embedding records JSON (built if missing).",
    )
    parser.add_argument(
        "--top-k", type=int, default=5,
        help="Number of top dataset matches to return per chunk (default: 5).",
    )
    parser.add_argument(
        "--out", default="output/relevance_screening_results.json",
        help="Path for the screening results output file.",
    )
    parser.add_argument(
        "--summary", default="output/relevance_screening_summary.json",
        help="Path for the summary output file.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # Check for required libraries early with a clear error message
    try:
        import faiss  # noqa: F401
    except ImportError:
        sys.exit(
            "Error: faiss-cpu is not installed.\n"
            "Run: pip install faiss-cpu"
        )
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        sys.exit(
            "Error: sentence-transformers is not installed.\n"
            "Run: pip install sentence-transformers"
        )

    print(f"\n=== Embedding-Based Relevance Screening ===\n")

    print(f"Loading embedding model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    print(f"\nLoading dataset: {args.dataset}")
    dataset = load_dataset(args.dataset)
    records = build_embedding_records(dataset)
    print(f"  {len(records)} embedding records prepared from {len(dataset)} dataset entries.")

    print(f"\nPreparing FAISS index...")
    index, records = get_or_build_index(records, model, args.index, args.records)

    print(f"\nLoading incoming chunks: {args.chunks}")
    chunks = load_chunks(args.chunks)
    print(f"  {len(chunks)} chunks loaded.")

    print(f"\nScreening chunks (top_k={args.top_k})...")
    results = screen_chunks(chunks, model, index, records, args.top_k)

    print(f"\nWriting output files...")
    write_json(results, args.out, "Results")
    summary = build_summary(results, args.top_k)
    write_json(summary, args.summary, "Summary")

    print(f"\n--- Screening complete ---")
    print(f"  Total chunks : {summary['total_chunks']}")
    print(f"  High         : {summary['high_relevance']}")
    print(f"  Possible     : {summary['possible_relevance']}")
    print(f"  Low          : {summary['low_relevance']}")
    print()


if __name__ == "__main__":
    main()
