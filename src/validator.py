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
    entry_id = entry.get("id", "?")
    validation_errors = []

    for field in REQUIRED_FIELDS:
        if field not in entry:
            validation_errors.append({
                "entry_id": entry_id,
                "field": field,
                "error": "missing field",
            })

    if "knowledge_type" in entry and entry["knowledge_type"] not in ALLOWED_KNOWLEDGE_TYPES:
        validation_errors.append({
            "entry_id": entry_id,
            "field": "knowledge_type",
            "error": f"invalid value '{entry['knowledge_type']}'",
        })

    if "category" in entry and entry["category"] not in ALLOWED_CATEGORIES:
        validation_errors.append({
            "entry_id": entry_id,
            "field": "category",
            "error": f"invalid value '{entry['category']}'",
        })

    if "confidence_level" in entry:
        if not _CONF_PATTERN.match(str(entry["confidence_level"])):
            validation_errors.append({
                "entry_id": entry_id,
                "field": "confidence_level",
                "error": "must match 'High|Medium|Low — reason'",
            })

    if "standardized_statement" in entry and not str(entry["standardized_statement"]).strip():
        validation_errors.append({
            "entry_id": entry_id,
            "field": "standardized_statement",
            "error": "empty",
        })

    if "source" in entry:
        source = entry["source"]
        if not isinstance(source, dict):
            validation_errors.append({
                "entry_id": entry_id,
                "field": "source",
                "error": "must be an object",
            })
        else:
            for source_field in ("citation", "page", "location"):
                if source_field not in source:
                    validation_errors.append({
                        "entry_id": entry_id,
                        "field": f"source.{source_field}",
                        "error": "missing",
                    })

    if "keywords" in entry:
        keywords = entry["keywords"]
        if not isinstance(keywords, list):
            validation_errors.append({
                "entry_id": entry_id,
                "field": "keywords",
                "error": "must be a list",
            })
        elif not (4 <= len(keywords) <= 6):
            validation_errors.append({
                "entry_id": entry_id,
                "field": "keywords",
                "error": f"must have 4–6 items, got {len(keywords)}",
            })

    return validation_errors
