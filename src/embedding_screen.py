"""Embedding-based relevance screening against the grounding dataset."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

THRESHOLDS = {
    "high": 0.70,
    "possible": 0.55,
}

RELEVANCE_ORDER = {
    "low": 0,
    "possible": 1,
    "high": 2,
}


@dataclass(frozen=True)
class EmbeddingScreenConfig:
    dataset_path: str = "data/combined_fixed_dataset.json"
    index_path: str = "data/indexes/combined_fixed_dataset.faiss"
    records_path: str = "data/indexes/combined_fixed_dataset_records.json"
    top_k: int = 5
    min_relevance: str = "possible"


def load_json(path: str | Path, label: str) -> Any:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"{label} file not found: {file_path}")
    return json.loads(file_path.read_text(encoding="utf-8"))


def load_dataset(path: str | Path) -> list[dict]:
    data = load_json(path, "dataset")
    if not isinstance(data, list) or len(data) == 0:
        raise ValueError(f"dataset at {path} must be a non-empty JSON array")
    return data


def load_chunks(path: str | Path) -> list[dict]:
    """Load chunks from JSON for the standalone screening command."""
    data = load_json(path, "chunks")
    if not isinstance(data, list) or len(data) == 0:
        raise ValueError(f"chunks file at {path} must be a non-empty JSON array")

    normalised: list[dict] = []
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
    return normalised


def build_embedding_records(dataset: list[dict]) -> list[dict]:
    """Convert dataset entries into one embedding record per semantic fact."""
    records: list[dict] = []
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


def build_index(embeddings):
    """Build a FAISS flat inner-product index from normalised embeddings."""
    import faiss
    import numpy as np

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings.astype(np.float32))
    return index


def save_index(index, index_path: str | Path, records: list[dict], records_path: str | Path) -> None:
    import faiss

    index_file = Path(index_path)
    records_file = Path(records_path)
    index_file.parent.mkdir(parents=True, exist_ok=True)
    records_file.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(index_file))
    records_file.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_index(index_path: str | Path, records_path: str | Path):
    import faiss

    index = faiss.read_index(str(index_path))
    records = load_json(records_path, "embedding records")
    return index, records


def get_or_build_index(
    records: list[dict],
    model,
    index_path: str | Path,
    records_path: str | Path,
):
    """Load a reusable FAISS index or rebuild it when the cache is stale."""
    index_file = Path(index_path)
    records_file = Path(records_path)
    if index_file.exists() and records_file.exists():
        index, saved_records = load_index(index_file, records_file)
        if index.ntotal == len(saved_records) == len(records):
            return index, saved_records

    texts = [record["text"] for record in records]
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
        batch_size=32,
    )
    index = build_index(embeddings)
    save_index(index, index_file, records, records_file)
    return index, records


def assign_relevance(score: float) -> tuple[str, str]:
    if score >= THRESHOLDS["high"]:
        return "high", "send_to_extraction"
    if score >= THRESHOLDS["possible"]:
        return "possible", "manual_review"
    return "low", "manual_review_or_reject"


def relevance_passes(label: str, min_relevance: str = "possible") -> bool:
    if min_relevance not in RELEVANCE_ORDER:
        raise ValueError(
            f"min_relevance must be one of {sorted(RELEVANCE_ORDER)}, got {min_relevance!r}"
        )
    return RELEVANCE_ORDER.get(label, -1) >= RELEVANCE_ORDER[min_relevance]


def screen_chunks(chunks: list[dict], model, index, records: list[dict], top_k: int) -> list[dict]:
    import numpy as np

    texts = [chunk.get("text") or chunk.get("raw_text") or "" for chunk in chunks]
    if not texts:
        return []

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
        batch_size=32,
    )
    scores_matrix, indices_matrix = index.search(
        embeddings.astype(np.float32),
        top_k,
    )

    results: list[dict] = []
    for i, chunk in enumerate(chunks):
        top_matches = []
        for rank, (score, idx) in enumerate(zip(scores_matrix[i], indices_matrix[i])):
            if idx < 0:
                continue
            record = records[idx]
            matched_text = record["text"]
            top_matches.append({
                "rank": rank + 1,
                "embedding_id": record["embedding_id"],
                "parent_id": record["parent_id"],
                "score": round(float(score), 4),
                "category": record["category"],
                "knowledge_type": record["knowledge_type"],
                "matched_fact": (
                    matched_text[:250] + "..."
                    if len(matched_text) > 250
                    else matched_text
                ),
                "source": record["source"],
            })

        best_score = top_matches[0]["score"] if top_matches else 0.0
        relevance, action = assign_relevance(best_score)
        results.append({
            "chunk_id": chunk.get("chunk_id", f"chunk_{i + 1:03d}"),
            "source_file": chunk.get("source_document") or chunk.get("source_file", "unknown"),
            "page": chunk.get("page", "unknown"),
            "chunk_text": chunk.get("text") or chunk.get("raw_text") or "",
            "top_matches": top_matches,
            "best_score": best_score,
            "probable_relevance": relevance,
            "suggested_action": action,
        })

    return results


def build_summary(
    results: list[dict],
    top_k: int,
    min_relevance: str = "possible",
) -> dict:
    counts = {"high": 0, "possible": 0, "low": 0}
    for result in results:
        counts[result["probable_relevance"]] += 1
    return {
        "total_chunks": len(results),
        "high_relevance": counts["high"],
        "possible_relevance": counts["possible"],
        "low_relevance": counts["low"],
        "passed_to_extraction": sum(
            1
            for result in results
            if relevance_passes(result["probable_relevance"], min_relevance)
        ),
        "rejected_before_extraction": sum(
            1
            for result in results
            if not relevance_passes(result["probable_relevance"], min_relevance)
        ),
        "model": MODEL_NAME,
        "top_k": top_k,
        "thresholds": THRESHOLDS,
        "min_relevance_for_extraction": min_relevance,
    }


def screen_chunks_for_pipeline(
    chunks: list[dict],
    config: EmbeddingScreenConfig,
) -> tuple[list[dict], dict]:
    """Load model/index and screen chunks for use inside run_pipeline()."""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "sentence-transformers is not installed. Run: pip install sentence-transformers"
        ) from exc

    try:
        import faiss  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("faiss-cpu is not installed. Run: pip install faiss-cpu") from exc

    model = SentenceTransformer(MODEL_NAME)
    dataset = load_dataset(config.dataset_path)
    records = build_embedding_records(dataset)
    index, records = get_or_build_index(
        records,
        model,
        config.index_path,
        config.records_path,
    )
    results = screen_chunks(chunks, model, index, records, config.top_k)
    return results, build_summary(results, config.top_k, config.min_relevance)
