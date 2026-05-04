"""Near-duplicate detection using Jaccard similarity on word sets."""


def _jaccard(text_a: str, text_b: str) -> float:
    words_a = set(text_a.lower().split())
    words_b = set(text_b.lower().split())
    if not words_a or not words_b:
        return 0.0
    return len(words_a & words_b) / len(words_a | words_b)


def find_duplicates(entries: list[dict], threshold: float = 0.7) -> list[dict]:
    """
    Compare every pair of accepted entries.
    Return pairs whose Jaccard content similarity >= threshold.
    """
    candidates = []
    for i in range(len(entries)):
        for j in range(i + 1, len(entries)):
            score = _jaccard(entries[i]["standardized_statement"], entries[j]["standardized_statement"])
            if score >= threshold:
                candidates.append({
                    "entry_id_a":       entries[i]["id"],
                    "entry_id_b":       entries[j]["id"],
                    "similarity_score": round(score, 4),
                    "method":           "jaccard",
                })
    return candidates
