"""Schema validation placeholders.

Implement required-field checks, type checks, confidence checks, and flagging
rules here later.
"""

REQUIRED_FIELDS = {
    "id": str,
    "raw_text": str,
    "semantic_facts": list,
    "location": str,
    "knowledge_type": str,
    "category": str,
    "exceptions": str,
    "confidence_level": str,
    "confidence_note": str,
    "source": dict,
    "keywords": list,
}

SOURCE_FIELDS = {
    "citation": str,
    "page": str,
}

ACCEPTED_CONFIDENCE = {"High", "Medium", "Low"}


def duplicate_keywords(keywords: list) -> list[str]:
    """Stub for future duplicate keyword detection."""
    return []


def remove_duplicate_keywords(record: dict) -> dict:
    """Stub for future duplicate keyword removal."""
    return record


def validate_record(record: dict, min_raw_text_length: int = 40) -> dict:
    """Stub for future record validation."""
    return {"status": "stub", "errors": [], "flags": []}


def _looks_title_only(text: str) -> bool:
    """Stub for future title-only text detection."""
    return False


def _facts_repeat_raw_text(semantic_facts: list, raw_text: str) -> bool:
    """Stub for future semantic fact repetition checks."""
    return False


def _normalize(text: str) -> str:
    """Stub for future text normalization."""
    return text
