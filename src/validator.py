"""Schema validation for extracted knowledge entries."""

import re

ALLOWED_KNOWLEDGE_TYPES = {
    "Traditional environmental observations",
    "Seasonal forecasting practices",
    "Agricultural adaptation strategies",
    "Local indicators of climate variability",
}

ALLOWED_CATEGORIES = {
    "Rain Prediction",
    "Soil Assessment",
    "Crop Timing",
    "Flood Response",
    "Drought Response",
    "Plant Use",
    "Seasonal Observation",
    "Farming Adaptation",
}

REQUIRED_FIELDS = [
    "id", "raw_text", "standardized_statement", "location",
    "knowledge_type", "category", "context_of_use",
    "action_taken", "exceptions", "confidence_level",
    "cultural_notes", "source", "keywords",
]

_CONF_PATTERN = re.compile(r"^(High|Medium|Low) — .+")


def validate_entry(entry: dict) -> list[dict]:
    """Return a list of error dicts. An empty list means the entry is valid."""
    eid = entry.get("id", "?")
    errors = []

    for field in REQUIRED_FIELDS:
        if field not in entry:
            errors.append({"entry_id": eid, "field": field, "error": "missing field"})

    if "knowledge_type" in entry and entry["knowledge_type"] not in ALLOWED_KNOWLEDGE_TYPES:
        errors.append({
            "entry_id": eid,
            "field": "knowledge_type",
            "error": f"invalid value '{entry['knowledge_type']}'",
        })

    if "category" in entry and entry["category"] not in ALLOWED_CATEGORIES:
        errors.append({
            "entry_id": eid,
            "field": "category",
            "error": f"invalid value '{entry['category']}'",
        })

    if "confidence_level" in entry:
        if not _CONF_PATTERN.match(str(entry["confidence_level"])):
            errors.append({
                "entry_id": eid,
                "field": "confidence_level",
                "error": "must match 'High|Medium|Low — reason'",
            })

    if "standardized_statement" in entry and not str(entry["standardized_statement"]).strip():
        errors.append({"entry_id": eid, "field": "standardized_statement", "error": "empty"})

    if "source" in entry:
        src = entry["source"]
        if not isinstance(src, dict):
            errors.append({"entry_id": eid, "field": "source", "error": "must be an object"})
        else:
            for sub in ("citation", "page", "location"):
                if sub not in src:
                    errors.append({"entry_id": eid, "field": f"source.{sub}", "error": "missing"})

    if "keywords" in entry:
        kw = entry["keywords"]
        if not isinstance(kw, list):
            errors.append({"entry_id": eid, "field": "keywords", "error": "must be a list"})
        elif not (4 <= len(kw) <= 6):
            errors.append({
                "entry_id": eid,
                "field": "keywords",
                "error": f"must have 4–6 items, got {len(kw)}",
            })

    return errors
