"""Rule-based filtering placeholders.

Implement low-cost positive and negative signal scoring here.
"""


def load_filter_config(path: str) -> dict:
    """Stub for future filter configuration loading."""
    return {}


def score_text(text: str, filter_config: dict) -> dict:
    """Stub for future rule scoring."""
    return {"score": 0, "positive_matches": [], "negative_matches": []}


def classify_text(text: str, filter_config: dict, accept_score: int = 2, reject_score: int = -2) -> dict:
    """Stub for future rule-based classification."""
    return {"score": 0, "positive_matches": [], "negative_matches": [], "status": "stub"}
